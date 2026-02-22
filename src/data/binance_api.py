import ccxt
import pandas as pd
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class BinanceClient:
    def __init__(self, api_key=None, api_secret=None):
        """
        Wrapper für die CCXT Binance API.
        
        Args:
            api_key (str): Dein Binance API Key
            api_secret (str): Dein Binance Secret
        """
        self.client = ccxt.binance({
            'apiKey': api_key,
            'secret': api_secret,
            'enableRateLimit': True, # Respektiere API-Limits automatisch
            'options': {
                'defaultType': 'spot', # Wir traden Spot, nicht Futures
            }
        })
        
        # Mapping für Timeframes
        self.timeframes = {
            '1m': '1m', '5m': '5m', '15m': '15m', 
            '1h': '1h', '4h': '4h', '1d': '1d'
        }

    def fetch_candles(self, symbol, timeframe='15m', limit=100):
        """
        Holt historische OHLCV-Kerzen (Open, High, Low, Close, Volume).
        
        Args:
            symbol (str): Trading-Paar, z.B. 'BTC/USDT'
            timeframe (str): Kerzen-Dauer, z.B. '15m'
            limit (int): Anzahl der Kerzen (max 1000)
            
        Returns:
            pd.DataFrame: DataFrame mit Timestamp als Index
        """
        try:
            logger.info(f"Fetching {limit} candles for {symbol} ({timeframe})...")
            
            # ccxt holt Daten als Liste von Listen
            candles = self.client.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
            
            # Umwandlung in Pandas DataFrame
            df = pd.DataFrame(candles, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            
            # Zeitstempel konvertieren (ms -> datetime)
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df.set_index('timestamp', inplace=True)
            
            return df
            
        except Exception as e:
            logger.error(f"Error fetching candles for {symbol}: {e}")
            raise

    def get_current_price(self, symbol):
        """
        Holt den aktuellen Preis (Ticker).
        """
        try:
            ticker = self.client.fetch_ticker(symbol)
            return ticker['last']
        except Exception as e:
            logger.error(f"Error fetching price for {symbol}: {e}")
            return None
