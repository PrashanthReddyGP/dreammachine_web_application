# LIBRARIES

import pandas as pd
import numpy as np

import ta
import pandas_ta as pta
from numba import njit
import ta.trend

# INDICATORS

class Indicators:

    # HULL MOVING AVERAGE (HMA)
    def calculate_hma(self, df, length):
        wma1 = df['close'].rolling(window=int(length / 2)).mean()  # WMA of half the period
        wma2 = df['close'].rolling(window=length).mean()           # WMA of the full period
        df[f'HMA_{length}'] = (2 * wma1 - wma2).rolling(window=int(np.sqrt(length))).mean()  # WMA of the difference

    # Exponential Moving Average (EMA)
    def calculate_ema(self, df, timeframe, length):
        df[f'{timeframe}_EMA_{length}'] = ta.trend.ema_indicator(df['close'], length)

    # Simple Moving Average (SMA)
    def calculate_sma(self, df, timeframe, length = 200):
        sma_values = ta.trend.sma_indicator(df['close'], length)
        df[f'sma_{length}'] = sma_values

    # Weighted Moving Average (WMA)
    def calculate_wma(self, df, length):
        df[f'WMA_{length}'] = ta.trend.wma_indicator(df['close'], length)

    # # Adaptive Moving Average (AMA)
    # def calculate_ama(self, df, length):
    #     df[f'AMA_{length}'] = ta.trend.wma_indicator(df['close'], length)
    #     return df

    # RSI
    def calculate_rsi(self, df, length):    
        df[f'RSI_{length}'] = ta.momentum.RSIIndicator(close=df['close'], window=length).rsi()

    # MACD
    def calculate_macd(self, df, short_window, long_window, signal_window):
        
        # Calculate the short-term EMA (12-period by default)
        emaS = df['close'].ewm(span=short_window, adjust=False).mean()
        
        # Calculate the long-term EMA (26-period by default)
        emaL = df['close'].ewm(span=long_window, adjust=False).mean()
        
        # MACD Line: (12-period EMA - 26-period EMA)
        df[f'MACD_LINE_{short_window}_{long_window}_{signal_window}'] = emaS - emaL
        
        # Signal Line: 9-period EMA of the MACD Line
        df[f'SIGNAL_LINE_{short_window}_{long_window}_{signal_window}'] = df[f'MACD_LINE_{short_window}_{long_window}_{signal_window}'].ewm(span=signal_window, adjust=False).mean()
        
        # MACD Histogram: MACD Line - Signal Line
        df[f'MACD_HISTOGRAM_{short_window}_{long_window}_{signal_window}'] = df[f'MACD_LINE_{short_window}_{long_window}_{signal_window}'] - df[f'SIGNAL_LINE_{short_window}_{long_window}_{signal_window}']

    #STOCASTIC
    def calculate_stocastic(df):
        
        stochastic  = pta.stoch(df['high'], df['low'], df['close'], k=14, d=3)
        
        # Rename the columns
        stochastic.columns = ['Stochastic_%K', 'Stochastic_%D']

        df = pd.concat([df, stochastic], axis=1)


    # EMA DISTANCE
    @njit
    def calculate_distances(self, close, ema, sma, wma, hma):
        n = len(close)
        distances = np.zeros((n, 4))  # Store distances for EMA, SMA, WMA, HMA

        for i in range(n):
            distances[i, 0] = max(0, close[i] - ema[i]) if close[i] > ema[i] else max(0, ema[i] - close[i])
            distances[i, 1] = max(0, close[i] - sma[i]) if close[i] > sma[i] else max(0, sma[i] - close[i])
            distances[i, 2] = max(0, close[i] - wma[i]) if close[i] > wma[i] else max(0, wma[i] - close[i])
            distances[i, 3] = max(0, close[i] - hma[i]) if close[i] > hma[i] else max(0, hma[i] - close[i])

        return distances


    # Main distance function
    def ema_distance(self, df, ema_lengths):
        close_array = df['close'].to_numpy()
        
        # Prepare indicator arrays
        distances = np.zeros((len(close_array), len(ema_lengths) * 4))  # 4 indicators

        for idx, length in enumerate(ema_lengths):
            ema = df[f'EMA_{length}'].to_numpy()
            sma = df[f'SMA_{length}'].to_numpy()
            wma = df[f'WMA_{length}'].to_numpy()
            hma = df[f'HMA_{length}'].to_numpy()

            # Calculate distances
            dists = self.calculate_distances(close_array, ema, sma, wma, hma)

            # Store results
            distances[:, idx * 4] = dists[:, 0]  # EMA Distance
            distances[:, idx * 4 + 1] = dists[:, 1]  # SMA Distance
            distances[:, idx * 4 + 2] = dists[:, 2]  # WMA Distance
            distances[:, idx * 4 + 3] = dists[:, 3]  # HMA Distance

        # Add distance results to DataFrame
        for i, length in enumerate(ema_lengths):
            df[f'EMA_{length}_Distance'] = distances[:, i * 4]
            df[f'SMA_{length}_Distance'] = distances[:, i * 4 + 1]
            df[f'WMA_{length}_Distance'] = distances[:, i * 4 + 2]
            df[f'HMA_{length}_Distance'] = distances[:, i * 4 + 3]

        return df


    # ADX
    def calculate_adx(df):
        
        # Calculate the ADX with the default period of 14
        adx = pta.adx(df['high'], df['low'], df['close'], length=14)

        adx.columns = ['ADX', '+DM', '-DM']

        # Add the ADX components to the original DataFrame
        df = pd.concat([df, adx], axis=1)
        
        return df

    # CCI
    def calculate_cci(df):
        
        # Calculate the CCI with the default period of 20
        cci = pta.cci(df['high'], df['low'], df['close'], length=20)

        # Add the CCI column to the original DataFrame
        df['CCI'] = cci
        
        return df

    # VWAP
    def calculate_VWAP(df):
        
        # Calculate typical price (which is (High + Low + Close) / 3)
        df['typical_price'] = (df['high'] + df['low'] + df['close']) / 3

        # Calculate cumulative price * volume and cumulative volume
        df['cum_price_vol'] = (df['typical_price'] * df['volume']).cumsum()
        df['cum_vol'] = df['volume'].cumsum()

        # Calculate VWAP
        df['VWAP'] = df['cum_price_vol'] / df['cum_vol']
        
        return df

    # BOLLINGER BANDS
    def calculate_bollinger_bands(df, slength, deviation):

        # Calculate the Simple Moving Average (SMA)
        df['SMA20'] = df['close'].rolling(window=slength).mean()
        
        # Calculate the rolling standard deviation
        df['STD'] = df['close'].rolling(window=slength).std()
        
        # Calculate Upper and Lower Bands
        df['Upper Band'] = df['SMA20'] + (deviation * df['STD'])
        df['Lower Band'] = df['SMA20'] - (deviation * df['STD'])
        
        
        return df

    # MOMENTUM
    def calculate_momentum(df, lookback):

        momentum = df['close'] / df['close'].shift(lookback) * 100
        
        df['Momentum'] = momentum
        
        return df

    # OBV
    def calculate_obv(df):

        obv = [0]  # OBV starts at 0
        
        # Loop through the dataframe and calculate OBV
        for i in range(1, len(df)):
            
            if df['close'][i] > df['close'][i-1]:
                obv.append(obv[-1] + df['volume'][i])
            elif df['close'][i] < df['close'][i-1]:
                obv.append(obv[-1] - df['volume'][i])
            else:
                obv.append(obv[-1])
        
        df['OBV'] = pd.Series(obv, index=df.index)
        
        return df

    # ROC
    def calculate_roc(df, lookback):
        
        df['ROC'] = ((df['close'] - df['close'].shift(lookback)) / df['close'].shift(lookback)) * 100

        return df

    # ICHIMOKU
    def calculate_ichimoku(df):

        # Tenkan-sen (Conversion Line)
        df['Tenkan-sen'] = (df['high'].rolling(window=9).max() + df['low'].rolling(window=9).min()) / 2
        
        # Kijun-sen (Base Line)
        df['Kijun-sen'] = (df['high'].rolling(window=26).max() + df['low'].rolling(window=26).min()) / 2
        
        # Senkou Span A (Leading Span A)
        df['Senkou Span A'] = ((df['Tenkan-sen'] + df['Kijun-sen']) / 2).shift(26)
        
        # Senkou Span B (Leading Span B)
        df['Senkou Span B'] = ((df['high'].rolling(window=52).max() + df['low'].rolling(window=52).min()) / 2).shift(26)
        
        # Chikou Span (Lagging Span)
        df['Chikou Span'] = df['close'].shift(-26)
        
        return df

    # PSAR
    def calculate_psar(df, af_initial=0.02, af_step=0.02, af_max=0.20):
        """
        Calculate the Parabolic SAR for a given DataFrame of OHLC data.
        
        Parameters:
        df (pd.DataFrame): DataFrame containing 'high', 'low', and 'close' prices.
        af_initial (float): The initial acceleration factor (default is 0.02).
        af_step (float): The step by which AF increases (default is 0.02).
        af_max (float): The maximum acceleration factor (default is 0.20).
        
        Returns:
        pd.DataFrame: DataFrame with the PSAR values.
        """
        # Initialize variables
        psar = df['low'][0]  # Starting PSAR value
        af = af_initial  # Initial acceleration factor
        high_point = df['high'][0]  # Highest point in uptrend
        low_point = df['low'][0]  # Lowest point in downtrend
        long_position = True  # Start assuming a long position
        
        psar_values = [psar]  # Initialize the PSAR values with the first value
        
        # Loop through the DataFrame and calculate PSAR for each row
        for i in range(1, len(df)):
            previous_psar = psar
            if long_position:
                # Uptrend case
                psar = previous_psar + af * (high_point - previous_psar)
                psar = min(psar, df['low'][i-1], df['low'][i])
                if df['high'][i] > high_point:
                    high_point = df['high'][i]
                    af = min(af + af_step, af_max)
                if df['low'][i] < psar:
                    long_position = False
                    psar = high_point
                    low_point = df['low'][i]
                    af = af_initial
            else:
                # Downtrend case
                psar = previous_psar + af * (low_point - previous_psar)
                psar = max(psar, df['high'][i-1], df['high'][i])
                if df['low'][i] < low_point:
                    low_point = df['low'][i]
                    af = min(af + af_step, af_max)
                if df['high'][i] > psar:
                    long_position = True
                    psar = low_point
                    high_point = df['high'][i]
                    af = af_initial
            
            psar_values.append(psar)
        
        # Append the PSAR values to the dataframe
        df['PSAR'] = pd.Series(psar_values, index=df.index)
        
        return df

    # SUPERTREND

    # ATR for Supertrend
    def atr(data, period):
        data['H-L'] = data['high'] - data['low']
        data['H-C'] = abs(data['high'] - data['close'].shift(1))
        data['L-C'] = abs(data['low'] - data['close'].shift(1))
        data['TR_ST'] = data[['H-L', 'H-C', 'L-C']].max(axis=1)
        data['ATR_ST'] = data['TR_ST'].rolling(window=period).mean()
        return data

    # Function to calculate SuperTrend
    def supertrend(data, period, multiplier):
        
        data = atr(data, period)
        
        # Compute the basic upper and lower bands
        data['ST Upper Band'] = ((data['high'] + data['low']) / 2) + (multiplier * data['ATR_ST'])
        data['ST Lower Band'] = ((data['high'] + data['low']) / 2) - (multiplier * data['ATR_ST'])
        
        # Initialize SuperTrend column with True/False
        data['SuperTrend'] = True
        
        # SuperTrend logic
        for current in range(1, len(data.index)):
            previous = current - 1
            
            # Bullish Trend
            if data.loc[current, 'close'] > data.loc[previous, 'ST Upper Band']:
                data.loc[current, 'SuperTrend'] = True
            # Bearish Trend
            elif data.loc[current, 'close'] < data.loc[previous, 'ST Lower Band']:
                data.loc[current, 'SuperTrend'] = False
            else:
                # Continue previous trend
                data.loc[current, 'SuperTrend'] = data.loc[previous, 'SuperTrend']
                
                # Adjust the upper/lower band during the trend
                if data.loc[current, 'SuperTrend'] and data.loc[current, 'ST Lower Band'] < data.loc[previous, 'ST Lower Band']:
                    data.loc[current, 'ST Lower Band'] = data.loc[previous, 'ST Lower Band']
                if not data.loc[current, 'SuperTrend'] and data.loc[current, 'ST Upper Band'] > data.loc[previous, 'ST Upper Band']:
                    data.loc[current, 'ST Upper Band'] = data.loc[previous, 'ST Upper Band']
        
        return data

    # DONCHAIN CHANNELS
    def donchian_channels(data, window):
        # Upper channel (max over the window)
        data['DC Upper Band'] = data['high'].rolling(window=window).max()
        # Lower channel (min over the window)
        data['DC Lower Band'] = data['low'].rolling(window=window).min()
        # Middle channel (average of upper and lower)
        data['DC Middle Line'] = (data['DC Upper Band'] + data['DC Lower Band']) / 2
        return data

    # PIVOT POINTS

    # WILLIAMS %R

    # CHAIKIN MONEY FLOW

    # KELTNER CHANNELS

    # MONEY FLOW INDEX

    # HEIKIN-ASHI CANDLES
    def heikin_ashi(data):
        ha_data = data.copy()
        
        # Initialize Heikin Ashi columns
        ha_data['HA_Close'] = (data['open'] + data['high'] + data['low'] + data['close']) / 4
        ha_data['HA_Open'] = 0.0
        ha_data['HA_High'] = 0.0
        ha_data['HA_Low'] = 0.0
        
        # Set the first row's HA_Open as the original open price
        ha_data.loc[0, 'HA_Open'] = (data.loc[0, 'open'] + data.loc[0, 'close']) / 2
        
        # Calculate the Heikin Ashi values
        for i in range(1, len(data)):
            ha_data.loc[i, 'HA_Open'] = (ha_data.loc[i-1, 'HA_Open'] + ha_data.loc[i-1, 'HA_Close']) / 2
            ha_data.loc[i, 'HA_High'] = max(data.loc[i, 'high'], ha_data.loc[i, 'HA_Open'], ha_data.loc[i, 'HA_Close'])
            ha_data.loc[i, 'HA_Low'] = min(data.loc[i, 'low'], ha_data.loc[i, 'HA_Open'], ha_data.loc[i, 'HA_Close'])
        
        return ha_data

    # CANDLESTICK PATTERNS
    def identify_candlestick_patterns(data):
        # Initialize pattern columns
        data['Bullish_Engulfing'] = 0
        data['Bearish_Engulfing'] = 0
        data['Hammer'] = 0
        data['Shooting_Star'] = 0
        data['Doji'] = 0
        
        for i in range(1, len(data)):
            # Bullish Engulfing Pattern
            if data.loc[i, 'close'] > data.loc[i, 'open'] and \
                data.loc[i-1, 'close'] < data.loc[i-1, 'open'] and \
                data.loc[i, 'open'] < data.loc[i-1, 'close'] and \
                data.loc[i, 'close'] > data.loc[i-1, 'open']:
                data.loc[i, 'Bullish_Engulfing'] = 1
            
            # Bearish Engulfing Pattern
            if data.loc[i, 'close'] < data.loc[i, 'open'] and \
                data.loc[i-1, 'close'] > data.loc[i-1, 'open'] and \
                data.loc[i, 'open'] > data.loc[i-1, 'close'] and \
                data.loc[i, 'close'] < data.loc[i-1, 'open']:
                data.loc[i, 'Bearish_Engulfing'] = 1

            # Bullish Hammer
            if (data.loc[i, 'close'] > data.loc[i, 'open']) and \
                ((data.loc[i, 'open'] - data.loc[i, 'low']) > 2 * (data.loc[i, 'close'] - data.loc[i, 'open'])) and \
                ((data.loc[i, 'high'] - data.loc[i, 'close']) < (data.loc[i, 'close'] - data.loc[i, 'open'])):
                data.loc[i, 'Hammer'] = 1

            # Bearish Hammer
            elif (data.loc[i, 'close'] < data.loc[i, 'open']) and \
                ((data.loc[i, 'close'] - data.loc[i, 'low']) > 2 * (data.loc[i, 'open'] - data.loc[i, 'close'])) and \
                ((data.loc[i, 'high'] - data.loc[i, 'open']) < (data.loc[i, 'open'] - data.loc[i, 'close'])):
                data.loc[i, 'Hammer'] = 1

            # Shooting Star Pattern (Bullish)
            if (data.loc[i, 'close'] > data.loc[i, 'open']) and \
                ((data.loc[i, 'high'] > data.loc[i, 'close']) and \
                (data.loc[i, 'high'] - data.loc[i, 'close']) > 2 * (data.loc[i, 'close'] - data.loc[i, 'open']) and \
                (data.loc[i, 'open'] - data.loc[i, 'low']) < (data.loc[i, 'close'] - data.loc[i, 'low']) * 0.5):
                data.loc[i, 'Shooting_Star'] = 1

            # Shooting Star Pattern (Bearish)
            elif (data.loc[i, 'close'] < data.loc[i, 'open']) and \
                ((data.loc[i, 'high'] > data.loc[i, 'open']) and \
                (data.loc[i, 'high'] - data.loc[i, 'open']) > 2 * (data.loc[i, 'open'] - data.loc[i, 'close']) and \
                (data.loc[i, 'low'] - data.loc[i, 'close']) < (data.loc[i, 'low'] - data.loc[i, 'open']) * 0.5):
                data.loc[i, 'Shooting_Star'] = 1

            # Doji Pattern
            if abs(data.loc[i, 'close'] - data.loc[i, 'open']) <= 0.01 * (data.loc[i, 'high'] - data.loc[i, 'low']):
                data.loc[i, 'Doji'] = 1
        
        return data
    
    # ATR
    def calculate_atr(self, df, length, smoothing='sma'):
        
        df['tr'] = np.maximum(df['high'] - df['low'], np.maximum(abs(df['high'] - df['close'].shift(1)), abs(df['low'] - df['close'].shift(1))))
        
        if smoothing == 'rma':
            df['atr'] = df['tr'].ewm(span=length, adjust=False).mean()
        elif smoothing == 'sma':
            df['atr'] = df['tr'].rolling(window=length).mean()
        elif smoothing == 'ema':
            df['atr'] = df['tr'].ewm(span=length, adjust=False).mean()
    
    # CALCULATE STOP LOSS
    def calculate_stop_loss(self, df, length = 14, multiplier = 8):
        
        df[['open', 'high', 'low', 'close', 'volume']] = df[['open', 'high', 'low', 'close', 'volume']].apply(pd.to_numeric)
        
        self.calculate_atr(df, length)
        df['atr_multiplier'] = df['atr'] * multiplier
        df['stoploss_long'] = df['low'] - df['atr_multiplier']
        df['stoploss_short'] = df['high'] + df['atr_multiplier']
    
    # # EMA SLOPE
    # def calculate_ema_slope(self, df, length):
        
    #     df[f'EMA_Slope_{length}'] = df[f'EMA_{length}'].diff()
        
    #     return df
    
    def calculate_ema_slope(self, df, timeframe, length, smoothBars, hLineHeight):

        # Calculate the difference between current MA and MA from `smoothBars` ago
        df['maDF'] = df[f'{timeframe}_EMA_{length}'] - df[f'{timeframe}_EMA_{length}'].shift(smoothBars)

        # MA Slope Scaling
        def fmaDf(ma, maDF):
            maMax = maDF.rolling(window=500).max()
            maMin = maDF.rolling(window=500).min()
            ma_range = maMax - maMin
            maDf = 100 * maDF / ma_range
            return maDf

        # Calculate the normalized slope (scaled slope)
        df['maDf'] = fmaDf(df[f'{timeframe}_EMA_{length}'], df['maDF'])

        # Calculate acceleration of the MA slope
        df['maAcce'] = np.abs(df['maDf'] - df['maDf'].shift(1)) * smoothBars * 2

        # Normalize acceleration by the highest value over the last 200 periods
        df['maAccHt'] = df['maAcce'].rolling(window=200).max()
        df['maAcc'] = 50 * df['maAcce'] / df['maAccHt']
        
        # Determine the trend based on MA slope
        df['Trend'] = np.where((df['maDf'] < -hLineHeight), -1,  # Down Trend
                    np.where((df['maDf'] > hLineHeight), 1,    # Up Trend
                                0))                              # Sideways
                        
        # # Determine if the MA slope is in the "Neutral Zone" channel
        # df['inChannel'] = (df['maDf'] < hLineHeight) & (df['maDf'] > -hLineHeight) & \
        #                 ((df['maDf'].shift(1) >= hLineHeight) | (df['maDf'].shift(1) <= -hLineHeight))


    def day_of_the_week(self, df):
        df['day'] = df['timestamp'].dt.day_name()
        # If you want the integer representation of the day of the week (Monday=0, Sunday=6):
        df['day_num'] = df['timestamp'].dt.weekday
        
    def hh_ll(self, df, period):
        df['hh'] = df['high'].rolling(window=period).max()
        df['hl'] = df['low'].rolling(window=period).max()
        df['hc'] = df['close'].rolling(window=period).max()
        df['ho'] = df['open'].rolling(window=period).max()
        
        df['lh'] = df['high'].rolling(window=period).min()
        df['ll'] = df['low'].rolling(window=period).min()
        df['lc'] = df['close'].rolling(window=period).min()
        df['lo'] = df['open'].rolling(window=period).min()
        
    def calculate_hl_oscillator(self, df, period=14):
        
        # Calculate higher high and lower low
        df['higher_high'] = df['high'].rolling(window=period).max()
        df['lower_low'] = df['low'].rolling(window=period).min()
        
        # Shift higher_high and lower_low to compare with the previous period
        df['higher_high_prev'] = df['higher_high'].shift(1)
        df['lower_low_prev'] = df['lower_low'].shift(1)
        
        # Check if current candle forms a new HH or LL
        df['hl_oscillator'] = np.where(df['close'] > df['higher_high_prev'], 1, 
                                np.where(df['close'] < df['lower_low_prev'], -1, 0))
        
        # Drop intermediate columns (optional, if you want to keep them, remove this line)
        df.drop(columns=['higher_high', 'lower_low', 'higher_high_prev', 'lower_low_prev'], inplace=True)