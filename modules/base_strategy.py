import pandas as pd
import numpy as np
from lib.logger import logger

class BaseStrategy:
    
    def __init__(self, symbol='ADAUSDT', timeframe='1d', start_date='2000-01-01', end_date='2100-12-31'):
        self.symbol = symbol
        self.timeframe = timeframe
        self.start_date = start_date
        self.end_date = end_date
        
        self.rr = 1
        
        # Indicators as a dictionary, specifying the indicator type and parameters
        self.indicators = [
            ('ATR', '1m', (100, 8))
        ]
        
    def def_init(self, temp_df, capital, cash, risk_percent):
        
        self.initial_capital = capital
        self.capital = capital
        self.cash = cash
        self.risk_percent = risk_percent
        
        # self.rr = 3
        
        self.close = temp_df['close'].values
        
        temp_df['timestamp'] = temp_df['timestamp'].astype(np.int64) // 10**9  # Unix timestamp in seconds
        self.timestamp = temp_df['timestamp'].values
        
        self.signal = np.zeros(len(self.close))
        
        self.df = temp_df
        
    def entry_condition(self):
        """Override this method in specific strategy class to define exit conditions."""
        raise NotImplementedError
    
    def optimized_run(self):
        
        if self.entry_condition(): # Replace the ENTRY CONDITION
            
            if self.close[-1] > self.stop_loss[-1]:
                self.signal[-1] = 1
                logger.info('Long signal generated')
            
            elif self.close[-1] < self.stop_loss[-1]:
                self.signal[-1] = -1
                logger.info('Short signal generated')
    
    def run(self):
        
        temp_df = self.df
        
        self.optimized_run()
        
        temp_df['timestamp'] = pd.to_datetime(temp_df['timestamp'], unit='s')
        temp_df['Signal'] = self.signal
        
        return temp_df, self.rr