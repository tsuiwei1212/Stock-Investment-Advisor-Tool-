"""
Dynamic Valuation Calculator
Calculates daily valuation zones based on multiple technical indicators
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)

class DynamicValuation:
    """Calculate dynamic valuation zones that change daily"""
    
    def __init__(self):
        self.lookback_period = 365  # 1 year for historical analysis
    
    def calculate_daily_zones(self, hist_data: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate dynamic valuation zones for each day
        
        Zones are calculated using:
        1. Bollinger Bands (20-day)
        2. Price percentiles (rolling 90-day)
        3. RSI-based zones
        4. Moving average envelopes
        
        Returns DataFrame with columns: cheap_zone, fair_zone_low, fair_zone_high, expensive_zone
        """
        if hist_data.empty or len(hist_data) < 90:
            return pd.DataFrame()
        
        df = hist_data.copy()
        
        # 1. Bollinger Bands (20-day, 2 std dev)
        df['SMA_20'] = df['Close'].rolling(window=20).mean()
        df['BB_std'] = df['Close'].rolling(window=20).std()
        df['BB_upper'] = df['SMA_20'] + (df['BB_std'] * 2)
        df['BB_lower'] = df['SMA_20'] - (df['BB_std'] * 2)
        
        # 2. Rolling percentiles (90-day window)
        df['percentile_25'] = df['Close'].rolling(window=90).quantile(0.25)
        df['percentile_50'] = df['Close'].rolling(window=90).quantile(0.50)
        df['percentile_75'] = df['Close'].rolling(window=90).quantile(0.75)
        
        # 3. RSI-based zones (14-day RSI)
        df['RSI'] = self._calculate_rsi(df['Close'], period=14)
        
        # 4. Moving Average Envelopes (50-day MA with ±10% bands)
        df['SMA_50'] = df['Close'].rolling(window=50).mean()
        df['MA_upper'] = df['SMA_50'] * 1.10
        df['MA_lower'] = df['SMA_50'] * 0.90
        
        # Combine indicators to create dynamic zones
        # Cheap Zone: Lower of BB_lower and percentile_25
        df['cheap_zone'] = df[['BB_lower', 'percentile_25', 'MA_lower']].min(axis=1)
        
        # Fair Zone Low: Average of median indicators
        df['fair_zone_low'] = df[['percentile_25', 'BB_lower']].mean(axis=1)
        
        # Fair Zone High: Average of upper-mid indicators
        df['fair_zone_high'] = df[['percentile_75', 'BB_upper']].mean(axis=1)
        
        # Expensive Zone: Higher of BB_upper and percentile_75
        df['expensive_zone'] = df[['BB_upper', 'percentile_75', 'MA_upper']].max(axis=1)
        
        # Add zone classification for current price
        df['zone_classification'] = df.apply(self._classify_price_zone, axis=1)
        
        return df
    
    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """Calculate Relative Strength Index"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def _classify_price_zone(self, row) -> str:
        """Classify which zone the current price falls into"""
        price = row['Close']
        
        if pd.isna(price) or pd.isna(row['cheap_zone']):
            return 'Unknown'
        
        if price <= row['cheap_zone']:
            return 'Very Cheap'
        elif price <= row['fair_zone_low']:
            return 'Cheap'
        elif price <= row['fair_zone_high']:
            return 'Fair Value'
        elif price <= row['expensive_zone']:
            return 'Expensive'
        else:
            return 'Very Expensive'
    
    def get_current_valuation(self, hist_data: pd.DataFrame) -> Dict:
        """Get current day's valuation zones and classification"""
        zones_df = self.calculate_daily_zones(hist_data)
        
        if zones_df.empty:
            return {}
        
        latest = zones_df.iloc[-1]
        
        return {
            'current_price': latest['Close'],
            'cheap_zone': latest['cheap_zone'],
            'fair_zone_low': latest['fair_zone_low'],
            'fair_zone_high': latest['fair_zone_high'],
            'expensive_zone': latest['expensive_zone'],
            'classification': latest['zone_classification'],
            'rsi': latest['RSI'],
            'sma_20': latest['SMA_20'],
            'sma_50': latest['SMA_50'],
            'bb_upper': latest['BB_upper'],
            'bb_lower': latest['BB_lower']
        }
    
    def get_zone_colors(self) -> Dict[str, str]:
        """Get color scheme for zones with distinct colors"""
        return {
            'very_cheap': 'rgba(0, 180, 0, 0.35)',     # Dark Green
            'cheap': 'rgba(144, 238, 144, 0.25)',      # Light Green
            'fair': 'rgba(255, 215, 0, 0.20)',         # Gold/Yellow
            'expensive': 'rgba(255, 140, 0, 0.25)',    # Dark Orange
            'very_expensive': 'rgba(220, 20, 60, 0.35)', # Crimson Red
            'price_line': 'rgb(0, 100, 255)'           # Blue
        }
    
    def calculate_valuation_score(self, hist_data: pd.DataFrame) -> float:
        """
        Calculate overall valuation score (0-100)
        0 = Extremely cheap, 100 = Extremely expensive
        """
        current_val = self.get_current_valuation(hist_data)
        
        if not current_val:
            return 50  # Neutral if no data
        
        price = current_val['current_price']
        cheap = current_val['cheap_zone']
        expensive = current_val['expensive_zone']
        
        # Calculate where price falls in the range
        if expensive == cheap:
            return 50
        
        score = ((price - cheap) / (expensive - cheap)) * 100
        
        # Clamp between 0 and 100
        return max(0, min(100, score))

# Global instance
dynamic_valuation = DynamicValuation()
