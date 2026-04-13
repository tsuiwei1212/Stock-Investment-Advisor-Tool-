"""
Alternative Stock Data Fetcher
Uses requests directly to bypass yfinance SSL issues
"""

import requests
import pandas as pd
import json
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

# Disable SSL warnings
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class StockDataFetcher:
    """Alternative stock data fetcher using direct API calls"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.verify = False  # Disable SSL verification
        
        # Add headers to avoid 401 errors
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        
        # Get cookies from Yahoo Finance homepage first
        try:
            self.session.get('https://finance.yahoo.com', verify=False, timeout=5)
        except:
            pass
        
    def get_stock_info(self, symbol: str):
        """Get stock information using Yahoo Finance API directly"""
        try:
            # Use Yahoo Finance query API
            url = f"https://query2.finance.yahoo.com/v10/finance/quoteSummary/{symbol}"
            params = {
                'modules': 'price,summaryDetail,defaultKeyStatistics,financialData'
            }
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = self.session.get(url, params=params, headers=headers, verify=False)
            response.raise_for_status()
            
            data = response.json()
            result = data.get('quoteSummary', {}).get('result', [{}])[0]
            
            price_data = result.get('price', {})
            summary = result.get('summaryDetail', {})
            key_stats = result.get('defaultKeyStatistics', {})
            financial = result.get('financialData', {})
            
            # Extract values safely
            def safe_get(data, key, default=None):
                val = data.get(key, {})
                if isinstance(val, dict):
                    return val.get('raw', default)
                return val or default
            
            return {
                'symbol': symbol,
                'name': price_data.get('longName', symbol),
                'sector': safe_get(price_data, 'sector', 'N/A'),
                'industry': safe_get(price_data, 'industry', 'N/A'),
                'current_price': safe_get(price_data, 'regularMarketPrice', 0),
                'market_cap': safe_get(price_data, 'marketCap', 0),
                'pe_ratio': safe_get(summary, 'trailingPE'),
                'pb_ratio': safe_get(key_stats, 'priceToBook'),
                'dividend_yield': safe_get(summary, 'dividendYield', 0),
                'beta': safe_get(key_stats, 'beta'),
                '52w_high': safe_get(summary, 'fiftyTwoWeekHigh', 0),
                '52w_low': safe_get(summary, 'fiftyTwoWeekLow', 0),
                'avg_volume': safe_get(summary, 'averageVolume', 0),
                'description': price_data.get('longBusinessSummary', 'N/A')
            }
            
        except Exception as e:
            logger.error(f"Error fetching stock info for {symbol}: {e}")
            return {'symbol': symbol, 'error': str(e)}
    
    def get_historical_data(self, symbol: str, period: str = "1y"):
        """Get historical price data"""
        try:
            # Calculate date range
            end_date = datetime.now()
            
            if period == "1d":
                start_date = end_date - timedelta(days=1)
            elif period == "5d":
                start_date = end_date - timedelta(days=5)
            elif period == "1mo":
                start_date = end_date - timedelta(days=30)
            elif period == "3mo":
                start_date = end_date - timedelta(days=90)
            elif period == "6mo":
                start_date = end_date - timedelta(days=180)
            elif period == "1y":
                start_date = end_date - timedelta(days=365)
            elif period == "2y":
                start_date = end_date - timedelta(days=730)
            else:
                start_date = end_date - timedelta(days=365)
            
            # Convert to timestamps
            start_ts = int(start_date.timestamp())
            end_ts = int(end_date.timestamp())
            
            # Yahoo Finance chart API
            url = f"https://query2.finance.yahoo.com/v8/finance/chart/{symbol}"
            params = {
                'period1': start_ts,
                'period2': end_ts,
                'interval': '1d',
                'events': 'history'
            }
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = self.session.get(url, params=params, headers=headers, verify=False)
            response.raise_for_status()
            
            data = response.json()
            chart = data.get('chart', {}).get('result', [{}])[0]
            
            timestamps = chart.get('timestamp', [])
            quotes = chart.get('indicators', {}).get('quote', [{}])[0]
            
            # Create DataFrame
            df = pd.DataFrame({
                'Date': [datetime.fromtimestamp(ts) for ts in timestamps],
                'Open': quotes.get('open', []),
                'High': quotes.get('high', []),
                'Low': quotes.get('low', []),
                'Close': quotes.get('close', []),
                'Volume': quotes.get('volume', [])
            })
            
            df.set_index('Date', inplace=True)
            df.dropna(inplace=True)
            
            return df
            
        except Exception as e:
            logger.error(f"Error fetching historical data for {symbol}: {e}")
            return pd.DataFrame()

# Global instance
stock_fetcher = StockDataFetcher()
