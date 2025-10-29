import time
import asyncio
import ssl
from typing import Optional, Dict, List
import pandas as pd
import json
import websockets # Import the async websockets library
import traceback # Import traceback for detailed error logging

# Assuming these are your custom modules. Adjust paths if necessary.
# Access these via the parent object (TradingApp instance)
# from .indicator_verfier import IndicatorVerifier
# from .trade import Trade
# from .account import Account
# from lib.logger import logger
# from lib import notifier
# from .fetcher import Fetcher

# Removed PySide6 imports and Signal definitions
# from PySide6.QtCore import Signal, QObject
# candle_closed_signal = Signal()
# tick_update = Signal(pd.DataFrame, str)

class Websocket:

    def __init__(self, parent, state_manager, trade):
        self.parent = parent
        
        # self.account = self.parent.account
        self.idk_verifier = self.parent.indicatorVerifier
        self.fetcher = self.parent.fetcher
        self.notifier = self.parent.notifier
        self.logger = self.parent.logger
        
        self.state_manager = state_manager
        self.trade = trade
        
        # self._websocket: Optional[websockets.WebSocketClientProtocol] = None # To hold the active websocket connection
        
        self.active_streams: Dict[str, Dict] = {} # e.g., {'adausdt@kline_1m': {'task': ..., 'listeners': [...]}}
        self._global_stop_event = asyncio.Event()

    async def establish_websocket_connections(self, strategy_instance):
        """
        Establishes and manages the WebSocket connection asynchronously.
        This method is now async and should be awaited.
        """
        symbol = None
        interval = None

        if hasattr(strategy_instance, 'symbol'):
            symbol = strategy_instance.symbol

        if hasattr(strategy_instance, 'timeframe'):
            interval = strategy_instance.timeframe

        if not symbol or not interval:
            self.logger.error("Symbol or Interval not set in strategy instance. Cannot establish WebSocket.")
            self.notifier.send_email("WEBSOCKET ERROR", "Symbol or Interval not set in strategy instance. Cannot establish WebSocket.")
            self.notifier.pb("WEBSOCKET ERROR", "Symbol or Interval not set in strategy instance. Cannot establish WebSocket.")
            return # Exit if essential info is missing
        
        stream_name = f"{symbol.lower()}@kline_{interval}"
        
        # Check if this specific stream is already running
        if stream_name in self.active_streams and not self.active_streams[stream_name]['task'].done():
            # Stream already exists, just add this strategy as a listener
            self.active_streams[stream_name]['listeners'].append(strategy_instance)
            self.logger.info(f"Strategy '{strategy_instance.__class__.__name__}' subscribed to existing stream '{stream_name}'.")
        else:
            # Stream does not exist, create it and add the first listener
            self.logger.info(f"Creating new stream '{stream_name}' for strategy '{strategy_instance.__class__.__name__}'.")
            task = asyncio.create_task(self._connect_and_process(stream_name, symbol, interval))
            self.active_streams[stream_name] = {
                'task': task,
                'listeners': [strategy_instance] # Add the first strategy to the listeners list
            }
        
        # # Create and store the asyncio.Task for this specific stream
        # task = asyncio.create_task(
        #     self._connect_and_process(socket_url, symbol, interval, indicators, strategy_instance)
        # )
        # self.active_streams[stream_name] = task
        
        # # Reset stop event for a new connection attempt
        # self._stop_event.clear()

        # # Start the async connection and message processing loop
        # # This will run until stopped or an unrecoverable error occurs
        # await self._connect_and_process(socket_url, symbol, interval, indicators, strategy_instance)


    async def _connect_and_process(self, stream_name, symbol, interval):
        """
        Handles the async WebSocket connection, message receiving, and retry logic.
        Inclueds application-level health check for stale connections.
        """
        
        socket_url = f"wss://fstream.binance.com/ws/{stream_name}"
        
        # Fetch initial candles before starting the stream
        # This is now awaited as fetcher methods should be async
        df = await self.fetcher.fetch_initial_candles(symbol, interval)
        
        if df is None or df.empty:
            self.logger.error(f"Failed to fetch initial candles for {symbol}@{interval}. Cannot start WebSocket.")
            self.notifier.send_email("WEBSOCKET ERROR", f"Failed to fetch initial candles for {symbol}@{interval}. Cannot start WebSocket.")
            self.notifier.pb("WEBSOCKET ERROR", f"Failed to fetch initial candles for {symbol}@{interval}. Cannot start WebSocket.")
            return # Cannot proceed without initial data
        
        retry_count = 0
        max_retries = 5
        receive_timeout = 10.0 # Timeout for waiting for a message to allow checking stop event
        
        STALE_CONNECTION_TIMEOUT_SECONDS = 20*60 # 20 minutes
        
        # Loop while not explicitly stopped and retries are not exhausted
        while not self._global_stop_event.is_set() and retry_count < max_retries:
            try:
                self.logger.info(f"Attempting to connect to WebSocket: {socket_url}")
                
                ssl_context = ssl.create_default_context() # Binance requires TLS v1.2 or higher
                ssl_context.check_hostname = False  # Disable hostname checking
                ssl_context.verify_mode = ssl.CERT_NONE  # Disable certificate verification
                
                # Use websockets.connect for async connection
                async with websockets.connect(
                    socket_url,
                    ssl=ssl_context,
                    ping_interval=240, # Proactively send a ping every 4 minutes
                    ping_timeout=540,   # If a "pong" isn't revceived in 9m, it will auto-disconnect
                    close_timeout=10     # Timeout for close handshake
                ) as websocket:
                    # self._websocket = websocket # Store the active connection
                    self.logger.info(f"[{symbol}] WebSocket stream connected successfully.")
                    self.notifier.send_email("BOT STATUS", "Connection established.\nBot is Online!")
                    self.notifier.pb("BOT STATUS", "Connection established.\nBot is Online!")
                    
                    # Reset retry count on successful connection
                    retry_count = 0
                    
                    last_message_time = time.time()
                    
                    # Async loop to receive messages
                    while not self._global_stop_event.is_set():
                        try:
                            message = await asyncio.wait_for(websocket.recv(), timeout=60.0)
                            
                            last_message_time = time.time()  # Update last message time on successful receive
                            
                            # Get the list of strategies listening to this stream
                            listeners = self.active_streams.get(stream_name, {}).get('listeners', [])
                            
                            if listeners:
                                await self._process_message(message, df, listeners, symbol, interval)
                        
                        except asyncio.TimeoutError:
                        
                            # Instead of silently continuing, we now check how long it's been.
                            time_since_last_message = time.time() - last_message_time
                            
                            self.logger.warning(
                                f"[{symbol}] No message received for {int(time_since_last_message)}s. "
                                f"Checking for stale connection..."
                            )
                            
                            if time_since_last_message > STALE_CONNECTION_TIMEOUT_SECONDS:
                                
                                self.logger.error(
                                    f"[{symbol}] Stale connection detected. No message in over "
                                    f"{STALE_CONNECTION_TIMEOUT_SECONDS / 60} minutes. Forcing reconnect."
                                )
                                
                                self.notifier.pb(
                                    "WEBSOCKET STALE",
                                    f"[{symbol}] Forcing reconnect due to stale connection."
                                )
                                
                                # By breaking here, we exit the inner loop, which closes the
                                # 'async with' block and triggers the outer reconnection loop.
                                break
                            
                            self.logger.info(
                                f"[{symbol}] last message received "
                                f"{int(time_since_last_message)}s ago."
                            )
                            
                            # If the connection is not yet stale, we can continue waiting.
                            continue
                        
                        except websockets.exceptions.ConnectionClosed as e:
                            self.logger.warning(f"[{symbol}] Stream disconnected with code {e.code}. Reconnecting...")
                            break
            
            except Exception as e:
                if self._global_stop_event.is_set():
                    self.logger.info("WebSocket connection attempt aborted during shutdown.")
                    break # Exit retry loop if stopping
                self.logger.warning(f"Connection failed: {e}. Retry {retry_count + 1}/{max_retries}")
                self.notifier.send_email("WEBSOCKET STATUS", f"Connection failed: {e}. Retry {retry_count + 1}/{max_retries}")
                self.notifier.pb("WEBSOCKET STATUS", f"Connection failed: {e}. Retry {retry_count + 1}/{max_retries}")

                retry_count += 1  # Increment on failure

                if retry_count >= max_retries:
                    self.logger.error(f"❗ Max retries ({max_retries}) reached. Stopping WebSocket connection attempts.")
                    self.notifier.send_email("WEBSOCKET STATUS", f"❗ Max retries ({max_retries}) reached. Stopping.")
                    self.notifier.pb("WEBSOCKET STATUS", f"❗ Max retries ({max_retries}) reached. Stopping.")
                    break  # Exit the retry loop

                # Exponential backoff
                sleep_time = min(2 ** retry_count, 30)
                self.logger.info(f"Retrying in {sleep_time}s...")
                self.notifier.send_email("WEBSOCKET STATUS", f"Retrying in {sleep_time}s...")
                self.notifier.pb("WEBSOCKET STATUS", f"Retrying in {sleep_time}s...")
                await asyncio.sleep(sleep_time) # Use async sleep

            except Exception as e:
                if self._global_stop_event.is_set():
                    self.logger.info("WebSocket encountered error during shutdown.")
                    break # Exit retry loop if stopping
                self.logger.critical(f"Fatal error in WebSocket connection loop: {e}\n{traceback.format_exc()}")
                self.notifier.send_email("WEBSOCKET STATUS", f"Fatal error: {e}")
                self.notifier.pb("WEBSOCKET STATUS", f"Fatal error: {e}")
                break  # Stop on unexpected errors

        # This block is reached when the retry loop exits
        # self._websocket = None # Clear the connection reference
        if not self._global_stop_event.is_set():
            self.logger.error("🚨 WebSocket connection stopped unexpectedly after retries.")
            self.notifier.send_email("WEBSOCKET STATUS", "🚨 WebSocket connection stopped unexpectedly after retries.")
            self.notifier.pb("WEBSOCKET STATUS", "🚨 WebSocket connection stopped unexpectedly after retries.")
        else:
            self.logger.info("WebSocket connection loop finished due to stop signal.")


    async def _process_message(self, message, df, listeners: List, symbol, interval):
        """
        Processes a single WebSocket message. This runs within the async loop.
        """
        try:
            json_message = json.loads(message)
            candle = json_message.get('k') # Use .get() for safety
            
            if not candle or not candle.get('x', False):
                return
            
            # Update df in place - this is safe within the async context
            # Assuming fetch_candlestick_data is now async
            await self.fetcher.fetch_candlestick_data(candle, df)
            
            for strategy_instance in listeners:
                try:
                    # Account information - Await the async call
                    balance_info = await self.state_manager.get_balance()
                    
                    # Extract balance from the returned balance_info dictionary
                    balance = round(float(balance_info.get('totalWalletBalance', '0')), 2)
                    
                    risk_percent = 1 # Assuming a default risk percent
                    risk_amount = round(balance * (risk_percent/100), 4)
                    
                    indicators = getattr(strategy_instance, 'indicators', [])
                    
                    # INDICATOR CALCULATION #
                    # Update the DataFrame with the selected indicators in place
                    # Assuming indicator_verification is synchronous or handles async internally if needed
                    temp_df = self.idk_verifier.indicator_verification(df.copy(), indicators) # Use a copy of df
                    
                    # SIGNAL GENERATION #
                    # Assuming strategy_instance methods are synchronous or handle async internally
                    strategy_instance.def_init(temp_df, balance, risk_amount, risk_percent)
                    temp_df, rr = strategy_instance.run() # update df in place
                    
                    # Log the last row of the DataFrame
                    pd.set_option('display.width', None)  # No wrapping of columns
                    pd.set_option('display.max_columns', None)
                    self.logger.info(f"Dataframe:\n{temp_df.tail(1)}\nSymbol: {symbol}, Balance: {balance}, Risk Amount: {risk_amount}, RR: {rr}")
                    
                    # Pass positions_data to exec_trade for position checks
                    # Await the async trade execution call
                    await self.trade.exec_trade(temp_df, symbol, balance, risk_amount, rr)
                
                except Exception as e:
                    self.logger.error(f"Error processing strategy '{strategy_instance.__class__.__name__}': {e}\n{traceback.format_exc()}")

        except Exception as e:
            self.logger.error(f"Error processing WebSocket message: {e}\n{traceback.format_exc()}")
            # Do NOT raise exceptions here; just log and continue processing messages

    async def close_all_connections(self):
        """
        Signals the WebSocket connection to stop and attempts to close it gracefully.
        This method is now async and should be awaited.
        """
        self.logger.info("Signaling WebSocket connection to stop...")
        self._global_stop_event.set() # Set the async stop event
        
        tasks_to_cancel = [stream_data['task'] for stream_data in self.active_streams.values()]
        
        if not tasks_to_cancel:
            self.logger.info("No active streams to close.")
            return
        
        for task in tasks_to_cancel:
            task.cancel()
            
        await asyncio.gather(*tasks_to_cancel, return_exceptions=True)
        
        self.active_streams.clear()
        self.logger.info("All market data streams have been shut down.")