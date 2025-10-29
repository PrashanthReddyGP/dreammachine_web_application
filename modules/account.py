import hashlib
import hmac
import time
from datetime import datetime
import pandas as pd
import aiohttp # Import aiohttp for async HTTP requests
import numpy as np

from lib.logger import logger
from lib import notifier

class Account:
    
    def __init__(self, parent):
        
        self.parent = parent
        
        self.Notifier = notifier.Notifier()
    
    async def account_information(self):
        try:
            # Get account information from the API
            account_info = await self.parent.client.futures_account(recvWindow=5000)
            print(f"DEBUG: Raw account_info['positions'] from API: {account_info.get('positions', [])}")
            
            # Extract balance information separately
            balance_info = {
                'totalWalletBalance': account_info['totalWalletBalance'],
                'availableBalance': account_info['availableBalance'],
                'totalMarginBalance': account_info['totalMarginBalance']
            }
            
            # Create a lookup for leverage from futures_account positions
            # Use symbol and positionSide as the key
            leverage_lookup = {}
            for pos in account_info.get('positions', []):
                # Ensure positionAmt is not zero for relevant positions
                if float(pos.get('positionAmt', '0')) != 0:
                    key = f"{pos.get('symbol')}_{pos.get('positionSide')}"
                    leverage_lookup[key] = pos.get('leverage', '1')
            
            # Get detailed position information (includes markPrice)
            position_info_list = await self.parent.client.futures_position_information(recvWindow=5000)
            
            # Filter for open positions (positionAmt != 0)
            open_positions = [
                p for p in position_info_list
                if float(p.get('positionAmt', '0')) != 0
            ]
            
            # Fetch open orders to find TP/SL
            open_orders = await self.parent.client.futures_get_open_orders(recvWindow=5000)
            
            # Create a dictionary to easily find TP/SL orders for each position
            # Assuming TP/SL orders are linked to positions by symbol and positionSide
            # You might need a more sophisticated linking mechanism if clientOrderId prefixes are used
            # across different symbols/sides or if one position can have multiple TP/SL orders.
            # This example assumes one TP and one SL per symbol/positionSide.
            position_orders = {}
            for order in open_orders:
                key = f"{order.get('symbol')}_{order.get('positionSide')}"
                if key not in position_orders:
                    position_orders[key] = {'tp': None, 'sl': None}
                
                # Assuming order types or clientOrderIds indicate TP/SL
                # You might need to adjust this logic based on how you place TP/SL orders
                if order.get('type') == 'TAKE_PROFIT_MARKET' or (order.get('clientOrderId') and 'tp' in order['clientOrderId'].lower()):
                    position_orders[key]['tp'] = order.get('stopPrice') or order.get('price') # Use stopPrice for TP/SL orders
                elif order.get('type') == 'STOP_MARKET' or (order.get('clientOrderId') and 'sl' in order['clientOrderId'].lower()):
                    position_orders[key]['sl'] = order.get('stopPrice') or order.get('price') # Use stopPrice for TP/SL orders
            
            # Prepare data for the frontend
            positions_data = []
            for position in open_positions:
                symbol = position.get('symbol')
                position_amt_float = float(position.get('positionAmt', '0'))
                
                def_position_side = position.get('positionSide', 'BOTH') # Default to BOTH if not specified
                
                if position_amt_float > 0:
                    position_side = 'LONG'
                elif position_amt_float < 0:
                    position_side = 'SHORT'
                else:
                    # This case should ideally not be reached due to the filtering above,
                    # but handle it defensively.
                    position_side = position.get('positionSide', 'UNKNOWN') # Fallback to API value or 'UNKNOWN'
                
                # Determine margin type based on isolatedMargin
                margin_type = '(Isolated)' if position.get('isolatedMargin', False) else '(Cross)'
                
                # Use the determined margin_type
                key = f"{symbol}_{def_position_side}"
                
                associated_orders = position_orders.get(key, {'tp': None, 'sl': None})
                
                # Look up leverage from the futures_account data
                leverage = leverage_lookup.get(key, '1') # Default to '1' if not found
                
                # --- Logic to find Position Open Time from Trade History ---
                open_time = "N/A" # Default value
                try:
                    # Fetch recent user trades for this symbol
                    # You might need to adjust the limit or use startTime/endTime
                    # if positions can be open for a very long time.
                    trades = await self.parent.client.futures_account_trades(symbol=symbol, limit=100, recvWindow=5000)
                    
                    # Iterate through trades in reverse to find the opening trade
                    # We are looking for the first trade that established the current position side
                    current_pos_qty = position_amt_float # Start with the current position amount
                    
                    # Determine the trade side that would open this position
                    opening_trade_side = 'BUY' if position_amt_float > 0 else ('SELL' if position_amt_float < 0 else None)
                    
                    if opening_trade_side:
                        # Iterate through trades from newest to oldest
                        for trade in reversed(trades):
                            trade_qty = float(trade.get('qty', '0'))
                            trade_side = trade.get('side')
                            
                            # Adjust current position quantity based on the trade
                            if trade_side == 'BUY':
                                current_pos_qty -= trade_qty # A BUY trade adds to a LONG, subtracts from our reverse calculation
                            elif trade_side == 'SELL':
                                current_pos_qty += trade_qty # A SELL trade adds to a SHORT, adds to our reverse calculation
                                
                            # If the quantity crosses zero after this trade (in reverse),
                            # the *next* trade in the reverse sequence was the opening trade.
                            # This logic is simplified and might need refinement for complex scenarios
                            # like partial closes or additions to the position.
                            # A more robust method would track the position amount over time.
                            # For a simple open, the first trade that matches the opening side
                            # and results in a non-zero position is likely the opener.
                            
                            # Let's use a simpler approach: find the first trade matching the opening side
                            # that occurred before the current updateTime and has a non-zero quantity.
                            # This is an approximation but often sufficient.
                            if trade_side == opening_trade_side and float(trade.get('qty', '0')) != 0 and trade.get('time', 0) <= position.get('updateTime', 0):
                                open_time_ms = trade.get('time', 0)
                                if open_time_ms > 0:
                                    open_time = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(open_time_ms / 1000))
                                break # Found a potential opening trade, stop searching
                except Exception as trade_e:
                    logger.warning(f"Could not fetch or process trade history for {symbol}: {trade_e}")
                    open_time = "Error" # Indicate an error occurred
                
                positions_data.append({
                    "symbol": symbol,
                    "openTime": open_time, # Use updateTime from position info
                    "positionSide": position_side,
                    "positionAmt": position.get('positionAmt', '0'),
                    "leverage": leverage,
                    "isolatedWallet": position.get('isolatedWallet', '0'), # Available in position info
                    "marginType": margin_type,
                    "entryPrice": position.get('entryPrice', '0'),
                    "liquidationPrice": position.get('liquidationPrice', '0'),
                    "unRealizedProfit": position.get('unRealizedProfit', '0'),
                    "markPrice": position.get('markPrice', '0'), # Available in position info
                    "takeProfitPrice": associated_orders['tp'], # Add TP price
                    "stopLossPrice": associated_orders['sl'],   # Add SL price
                })
            
            return balance_info, positions_data
        except Exception as e:
            logger.error(f"Error fetching balances for web: {e}")
            raise e # Re-raise the exception
        
    async def get_today_pnl(self):
        try:
            today_start = int(time.mktime(datetime.now().replace(hour=0, minute=0, second=0, microsecond=0).timetuple())) * 1000
            now = int(time.time()) * 1000
            
            # Fetch the income history for today
            income_history = await self.parent.client.futures_income_history(startTime=today_start, endTime=now, recvWindow=5000)
            
            # Filter the income history for realized PnL
            today_pnl = 0
            for entry in income_history:
                if entry['incomeType'] == 'REALIZED_PNL':
                    today_pnl += float(entry['income'])
            
            account_info = await self.parent.client.futures_account(recvWindow=5000)
            
            unrealized_profit = round(float(account_info['totalUnrealizedProfit']), 2)
            
            return {
                "today_pnl": round(today_pnl, 2), 
                "unrealized_pnl": unrealized_profit
                }
        except Exception as e:
            logger.error(f"Error fetching PnL for web: {e}")
            # Depending on how you want to handle errors, you might re-raise or return an error indicator
            raise e # Re-raise the exception to be handled by the FastAPI endpoint
    
    async def monitor_account(self):
        try:
            # Fetch position risk information
            position_info = await self.parent.client.futures_position_information(recvWindow=5000)
            
            # Count open positions
            open_positions_count = sum(1 for position in position_info if float(position.get('positionAmt', 0)) != 0)
            
            if open_positions_count == 0:
                logger.info('No open positions')
                return
            
            logger.info(f'Number of open positions: {open_positions_count}')
            
            # Process each open position
            for position in position_info:
                position_amt = float(position.get('positionAmt', 0))
                
                if position_amt != 0:
                    # Convert updateTime to readable format
                    update_time = position.get("updateTime", 0)
                    readable_time = (
                        time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime(update_time / 1000))
                        if update_time > 0 else "N/A"
                    )
                    
                    # Log position details
                    logger.info(
                        f'Trade Time: {readable_time}\n'
                        f'Symbol: {position.get("symbol")}\n'
                        f'Position Amount: {position_amt}\n'
                        f'Position Side: {position.get("positionSide")}\n'
                        f'Entry Price: {position.get("entryPrice")}\n'
                        f'Mark Price: {position.get("markPrice")}\n'
                        f'Liquidation Price: {position.get("liquidationPrice")}\n'
                        f'Unrealized Profit: {position.get("unRealizedProfit")}\n'
                        f'Break-even Price: {position.get("breakEvenPrice")}\n'
                        f'Leverage: {position.get("leverage")}\n'
                        f'Margin Type: {position.get("marginType")}\n'
                        f'Notional Value: {position.get("notional")}'
                    )
                    
                    # Warn if position is not isolated
                    if position.get("marginType") == "cross":
                        logger.warning('Position is using cross margin. Liquidation risk is higher.')
            
            # Get all open orders for the symbol
            open_orders = await self.parent.client.get_open_orders()
            
            order_by_prefix = {}
            
            for order in open_orders:
                
                print(order['symbol'], order['positionSide'], order['type'], order['origQty'], order['stopPrice'], order['clientOrderId'])
                
                prefix = order['clientOrderId'].split('_')[0] # Get the prefix before the underscore
                
                if prefix not in order_by_prefix:
                    order_by_prefix[prefix] = {}
                
                if 'pos' in order['clientOrderId']:
                    order_by_prefix[prefix]['pos'] = order
                elif 'tp' in order['clientOrderId']:
                    order_by_prefix[prefix]['tp'] = order
                elif 'sl' in order['clientOrderId']:
                    order_by_prefix[prefix]['sl'] = order
            
            # Check for missing SL or TP orders
            for prefix, orders in order_by_prefix.items():
                
                if 'sl' in orders and 'tp' in orders:
                    
                    # Both SL and TP orders exist
                    continue
                
                elif 'sl' in orders and 'tp' not in orders:
                    
                    # SL order exists but TP order is missing
                    logger.info("Take profit was hit\nClosing the trade and cancelling associated orders")
                    
                    try:
                        # Cancel the SL order and send an email notification
                        order_symbol = orders.get('sl', {}).get('symbol') or orders.get('pos', {}).get('symbol') or 'Unknown Symbol'
                        await self.parent.client.cancel_order(symbol = order_symbol, origClientOrderId = f'{prefix}_sl')
                        self.Notifier.send_email('TRADE STATUS', 
                            'Take Profit was hit\n'
                            f'Closing the {order_symbol} trade and cancelling associated orders'
                        )
                        self.Notifier.pb("TRADE STATUS", f'Take Profit was hit\nClosing the {order_symbol} trade and cancelling associated orders')
                    except Exception as e:
                        logger.error(f"Failed to cancel SL order for {prefix}: {str(e)}")
                
                elif 'tp' in orders and 'sl' not in orders:
                    
                    logger.info("Stop Loss was hit\nClosing the trade and cancelling associated orders")
                    
                    try:
                        # Cancel the TP order and send an email notification
                        order_symbol = orders.get('tp', {}).get('symbol') or orders.get('pos', {}).get('symbol') or 'Unknown Symbol'
                        await self.parent.client.cancel_order(symbol = order_symbol, origClientOrderId = f'{prefix}_tp')
                        self.Notifier.send_email('TRADE STATUS', 
                            'Stop Loss was hit\n'
                            f'Closing the {order_symbol} trade and cancelling associated orders'
                        )
                        self.Notifier.pb("TRADE STATUS", f'Stop Loss was hit\nClosing the {order_symbol} trade and cancelling associated orders')
                    except Exception as e: 
                        logger.error(f"Failed to cancel TP order for {prefix}: {str(e)}")
            return open_positions_count
        except Exception as e:
            logger.error(f"Error fetching open positions for web: {e}")
            raise e # Re-raise the exception
    
    async def get_max_leverage_allowed(self, symbol, position_size):
        
        # Binance API endpoint for leverage bracket
        url = 'https://fapi.binance.com/fapi/v1/leverageBracket'

        # Query parameters
        params = {
            'symbol': symbol,  # Specify the symbol here (e.g., ETHUSDT)
            'timestamp': int(time.time() * 1000)  # Current timestamp in milliseconds
        }

        # Generate the signature
        query_string = '&'.join([f"{key}={value}" for key, value in params.items()])
        signature = hmac.new(self.parent.secret_key.encode(), query_string.encode(), hashlib.sha256).hexdigest()

        # Add signature to the params
        params['signature'] = signature

        # Set request headers
        headers = {
            'X-MBX-APIKEY': self.parent.api_key
        }
        

        # Send the request using aiohttp
        async with aiohttp.ClientSession() as session: # Use an aiohttp session
            async with session.get(url, params=params, headers=headers) as response: # Await the get request

                # Check response status
                if response.status == 200: # Check status code from aiohttp response

                    data = await response.json() # Await the json parsing

                    # Parse and print the 'initialLeverage' from the first bracket
                    for symbol_data in data:

                        if symbol_data['symbol'] == symbol:

                            # print(symbol_data)

                            initial_leverage = symbol_data['brackets'][0]['initialLeverage']

                            # print(f"Max initial leverage for {symbol_data['symbol']}: {initial_leverage}x")

                            maintenance_margin_rate = None # Initialize in case no bracket matches
                            for bracket in symbol_data['brackets']:
                                if bracket['notionalCap'] > position_size and bracket['notionalFloor'] < position_size:
                                    maintenance_margin_rate = bracket['maintMarginRatio']
                                    break # Found the correct bracket, no need to check further

                            return initial_leverage, maintenance_margin_rate
                else:
                    logger.error(f"Error: {response.status}, {await response.text()}") # Log status and text from aiohttp response
        return None, None # Return None if request fails or symbol not found


    async def is_position_open(self, symbol, positionSide):
        
        account_info = await self.parent.client.futures_account()
        
        for position in account_info['positions']:
            
            if position['symbol'] == symbol and position['positionSide'] == positionSide and float(position['positionAmt']) != 0:
                return True
            
        return False

    # Set leverage for the needed symbol. You need this bcz different symbols can have different leverage
    async def set_leverage(self, symbol, leverage):
        
        await self.parent.client.futures_change_leverage(symbol=symbol, leverage=leverage, recvWindow=6000)

    async def clear_orders(self):
        # Get all open orders
        open_orders = await self.parent.client.futures_get_open_orders(recvWindow=5000)
                
        # Identify order with no open positions
        for order in open_orders:
            symbol = order['symbol']
            position_side = order['positionSide']
            
            # Check if there is an open position for this symbol and side
            is_open = await self.is_position_open(symbol, position_side)
            
            if not is_open:
                try:
                    # Cancel the order if no open position exists
                    await self.parent.client.futures_cancel_order(symbol=symbol, orderId=order['orderId'], recvWindow=5000)
                    logger.info(f"Cancelled order {order['orderId']} for {symbol} with position side {position_side}")
                except Exception as e:
                    logger.error(f"Failed to cancel order {order['orderId']} for {symbol}: {e}")
                    
    async def add_isolated_margin(self, symbol: str, position_side: str, amount: float, type: int = 1):
        """
        Adds (type=1) or removes (type=2) margin from an open isolated position.
        Uses the correct function name: futures_change_position_margin.
        """
        try:
            # Ensure amount is a string with appropriate precision for the API
            amount_str = f"{amount:.8f}"
            
            self.parent.logger.info(
                f"Attempting to {'add' if type == 1 else 'remove'} {amount_str} USDT margin "
                f"for {symbol} {position_side} position."
            )
            
            # This is the correct function call from the library you are using
            response = await self.parent.client.futures_change_position_margin(
                symbol=symbol,
                amount=amount_str,
                type=type,
                # positionSide is not a parameter for this specific call in some library versions,
                # as it's for isolated positions which are already unique by symbol.
                # If you are in Hedge Mode, it IS required. The library should handle it.
                positionSide=position_side
            )
            self.parent.logger.info(f"Successfully modified margin for {symbol}: {response}")
            return True
        except Exception as e:
            self.parent.logger.error(f"Failed to modify margin for {symbol} {position_side}: {e}")
            return False