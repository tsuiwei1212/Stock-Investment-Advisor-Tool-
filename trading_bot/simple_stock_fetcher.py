"""
Simple Stock Data Fetcher
Pure requests-based implementation without yfinance
"""

import requests
import pandas as pd
import json
from datetime import datetime, timedelta
import logging
import urllib3

logger = logging.getLogger(__name__)

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class SimpleStockFetcher:
    """Fetch stock data using pure requests without yfinance"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.verify = False
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': '*/*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Referer': 'https://finance.yahoo.com/',
            'Origin': 'https://finance.yahoo.com'
        })
        
        # Get initial cookies
        try:
            self.session.get('https://finance.yahoo.com/', verify=False, timeout=10)
        except:
            pass
    
    def get_stock_info(self, symbol: str):
        """Get basic stock information"""
        try:
            # Try to get quote data
            url = f"https://query1.finance.yahoo.com/v7/finance/quote"
            params = {'symbols': symbol}
            
            response = self.session.get(url, params=params, verify=False, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                quote = data.get('quoteResponse', {}).get('result', [])
                
                if quote:
                    q = quote[0]
                    return {
                        'symbol': symbol,
                        'name': q.get('longName', q.get('shortName', symbol)),
                        'sector': q.get('sector', 'N/A'),
                        'industry': q.get('industry', 'N/A'),
                        'current_price': q.get('regularMarketPrice', 0),
                        'market_cap': q.get('marketCap', 0),
                        'pe_ratio': q.get('trailingPE'),
                        'pb_ratio': q.get('priceToBook'),
                        'dividend_yield': q.get('dividendYield', 0),
                        'beta': q.get('beta'),
                        '52w_high': q.get('fiftyTwoWeekHigh', 0),
                        '52w_low': q.get('fiftyTwoWeekLow', 0),
                        'avg_volume': q.get('averageVolume', 0),
                        'description': q.get('longBusinessSummary', 'N/A')
                    }
            
            # Fallback: try chart API for basic price
            return self._get_basic_info_from_chart(symbol)
            
        except Exception as e:
            logger.error(f"Error fetching stock info for {symbol}: {e}")
            return {'symbol': symbol, 'error': str(e)}
    
    def _get_basic_info_from_chart(self, symbol: str):
        """Fallback method to get basic info from chart API"""
        try:
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
            params = {
                'interval': '1d',
                'range': '1d'
            }
            
            response = self.session.get(url, params=params, verify=False, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                chart = data.get('chart', {}).get('result', [])
                
                if chart:
                    meta = chart[0].get('meta', {})
                    quotes = chart[0].get('indicators', {}).get('quote', [{}])[0]
                    
                    return {
                        'symbol': symbol,
                        'name': symbol,
                        'sector': 'N/A',
                        'industry': 'N/A',
                        'current_price': meta.get('regularMarketPrice', 0),
                        'market_cap': 0,
                        'pe_ratio': None,
                        'pb_ratio': None,
                        'dividend_yield': 0,
                        'beta': None,
                        '52w_high': 0,
                        '52w_low': 0,
                        'avg_volume': 0,
                        'description': 'N/A'
                    }
            
            return {'symbol': symbol, 'error': 'Unable to fetch data'}
            
        except Exception as e:
            logger.error(f"Error in fallback fetch for {symbol}: {e}")
            return {'symbol': symbol, 'error': str(e)}
    
    def get_historical_data(self, symbol: str, period: str = "1y"):
        """Get historical price data"""
        try:
            # Calculate timestamps
            end_time = int(datetime.now().timestamp())
            
            if period == "1d":
                start_time = end_time - (1 * 24 * 3600)
            elif period == "5d":
                start_time = end_time - (5 * 24 * 3600)
            elif period == "1mo":
                start_time = end_time - (30 * 24 * 3600)
            elif period == "3mo":
                start_time = end_time - (90 * 24 * 3600)
            elif period == "6mo":
                start_time = end_time - (180 * 24 * 3600)
            elif period == "1y":
                start_time = end_time - (365 * 24 * 3600)
            elif period == "2y":
                start_time = end_time - (730 * 24 * 3600)
            elif period.endswith('d'):
                days = int(period[:-1])
                start_time = end_time - (days * 24 * 3600)
            else:
                start_time = end_time - (365 * 24 * 3600)
            
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
            params = {
                'period1': start_time,
                'period2': end_time,
                'interval': '1d'
            }
            
            response = self.session.get(url, params=params, verify=False, timeout=10)
            
            if response.status_code != 200:
                logger.warning(f"Failed to fetch historical data for {symbol}: {response.status_code}")
                return pd.DataFrame()
            
            data = response.json()
            chart = data.get('chart', {}).get('result', [])
            
            if not chart:
                return pd.DataFrame()
            
            result = chart[0]
            timestamps = result.get('timestamp', [])
            quotes = result.get('indicators', {}).get('quote', [{}])[0]
            
            # Create DataFrame
            df = pd.DataFrame({
                'Open': quotes.get('open', []),
                'High': quotes.get('high', []),
                'Low': quotes.get('low', []),
                'Close': quotes.get('close', []),
                'Volume': quotes.get('volume', [])
            }, index=[datetime.fromtimestamp(ts) for ts in timestamps])
            
            # Remove rows with NaN values
            df = df.dropna()
            
            return df
            
        except Exception as e:
            logger.error(f"Error fetching historical data for {symbol}: {e}")
            return pd.DataFrame()

# Global instance
simple_fetcher = SimpleStockFetcher()
