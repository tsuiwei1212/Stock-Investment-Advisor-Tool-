"""
Stock Valuation Module
Analyzes stock valuation to determine if price is cheap or expensive
"""

import logging
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple
from dataclasses import dataclass

from config.settings import settings
from trading_bot.simple_stock_fetcher import simple_fetcher

logger = logging.getLogger(__name__)

@dataclass
class ValuationMetrics:
    symbol: str
    current_price: float
    pe_ratio: Optional[float]
    pb_ratio: Optional[float]
    avg_price_365d: float
    price_percentile: float
    sma_200: float
    distance_from_sma: float
    valuation_score: float
    classification: str
    is_cheap: bool
    is_expensive: bool

class StockValuation:
    """Analyzes stock valuation metrics"""
    
    def __init__(self):
        self.cache: Dict[str, ValuationMetrics] = {}
        self.cache_duration = 3600  # 1 hour
    
    def calculate_valuation(self, symbol: str, lookback_days: int = None) -> Optional[ValuationMetrics]:
        """Calculate comprehensive valuation metrics for a stock"""
        try:
            if lookback_days is None:
                lookback_days = settings.VALUATION_LOOKBACK_DAYS
            
            logger.info(f"Calculating valuation for {symbol}...")
            
            # Fetch stock data using alternative fetcher
            info = simple_fetcher.get_stock_info(symbol)
            
            if 'error' in info:
                logger.warning(f"Could not get data for {symbol}: {info['error']}")
                return None
            
            current_price = info.get('current_price', 0)
            
            if not current_price:
                logger.warning(f"Could not get current price for {symbol}")
                return None
            
            # Get fundamental ratios
            pe_ratio = info.get('pe_ratio')
            pb_ratio = info.get('pb_ratio')
            
            # Get historical data
            hist_data = simple_fetcher.get_historical_data(symbol, period=f"{lookback_days}d")
            
            if hist_data.empty:
                logger.warning(f"No historical data for {symbol}")
                return None
            
            # Calculate metrics
            avg_price_365d = hist_data['Close'].mean()
            price_percentile = self._calculate_percentile(current_price, hist_data['Close'])
            
            # Calculate 200-day SMA
            if len(hist_data) >= 200:
                sma_200 = hist_data['Close'].tail(200).mean()
            else:
                sma_200 = hist_data['Close'].mean()
            
            distance_from_sma = (current_price - sma_200) / sma_200
            
            # Calculate valuation score (0-100, lower is cheaper)
            valuation_score = self._calculate_valuation_score(
                current_price, pe_ratio, pb_ratio, price_percentile, distance_from_sma
            )
            
            # Classify valuation
            classification = self._classify_valuation(valuation_score)
            is_cheap = valuation_score < 35
            is_expensive = valuation_score > 65
            
            metrics = ValuationMetrics(
                symbol=symbol,
                current_price=current_price,
                pe_ratio=pe_ratio,
                pb_ratio=pb_ratio,
                avg_price_365d=avg_price_365d,
                price_percentile=price_percentile,
                sma_200=sma_200,
                distance_from_sma=distance_from_sma,
                valuation_score=valuation_score,
                classification=classification,
                is_cheap=is_cheap,
                is_expensive=is_expensive
            )
            
            logger.info(f"{symbol} valuation: {classification} (score: {valuation_score:.1f})")
            return metrics
            
        except Exception as e:
            logger.error(f"Error calculating valuation for {symbol}: {e}")
            return None
    
    def _calculate_percentile(self, current_price: float, price_series: pd.Series) -> float:
        """Calculate what percentile the current price is in historical range"""
        try:
            prices_below = (price_series <= current_price).sum()
            total_prices = len(price_series)
            percentile = (prices_below / total_prices) * 100
            return percentile
        except:
            return 50.0
    
    def _calculate_valuation_score(self, current_price: float, pe_ratio: Optional[float], 
                                   pb_ratio: Optional[float], price_percentile: float,
                                   distance_from_sma: float) -> float:
        """Calculate overall valuation score (0-100, lower is cheaper)"""
        scores = []
        weights = []
        
        # Price percentile score (0-100)
        scores.append(price_percentile)
        weights.append(0.3)
        
        # P/E ratio score
        if pe_ratio and pe_ratio > 0:
            if pe_ratio < settings.PE_RATIO_CHEAP:
                pe_score = 20
            elif pe_ratio > settings.PE_RATIO_EXPENSIVE:
                pe_score = 80
            else:
                # Linear interpolation between cheap and expensive
                pe_score = 20 + ((pe_ratio - settings.PE_RATIO_CHEAP) / 
                               (settings.PE_RATIO_EXPENSIVE - settings.PE_RATIO_CHEAP)) * 60
            scores.append(pe_score)
            weights.append(0.25)
        
        # P/B ratio score
        if pb_ratio and pb_ratio > 0:
            if pb_ratio < settings.PB_RATIO_CHEAP:
                pb_score = 20
            elif pb_ratio > settings.PB_RATIO_EXPENSIVE:
                pb_score = 80
            else:
                pb_score = 20 + ((pb_ratio - settings.PB_RATIO_CHEAP) / 
                               (settings.PB_RATIO_EXPENSIVE - settings.PB_RATIO_CHEAP)) * 60
            scores.append(pb_score)
            weights.append(0.25)
        
        # Distance from SMA score
        if distance_from_sma < -0.1:
            sma_score = 20  # More than 10% below SMA = cheap
        elif distance_from_sma > 0.1:
            sma_score = 80  # More than 10% above SMA = expensive
        else:
            sma_score = 50 + (distance_from_sma * 300)  # Linear scale
        scores.append(sma_score)
        weights.append(0.2)
        
        # Calculate weighted average
        total_weight = sum(weights)
        weighted_score = sum(s * w for s, w in zip(scores, weights)) / total_weight
        
        return max(0, min(100, weighted_score))
    
    def _classify_valuation(self, score: float) -> str:
        """Classify valuation based on score"""
        if score < 25:
            return "Very Cheap"
        elif score < 40:
            return "Cheap"
        elif score < 60:
            return "Fair Value"
        elif score < 75:
            return "Expensive"
        else:
            return "Very Expensive"
    
    def get_valuation_zones(self, symbol: str, lookback_days: int = None) -> Dict:
        """Get price zones for visualization (cheap/fair/expensive)"""
        try:
            if lookback_days is None:
                lookback_days = settings.VALUATION_LOOKBACK_DAYS
            
            hist_data = simple_fetcher.get_historical_data(symbol, period="1y")
            
            if hist_data.empty:
                return {}
            
            # Calculate percentile-based zones
            prices = hist_data['Close']
            
            # Cheap zone: bottom 25%
            cheap_threshold = prices.quantile(0.25)
            
            # Expensive zone: top 25%
            expensive_threshold = prices.quantile(0.75)
            
            # Fair zone: middle 50%
            fair_lower = cheap_threshold
            fair_upper = expensive_threshold
            
            return {
                'cheap_max': cheap_threshold,
                'fair_min': fair_lower,
                'fair_max': fair_upper,
                'expensive_min': expensive_threshold,
                'current_price': prices.iloc[-1],
                'min_price': prices.min(),
                'max_price': prices.max(),
                'avg_price': prices.mean()
            }
            
        except Exception as e:
            logger.error(f"Error getting valuation zones for {symbol}: {e}")
            return {}
    
    def get_stock_info(self, symbol: str) -> Dict:
        """Get comprehensive stock information"""
        try:
            return simple_fetcher.get_stock_info(symbol)
        except Exception as e:
            logger.error(f"Error getting stock info for {symbol}: {e}")
            return {'symbol': symbol, 'error': str(e)}
