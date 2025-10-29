# user_data_stream.py
import asyncio
import websockets
import json
from lib.logger import logger
from binance.exceptions import BinanceAPIException

class UserDataStreamManager:
    def __init__(self, client, state_manager):
        self.client = client
        self.state_manager = state_manager
        self._listen_key = None
        self._stop_event = asyncio.Event()
        self.logger = logger

    async def start(self):
        """Starts the user data stream and the keep-alive task."""
        self.logger.info("Starting User Data Stream Manager...")
        asyncio.create_task(self._stream_loop())
        asyncio.create_task(self._keep_alive_loop())

    async def _get_listen_key(self):
        try:
            # This call directly returns the listen key string on success
            res = await self.client.futures_stream_get_listen_key()
            self._listen_key = res
            self.logger.info("Successfully obtained new listen key for User Data Stream.")
            
        except BinanceAPIException as e:
            # This will catch any API-level errors, like permission issues
            self.logger.error(f"Binance API error while getting listen key: {e}")
            print(f"Binance API error while getting listen key: {e}")
            self._listen_key = None
        except Exception as e:
            # This catches other errors like network problems
            self.logger.error(f"Unexpected exception while getting listen key: {e}")
            self._listen_key = None
            print(f"Unexpected exception while getting listen key: {e}")

    async def _stream_loop(self):
        """Main loop to connect and process messages."""
        while not self._stop_event.is_set():
            await self._get_listen_key()
            if not self._listen_key:
                self.logger.warning("Could not obtain listen key. Retrying in 60 seconds...")
                await asyncio.sleep(60)
                continue
            
            socket_url = f"wss://fstream.binance.com/ws/{self._listen_key}"
            
            try:
                async with websockets.connect(socket_url) as websocket:
                    
                    self.logger.info("User Data Stream connected successfully.")
                    print("User Data Stream connected successfully.")
                    
                    while not self._stop_event.is_set():
                        
                        message = await websocket.recv()
                        
                        try:
                            data = json.loads(message)
                        except json.JSONDecodeError:
                            self.logger.error(f"Invalid JSON received: {message}")
                        
                        # Ensure it's a dict
                        if not isinstance(data, dict):
                            self.logger.debug(f"Ignoring non-dict message: {data}")
                            continue
                        
                        # Only pass account/trade updates to state manager
                        event_type = data.get('e')
                        
                        if event_type in ['ACCOUNT_UPDATE', 'ORDER_TRADE_UPDATE']:
                            try:
                                self.state_manager.update_from_socket(data)
                            except Exception as e:
                                self.logger.error(f"Error updating from socket: {e}")
                        else:
                            # Handle market/kline data here if needed
                            self.logger.debug(f"Non-account event ignored: {event_type} -> {data}")
                        
            except (websockets.exceptions.ConnectionClosed, asyncio.CancelledError) as e:
                self.logger.warning(f"User Data Stream disconnected: {e}. Reconnecting...")
            except Exception as e:
                self.logger.error(f"Error in User Data Stream loop: {e}. Reconnecting...")
            
            await asyncio.sleep(5)

    async def _keep_alive_loop(self):
        """Periodically sends a keep-alive to prevent the listen key from expiring."""
        while not self._stop_event.is_set():
            await asyncio.sleep(30 * 60) # Sleep for 30 minutes
            if self._listen_key:
                try:
                    await self.client.futures_stream_keepalive(listenKey=self._listen_key)
                    self.logger.info("User Data Stream listen key keep-alive successful.")
                except Exception as e:
                    self.logger.warning(f"Failed to keep listen key alive: {e}")

    def stop(self):
        self._stop_event.set()