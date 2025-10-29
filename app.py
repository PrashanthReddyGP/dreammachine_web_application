# LIBRARIES
import os
import sys
import asyncio
import queue
import inspect
import importlib
import traceback # Import traceback for detailed error logging
from fastapi import FastAPI, HTTPException, WebSocket, Request, Query
from fastapi.websockets import WebSocketDisconnect
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from importlib import resources
import toml
from bs4 import BeautifulSoup # Keep if you stick to server-side HTML injection
from typing import Dict, List, Optional # Updated typing
from binance.async_client import AsyncClient
from pydantic import BaseModel
from contextlib import asynccontextmanager
import aiofiles
import logging
import json
import uvicorn
import pandas as pd # Import pandas

# Assuming these are your custom modules. Adjust paths if necessary.
from lib.logger import logger # Your custom logger instance
from modules.account import Account
from modules.base_strategy import BaseStrategy
from lib.notifier import Notifier
# from modules.chart import Chart # Uncomment if used
from modules.indicators import Indicators
from modules.indicator_verfier import IndicatorVerifier
from modules.trade import Trade # Uncommented and imported
from modules.websocket import Websocket as WS # Renamed to avoid conflict with fastapi.WebSocket
# from modules.strategy_widget import StrategyWidget # Uncomment if used
from modules.fetcher import Fetcher # Uncommented and imported
from modules.user_data_stream import UserDataStreamManager # Import your user data stream manager
from modules.state_manager import StateManager # Import your state manager

# --- Pydantic models ---
class ConnectAccountRequest(BaseModel):
    api_key: str
    secret_key: str

class StrategyFile(BaseModel):
    fileName: str
    fileContent: str

# --- Constants ---
APP_DIR = os.path.dirname(os.path.abspath(__file__))
WEB_UI_DIR = os.path.join(APP_DIR, 'web_ui')
INDEX_HTML_PATH = os.path.join(WEB_UI_DIR, 'index.html') # Keep if using direct file read
STRATEGIES_SAVE_DIR = os.path.join(APP_DIR, 'backend_strategies')
os.makedirs(STRATEGIES_SAVE_DIR, exist_ok=True)

class TradingApp:
    """
    Encapsulates the FastAPI trading application, its state, and logic.
    """

    def __init__(self):
        # --- Core Application and State ---
        self.app = FastAPI(lifespan=self.lifespan) # FastAPI app instance
        self.user_setup: Dict = {}                # User configuration
        self.client: Optional[AsyncClient] = None # Binance client instance
        self.api_key = None
        self.secret_key = None
        # The custom WebSocket manager for Binance streams. It's now async.
        self.websocket_manager: Optional[WS] = None
        self.websocket_clients: List[WebSocket] = []     # List of connected UI WebSocket clients for logs
        self.log_message_queue: queue.Queue = queue.Queue() # Queue for log messages to UI
        # Removed websocket_event_queue as Websocket is now fully async
        self.strategies_filepaths: List[str] = []     # List of paths to strategy files
        self.broadcast_log_task: Optional[asyncio.Task] = None # Task for broadcasting logs
        # Removed process_websocket_events_task as processing is done directly in async Websocket
        self.is_online: bool = False # Added is_online state
        self.logger = logger # Make the logger instance available as a class attribute
        
        self.max_candles = 500
        
        # --- Services ---
        self.notifier = Notifier()
        self.idk = Indicators()
        self.indicatorVerifier = IndicatorVerifier()
        self.account = Account(self)
        # self.chart = Chart() # Uncomment if used
        self.trade: Optional[Trade] = None
        self.fetcher = Fetcher(self) # Uncommented and instantiated
        self.base_strategy = BaseStrategy() # If it's just for type hinting or shared methods
        self.state_manager: Optional[StateManager] = None # State manager for account and positions
        self.user_data_stream_manager: Optional[UserDataStreamManager] = None # User Data Stream manager

        # --- Initialization ---
        self._load_config()
        self._setup_logging()
        self._register_routes()
        self._mount_static_files()

    def _load_config(self):
        """Loads user setup from user_setup.toml."""
        try:
            user_setup_path = resources.files('resources').joinpath("user_setup.toml")
            with open(user_setup_path, 'r') as f:
                self.user_setup = toml.load(f)
            self.logger.info("user_setup.toml loaded successfully.")
        except FileNotFoundError:
            self.logger.warning("user_setup.toml not found in resources. Using empty config.")
            self.user_setup = {}
        except Exception as e:
            self.logger.error(f"Error loading user_setup.toml: {e}")
            self.user_setup = {}

    def _setup_logging(self):
        """Sets up the custom WebSocket log handler."""
        handler = WebSocketLogHandler(self.log_message_queue)
        # Configure formatter for the handler if needed, e.g.:
        # formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        # handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        self.logger.info("WebSocket log handler added to custom logger.")

    @asynccontextmanager
    async def lifespan(self, app: FastAPI):
        """
        Handles application startup and shutdown events.
        `app` here is the FastAPI instance, `self` is the TradingApp instance.
        """
        self.logger.info("Application startup sequence initiated...")

        # 1. Start the background task for broadcasting log messages to UI
        self.broadcast_log_task = asyncio.create_task(self._broadcast_log_messages_to_ui())
        self.logger.info("Log broadcasting task started.")

        # 2. Initialize Binance client if API keys are in user_setup
        self.api_key = self.user_setup.get('binance_api')
        self.secret_key = self.user_setup.get('binance_secret')
        
        if self.api_key and self.secret_key:
            await self._initialize_services(self.api_key, self.secret_key)
            
            if self.state_manager:
                self.state_manager.start_periodic_refresh()
        else:
            self.logger.warning("Binance API key/secret not found in user_setup. Services not initialized at startup.")
            
        self.logger.info("Application startup complete. Ready to serve requests.")
        yield  # Application runs here

        # --- Shutdown Logic ---
        self.logger.info("Application shutdown sequence initiated...")

        # 1. Go offline (stop strategies and WebSocket streams)
        # This will now await the async close_all_connections
        await self.go_offline() # Call the class method
        
        if self.state_manager:
            self.state_manager.stop_periodic_refresh()
        
        # Stop the User Data Stream
        if self.user_data_stream_manager:
            self.logger.info("Stopping User Data Stream Manager...")
            self.user_data_stream_manager.stop()

        # 2. Cancel and await the log broadcasting task
        if self.broadcast_log_task:
            self.logger.info("Cancelling log broadcasting task...")
            self.broadcast_log_task.cancel()
            try:
                await self.broadcast_log_task
            except asyncio.CancelledError:
                self.logger.info("Log broadcasting task successfully cancelled.")
            except Exception as e:
                self.logger.error(f"Error during log broadcasting task shutdown: {e}")

        # 3. Close Binance client connection
        if self.client:
            self.logger.info("Closing Binance client connection...")
            try:
                await self.client.close_connection()
                self.logger.info("Binance client connection closed successfully.")
            except Exception as e:
                self.logger.error(f"Error closing Binance client connection: {e}")

        self.logger.info("Application shutdown complete.")

    async def _initialize_services(self, api_key: str, secret_key: str):
        """A helper to initialize all client-dependent services."""
        try:
            self.logger.info("Initializing Binance client and services...")
            # Create client
            self.client = await AsyncClient.create(api_key, secret_key)
            await self.client.get_account()  # Test connection

            # Initialize State Manager
            self.state_manager = StateManager(self.client)
            await self.state_manager.initialize_state() # Crucial: get initial state

            # Initialize User Data Stream Manager and start it
            self.user_data_stream_manager = UserDataStreamManager(self.client, self.state_manager)
            await self.user_data_stream_manager.start()
            
            # Initialize Trade module with the state manager
            self.trade = Trade(self, self.state_manager)

            # Initialize WebSocket manager for strategies
            self.websocket_manager = WS(self, self.state_manager, self.trade)

            self.logger.info("Binance client and all related services initialized successfully.")
            return True
        except Exception as e:
            self.logger.error(f"Failed to initialize Binance services: {e}")
            if self.client:
                await self.client.close_connection()
            self.client = None
            self.state_manager = None
            self.user_data_stream_manager = None
            self.trade = None
            self.websocket_manager = None
            return False

    async def _broadcast_log_messages_to_ui(self):
        """Continuously broadcasts log messages from the queue to connected UI WebSocket clients."""
        while True:
            try:
                # Use asyncio.to_thread for blocking queue.get
                message = await asyncio.to_thread(self.log_message_queue.get)
                log_entry = message if isinstance(message, str) else json.dumps(message)

                disconnected_ui_clients = []
                for client in self.websocket_clients:
                    try:
                        await client.send_text(log_entry)
                    except WebSocketDisconnect:
                        self.logger.info(f"UI WebSocket client disconnected: {client.client}")
                        disconnected_ui_clients.append(client)
                    except Exception as e:
                        self.logger.error(f"Error sending message to UI WebSocket client {client.client}: {e}")
                        disconnected_ui_clients.append(client) # Assume problematic

                for client in disconnected_ui_clients:
                    if client in self.websocket_clients:
                        self.websocket_clients.remove(client)

            except asyncio.CancelledError:
                self.logger.info("Log message broadcasting task is stopping.")
                break
            except Exception as e:
                self.logger.error(f"Error in _broadcast_log_messages_to_ui: {e}")
            finally:
                # Ensure task_done is called even if sending fails
                if 'message' in locals(): # Check if message was retrieved from queue
                    self.log_message_queue.task_done()
            # await asyncio.sleep(0.01) # Small sleep to yield control

    # Removed _process_websocket_events method as processing is now done directly in async Websocket

    async def go_online(self):
        """Handles the logic for going online and starting strategy streams."""
        if not self.client:
            raise HTTPException(status_code=503, detail="Not connected to brokerage.")
        if self.is_online:
             self.logger.warning("Bot is already online.")
             return {"message": "Bot is already online."}

        if not self.websocket_manager:
            self.logger.error("Custom WebSocket manager not initialized. Cannot go online.")
            # Attempt to re-initialize if client is available
            if self.client:
                try:
                    self.websocket_manager = WS(self, self.state_manager, self.trade)
                    self.logger.info("Custom WebSocket manager re-initialized in go_online method.")
                except Exception as e_ws:
                    self.logger.error(f"Failed to re-initialize WebSocket manager in go_online method: {e_ws}")
                    raise HTTPException(status_code=500, detail="WebSocket service failed to initialize.")
            else: # Should not happen if .client check passed, but defensive.
                raise HTTPException(status_code=500, detail="Critical error: Binance client unavailable for WebSocket manager.")

        if not self.strategies_filepaths:
            return {"message": "No strategies added to go online with."}
        
        loaded_strategy_names = []
        # Create a list of tasks for establishing WebSocket connections
        connection_tasks = []
        
        for strategy_file_path in self.strategies_filepaths:
            try:
                module = self._load_module_from_file(strategy_file_path)
                StrategyClass = self._get_strategy_class_from_module(module)
                if StrategyClass:
                    strategy_instance = StrategyClass() # Instantiate
                    # Create a task for each strategy's WebSocket connection
                    # Await the async establish_websocket_connections method
                    task = asyncio.create_task(
                        self.websocket_manager.establish_websocket_connections(strategy_instance)
                    )
                    connection_tasks.append(task)
                    loaded_strategy_names.append(os.path.basename(strategy_file_path))
                    strategy_name = os.path.splitext(os.path.basename(strategy_file_path))[0]
                    self.logger.info(f"Prepared task for strategy '{strategy_name}' from {strategy_file_path}.")
                else:
                    self.logger.error(f"No suitable BaseStrategy subclass found in {strategy_file_path}.")
            except Exception as e:
                self.logger.error(f"Error loading/preparing strategy from {strategy_file_path}: {e}\n{traceback.format_exc()}")
                # Optionally, continue with other strategies or raise an error for the whole batch
        
        if not connection_tasks:
            raise HTTPException(status_code=400, detail="No strategies could be successfully loaded or prepared.")

        # Run connection tasks concurrently
        # You might want to add error handling here if a specific connection fails
        results = await asyncio.gather(*connection_tasks, return_exceptions=True)
        
        # Check results for exceptions
        successful_connections = []
        failed_connections = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                failed_connections.append(f"Strategy {loaded_strategy_names[i]}: {result}")
                self.logger.error(f"Failed to establish WebSocket for {loaded_strategy_names[i]}: {result}")
            else:
                successful_connections.append(loaded_strategy_names[i])
                self.logger.info(f"Successfully established WebSocket for {loaded_strategy_names[i]}.")


        if not successful_connections:
            # If no strategies connected, consider the bot offline
            self.is_online = False
            error_detail = "No strategies could establish WebSocket connections."
            if failed_connections:
                error_detail += " Failures: " + "; ".join(failed_connections)
            raise HTTPException(status_code=500, detail=error_detail)


        # Set online status only if at least one strategy started successfully
        self.is_online = True

        response_message = f"Selected strategies are now online: {', '.join(successful_connections)}."
        if failed_connections:
            response_message += f" Failed to connect: {', '.join([f.split(': ')[0] for f in failed_connections])}."

        return {"message": response_message, "strategies_online": successful_connections, "failed_connections": failed_connections}

    async def go_offline(self):
        """Handles the logic for going offline and stopping strategy streams."""
        if not self.is_online:
            self.logger.warning("Bot is already offline.")
            return {"message": "Bot is already offline."}

        self.logger.info("Initiating go offline sequence...")

        if not self.websocket_manager:
            self.logger.warning("Custom WebSocket manager was not active (already offline).")
            self.is_online = False # Ensure status is offline
            return {"message": "Already offline or WebSocket manager not initialized."}
        try:
            # Await the async close_all_connections method
            if hasattr(self.websocket_manager, 'close_all_connections'):
                await self.websocket_manager.close_all_connections()
                self.logger.info("All strategy WebSocket streams closed by custom manager.")
            else:
                self.logger.warning("Custom WebSocket manager does not have 'close_all_connections' method.")

            self.strategies_filepaths = [] # Clear the list of active strategies
            self.is_online = False
            self.logger.info("Bot is now offline.")
            return {"message": "Went offline. All strategy streams closed."}
        except Exception as e:
            self.logger.error(f"Error going offline: {e}")
            # Even if there's an error, try to set status to offline
            self.is_online = False
            raise HTTPException(status_code=500, detail=f"Error during offline process: {str(e)}")


    def _register_routes(self):
        """Registers all API endpoints."""
        @self.app.get("/api/initial_config")
        async def get_initial_config():
            self.api_key = self.user_setup.get('binance_api', '')
            self.secret_key = self.user_setup.get('binance_secret', '')
            return {"api_key": self.api_key, "secret_key": self.secret_key}

        @self.app.post("/account/connect")
        async def connect_account(data: ConnectAccountRequest):
            if not data.api_key or not data.secret_key:
                raise HTTPException(status_code=400, detail="API key and secret key are required.")

            # Close existing client if any
            if self.client:
                try:
                    await self.client.close_connection()
                    self.logger.info("Existing Binance client connection closed before new connection attempt.")
                    self.client = None
                except Exception as e:
                    self.logger.warning(f"Error closing existing Binance client: {e}")
            
            # Use the new helper to initialize everything
            success = await self._initialize_services(data.api_key, data.secret_key)

            if success:
                return {"status": "Connection Successful", "message": "Successfully connected to Binance."}
            else:
                self.notifier.send_email("BOT STATUS", "Failed to connect to Binance.")
                self.notifier.pb("BOT STATUS", "Failed to connect to Binance.")
                raise HTTPException(status_code=400, detail="Connection failed. Check logs for details.")

        @self.app.get("/update_ui_metrics")
        async def get_pnl_endpoint():
            """
            This endpoint is extremely fast and makes ZERO API calls.
            It reads everything from the StateManager.
            """
            if not self.client or not self.state_manager:
                raise HTTPException(status_code=400, detail="Broker not connected or services not initialized.")
            
            try:
                # 1. Get live data from the state manager's memory
                balance_data = await self.state_manager.get_balance()
                positions_data = await self.state_manager.get_formatted_positions()

                # 2. Format the data for the frontend
                pnl_data = {
                    "today_pnl": self.state_manager.pnl_today,
                    "unrealized_pnl": float(balance_data.get('totalUnrealizedProfit', 0.0))
                }
                
                # The 'count' is just the length of the list
                position_count_data = len(positions_data)

                # Return the data. This whole function completes in microseconds.
                return {
                    "pnl": pnl_data,
                    "balance": balance_data,
                    "positions_count": position_count_data,
                    "positions": positions_data
                }
            except Exception as e:
                self.logger.error(f"Error reading from StateManager in /update_ui_metrics: {e}")
                raise HTTPException(status_code=500, detail=f"Failed to fetch UI metrics from state: {e}")

        @self.app.post("/add_strategy_to_list")
        async def add_strategy_to_list(strategy_file: StrategyFile):
            safe_file_name = os.path.basename(strategy_file.fileName)
            if not safe_file_name.endswith('.py'): safe_file_name += '.py'
            file_path = os.path.join(STRATEGIES_SAVE_DIR, safe_file_name)

            # Check if the file path is already in the list (case-sensitive check)
            if file_path in self.strategies_filepaths:
                self.logger.warning(f"Strategy file already in list: {file_path}")
                return {"message": f"Strategy '{safe_file_name}' already in list.", "path": file_path}

            try:
                async with aiofiles.open(file_path, 'w', encoding='utf-8') as f:
                    await f.write(strategy_file.fileContent)
                self.strategies_filepaths.append(file_path)
                self.logger.info(f"Saved and added strategy file: {file_path}")
                return {"message": f"Strategy '{safe_file_name}' saved successfully.", "saved_file_path": file_path}
            except Exception as e:
                self.logger.error(f"Error saving strategy file {safe_file_name}: {e}")
                raise HTTPException(status_code=500, detail=f"Failed to save strategy: {str(e)}")

        # Endpoint to call the go_online class method
        @self.app.get("/go_online")
        async def go_online_endpoint():
            return await self.go_online() # Call the class method

        # Endpoint to call the go_offline class method
        @self.app.get("/go_offline")
        async def go_offline_endpoint():
            return await self.go_offline() # Call the class method


        @self.app.websocket("/ws/log_updates")
        async def websocket_log_updates_endpoint(websocket: WebSocket):
            await websocket.accept()
            self.websocket_clients.append(websocket)
            self.logger.info(f"UI WebSocket client connected: {websocket.client}")
            try:
                while True:
                    # Keep connection alive, optionally handle client messages
                    # If you expect messages from the UI, process them here
                    # For now, just receive to keep the connection open
                    await websocket.receive_text()
            except WebSocketDisconnect:
                self.logger.info(f"UI WebSocket client disconnected: {websocket.client}")
            except Exception as e:
                self.logger.error(f"Error in UI WebSocket connection {websocket.client}: {e}")
            finally:
                if websocket in self.websocket_clients:
                    self.websocket_clients.remove(websocket)

    def _mount_static_files(self):
        """Mounts static files for the web UI."""
        # This serves static files and index.html for the root path
        self.app.mount("/", StaticFiles(directory=WEB_UI_DIR, html=True), name="static")


    @staticmethod
    def _load_module_from_file(file_path: str):
        """Dynamically loads a Python module from a file path."""
        try:
            module_name = os.path.splitext(os.path.basename(file_path))[0]
            # Add the directory containing the strategy file to sys.path temporarily
            strategy_dir = os.path.dirname(file_path)
            if strategy_dir not in sys.path:
                sys.path.insert(0, strategy_dir)
            
            spec = importlib.util.spec_from_file_location(module_name, file_path)
            if spec is None or spec.loader is None:
                raise ImportError(f"Could not get spec for module {module_name} at {file_path}")
            
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module
        except Exception as e:
            logger.error(f"Error loading module from {file_path}: {e}")
            return None # Or re-raise
        finally:
            # Clean up sys.path
            strategy_dir = os.path.dirname(file_path)
            if strategy_dir in sys.path:
                sys.path.remove(strategy_dir)

    @staticmethod
    def _get_strategy_class_from_module(module):
        """Finds a class in the module that inherits from BaseStrategy."""
        if not module:
            return None
        for name, obj in inspect.getmembers(module, inspect.isclass):
            # Check if it's a class, not BaseStrategy itself, and is a subclass
            if inspect.isclass(obj) and obj is not BaseStrategy and issubclass(obj, BaseStrategy):
                return obj
        return None

    def run(self):
        """Runs the FastAPI application using Uvicorn."""
        host = self.user_setup.get('host', '127.0.0.1')
        port_str = self.user_setup.get('port', '8000')
        try:
            port = int(port_str)
        except ValueError:
            self.logger.error(f"Invalid port '{port_str}' in user_setup. Using default 8000.")
            port = 8000

        self.logger.info(f"Starting Uvicorn server on {host}:{port}")
        uvicorn.run(
            self.app, # Pass the FastAPI app instance
            host=host,
            port=port,
            log_level="info",
            # lifespan="on" is implied when a lifespan function is passed to FastAPI constructor
            reload=False # Set to True for development if needed, but usually False for "production" runs
        )

class WebSocketLogHandler(logging.Handler):
    """A logging handler that puts log records into a queue."""
    def __init__(self, log_queue: queue.Queue):
        super().__init__()
        self.log_queue = log_queue
        # Optional: Set a formatter if you want specific log message format
        # self.formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

    def emit(self, record):
        # Use the handler's formatter if set, otherwise default format
        log_entry = self.format(record)
        
        try:
            # Use put_nowait to avoid blocking the logging thread
            self.log_queue.put_nowait(log_entry)
        except queue.Full:
            # Fallback logging if queue is full (should ideally not happen with reasonable queue size)
            # print(f"Log message queue is full. Dropping log: {log_entry}", file=sys.stderr)
            pass # Suppress this warning to avoid flooding console if queue is truly stuck


# --- Main Execution ---
if __name__ == "__main__":
    # Create the TradingApp instance which sets up the FastAPI app and routes
    trading_app_instance = TradingApp()
    # Run the Uvicorn server using the app instance managed by TradingApp
    trading_app_instance.run()