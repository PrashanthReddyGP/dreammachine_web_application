# state_manager.py
import time
from datetime import datetime
import asyncio
from lib.logger import logger
from typing import Optional

class StateManager:
    def __init__(self, client):
        self.client = client
        self.logger = logger
    
        self.balance = {}
        self.positions = {}
        self.open_orders = {}
        self.pnl_today = 0.0
        self.symbol_info = {} # Cache for exchange info like precision
        self.leverage_brackets = {} # Cache for leverage brackets
        
        self._lock = asyncio.Lock() # To prevent race conditions when updating state
        
        self._refresh_task = None
        self._stop_refresh_event = asyncio.Event()
    
    async def initialize_state(self):
        """
        Called once at startup to get the initial state of the account.
        This is one of the few places we make a batch of API calls.
        """
        logger.info("Initializing account state...")
        try:
            # # 1. Fetch initial balance and positions
            # account_info = await self.client.futures_account(recvWindow=6000)
            
            # # Step 2: Get position risk info (for live PnL, markPrice, liquidationPrice)
            # position_risk_info = await self.client.futures_position_information(recvWindow=6000)
            
            account_info, initial_open_positions = await self._update_positions_from_api()
            
            async with self._lock:
                self.balance = {
                    'totalWalletBalance': account_info['totalWalletBalance'],
                    'availableBalance': account_info['availableBalance'],
                    'totalMarginBalance': account_info['totalMarginBalance'],
                    'totalUnrealizedProfit': account_info['totalUnrealizedProfit']
                }
                
                self.positions = initial_open_positions
                self.logger.info(f"Initialized state with {len(self.positions)} open positions.")
                
                # # Create a lookup for the rich PnL data
                # risk_info_map = {pos['symbol']: pos for pos in position_risk_info}
                
                # # Step 3: Merge the two data sources
                # initial_open_positions = {}
                
                # for pos in account_info.get('positions', []):
                #     if float(pos.get('positionAmt', '0')) != 0:
                #         symbol = pos['symbol']
                #         if symbol in risk_info_map:
                #             pos.update(risk_info_map[symbol])
                #         initial_open_positions[symbol] = pos
                
                # self.positions = initial_open_positions
                # self.logger.info(f"Initialized state with {len(self.positions)} open positions.")
            
            # This loop runs only once at startup to fill in the missing data.
            positions_to_check = list(self.positions.items()) # Copy to iterate safely
            for key, pos_obj in positions_to_check:
                try:
                    symbol = pos_obj['symbol']
                    
                    api_side = pos_obj['positionSide']
                    
                    # Robustly determine the side of the trade that opened the position
                    if api_side == 'BOTH': # One-Way Mode
                        pos_amt = float(pos_obj.get('positionAmt', '0'))
                        opening_trade_side = 'BUY' if pos_amt > 0 else 'SELL'
                    else: # Hedge Mode
                        opening_trade_side = 'BUY' if api_side == 'LONG' else 'SELL'
                    
                    # Fetch the last few trades for this symbol
                    trades = await self.client.futures_account_trades(symbol=symbol, limit=50)
                    
                    # Find the most recent trade that matches the opening direction
                    for trade in reversed(trades):
                        if trade.get('side') == opening_trade_side:
                            open_time_ms = trade.get('time')
                            # Add the openTime directly to our state object
                            async with self._lock:
                                if key in self.positions:
                                    self.positions[key]['openTime'] = open_time_ms
                            self.logger.info(f"Found pre-existing open time for {symbol}: {open_time_ms}")
                            break # We only need the most recent one
                except Exception as e:
                    self.logger.warning(f"Could not fetch open time for pre-existing position {symbol}: {e}")
            
            # 2. Fetch initial open orders
            open_orders = await self.client.futures_get_open_orders(recvWindow=6000)
            async with self._lock:
                for order in open_orders:
                    self.open_orders[order['orderId']] = order

            # 3. Cache exchange info
            exchange_info = await self.client.futures_exchange_info()
            async with self._lock:
                for s_info in exchange_info['symbols']:
                    self.symbol_info[s_info['symbol']] = {
                        'pricePrecision': s_info['pricePrecision'],
                        'quantityPrecision': s_info['quantityPrecision']
                    }
            
            # 4. Get Initial Realized PnL for Today ###
            today_start = int(time.mktime(datetime.now().replace(hour=0, minute=0, second=0, microsecond=0).timetuple())) * 1000
            income_history = await self.client.futures_income_history(startTime=today_start, incomeType='REALIZED_PNL', recvWindow=6000)
            
            initial_pnl_today = 0.0
            for entry in income_history:
                initial_pnl_today += float(entry['income'])
            
            async with self._lock:
                self.pnl_today = initial_pnl_today
            
            logger.info(f"Account state initialized successfully. Initial Realized PnL for today: {self.pnl_today:.2f}")
            
            # Get Margin & Leverage Bracket Info
            leverage_brackets = await self.client.futures_leverage_bracket()
            
            async with self._lock:
                for symbol in leverage_brackets:
                    self.leverage_brackets[symbol['symbol']] = {
                        'brackets': symbol['brackets']
                    }
                       
        except Exception as e:
            logger.error(f"FATAL: Failed to initialize state: {e}")
            # Handle this critical error, maybe by shutting down
            raise

    # --- Getters (Safe to call from anywhere) ---
    async def get_balance(self):
        async with self._lock:
            return self.balance.copy()

    async def is_position_open(self, symbol, position_side='BOTH'):
        """
        Checks if a specific position (e.g., BTCUSDT LONG) is open.
        This version correctly handles both Hedge Mode and One-Way Mode and
        always returns True or False.
        """
        async with self._lock:
            
            # Check if the symbol position exists at all or if symbol pernding orders exist else return True
            # If position exists and of same side, return True
            # *If opposite side exists, perform the advanced steps
            # If no position exists, but pending orders exist, return True
            
            # What to do when opposite side exists?
            # First get required details of the opposite side trade
            # Then close the opposite side position
            # Place two limit orders at the stop loss of both sides
                # THIS ADVANCED LOGIC IS BIT MORE NUANCED
                # IT WON'T DIRECTLY CLOSE THE OPPSOSITE SIDE POSITION AND PLACE LIMIT ORDERS
                # INSTEAD, IT HAS TO CHECK THE POSITION SIZE, RISK AND OTHER LOTS TO FACTOR AND DECIDE WHERE TO CLOSE THE CURRENT ONE, INCREASE OR DECREASE THE POSITION SIZE,
                # AND THEN PLACE THE LIMIT ORDERS IF NEEDED AND AT STOPS WHETHER ONE OR TWO
            # Side of the limit orders is opposite of the stop loss side i.e. if stop loss is LONG, place a SHORT limit order and vice versa
            
            # First, handle Hedge Mode with a direct, efficient lookup.
            # The key will be something like 'BTCUSDT_LONG'.
            hedge_key = f"{symbol}_{position_side}"
            if hedge_key in self.positions:
                return True

            # If not found, check for a One-Way Mode position.
            # The key will be something like 'BTCUSDT_BOTH'.
            oneway_key = f"{symbol}_BOTH"
            pos_obj = self.positions.get(oneway_key)
            if pos_obj:
                # A One-Way position exists. Now check if its direction matches what we're looking for.
                pos_amt = float(pos_obj.get('positionAmt', '0'))
                if position_side == 'LONG' and pos_amt > 0:
                    return True
                if position_side == 'SHORT' and pos_amt < 0:
                    return True

            # If neither the Hedge Mode key nor a matching One-Way Mode position was found,
            # then the position is not open.
            return False

        
        # async with self._lock:
        #     pos = self.positions.get(symbol)
        #     if not pos:
        #         return False
            
        #     pos_amt_float = float(pos.get('positionAmt', '0'))
        #     position_on_exchange = 'LONG' if pos_amt_float > 0 else 'SHORT'
            
        #     # Check if position side matches if specified
        #     if position_side != 'BOTH' and position_on_exchange != position_side:
        #         return False
        #     return float(pos.get('positionAmt', '0')) != 0

    async def get_all_positions(self):
        print("Fetching all positions...")
        async with self._lock:
            print(f"Current positions: {self.positions}")
            return list(self.positions.values())
            
    async def get_symbol_precision(self, symbol):
        async with self._lock:
            return self.symbol_info.get(symbol, {'pricePrecision': 8, 'quantityPrecision': 8}) ##########################
    
    async def get_leverage_bracket(self, symbol):
        async with self._lock:
            return self.leverage_brackets.get(symbol, None)
    
    async def get_formatted_positions(self):
        """
        Synthesizes data from the state manager into the final format for the UI.
        This method makes ZERO API calls.
        """
        positions_data = []
        async with self._lock:
            # Create a dictionary of open orders by symbol for easy lookup
            orders_by_symbol = {}
            for order in self.open_orders.values():
                # Use REST API keys: 'symbol' and 'positionSide'
                key = f"{order.get('symbol')}_{order.get('positionSide')}"
                if key not in orders_by_symbol:
                    orders_by_symbol[key] = {'tp': None, 'sl': None}
                
                # Use REST API key: 'type'
                order_type = order.get('type')
                if order_type == 'TAKE_PROFIT_MARKET':
                    # Use REST API key: 'stopPrice'
                    orders_by_symbol[key]['tp'] = order.get('stopPrice')
                elif order_type == 'STOP_MARKET':
                    orders_by_symbol[key]['sl'] = order.get('stopPrice')
            
            # Loop through our rich position objects
            for pos_obj in self.positions.values():
                
                if float(pos_obj.get('positionAmt', '0')) == 0:
                    continue
                
                symbol = pos_obj.get('symbol')
                
                # 1. Get the position side directly from the API data.
                api_position_side = pos_obj.get('positionSide')
                
                # 2. Determine the final display string based on the mode.
                if api_position_side == 'BOTH':
                    # We are in One-Way Mode, so derive from the amount's sign.
                    pos_amt_float = float(pos_obj.get('positionAmt', '0'))
                    display_position_side = 'LONG' if pos_amt_float > 0 else 'SHORT'
                else:
                    # We are in Hedge Mode, so the API value is the truth.
                    display_position_side = api_position_side # Will be 'LONG' or 'SHORT'
                
                key = f"{symbol}_{api_position_side}"
                
                
                # This will now find the openTime we fetched at startup
                open_time_ms = pos_obj.get('openTime')
                open_time_str = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(open_time_ms / 1000)) if open_time_ms else "N/A"
                
                associated_orders = orders_by_symbol.get(key, {'tp': None, 'sl': None})
                
                is_isolated = pos_obj.get('isolated', False) 
                margin_type_str = "(Isolated)" if is_isolated else "(Cross)"
                
                print(f"DEBUG: Open Time for {symbol}: {open_time_str}, Position Side: {display_position_side}, Margin Type: {margin_type_str}")
                
                positions_data.append({
                    "symbol": symbol,
                    "openTime": open_time_str,
                    "positionSide": display_position_side,
                    "positionAmt": pos_obj.get('positionAmt'),
                    "leverage": pos_obj.get('leverage'), 
                    "marginType": margin_type_str,
                    "isolatedWallet": pos_obj.get('isolatedWallet'), 
                    "entryPrice": pos_obj.get('entryPrice'),
                    "liquidationPrice": pos_obj.get('liquidationPrice'), 
                    "unRealizedProfit": pos_obj.get('unRealizedProfit'),
                    "markPrice": pos_obj.get('markPrice'),
                    "takeProfitPrice": associated_orders.get('tp'),
                    "stopLossPrice": associated_orders.get('sl'),
                })
        return positions_data

    ### Method to periodically refresh state via a single API call ###
    async def refresh_account_state(self):
        """
        Makes a single, lightweight API call to get the latest account snapshot
        and merges it into the current state. This is safe to call periodically.
        """
        try:
        #     # Step 1: Get account snapshot
        #     account_info = await self.client.futures_account(recvWindow=6000)
        
        #     # Step 2: Get position risk info
        #     position_risk_info = await self.client.futures_position_information(recvWindow=6000)
            account_info, current_open_positions = await self._update_positions_from_api()
            
            today_start = int(time.mktime(datetime.now().replace(hour=0, minute=0, second=0, microsecond=0).timetuple())) * 1000
            
            # # Check if the date has changed (i.e., if it's a new day)
            # if not hasattr(self, "_last_pnl_refresh_date"):
            #     self._last_pnl_refresh_date = today_start

            # if today_start != self._last_pnl_refresh_date:
                # self._last_pnl_refresh_date = today_start
            
            income_history = await self.client.futures_income_history(startTime=today_start, incomeType='REALIZED_PNL', recvWindow=6000)
            
            initial_pnl_today = 0.0
            for entry in income_history:
                initial_pnl_today += float(entry['income'])
            
            async with self._lock:
                self.pnl_today = initial_pnl_today
            
            # Fetch the latest list of open orders as well.
            open_orders_list = await self.client.futures_get_open_orders(recvWindow=6000)
            
            async with self._lock:
                # Update balance details
                self.balance['totalWalletBalance'] = account_info['totalWalletBalance']
                self.balance['availableBalance'] = account_info['availableBalance']
                self.balance['totalMarginBalance'] = account_info['totalMarginBalance']
                self.balance['totalUnrealizedProfit'] = account_info['totalUnrealizedProfit']
                
                self.positions = current_open_positions
                
                for key, new_pos_obj in current_open_positions.items():
                    # Check if this position existed in our old state
                    if key in self.positions and 'openTime' in self.positions[key]:
                        # If it did, and it had an 'openTime', preserve it!
                        new_pos_obj['openTime'] = self.positions[key]['openTime']
                        
                # # Create a lookup for the rich PnL data
                # risk_info_map = {pos['symbol']: pos for pos in position_risk_info}
                
                # # Step 3: Merge and update positions
                # current_open_positions = {}
                # for pos in account_info.get('positions', []):
                #     if float(pos.get('positionAmt', '0')) != 0:
                #         symbol = pos['symbol']
                #         if symbol in risk_info_map:
                #             pos.update(risk_info_map[symbol])
                #         current_open_positions[symbol] = pos
                
                # self.positions = current_open_positions
                
                self.open_orders = {order['orderId']: order for order in open_orders_list}
            
            logger.info("Periodic account state refresh successful.")

        except Exception as e:
            logger.error(f"Error during periodic account state refresh: {e}")

    ### Background task loop for the periodic refresh ###
    async def _periodic_refresh_loop(self):
        # How often to refresh, in seconds. 60 seconds is very safe.
        REFRESH_INTERVAL_SECONDS = 60 
        
        while not self._stop_refresh_event.is_set():
            try:
                await self.refresh_account_state()
                
                await self.clear_orphan_orders()
                
                # Wait for the next interval
                await asyncio.wait_for(
                    self._stop_refresh_event.wait(), 
                    timeout=REFRESH_INTERVAL_SECONDS
                )
            except asyncio.TimeoutError:
                # This is the normal case, the timeout is hit and we loop again
                continue
            except Exception as e:
                logger.error(f"Error in periodic refresh loop: {e}")
                # Wait before retrying to avoid spamming logs on persistent errors
                await asyncio.sleep(REFRESH_INTERVAL_SECONDS)

    ### Public methods to start and stop the refresh loop ###
    def start_periodic_refresh(self):
        """Starts the background task for periodic state refreshes."""
        if self._refresh_task is None or self._refresh_task.done():
            self.logger.info("Starting periodic account state refresh loop...")
            self._stop_refresh_event.clear()
            self._refresh_task = asyncio.create_task(self._periodic_refresh_loop())

    def stop_periodic_refresh(self):
        """Stops the background refresh task."""
        self.logger.info("Stopping periodic account state refresh loop...")
        self._stop_refresh_event.set()
        if self._refresh_task:
            self._refresh_task.cancel()


    # --- Updaters (Called ONLY by the User Data Stream) ---
    def update_from_socket(self, message):
        """
        Parses a message from the User Data Stream and updates the state.
        This method is synchronous as it's just updating dicts.
        """
        event_type = message.get('e')
        
        print(f"Received event: {event_type}")
        
        if event_type == 'ACCOUNT_UPDATE':
            # This event contains balance and position updates
            for balance_update in message.get('a', {}).get('B', []):
                if balance_update['a'] == 'USDT':
                    self.balance['totalWalletBalance'] = balance_update['wb']
                    self.balance['availableBalance'] = balance_update['cw']
            
            for pos_update in message.get('a', {}).get('P', []):
                key = f"{pos_update['s']}_{pos_update['ps']}"  # e.g., 'BTCUSDT_LONG'
                symbol = pos_update['s']
                if float(pos_update['pa']) == 0:
                    if key in self.positions:
                        del self.positions[key] # Position closed
                else:
                    if key in self.positions:
                        self.positions[key]['positionAmt'] = pos_update['pa']
                        self.positions[key]['entryPrice'] = pos_update['ep']
                        self.positions[key]['unRealizedProfit'] = pos_update['up']
                        self.positions[key]['isolatedWallet'] = pos_update['iw']
                    else:
                        # This is a new position. The socket message is partial,
                        # so we should ideally fetch the full details once.
                        # For now, we'll just add it. A full fetch can be added later if needed.
                        self.positions[key] = {
                            'symbol': symbol,
                            'positionAmt': pos_update['pa'],
                            'entryPrice': pos_update['ep'],
                            'unRealizedProfit': pos_update['up'],
                            # ... other fields will be missing until a full refresh
                        }
            # After updating all individual positions, recalculate the total unrealized PnL.
            total_unrealized_pnl = 0.0
            for pos in self.positions.values():
                total_unrealized_pnl += float(pos.get('unRealizedProfit', 0.0))
            
            # Update the total in our balance state
            self.balance['totalUnrealizedProfit'] = total_unrealized_pnl
        
        elif event_type == 'ORDER_TRADE_UPDATE':
            order_data = message.get('o', {})
            order_id = order_data['i']
            order_status = order_data['X']
            symbol = order_data['s']

            if order_status in ['CANCELED', 'FILLED', 'EXPIRED']:
                if order_id in self.open_orders:
                    del self.open_orders[order_id]
            elif order_status == 'NEW':
                self.open_orders[order_id] = order_data
            
            # If a trade was executed, update PnL and potentially the position open time
            if order_status == 'FILLED':
                # 1. Get the symbol and position side from the order data
                symbol = order_data.get('s')
                position_side = order_data.get('ps')
                
                # 2. Construct the correct compound key
                key = f"{symbol}_{position_side}"
                
                # realized_pnl_for_this_trade = float(order_data.get('rp', 0.0))
                
                # if realized_pnl_for_this_trade != 0:
                #     self.pnl_today += realized_pnl_for_this_trade
                #     self.logger.info(f"Realized PnL from trade: {realized_pnl_for_this_trade:.2f}. New Daily PnL: {self.pnl_today:.2f}")

                if key in self.positions and 'openTime' not in self.positions[key]:
                    self.positions[key]['openTime'] = order_data.get('T')
                
                # When a trade fills, the position data might be created or updated.
                # However, the position details (leverage, marginType) are NOT in this message.
                # The safest way to ensure our state is consistent is to immediately trigger
                # a refresh after a trade is filled. This is a small, targeted API cost for
                # guaranteed data integrity.
                if order_data.get('x') == 'TRADE': # Only do this for actual trades
                    self.logger.info(f"Trade filled for {symbol}. Triggering an immediate account state refresh to ensure data consistency.")
                    asyncio.create_task(self.refresh_account_state())

    async def clear_orphan_orders(self):
        """
        Efficiently cancels TRULY orphan orders, with a grace period for new orders
        to prevent race conditions with the User Data Stream.
        """
        self.logger.info("Running periodic check for orphan orders...")
        
        # We don't need to fetch open orders; we already have them in self.open_orders.
        # We don't need to fetch positions; we already have them in self.positions.
        
        # A grace period in seconds. Orders newer than this will not be considered orphans.
        # This gives the WebSocket time to deliver the update for a new position.
        GRACE_PERIOD_SECONDS = 15

        # Create a simple set of symbols for open positions for fast lookups.
        # We check both LONG and SHORT sides.
        open_position_keys = set()
        async with self._lock:
            for pos in self.positions.values():
                symbol = pos['symbol']
                api_side = pos['positionSide']

                if api_side == 'BOTH':
                    # One-Way Mode: Derive the side from the position amount.
                    pos_amt = float(pos.get('positionAmt', '0'))
                    side = 'LONG' if pos_amt > 0 else 'SHORT'
                    open_position_keys.add(f"{symbol}_{side}")
                else:
                    # Hedge Mode: The API side is the truth.
                    open_position_keys.add(f"{symbol}_{api_side}")
            
            orders_to_cancel = []
            current_time_ms = int(time.time() * 1000)
            
            for order in self.open_orders.values():
                order_key = f"{order['symbol']}_{order['positionSide']}"
                if order_key not in open_position_keys:
                    # This is a POTENTIAL orphan. Now check its age.
                    order_time_ms = int(order.get('time', 0)) # 'time' is the creation timestamp
                    
                    if (current_time_ms - order_time_ms) > (GRACE_PERIOD_SECONDS * 1000):
                        # This order is old AND has no matching position. It is a true orphan.
                        orders_to_cancel.append(order)
                    else:
                        # This order is new. Give it time for the position data to arrive via WebSocket.
                        self.logger.info(f"Potential orphan order {order['orderId']} is too new to be cancelled. Giving it a grace period.")
        
        # Now, perform cancellations outside the lock
        if not orders_to_cancel:
            self.logger.info("No orphan orders found.")
            return

        for order in orders_to_cancel:
            try:
                await self.client.futures_cancel_order(symbol=order['symbol'], orderId=order['orderId'])
                self.logger.warning(f"Cancelled orphan order {order['orderId']} for {order['symbol']} side {order['positionSide']}.")
            except Exception as e:
                self.logger.error(f"Failed to cancel orphan order {order['orderId']}: {e}")
    
    async def _update_positions_from_api(self):
        """Helper function to fetch and merge position data, used by init and refresh."""
        account_info = await self.client.futures_account(recvWindow=6000)
        position_risk_info = await self.client.futures_position_information(recvWindow=6000)
        
        # Create a lookup map using the compound key
        risk_info_map = {f"{pos['symbol']}_{pos['positionSide']}": pos for pos in position_risk_info}
        
        updated_positions = {}
        for pos in account_info.get('positions', []):
            if float(pos.get('positionAmt', '0')) != 0:
                # The new, unique key
                key = f"{pos['symbol']}_{pos['positionSide']}"
                # Merge the rich PnL data
                if key in risk_info_map:
                    pos.update(risk_info_map[key])
                updated_positions[key] = pos
        
        return account_info, updated_positions

    async def get_current_leverage(self, symbol: str) -> Optional[int]:
        """
        Gets the current leverage for a symbol from the state if a position exists.
        Returns the leverage as an integer or None if no position is found.
        """
        async with self._lock:
            # We need to check for LONG, SHORT, and BOTH sides to be robust
            for side in ['LONG', 'SHORT', 'BOTH']:
                key = f"{symbol}_{side}"
                if key in self.positions:
                    leverage_str = self.positions[key].get('leverage')
                    if leverage_str:
                        return int(leverage_str)
            return None # No position found for this symbol
        
    async def verify_liquidation_price(self, symbol: str, position_side: str, expected_lp: float):
        """
        Performs a targeted refresh to verify the liquidation price of a specific position
        after a margin adjustment.
        """
        try:
            self.logger.info(f"Verifying liquidation price for {symbol} {position_side}...")
            
            # Fetch the latest risk info for all positions (lightweight call)
            position_risk_info = await self.client.futures_position_information(symbol=symbol)
            
            actual_lp = None
            for pos in position_risk_info:
                # Find the specific position we just opened
                if pos.get('positionSide') == position_side.upper():
                    actual_lp = float(pos.get('liquidationPrice', 0.0))
                    break
            
            if actual_lp is None:
                self.logger.warning(f"Could not find live position for {symbol} {position_side} during verification.")
                return

            # Compare the actual LP to the expected LP with a small tolerance for rounding
            tolerance = 0.01 # 1% tolerance
            if abs(actual_lp - expected_lp) / expected_lp <= tolerance:
                self.logger.info(
                    f"✅ LP VERIFIED for {symbol} {position_side}: "
                    f"Expected LP ≈ {expected_lp:.5f}, Actual LP = {actual_lp:.5f}. Margin adjustment successful."
                )
            else:
                self.logger.critical(
                    f"❌ LP MISMATCH for {symbol} {position_side}: "
                    f"Expected LP ≈ {expected_lp:.5f}, but Actual LP is {actual_lp:.5f}. "
                    "The position may have higher risk than intended!"
                )
                # You could add a notifier alert here as well
                self.parent.notifier.send_email(
                    "CRITICAL: LP MISMATCH",
                    f"Liquidation price for {symbol} {position_side} is {actual_lp:.5f}, "
                    f"but was expected to be near {expected_lp:.5f} after margin adjustment."
                )

        except Exception as e:
            self.logger.error(f"Error during liquidation price verification for {symbol}: {e}")