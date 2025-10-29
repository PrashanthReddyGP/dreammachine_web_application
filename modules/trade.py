import uuid
import asyncio
import traceback

from lib import notifier
from .account import Account

class Trade:
    
    def __init__(self, parent, state_manager):
        
        self.parent = parent
        self.logger = self.parent.logger
        self.account = Account(self.parent)
        self.Notifier = notifier.Notifier()
        self.state_manager = state_manager

    async def exec_trade(self, df, symbol, balance, risk_amount, rr):
    
        signal = df['Signal'].iloc[-1]
        
        # Determine position side from signal
        if signal == 1:
            position_side = 'LONG'
            stop_loss = df['stoploss_long'].iloc[-1]
        elif signal == -1:
            position_side = 'SHORT'
            stop_loss = df['stoploss_short'].iloc[-1]
        else:
            return # No signal, do nothing
        
        if await self.state_manager.is_position_open(symbol, position_side):
            self.logger.info(f'Skipping trade: Position already open for {symbol} according to state.')
            return
        
        self.logger.info(f'Initiating {position_side} Trade on {symbol}')
        
        # --- 1. Calculate Trade Parameters ---
        entry_price = df['close'].iloc[-1]
        
        # Use your helper function for cleaner code
        position_size = self.calculate_position_size(entry_price, stop_loss, risk_amount)
        
        if not position_size or position_size <= 0:
            self.logger.error(f"Invalid position size calculated for {symbol}. Aborting trade.")
            return
        
        take_profit = 0
        if position_side == 'LONG':
            take_profit = entry_price + ((entry_price - stop_loss) * rr)
        else: # SHORT
            take_profit = entry_price - ((stop_loss - entry_price) * rr)
        
        # --- 2. Determine Safe Leverage ---
        # Get exchange constraints based on the calculated position size
        position_value = position_size * entry_price
        
        max_leverage, maintenance_margin_rate = await self.account.get_max_leverage_allowed(symbol, position_value)
        
        if not max_leverage:
            self.logger.error(f"Could not retrieve max leverage for {symbol}. Aborting trade.")
            return
    
        # Get notional and leverage bracket info
        bracket_info = await self.state_manager.get_leverage_bracket(symbol)
        
        # Calculate the final, safe leverage
        safe_leverage = self.calculate_safe_leverage(
            symbol=symbol,
            position_side=position_side,
            entry_price=entry_price,
            stop_loss=stop_loss,
            initial_leverage=int(max_leverage), # Start with the max allowed
            maintenance_margin_rate=maintenance_margin_rate,
            position_size=position_size,
            safety_buffer_percentage=1.0, # 100% safety buffer is a more reasonable default
            bracket_info=bracket_info
        )
        
        # We calculate what the LP *should be* if our plan works perfectly.
        expected_liquidation_price = self.calculate_liquidation_price(
            entry_price=entry_price,
            position_side=position_side,
            leverage=safe_leverage, # Use the ideal safe leverage for this calc
            maintenance_margin_rate=maintenance_margin_rate,
            position_size=position_size
        )

        ideal_margin_required = position_value / safe_leverage

        # 2. Check if a position already exists and get its current leverage
        current_leverage = await self.state_manager.get_current_leverage(symbol)
        final_leverage_to_use = safe_leverage
        margin_adjustment_needed = 0.0

        if current_leverage is not None:
            # A position already exists. We must follow the rules.
            self.logger.info(f"Existing position found for {symbol} with leverage {current_leverage}x.")
            if safe_leverage < current_leverage:
                # Our calculated leverage is lower. We CANNOT reduce it.
                # We must use the existing, higher leverage.
                final_leverage_to_use = current_leverage
                margin_at_forced_leverage = position_value / final_leverage_to_use
                margin_adjustment_needed = ideal_margin_required - margin_at_forced_leverage
                
                self.logger.warning(
                    f"Leverage conflict: Safe leverage is {safe_leverage}x but must use {final_leverage_to_use}x. "
                    f"Will attempt to add {margin_adjustment_needed:.4f} USDT margin after opening."
                )
            else:
                # Our calculated leverage is higher or the same, so it's safe to set.
                final_leverage_to_use = safe_leverage
        
        # 3. Set the leverage only if it's different from the current one.
        if current_leverage != final_leverage_to_use:
             try:
                 await self.account.set_leverage(symbol=symbol, leverage=final_leverage_to_use)
                 self.logger.info(f"Leverage for {symbol} set to {final_leverage_to_use}x.")
             except Exception as e:
                self.logger.error(f"Failed to set leverage for {symbol}, aborting trade: {e}")
                return

        # --- 3. Log and Execute ---
        position_value = position_size * entry_price
        margin_used_on_open = position_value / final_leverage_to_use
        
        self.logger.info(
            f"--- {position_side} Trade Plan for {symbol} ---\n"
            f"Entry Price: {entry_price}\n"
            f"Stop Loss: {stop_loss}\n"
            f"Take Profit: {take_profit}\n"
            f"Risk Amount: {risk_amount} USDT\n"
            f"Position Size: {position_size:.4f} {symbol.replace('USDT','')} ({position_value:.2f} USDT)\n"
            f"Final Leverage to Use: {final_leverage_to_use}x\n"
            f"Margin on Open: {margin_used_on_open:.4f} USDT\n"
            f"Maintenance Margin Rate: {maintenance_margin_rate * 100:.3f}%"
            f"Post-Trade Margin Adjustment: +{margin_adjustment_needed:.2f} USDT"
        )
        
        trade_successful = False

        # await self.account.set_leverage(symbol=symbol, leverage=safe_leverage)
        
        if position_side == 'LONG':
            trade_successful = await self.execute_long_trade(symbol, entry_price, stop_loss, take_profit, position_size)
        elif position_side == 'SHORT':
            trade_successful = await self.execute_short_trade(symbol, entry_price, stop_loss, take_profit, position_size)
        
        # 5. Perform Margin Adjustment if the trade was successful and an adjustment is needed
        if trade_successful and margin_adjustment_needed > 0.01: # Use a small threshold
            self.logger.info(f"Waiting 2 seconds before adjusting margin for {symbol}...")
            await asyncio.sleep(2) # Give Binance time to register the new position fully
            await self.account.add_isolated_margin(symbol, position_side, margin_adjustment_needed)
            
            # ### NEW: Call the verification step ###
            await asyncio.sleep(1) # Extra brief delay for the change to register
            await self.state_manager.verify_liquidation_price(symbol, position_side, expected_liquidation_price)


    def calculate_position_size(self, entry_price, stop_loss, risk_amount):
        """Calculates the position size in the base asset."""
        if entry_price == stop_loss:
            self.logger.error("Entry price and stop loss cannot be the same.")
            return None
        
        # Percentage distance between entry and stop loss
        risk_per_unit = abs(entry_price - stop_loss)
        
        # How many units can we buy so that the loss equals our risk_amount
        position_size_asset = risk_amount / risk_per_unit
        
        self.logger.info(f"Calculated position size: {position_size_asset:.4f} for risk ${risk_amount} and SL distance ${risk_per_unit}")
        return position_size_asset
    
    async def execute_long_trade(self, symbol, Entry_Price, Stop_Loss, Take_Profit, leveraged_Margin):
        
        price_precision = 8 # Default precision
        quantity_precision = 8 # Default precision
        
        precisions = await self.state_manager.get_symbol_precision(symbol)
        price_precision = int(precisions['pricePrecision'])
        quantity_precision = int(precisions['quantityPrecision'])
        
        # for symbol_info in exchange_info['symbols']:
        #     if symbol_info['symbol'] == symbol:
        #         price_precision = int(symbol_info['pricePrecision'])
        #         quantity_precision = int(symbol_info['quantityPrecision'])
        #         print(f"Price Precision: {price_precision}")
        #         print(f"Quantity Precision: {quantity_precision}")                
        #         break
        
        print(f"Using cached precisions for {symbol}: Price={price_precision}, Quantity={quantity_precision}")
        
        tp_price = round(Take_Profit, price_precision)
        sl_price = round(Stop_Loss, price_precision)
        
        order_quantity = round(leveraged_Margin, quantity_precision)
        
        # Generate a unique clientOrderId
        client_order_id = str(uuid.uuid4())[:8]  # Generate a unique ID and take the first 8 characters
        
        try:
            # Place a batch order - Await the async call
            # Ensure quantity is passed as a string as required by some clients
            batch_orders = [
                {
                    'newClientOrderId': f'{client_order_id}_pos',
                    'symbol': symbol, # Opening a Long position
                    'positionSide' : 'LONG',
                    'side': 'BUY',
                    'type': 'MARKET',
                    'quantity': f'{order_quantity}' # Quantity as string
                },
                {
                    'newClientOrderId': f'{client_order_id}_tp',
                    'symbol': symbol, # Setting a Take Profit
                    'positionSide' : 'LONG',
                    'side': 'SELL',
                    'type': 'TAKE_PROFIT_MARKET',
                    'quantity': f'{order_quantity}', # Quantity as string
                    'stopPrice': f'{tp_price}', # Stop price as string
                    'timeInForce': 'GTC'
                },
                {
                    'newClientOrderId': f'{client_order_id}_sl',
                    'symbol': symbol, # Setting a Stop Loss
                    'positionSide' : 'LONG',
                    'side': 'SELL',
                    'type': 'STOP_MARKET',
                    'quantity': f'{order_quantity}', # Quantity as string
                    'stopPrice': f'{sl_price}', # Stop price as string
                    'timeInForce': 'GTC'
                }
            ]
            self.logger.info(f"Placing batch order for {symbol} Long: {batch_orders}")
            # Assuming new_batch_order is an async method
            response = await self.parent.client.futures_place_batch_order(batchOrders=batch_orders)
            self.logger.info(f"Batch order response for {symbol} Long: {response}")

            self.logger.info(f'Opened {symbol} Long Position')

            self.Notifier.send_email('TRADE STATUS',
                        f'Opened a LONG position of {order_quantity} {symbol} aka of {round(order_quantity * Entry_Price, 2)} USDT\n'
                        f'Exp. Entry Price: {Entry_Price}\n'
                        f'Exp. Take Profit: {tp_price}\n'
                        f'Exp. Stop Loss: {sl_price}\n'
                        f'Client Order ID: {client_order_id}\n'
                    )
            self.Notifier.pb("TRADE STATUS",
                        f'Opened a LONG position of {order_quantity} {symbol} aka of {round(order_quantity * Entry_Price, 2)} USDT\n'
                        f'Exp. Entry Price: {Entry_Price}\n'
                        f'Exp. Take Profit: {tp_price}\n'
                        f'Exp. Stop Loss: {sl_price}\n'
                        f'Client Order ID: {client_order_id}\n')

            # Assuming update_on_min_change is an async method if it involves I/O
            # await self.parent.update_on_min_change() # Uncomment and await if async
            
            return True  # Indicate success

        except Exception as e:
            self.logger.error(f"Error executing long trade for {symbol}: {e}\n{traceback.format_exc()}")
            self.Notifier.send_email("TRADE ERROR", f"Error executing long trade for {symbol}: {e}")
            self.Notifier.pb("TRADE ERROR", f"Error executing long trade for {symbol}: {e}")
            # Consider adding logic to handle partial order failures if necessary
            
            return False  # Indicate failure
    
    async def execute_short_trade(self, symbol, Entry_Price, Stop_Loss, Take_Profit, leveraged_Margin):
        """
        Executes a short trade by placing a MARKET order, TP, and SL. This is an async method.
        """
        price_precision = 8 # Default precision
        quantity_precision = 8 # Default precision
        
        precisions = await self.state_manager.get_symbol_precision(symbol)
        price_precision = int(precisions['pricePrecision'])
        quantity_precision = int(precisions['quantityPrecision'])
        
        # for symbol_info in exchange_info['symbols']:
        #     if symbol_info['symbol'] == symbol:
        #         price_precision = int(symbol_info['pricePrecision'])
        #         quantity_precision = int(symbol_info['quantityPrecision'])
        #         print(f"Price Precision: {price_precision}")
        #         print(f"Quantity Precision: {quantity_precision}")                
        #         break
        
        print(f"Using cached precisions for {symbol}: Price={price_precision}, Quantity={quantity_precision}")
        
        tp_price = round(Take_Profit, price_precision)
        sl_price = round(Stop_Loss, price_precision)
        
        order_quantity = round(leveraged_Margin, quantity_precision)

        # Ensure order_quantity is positive and greater than minimum order size if applicable
        if order_quantity <= 0:
            self.logger.error(f"Calculated order quantity is zero or negative ({order_quantity}) for {symbol} Short. Cannot place order.")
            self.Notifier.send_email("TRADE STATUS", f"Skipping trade!\nInvalid order quantity for {symbol} Short.")
            self.Notifier.pb("TRADE STATUS", f"Skipping trade!\nInvalid order quantity for {symbol} Short.")
            return False# Exit if quantity is invalid


        # Generate a unique clientOrderId
        client_order_id = str(uuid.uuid4())[:8]  # Generate a unique ID and keep only the first 8 characters

        try:
            # Place a batch order - Await the async call
            # Ensure quantity is passed as a string as required by some clients
            batch_orders = [
                {
                    'newClientOrderId': f'{client_order_id}_pos',
                    'symbol': symbol, # Opening a Short position
                    'positionSide' : 'SHORT',
                    'side': 'SELL', # SELL for short position
                    'type': 'MARKET',
                    'quantity': f'{order_quantity}' # Quantity as string
                },
                {
                    'newClientOrderId': f'{client_order_id}_tp',
                    'symbol': symbol, # Setting a Take Profit
                    'positionSide' : 'SHORT',
                    'side': 'BUY', # BUY to close short position
                    'type': 'TAKE_PROFIT_MARKET',
                    'quantity': f'{order_quantity}', # Quantity as string
                    'stopPrice': f'{tp_price}', # Stop price as string
                    'timeInForce': 'GTC'
                },
                {
                    'newClientOrderId': f'{client_order_id}_sl',
                    'symbol': symbol, # Setting a Stop Loss
                    'positionSide' : 'SHORT',
                    'side': 'BUY', # BUY to close short position
                    'type': 'STOP_MARKET',
                    'quantity': f'{order_quantity}', # Quantity as string
                    'stopPrice': f'{sl_price}', # Stop price as string
                    'timeInForce': 'GTC'
                }
            ]
            self.logger.info(f"Placing batch order for {symbol} Short: {batch_orders}")
            # Assuming new_batch_order is an async method
            response = await self.parent.client.futures_place_batch_order(batchOrders=batch_orders)
            self.logger.info(f"Batch order response for {symbol} Short: {response}")


            self.logger.info(f"Opened {symbol} Short Position")

            self.Notifier.send_email('TRADE STATUS',
                        f'Opened a SHORT position of {order_quantity} {symbol} aka of {round(order_quantity * Entry_Price, 2)} USDT\n'
                        f'Exp. Entry Price: {Entry_Price}\n'
                        f'Exp. Take Profit: {tp_price}\n'
                        f'Exp. Stop Loss: {sl_price}\n'
                        f'Client Order ID: {client_order_id}\n'
                    )
            self.Notifier.pb("TRADE STATUS",
                        f'Opened a SHORT position of {order_quantity} {symbol} aka of {round(order_quantity * Entry_Price, 2)} USDT\n'
                        f'Exp. Entry Price: {Entry_Price}\n'
                        f'Exp. Take Profit: {tp_price}\n'
                        f'Exp. Stop Loss: {sl_price}\n'
                        f'Client Order ID: {client_order_id}\n')

            # Assuming update_on_min_change is an async method if it involves I/O
            # await self.parent.update_on_min_change() # Uncomment and await if async
            
            return True  # Indicate success

        except Exception as e:
            self.logger.error(f"Error executing short trade for {symbol}: {e}\n{traceback.format_exc()}")
            self.Notifier.send_email("TRADE ERROR", f"Error executing short trade for {symbol}: {e}")
            self.Notifier.pb("TRADE ERROR", f"Error executing short trade for {symbol}: {e}")
            # Consider adding logic to handle partial order failures if necessary
            
            return False  # Indicate failure
    
    def calculate_safe_leverage(
        self, symbol: str, position_side: str, entry_price: float, stop_loss: float, 
        initial_leverage: int, maintenance_margin_rate: float, position_size: float, 
        safety_buffer_percentage: float = 1.0, bracket_info = None
    ) -> int:
        """
        Calculates a safe leverage to ensure the liquidation price is a safe distance from the stop-loss.
        It iteratively reduces leverage until the liquidation price is "safer" than the stop-loss.
        """
        position_value = entry_price * position_size
        maintenance_margin_amount = position_value * maintenance_margin_rate

        leverage = int(initial_leverage)

        while leverage >= 1:
            initial_margin_amount = position_value / leverage

            liquidation_price = 0.0
            available_loss_margin = initial_margin_amount - maintenance_margin_amount
            
            # This check prevents illogical scenarios where margin isn't enough to cover MMR
            if available_loss_margin <= 0:
                leverage -= 1
                continue

            if position_side.upper() == 'LONG':
                liquidation_price = entry_price - (available_loss_margin / position_size)
                stop_loss_distance = entry_price - stop_loss
                safe_liquidation_price = entry_price - (stop_loss_distance * (1 + safety_buffer_percentage))
                
                # print(f"Entry Price: {entry_price}, Stop Loss: {stop_loss}, Maintenance Margin Rate: {maintenance_margin_rate}, Leverage: {leverage}, Liquidation Price: {liquidation_price}, Safe Liquidation Price: {safe_liquidation_price}")
                
                if liquidation_price > safe_liquidation_price:
                    leverage -= 1
                    continue

            elif position_side.upper() == 'SHORT':
                liquidation_price = entry_price + (available_loss_margin / position_size)
                stop_loss_distance = stop_loss - entry_price
                safe_liquidation_price = entry_price + (stop_loss_distance * (1 + safety_buffer_percentage))
                
                # print(f"Entry Price: {entry_price}, Stop Loss: {stop_loss}, Leverage: {leverage}, Liquidation Price: {liquidation_price}, Safe Liquidation Price: {safe_liquidation_price}")
                
                if liquidation_price < safe_liquidation_price:
                    leverage -= 1
                    continue
            
            # Check if the position size at this leverage allowed
            if bracket_info:
                brackets = bracket_info.get('brackets', [])
                
                max_allowed_leverage = None

                # 1. Find the correct tier by checking the position_value against each bracket's notional cap.
                #    This assumes the 'brackets' list is sorted by notionalCap, from smallest to largest.
                for bracket in brackets:
                    notional_cap = float(bracket['notionalCap'])
                    if position_value <= notional_cap:
                        max_allowed_leverage = int(bracket['initialLeverage'])
                        break

                # Fallback: If position_value is larger than the highest defined cap,
                # some exchanges use the rules from the last tier. Confirm this with your exchange's API docs.
                if max_allowed_leverage is None and brackets:
                    max_allowed_leverage = int(brackets[-1]['initialLeverage'])

                # If we still couldn't determine the tier, log an error and skip.
                if max_allowed_leverage is None:
                    self.logger.error(f"Could not determine leverage tier for position value {position_value} on {symbol}. Skipping.")
                    continue # Assumes this code is in a loop you want to continue.

                # 2. Now, verify if the desired leverage is within the allowed limit for that tier.
                if leverage > max_allowed_leverage:
                    self.logger.warning(
                        f"Leverage {leverage}x is too high for a position of {position_value} USDT. "
                        f"The maximum allowed for this tier is {max_allowed_leverage}x. Adjusting leverage down."
                    )
                    # Adjust leverage directly to the maximum valid amount.
                    leverage = max_allowed_leverage
            
            if leverage != int(initial_leverage):
                self.logger.warning(f"Leverage for {symbol} {position_side} adjusted from {initial_leverage}x to {leverage}x to avoid liquidation risk.")
            else:
                self.logger.info(f"Initial leverage of {leverage}x for {symbol} {position_side} is safe.")
            
            return leverage

        self.logger.critical(f"Could not find a safe leverage for {symbol} {position_side}. Risk of liquidation is too high even at 1x. Fallback to 1x.")
        return 1
    
    def calculate_liquidation_price(self, entry_price: float, position_side: str, leverage: int, maintenance_margin_rate: float, position_size: float) -> float:
        """
        Calculates the approximate liquidation price based on the trade parameters.
        This is used for verification purposes.
        """
        position_value = entry_price * position_size
        initial_margin_amount = position_value / leverage
        maintenance_margin_amount = position_value * maintenance_margin_rate
        
        available_loss_margin = initial_margin_amount - maintenance_margin_amount
        
        if position_side.upper() == 'LONG':
            return entry_price - (available_loss_margin / position_size)
        else: # SHORT
            return entry_price + (available_loss_margin / position_size)
