import traceback
from typing import Optional
import aiohttp
import pytz
import requests
import pandas as pd
import asyncio

# from lib.logger import logger

class Fetcher:
    
    def __init__(self, parent):
        
        self.parent = parent
        self.logger = self.parent.logger
        self.max_candles=  self.parent.max_candles
    

    # Fetch recent historical candlestick data from Binance
    async def fetch_initial_candles(self, symbol: str, interval: str) -> Optional[pd.DataFrame]:
        """
        Asynchronously fetches initial historical candlestick data using requests
        in a separate thread to avoid blocking the event loop.
        """
        # Access the client directly from the parent when needed
        # client = self.parent.client # Not needed with requests

        # if not client:
        #     self.logger.error("Binance client not initialized in Fetcher. Cannot fetch initial candles.")
        #     return None

        try:
            self.logger.info(f"Fetching initial {self.max_candles} candles for {symbol}@{interval} using requests...")

            # Define the synchronous fetching logic
            def sync_fetch():
                base_url = 'https://fapi.binance.com' # Futures API endpoint
                endpoint = f'/fapi/v1/klines?symbol={symbol}&interval={interval}&limit={self.max_candles}'
                url = base_url + endpoint
                response = requests.get(url)
                response.raise_for_status()  # Check for HTTP errors
                data = response.json()

                # Process the fetched data
                candles = []

                # The structure from the API is [timestamp, open, high, low, close, volume, ...]
                for row in data:
                    timestamp, open_price, high_price, low_price, close_price, volume = row[:6]
                    candles.append([symbol, interval, timestamp, open_price, high_price, low_price, close_price, volume])
                
                # Convert to DataFrame
                df = pd.DataFrame(candles, columns=['symbol', 'interval', 'timestamp', 'open', 'high', 'low', 'close', 'volume'])
                
                # The last candle from historical data is usually the current, incomplete one.
                # We typically remove it to avoid using incomplete data for indicator calculations.
                if not df.empty:
                    df = df.iloc[:-1]  # Keep all rows except the last one
                
                # Convert types
                df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
                # Apply timezone conversion if needed, but be cautious with timezones in trading logic
                df['timestamp'] = df['timestamp'].dt.tz_localize('UTC').dt.tz_convert('America/Los_Angeles').dt.tz_localize(None)

                # Convert prices and volume to numeric types
                df[['open', 'high', 'low', 'close', 'volume']] = df[['open', 'high', 'low', 'close', 'volume']].apply(pd.to_numeric)

                return df

            # Run the synchronous fetching logic in a separate thread
            df = await asyncio.to_thread(sync_fetch)

            if df is None or df.empty:
                self.logger.warning(f"No initial candles received or processed for {symbol}@{interval}.")
                return pd.DataFrame() # Return empty DataFrame

            # # Set timestamp as index after processing
            # df.set_index('timestamp', inplace=True)

            # Ensure the DataFrame has the expected number of rows after removing the last candle
            # and potentially being limited by max_candles
            self.logger.info(f"Successfully fetched and processed {len(df)} initial candles for {symbol}@{interval}.")

            return df
        
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error fetching initial candles for {symbol}@{interval} using requests: {e}\n{traceback.format_exc()}")
            return None # Return None on failure
        except Exception as e:
            self.logger.error(f"An unexpected error occurred during initial candle fetching for {symbol}@{interval}: {e}\n{traceback.format_exc()}")
            return None # Return None on failure


    async def fetch_candlestick_data(self, candle_data: dict, df: pd.DataFrame):
        """
        Asynchronously processes a single closed candle from the WebSocket
        and appends it to the DataFrame, maintaining max_candles limit.
        """
        try:
            
            symbol = candle_data['s']
            interval = candle_data['i']
            timestamp = candle_data['t']
            open_price = candle_data['o']
            high_price = candle_data['h']
            low_price = candle_data['l']
            close_price = candle_data['c']
            volume = candle_data['v']
            
            new_df = pd.DataFrame([[symbol, interval, timestamp, open_price, high_price, low_price, close_price, volume]], 
                                    columns=['symbol', 'interval', 'timestamp', 'open', 'high', 'low', 'close', 'volume'])
            
            # Convert the timestamp to the local timezone
            new_df['timestamp'] = pd.to_datetime(new_df['timestamp'], unit='ms')
            new_df['timestamp'] = new_df['timestamp'].dt.tz_localize('UTC')
            
            local_tz = pytz.timezone('America/Los_Angeles')
            new_df['timestamp'] = new_df['timestamp'].dt.tz_convert(local_tz)
            new_df['timestamp'] = new_df['timestamp'].dt.tz_localize(None)
            
            # Convert prices and volume to numeric types
            new_df[['open', 'high', 'low', 'close', 'volume']] = new_df[['open', 'high', 'low', 'close', 'volume']].apply(pd.to_numeric)
            
            # Append the new row to the existing DataFrame in place
            df.loc[len(df)+1] = new_df.iloc[0]  # Append new row at the end
            
            # # Check if the main DataFrame is empty
            # if df.empty:
            #     df = new_df
            # else:
            #     # Append the new data to the existing DataFrame
            #     df = pd.concat([df, new_df], ignore_index=True)
            
            # Find duplicate timestamps
            duplicate_timestamps = df[df.duplicated(subset=['timestamp'], keep=False)]['timestamp'].unique()
            
            # Loop through the duplicate timestamps
            for ts in duplicate_timestamps:
                # Get indices of the first and last occurrence of the duplicate timestamp
                indices = df.index[df['timestamp'] == ts].tolist()
                
                if len(indices) > 1:
                    # Drop rows between the first and last occurrence of the duplicate timestamp
                    df.drop(df.index[indices[0]:indices[-1]], inplace=True)
            
            df.drop_duplicates(subset=['timestamp'], keep='last', inplace=True)
            
            df.reset_index(drop=True, inplace=True)
            
            # Keep only the last 500 candles
            if len(df) > self.parent.max_candles:
                df.drop(df.index[:-self.parent.max_candles], inplace=True)  # Drop excess rows in place
            
            # self.tick_update.emit(df, symbol, 2)
            
            return df
        except Exception as e:
            self.logger.error(f"Error processing candlestick data: {e}\n{traceback.format_exc()}")
            # Do not raise, just log the error
