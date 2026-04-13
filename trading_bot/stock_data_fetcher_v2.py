"""
Improved Stock Data Fetcher
Uses yfinance with proper SSL handling
"""

import yfinance as yf
import pandas as pd
import logging
from datetime import datetime, timedelta
import ssl
import urllib3

logger = logging.getLogger(__name__)

# Disable SSL verification globally
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
ssl._create_default_https_context = ssl._create_unverified_context

# Patch yfinance session
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

def create_session():
    """Create a session with retry logic and SSL disabled"""
    session = requests.Session()
    session.verify = False
    
    retry = Retry(
        total=3,
        backoff_factor=0.3,
        status_forcelist=[500, 502, 503, 504]
    )
    
    adapter = HTTPAdapter(max_retries=retry)
    session.mount('http://', adapter)
    session.mount('https://', adapter)
    
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    })
    
    return session

# Monkey patch yfinance to use our session
yf.utils.get_json = lambda url, proxy=None, session=create_session(): session.get(url, verify=False).json()

class StockDataFetcherV2:
    """Stock data fetcher using yfinance with SSL disabled"""
    
    def __init__(self):
        self.cache = {}
    
    def get_stock_info(self, symbol: str):
        """Get stock information"""
        try:
            ticker = yf.Ticker(symbol)
            
            # Override session
            if hasattr(ticker, '_data'):
                ticker._data = None
            
            info = ticker.info
            
            return {
                'symbol': symbol,
                'name': info.get('longName', info.get('shortName', symbol)),
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A'),
                'current_price': info.get('currentPrice', info.get('regularMarketPrice', 0)),
                'market_cap': info.get('marketCap', 0),
                'pe_ratio': info.get('trailingPE'),
                'pb_ratio': info.get('priceToBook'),
                'dividend_yield': info.get('dividendYield', 0),
                'beta': info.get('beta'),
                '52w_high': info.get('fiftyTwoWeekHigh', 0),
                '52w_low': info.get('fiftyTwoWeekLow', 0),
                'avg_volume': info.get('averageVolume', 0),
                'description': info.get('longBusinessSummary', 'N/A')
            }
            
        except Exception as e:
            logger.error(f"Error fetching stock info for {symbol}: {e}")
            
            # Fallback: try to get basic data from history
            try:
                ticker = yf.Ticker(symbol)
                hist = ticker.history(period="1d")
                
                if not hist.empty:
                    return {
                        'symbol': symbol,
                        'name': symbol,
                        'sector': 'N/A',
                        'industry': 'N/A',
                        'current_price': hist['Close'].iloc[-1],
                        'market_cap': 0,
                        'pe_ratio': None,
                        'pb_ratio': None,
                        'dividend_yield': 0,
                        'beta': None,
                        '52w_high': 0,
                        '52w_low': 0,
                        'avg_volume': hist['Volume'].iloc[-1],
                        'description': 'N/A'
                    }
            except:
                pass
            
            return {'symbol': symbol, 'error': str(e)}
    
    def get_historical_data(self, symbol: str, period: str = "1y"):
        """Get historical price data"""
        try:
            ticker = yf.Ticker(symbol)
            
            # Map period strings
            if period.endswith('d'):
                days = int(period[:-1])
                if days <= 7:
                    yf_period = "5d"
                elif days <= 30:
                    yf_period = "1mo"
                elif days <= 90:
                    yf_period = "3mo"
                elif days <= 180:
                    yf_period = "6mo"
                elif days <= 365:
                    yf_period = "1y"
                else:
                    yf_period = "2y"
            else:
                yf_period = period
            
            hist = ticker.history(period=yf_period)
            
            if hist.empty:
                logger.warning(f"No historical data for {symbol}")
                return pd.DataFrame()
            
            return hist
            
        except Exception as e:
            logger.error(f"Error fetching historical data for {symbol}: {e}")
            return pd.DataFrame()

# Global instance
stock_fetcher_v2 = StockDataFetcherV2()
