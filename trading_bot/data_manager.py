"""
Data Manager Module
Handles fetching and managing stock market data
"""

import asyncio
import logging
import pandas as pd
import yfinance as yf
import ssl
import certifi
import os
import urllib3
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

from config.settings import settings

logger = logging.getLogger(__name__)

# Disable SSL warnings and verification for environments with path issues
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
os.environ['PYTHONHTTPSVERIFY'] = '0'
os.environ['CURL_CA_BUNDLE'] = ''
ssl._create_default_https_context = ssl._create_unverified_context

@dataclass
class StockData:
    symbol: str
    price: float
    volume: int
    timestamp: datetime
    open_price: float
    high_price: float
    low_price: float
    close_price: float

class DataManager:
    def __init__(self):
        self.cache: Dict[str, pd.DataFrame] = {}
        self.watchlist: List[str] = []
        self.last_update: Dict[str, datetime] = {}

    async def get_stock_data(self, symbol: str, period: str = "1d") -> Optional[pd.DataFrame]:
        """Fetch stock data for a given symbol"""
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period=period)
            
            if data.empty:
                logger.warning(f"No data found for symbol {symbol}")
                return None
            
            # Cache the data
            self.cache[symbol] = data
            self.last_update[symbol] = datetime.now()
            
            logger.info(f"Fetched data for {symbol}: {len(data)} records")
            return data
            
        except Exception as e:
            logger.error(f"Error fetching data for {symbol}: {e}")
            return None

    async def get_real_time_price(self, symbol: str) -> Optional[StockData]:
        """Get real-time price data for a symbol"""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            # Get the most recent day's data
            data = ticker.history(period="1d")
            if data.empty:
                return None
            
            latest = data.iloc[-1]
            
            stock_data = StockData(
                symbol=symbol,
                price=info.get('currentPrice', latest['Close']),
                volume=int(latest['Volume']),
                timestamp=datetime.now(),
                open_price=latest['Open'],
                high_price=latest['High'],
                low_price=latest['Low'],
                close_price=latest['Close']
            )
            
            return stock_data
            
        except Exception as e:
            logger.error(f"Error getting real-time price for {symbol}: {e}")
            return None

    async def get_multiple_prices(self, symbols: List[str]) -> Dict[str, StockData]:
        """Get real-time prices for multiple symbols"""
        tasks = [self.get_real_time_price(symbol) for symbol in symbols]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        prices = {}
        for symbol, result in zip(symbols, results):
            if isinstance(result, StockData):
                prices[symbol] = result
            else:
                logger.error(f"Failed to get price for {symbol}: {result}")
        
        return prices

    async def get_historical_data(self, symbol: str, start_date: str, end_date: str) -> Optional[pd.DataFrame]:
        """Get historical data for a symbol within date range"""
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(start=start_date, end=end_date)
            
            if data.empty:
                logger.warning(f"No historical data found for {symbol} from {start_date} to {end_date}")
                return None
            
            return data
            
        except Exception as e:
            logger.error(f"Error fetching historical data for {symbol}: {e}")
            return None

    def add_to_watchlist(self, symbol: str):
        """Add a symbol to the watchlist"""
        if symbol not in self.watchlist:
            self.watchlist.append(symbol)
            logger.info(f"Added {symbol} to watchlist")

    def remove_from_watchlist(self, symbol: str):
        """Remove a symbol from the watchlist"""
        if symbol in self.watchlist:
            self.watchlist.remove(symbol)
            logger.info(f"Removed {symbol} from watchlist")

    async def update_watchlist_data(self):
        """Update data for all symbols in watchlist"""
        if not self.watchlist:
            return
        
        logger.info(f"Updating data for {len(self.watchlist)} symbols in watchlist")
        await self.get_multiple_prices(self.watchlist)

    def calculate_technical_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """Calculate basic technical indicators"""
        df = data.copy()
        
        # Simple Moving Averages
        df['SMA_20'] = df['Close'].rolling(window=settings.SMA_SHORT_PERIOD).mean()
        df['SMA_50'] = df['Close'].rolling(window=settings.SMA_LONG_PERIOD).mean()
        
        # RSI
        delta = df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=settings.RSI_PERIOD).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=settings.RSI_PERIOD).mean()
        rs = gain / loss
        df['RSI'] = 100 - (100 / (1 + rs))
        
        # Bollinger Bands
        df['BB_Middle'] = df['Close'].rolling(window=20).mean()
        bb_std = df['Close'].rolling(window=20).std()
        df['BB_Upper'] = df['BB_Middle'] + (bb_std * 2)
        df['BB_Lower'] = df['BB_Middle'] - (bb_std * 2)
        
        # Volume Moving Average
        df['Volume_SMA'] = df['Volume'].rolling(window=20).mean()
        
        return df

    async def initialize(self):
        """Initialize the data manager"""
        logger.info("Initializing Data Manager...")
        
        # Add some default stocks to watchlist
        default_stocks = ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA']
        for symbol in default_stocks:
            self.add_to_watchlist(symbol)
        
        # Fetch initial data
        await self.update_watchlist_data()
        logger.info("Data Manager initialized successfully")
