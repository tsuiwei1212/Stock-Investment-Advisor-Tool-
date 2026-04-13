"""
Fear & Greed Index Module
Fetches and analyzes the CNN Fear & Greed Index for market sentiment
"""

import logging
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from typing import Optional, Dict
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class FearGreedData:
    value: int
    classification: str
    timestamp: datetime
    previous_close: Optional[int] = None
    previous_week: Optional[int] = None
    previous_month: Optional[int] = None

class FearGreedIndex:
    """Fetches and manages Fear & Greed Index data"""
    
    def __init__(self):
        self.current_value = None
        self.last_update = None
        self.cache_duration = 3600  # Cache for 1 hour
        
        # CNN Fear & Greed Index URL
        self.url = "https://production.dataviz.cnn.io/index/fearandgreed/graphdata"
        
    def _classify_sentiment(self, value: int) -> str:
        """Classify sentiment based on Fear & Greed value"""
        if value <= 25:
            return "Extreme Fear"
        elif value <= 45:
            return "Fear"
        elif value <= 55:
            return "Neutral"
        elif value <= 75:
            return "Greed"
        else:
            return "Extreme Greed"
    
    def fetch_index(self) -> Optional[FearGreedData]:
        """Fetch current Fear & Greed Index"""
        try:
            # Check cache
            if self.current_value and self.last_update:
                time_since_update = (datetime.now() - self.last_update).total_seconds()
                if time_since_update < self.cache_duration:
                    logger.info(f"Using cached Fear & Greed Index: {self.current_value.value}")
                    return self.current_value
            
            logger.info("Fetching Fear & Greed Index from CNN...")
            
            response = requests.get(self.url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            # Extract current value
            current_value = int(float(data['fear_and_greed']['score']))
            classification = self._classify_sentiment(current_value)
            
            # Extract historical values if available
            previous_close = None
            previous_week = None
            previous_month = None
            
            if 'fear_and_greed_historical' in data:
                historical = data['fear_and_greed_historical']['data']
                if len(historical) > 0:
                    previous_close = int(float(historical[0]['score']))
                if len(historical) > 5:
                    previous_week = int(float(historical[5]['score']))
                if len(historical) > 20:
                    previous_month = int(float(historical[20]['score']))
            
            fear_greed_data = FearGreedData(
                value=current_value,
                classification=classification,
                timestamp=datetime.now(),
                previous_close=previous_close,
                previous_week=previous_week,
                previous_month=previous_month
            )
            
            # Update cache
            self.current_value = fear_greed_data
            self.last_update = datetime.now()
            
            logger.info(f"Fear & Greed Index: {current_value} ({classification})")
            return fear_greed_data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Network error fetching Fear & Greed Index: {e}")
            return self.current_value  # Return cached value if available
        except Exception as e:
            logger.error(f"Error fetching Fear & Greed Index: {e}")
            return self.current_value  # Return cached value if available
    
    def get_trading_signal(self, buy_threshold: int = 30, sell_threshold: int = 75) -> str:
        """Get trading signal based on Fear & Greed Index"""
        data = self.fetch_index()
        
        if not data:
            return "HOLD"
        
        if data.value <= buy_threshold:
            return "BUY"  # Extreme fear - good buying opportunity
        elif data.value >= sell_threshold:
            return "SELL"  # Extreme greed - consider taking profits
        else:
            return "HOLD"
    
    def get_market_sentiment_summary(self) -> Dict:
        """Get comprehensive market sentiment summary"""
        data = self.fetch_index()
        
        if not data:
            return {
                'available': False,
                'message': 'Fear & Greed Index data unavailable'
            }
        
        # Calculate trend
        trend = "Stable"
        if data.previous_close:
            change = data.value - data.previous_close
            if change > 5:
                trend = "Increasing (More Greedy)"
            elif change < -5:
                trend = "Decreasing (More Fearful)"
        
        return {
            'available': True,
            'current_value': data.value,
            'classification': data.classification,
            'trend': trend,
            'previous_close': data.previous_close,
            'previous_week': data.previous_week,
            'previous_month': data.previous_month,
            'timestamp': data.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            'recommendation': self._get_recommendation(data.value)
        }
    
    def _get_recommendation(self, value: int) -> str:
        """Get investment recommendation based on index value"""
        if value <= 25:
            return "Strong Buy - Market is in extreme fear, good long-term entry point"
        elif value <= 35:
            return "Buy - Market sentiment is fearful, consider accumulating positions"
        elif value <= 45:
            return "Cautious Buy - Slight fear in market, selective buying"
        elif value <= 55:
            return "Hold - Market is neutral, maintain current positions"
        elif value <= 65:
            return "Cautious Hold - Market showing greed, avoid new positions"
        elif value <= 75:
            return "Consider Selling - High greed, take some profits"
        else:
            return "Strong Sell - Extreme greed, reduce exposure and take profits"
    
    def is_good_buying_opportunity(self, threshold: int = 35) -> bool:
        """Check if current sentiment indicates a good buying opportunity"""
        data = self.fetch_index()
        return data.value <= threshold if data else False
    
    def is_time_to_sell(self, threshold: int = 70) -> bool:
        """Check if current sentiment indicates it's time to sell"""
        data = self.fetch_index()
        return data.value >= threshold if data else False
    
    def get_current_index(self) -> Dict:
        """Get current index as dictionary (compatibility method)"""
        data = self.fetch_index()
        if not data:
            return {'value': 50, 'classification': 'Neutral', 'recommendation': 'Hold - Data unavailable'}
        
        return {
            'value': data.value,
            'classification': data.classification,
            'recommendation': self._get_recommendation(data.value),
            'timestamp': data.timestamp.strftime('%Y-%m-%d %H:%M:%S')
        }
    
    async def initialize(self):
        """Initialize the Fear & Greed Index fetcher"""
        logger.info("Initializing Fear & Greed Index...")
        data = self.fetch_index()
        if data:
            logger.info(f"Current market sentiment: {data.classification} ({data.value})")
            logger.info("Fear & Greed Index initialized successfully")
        else:
            logger.warning("Failed to fetch initial Fear & Greed Index data")
