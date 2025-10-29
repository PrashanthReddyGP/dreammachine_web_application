from .indicators import Indicators
from lib.logger import logger

class IndicatorVerifier:

    def __init__(self):
        
        self.indicators = Indicators()
    
    def indicator_verification(self, df, indicators):
        
        if df is not None:
            
            df = df.copy()
            
            # Iterate through all the tracked widgets and return combobox selections
            for i, indicator in enumerate(indicators, start=1):
                
                name, timeframe, params = indicator
                    
                if isinstance(params, tuple):  # Check if params is a tuple
                    # Join the tuple elements with a comma
                    params_str = ', '.join(map(str, params))
                elif isinstance(params, (int, float, str)):  # Handle single values
                    params_str = str(params)
                else:
                    raise ValueError(f"Unexpected type for params: {type(params)}")
                
                selected_indicator = name
                                
                # Assuming you have a QLineEdit named self.I_Variable_Text
                user_input = params_str # Get the text from the QLineEdit
                
                # Split the input string by commas and strip any whitespace
                values = [value.strip() for value in user_input.split(',') if value.strip()]
                
                # Validate parsed values
                if not values:
                    raise ValueError(f"No valid values found for indicator '{name}' with params: {params}")
                
                if selected_indicator == 'EMA':
                    
                    # Ensure you have only 1 value
                    if len(values) == 1:
                        # Convert the first three values to integers (or float, as needed)
                        length = int(values[0])  # or float(values[0]) if you need float
                        self.indicators.calculate_ema(df, timeframe, length)
                        
                    else:
                        logger.error(f"EMA takes 1 Input Value, But {len(values)} were given...")
                    
                if selected_indicator == 'SMA':
                    
                    # Ensure you have only 1 value
                    if len(values) == 1:
                        # Convert the first three values to integers (or float, as needed)
                        length = int(values[0])  # or float(values[0]) if you need float
                        if timeframe == '1m':                            
                            self.indicators.calculate_sma(df, timeframe, length)
                        elif timeframe == '15m':
                            df_15m = self.indicators.calculate_sma(self.df_15m, timeframe, length)
                            df.merge(df_15m[['timestamp', f'{timeframe}_SMA_{length}']], how='left', on='timestamp')
                            df[f'{timeframe}_SMA_{length}'].ffill()
                        elif timeframe == '1h':
                            df_1h = self.indicators.calculate_sma(self.df_1H, timeframe, length)
                            df.merge(df_1h[['timestamp', f'{timeframe}_SMA_{length}']], how='left', on='timestamp')
                            df[f'{timeframe}_SMA_{length}'].ffill()
                        elif timeframe == '1d':
                            df_1d = self.indicators.calculate_sma(self.df_1D, timeframe, length)
                            df.merge(df_1d[['timestamp', f'{timeframe}_SMA_{length}']], how='left', on='timestamp')
                            df[f'{timeframe}_SMA_{length}'].ffill()
                            
                    else:
                        logger.error(f"SMA takes 1 Input Value, But {len(values)} were given...")
                
                if selected_indicator == 'RSI':
                    
                    # Ensure you have only 1 value
                    if len(values) == 1:
                        # Convert the first three values to integers (or float, as needed)
                        length = int(values[0])  # or float(values[0]) if you need float
                        self.indicators.calculate_rsi(df, length)
                    
                    else:
                        
                        logger.error(f"RSI takes 1 Input Value, But {len(values)} were given...")
                    
                if selected_indicator == 'MACD':
                    
                    # Ensure you have at least 3 values
                    if len(values) == 3:
                        # Convert the first three values to integers (or float, as needed)
                        short_window = int(values[0])  # or float(values[0]) if you need float
                        long_window = int(values[1])  # or float(values[1]) if you need float
                        signal_window = int(values[2])  # or float(values[2]) if you need float
                        
                        self.indicators.calculate_macd(df, short_window, long_window, signal_window)
                                            
                    else:
                        
                        logger.error(f"MACD takes 3 Input Values, But {len(values)} were given...")
                        
                if selected_indicator == 'ATR':
                    
                    # Ensure you have at least 2 values
                    if len(values) == 2:
                        # Convert the first two values to integers (or float, as needed)
                        length = int(values[0])  # or float(values[0]) if you need float
                        multiplier = float(values[1])  # or float(values[1]) if you need float
                        
                        self.indicators.calculate_stop_loss(df, length, multiplier)
                    
                    else:
                        
                        logger.error(f"ATR takes 2 Input Values, But {len(values)} were given...")                            
                
                if selected_indicator == 'EMA SLOPE':
                    
                    # Ensure you have at least 3 values
                    if len(values) == 3:
                        # Convert the first value to integers (or float, as needed)
                        length = int(values[0])  # or float(values[0]) if you need float
                        smoothBars = int(values[1])  # or float(values[0]) if you need float
                        neutralZoneHeight = int(values[2])  # or float(values[0]) if you need float
                        
                        self.indicators.calculate_ema_slope(df, timeframe, length, smoothBars, neutralZoneHeight)
                        
                    else:
                        
                        logger.error(f"EMA Slope takes 3 Input Values, But {len(values)} were given...")  
                        
                if selected_indicator == 'DAY OF THE WEEK':
                    
                    self.indicators.day_of_the_week(df)
                    
                if selected_indicator == 'HH LL':
                    
                    # Ensure you have at least 3 values
                    if len(values) == 1:
                        # Convert the first value to integers (or float, as needed)
                        period = int(values[0])
                        
                        self.indicators.hh_ll(df, period)
                        
                    else:
                        
                        logger.error(f"HH LL takes 1 Input Value, But {len(values)} were given...")  
                
                if selected_indicator == 'HL OSCILLATOR':
                    
                    # Ensure you have at least 3 values
                    if len(values) == 1:
                        # Convert the first value to integers (or float, as needed)
                        period = int(values[0])
                        
                        self.indicators.calculate_hl_oscillator(df, period)
                        
                    else:
                        
                        logger.error(f"HL OSCILLATOR takes 1 Input Value, But {len(values)} were given...")    
            
            return df
            
        else:
            logger.error('error in indicators func')