"""
Enhanced Dynamic Valuation Calculator
Improved version with more indicators and reduced price correlation
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import logging

from trading_bot.simple_stock_fetcher import simple_fetcher
from trading_bot.fear_greed_index import FearGreedIndex

logger = logging.getLogger(__name__)

class EnhancedValuation:
    """
    Enhanced valuation calculator with:
    1. Fear & Greed Index integration
    2. Fundamental anchors (P/E, P/B)
    3. Historical price anchors (52-week high/low)
    4. Exponential smoothing for stability
    5. Multi-timeframe analysis
    """
    
    def __init__(self):
        self.smoothing_factor = 0.3  # 30% new data, 70% previous
        self.previous_zones = {}  # Cache for smoothing
        self.fg_index = FearGreedIndex()
    
    def calculate_enhanced_zones(self, symbol: str, hist_data: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate enhanced valuation zones with reduced price correlation
        """
        if hist_data.empty or len(hist_data) < 252:  # Need at least 1 year
            return pd.DataFrame()
        
        df = hist_data.copy()
        
        # ===== TECHNICAL INDICATORS (Price-based but smoothed) =====
        
        # 1. Long-term EMAs (slower to react)
        df['EMA_100'] = df['Close'].ewm(span=100, adjust=False).mean()
        df['EMA_200'] = df['Close'].ewm(span=200, adjust=False).mean()
        
        # 2. Bollinger Bands (20-day)
        df['SMA_20'] = df['Close'].rolling(window=20).mean()
        df['BB_std'] = df['Close'].rolling(window=20).std()
        df['BB_upper'] = df['SMA_20'] + (df['BB_std'] * 2)
        df['BB_lower'] = df['SMA_20'] - (df['BB_std'] * 2)
        
        # 3. Multi-timeframe percentiles (reduces daily volatility)
        df['percentile_25_90d'] = df['Close'].rolling(window=90).quantile(0.25)
        df['percentile_25_180d'] = df['Close'].rolling(window=180).quantile(0.25)
        df['percentile_75_90d'] = df['Close'].rolling(window=90).quantile(0.75)
        df['percentile_75_180d'] = df['Close'].rolling(window=180).quantile(0.75)
        
        # Blend short and medium term percentiles
        df['percentile_25_blended'] = (df['percentile_25_90d'] * 0.4 + 
                                        df['percentile_25_180d'] * 0.6)
        df['percentile_75_blended'] = (df['percentile_75_90d'] * 0.4 + 
                                        df['percentile_75_180d'] * 0.6)
        
        # 4. VWAP (Volume-weighted, more stable)
        if 'Volume' in df.columns:
            df['VWAP_30'] = (df['Close'] * df['Volume']).rolling(window=30).sum() / df['Volume'].rolling(window=30).sum()
        else:
            df['VWAP_30'] = df['Close'].rolling(window=30).mean()
        
        # ===== HISTORICAL ANCHORS (Very stable) =====
        
        # 5. 52-week high/low (updates slowly)
        df['year_high'] = df['Close'].rolling(window=252).max()
        df['year_low'] = df['Close'].rolling(window=252).min()
        
        # Create anchor zones from yearly extremes
        df['cheap_anchor'] = df['year_low'] * 1.15  # 15% above yearly low
        df['expensive_anchor'] = df['year_high'] * 0.85  # 15% below yearly high
        
        # ===== FUNDAMENTAL ANCHORS (Price-independent) =====
        
        # Get fundamental data (P/E, P/B) - these don't change daily
        fundamental_zones = self._calculate_fundamental_zones(symbol, df)
        if fundamental_zones:
            df['fundamental_cheap'] = fundamental_zones['cheap']
            df['fundamental_expensive'] = fundamental_zones['expensive']
        else:
            # Fallback if fundamentals not available
            df['fundamental_cheap'] = df['EMA_200'] * 0.90
            df['fundamental_expensive'] = df['EMA_200'] * 1.10
        
        # ===== COMBINE INDICATORS WITH WEIGHTS =====
        
        # Cheap Zone: Weighted average of cheap indicators
        cheap_components = []
        cheap_weights = []
        
        # Technical (40% total weight)
        cheap_components.append(df['BB_lower'])
        cheap_weights.append(0.15)
        
        cheap_components.append(df['percentile_25_blended'])
        cheap_weights.append(0.15)
        
        cheap_components.append(df['EMA_100'] * 0.92)  # 8% below 100-day EMA
        cheap_weights.append(0.10)
        
        # Historical anchor (30% weight) - very stable
        cheap_components.append(df['cheap_anchor'])
        cheap_weights.append(0.30)
        
        # Fundamental (20% weight) - price-independent
        cheap_components.append(df['fundamental_cheap'])
        cheap_weights.append(0.20)
        
        # VWAP-based (10% weight)
        cheap_components.append(df['VWAP_30'] * 0.95)
        cheap_weights.append(0.10)
        
        # Calculate weighted cheap zone
        df['cheap_zone_raw'] = sum(comp * weight for comp, weight in zip(cheap_components, cheap_weights))
        
        # Expensive Zone: Weighted average of expensive indicators
        expensive_components = []
        expensive_weights = []
        
        # Technical (40% total weight)
        expensive_components.append(df['BB_upper'])
        expensive_weights.append(0.15)
        
        expensive_components.append(df['percentile_75_blended'])
        expensive_weights.append(0.15)
        
        expensive_components.append(df['EMA_100'] * 1.08)  # 8% above 100-day EMA
        expensive_weights.append(0.10)
        
        # Historical anchor (30% weight) - very stable
        expensive_components.append(df['expensive_anchor'])
        expensive_weights.append(0.30)
        
        # Fundamental (20% weight) - price-independent
        expensive_components.append(df['fundamental_expensive'])
        expensive_weights.append(0.20)
        
        # VWAP-based (10% weight)
        expensive_components.append(df['VWAP_30'] * 1.05)
        expensive_weights.append(0.10)
        
        # Calculate weighted expensive zone
        df['expensive_zone_raw'] = sum(comp * weight for comp, weight in zip(expensive_components, expensive_weights))
        
        # Fair value zones (between cheap and expensive)
        df['fair_zone_low_raw'] = df['cheap_zone_raw'] * 1.05
        df['fair_zone_high_raw'] = df['expensive_zone_raw'] * 0.95
        
        # ===== APPLY FEAR & GREED INDEX ADJUSTMENT =====
        
        try:
            fg_data = self.fg_index.get_current_index()
            fear_greed_value = fg_data.get('value', 50)
            
            # Adjust zones based on market sentiment
            sentiment_multiplier = self._get_sentiment_multiplier(fear_greed_value)
            
            df['cheap_zone'] = df['cheap_zone_raw'] * sentiment_multiplier['cheap']
            df['fair_zone_low'] = df['fair_zone_low_raw'] * sentiment_multiplier['fair']
            df['fair_zone_high'] = df['fair_zone_high_raw'] * sentiment_multiplier['fair']
            df['expensive_zone'] = df['expensive_zone_raw'] * sentiment_multiplier['expensive']
            
        except Exception as e:
            logger.warning(f"Could not apply Fear & Greed adjustment: {e}")
            # Use raw zones without adjustment
            df['cheap_zone'] = df['cheap_zone_raw']
            df['fair_zone_low'] = df['fair_zone_low_raw']
            df['fair_zone_high'] = df['fair_zone_high_raw']
            df['expensive_zone'] = df['expensive_zone_raw']
        
        # ===== APPLY EXPONENTIAL SMOOTHING =====
        
        # Smooth zones to reduce daily volatility
        if symbol in self.previous_zones:
            prev = self.previous_zones[symbol]
            
            df['cheap_zone'] = self._smooth_series(df['cheap_zone'], prev.get('cheap_zone'))
            df['fair_zone_low'] = self._smooth_series(df['fair_zone_low'], prev.get('fair_zone_low'))
            df['fair_zone_high'] = self._smooth_series(df['fair_zone_high'], prev.get('fair_zone_high'))
            df['expensive_zone'] = self._smooth_series(df['expensive_zone'], prev.get('expensive_zone'))
        
        # Cache current zones for next calculation
        self.previous_zones[symbol] = {
            'cheap_zone': df['cheap_zone'].iloc[-1],
            'fair_zone_low': df['fair_zone_low'].iloc[-1],
            'fair_zone_high': df['fair_zone_high'].iloc[-1],
            'expensive_zone': df['expensive_zone'].iloc[-1]
        }
        
        # Add zone classification
        df['zone_classification'] = df.apply(self._classify_price_zone, axis=1)
        
        # Calculate RSI for additional context
        df['RSI'] = self._calculate_rsi(df['Close'], period=14)
        
        return df
    
    def _calculate_fundamental_zones(self, symbol: str, df: pd.DataFrame) -> Optional[Dict]:
        """
        Calculate zones based on fundamental metrics (P/E, P/B)
        These are price-independent and update quarterly
        """
        try:
            stock_info = simple_fetcher.get_stock_info(symbol)
            
            current_price = df['Close'].iloc[-1]
            pe_ratio = stock_info.get('pe_ratio')
            pb_ratio = stock_info.get('pb_ratio')
            
            if not pe_ratio or not pb_ratio:
                return None
            
            # Industry average P/E (simplified - could fetch real data)
            industry_avg_pe = 25
            industry_avg_pb = 3
            
            # Calculate fair value based on industry averages
            eps = current_price / pe_ratio if pe_ratio > 0 else 0
            book_value = current_price / pb_ratio if pb_ratio > 0 else 0
            
            # Fair value if trading at industry average multiples
            fair_value_pe = eps * industry_avg_pe if eps > 0 else current_price
            fair_value_pb = book_value * industry_avg_pb if book_value > 0 else current_price
            
            # Average the two methods
            fair_value = (fair_value_pe + fair_value_pb) / 2
            
            # Create zones around fair value
            return {
                'cheap': fair_value * 0.80,      # 20% below fair value
                'expensive': fair_value * 1.20   # 20% above fair value
            }
            
        except Exception as e:
            logger.warning(f"Could not calculate fundamental zones for {symbol}: {e}")
            return None
    
    def _get_sentiment_multiplier(self, fear_greed_value: float) -> Dict[str, float]:
        """
        Adjust zones based on Fear & Greed Index
        
        Extreme Fear (0-25): Lower zones (buying opportunity)
        Fear (25-45): Slightly lower zones
        Neutral (45-55): No adjustment
        Greed (55-75): Slightly higher zones
        Extreme Greed (75-100): Higher zones (caution)
        """
        if fear_greed_value < 25:  # Extreme Fear
            return {
                'cheap': 0.92,      # Lower cheap zone by 8%
                'fair': 0.96,       # Lower fair zone by 4%
                'expensive': 0.98   # Lower expensive zone by 2%
            }
        elif fear_greed_value < 45:  # Fear
            return {
                'cheap': 0.96,
                'fair': 0.98,
                'expensive': 0.99
            }
        elif fear_greed_value < 55:  # Neutral
            return {
                'cheap': 1.0,
                'fair': 1.0,
                'expensive': 1.0
            }
        elif fear_greed_value < 75:  # Greed
            return {
                'cheap': 1.02,
                'fair': 1.02,
                'expensive': 1.04
            }
        else:  # Extreme Greed
            return {
                'cheap': 1.05,      # Raise cheap zone by 5%
                'fair': 1.06,       # Raise fair zone by 6%
                'expensive': 1.08   # Raise expensive zone by 8%
            }
    
    def _smooth_series(self, new_series: pd.Series, previous_value: float) -> pd.Series:
        """
        Apply exponential smoothing to reduce volatility
        """
        if previous_value is None or pd.isna(previous_value):
            return new_series
        
        # Apply smoothing: new_value = alpha * new + (1-alpha) * old
        smoothed = new_series.copy()
        
        # Only smooth the last value (most recent)
        if len(smoothed) > 0 and not pd.isna(smoothed.iloc[-1]):
            smoothed.iloc[-1] = (self.smoothing_factor * smoothed.iloc[-1] + 
                                 (1 - self.smoothing_factor) * previous_value)
        
        return smoothed
    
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
        
        if pd.isna(price) or pd.isna(row.get('cheap_zone')):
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
    
    def get_current_valuation(self, hist_data: pd.DataFrame) -> Optional[Dict]:
        """Get current valuation metrics"""
        if hist_data.empty:
            return None
        
        last_row = hist_data.iloc[-1]
        
        return {
            'current_price': float(last_row['Close']),
            'cheap_zone': float(last_row.get('cheap_zone', 0)),
            'fair_zone_low': float(last_row.get('fair_zone_low', 0)),
            'fair_zone_high': float(last_row.get('fair_zone_high', 0)),
            'expensive_zone': float(last_row.get('expensive_zone', 0)),
            'classification': last_row.get('zone_classification', 'Unknown'),
            'RSI': float(last_row.get('RSI', 50))
        }
    
    def calculate_valuation_score(self, hist_data: pd.DataFrame) -> float:
        """
        Calculate valuation score (0-100)
        0 = Very Cheap, 100 = Very Expensive
        """
        if hist_data.empty:
            return 50
        
        last_row = hist_data.iloc[-1]
        price = last_row['Close']
        
        cheap = last_row.get('cheap_zone', price * 0.9)
        expensive = last_row.get('expensive_zone', price * 1.1)
        
        if expensive <= cheap:
            return 50
        
        # Linear scale between cheap and expensive
        score = ((price - cheap) / (expensive - cheap)) * 100
        
        return max(0, min(100, score))
    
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

# Create singleton instance
enhanced_valuation = EnhancedValuation()
