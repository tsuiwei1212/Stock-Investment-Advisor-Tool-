"""
Strategy Manager Module
Implements various trading strategies
"""

import logging
import pandas as pd
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Tuple

from config.settings import settings
from trading_bot.data_manager import StockData

logger = logging.getLogger(__name__)

class SignalType(Enum):
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"

@dataclass
class TradingSignal:
    symbol: str
    signal_type: SignalType
    confidence: float  # 0.0 to 1.0
    price: float
    timestamp: datetime
    strategy_name: str
    reason: str

class TradingStrategy(ABC):
    """Abstract base class for trading strategies"""
    
    def __init__(self, name: str):
        self.name = name
        self.positions: Dict[str, float] = {}
    
    @abstractmethod
    async def generate_signal(self, symbol: str, data: pd.DataFrame) -> Optional[TradingSignal]:
        """Generate trading signal for a given symbol"""
        pass
    
    @abstractmethod
    def get_required_data_period(self) -> str:
        """Return the required data period for this strategy"""
        pass

class SMAStrategy(TradingStrategy):
    """Simple Moving Average Crossover Strategy"""
    
    def __init__(self):
        super().__init__("SMA_Crossover")
    
    def get_required_data_period(self) -> str:
        return "60d"  # Need enough data for 50-day SMA
    
    async def generate_signal(self, symbol: str, data: pd.DataFrame) -> Optional[TradingSignal]:
        """Generate SMA crossover signals"""
        try:
            if len(data) < settings.SMA_LONG_PERIOD:
                return None
            
            # Calculate SMAs
            data['SMA_20'] = data['Close'].rolling(window=settings.SMA_SHORT_PERIOD).mean()
            data['SMA_50'] = data['Close'].rolling(window=settings.SMA_LONG_PERIOD).mean()
            
            # Get the most recent data
            latest = data.iloc[-1]
            previous = data.iloc[-2]
            
            current_price = latest['Close']
            sma_20 = latest['SMA_20']
            sma_50 = latest['SMA_50']
            prev_sma_20 = previous['SMA_20']
            prev_sma_50 = previous['SMA_50']
            
            # Bullish crossover: SMA_20 crosses above SMA_50
            if prev_sma_20 <= prev_sma_50 and sma_20 > sma_50:
                confidence = min(0.8, (sma_20 - sma_50) / sma_50 * 10)
                return TradingSignal(
                    symbol=symbol,
                    signal_type=SignalType.BUY,
                    confidence=confidence,
                    price=current_price,
                    timestamp=datetime.now(),
                    strategy_name=self.name,
                    reason=f"SMA_20 ({sma_20:.2f}) crossed above SMA_50 ({sma_50:.2f})"
                )
            
            # Bearish crossover: SMA_20 crosses below SMA_50
            elif prev_sma_20 >= prev_sma_50 and sma_20 < sma_50:
                confidence = min(0.8, (sma_50 - sma_20) / sma_50 * 10)
                return TradingSignal(
                    symbol=symbol,
                    signal_type=SignalType.SELL,
                    confidence=confidence,
                    price=current_price,
                    timestamp=datetime.now(),
                    strategy_name=self.name,
                    reason=f"SMA_20 ({sma_20:.2f}) crossed below SMA_50 ({sma_50:.2f})"
                )
            
            return None
            
        except Exception as e:
            logger.error(f"Error generating SMA signal for {symbol}: {e}")
            return None

class RSIStrategy(TradingStrategy):
    """RSI Mean Reversion Strategy"""
    
    def __init__(self):
        super().__init__("RSI_Mean_Reversion")
    
    def get_required_data_period(self) -> str:
        return "30d"
    
    async def generate_signal(self, symbol: str, data: pd.DataFrame) -> Optional[TradingSignal]:
        """Generate RSI-based signals"""
        try:
            if len(data) < settings.RSI_PERIOD:
                return None
            
            # Calculate RSI
            delta = data['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=settings.RSI_PERIOD).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=settings.RSI_PERIOD).mean()
            rs = gain / loss
            data['RSI'] = 100 - (100 / (1 + rs))
            
            latest = data.iloc[-1]
            current_price = latest['Close']
            rsi = latest['RSI']
            
            # Oversold condition - potential buy
            if rsi < settings.RSI_OVERSOLD:
                confidence = (settings.RSI_OVERSOLD - rsi) / settings.RSI_OVERSOLD
                return TradingSignal(
                    symbol=symbol,
                    signal_type=SignalType.BUY,
                    confidence=min(confidence, 0.9),
                    price=current_price,
                    timestamp=datetime.now(),
                    strategy_name=self.name,
                    reason=f"RSI ({rsi:.2f}) indicates oversold condition"
                )
            
            # Overbought condition - potential sell
            elif rsi > settings.RSI_OVERBOUGHT:
                confidence = (rsi - settings.RSI_OVERBOUGHT) / (100 - settings.RSI_OVERBOUGHT)
                return TradingSignal(
                    symbol=symbol,
                    signal_type=SignalType.SELL,
                    confidence=min(confidence, 0.9),
                    price=current_price,
                    timestamp=datetime.now(),
                    strategy_name=self.name,
                    reason=f"RSI ({rsi:.2f}) indicates overbought condition"
                )
            
            return None
            
        except Exception as e:
            logger.error(f"Error generating RSI signal for {symbol}: {e}")
            return None

class BollingerBandsStrategy(TradingStrategy):
    """Bollinger Bands Mean Reversion Strategy"""
    
    def __init__(self):
        super().__init__("Bollinger_Bands")
    
    def get_required_data_period(self) -> str:
        return "30d"
    
    async def generate_signal(self, symbol: str, data: pd.DataFrame) -> Optional[TradingSignal]:
        """Generate Bollinger Bands signals"""
        try:
            if len(data) < 20:
                return None
            
            # Calculate Bollinger Bands
            data['BB_Middle'] = data['Close'].rolling(window=20).mean()
            bb_std = data['Close'].rolling(window=20).std()
            data['BB_Upper'] = data['BB_Middle'] + (bb_std * 2)
            data['BB_Lower'] = data['BB_Middle'] - (bb_std * 2)
            
            latest = data.iloc[-1]
            current_price = latest['Close']
            bb_upper = latest['BB_Upper']
            bb_lower = latest['BB_Lower']
            bb_middle = latest['BB_Middle']
            
            # Price below lower band - potential buy
            if current_price < bb_lower:
                confidence = (bb_lower - current_price) / bb_lower
                return TradingSignal(
                    symbol=symbol,
                    signal_type=SignalType.BUY,
                    confidence=min(confidence, 0.8),
                    price=current_price,
                    timestamp=datetime.now(),
                    strategy_name=self.name,
                    reason=f"Price ({current_price:.2f}) below lower BB ({bb_lower:.2f})"
                )
            
            # Price above upper band - potential sell
            elif current_price > bb_upper:
                confidence = (current_price - bb_upper) / bb_upper
                return TradingSignal(
                    symbol=symbol,
                    signal_type=SignalType.SELL,
                    confidence=min(confidence, 0.8),
                    price=current_price,
                    timestamp=datetime.now(),
                    strategy_name=self.name,
                    reason=f"Price ({current_price:.2f}) above upper BB ({bb_upper:.2f})"
                )
            
            return None
            
        except Exception as e:
            logger.error(f"Error generating Bollinger Bands signal for {symbol}: {e}")
            return None

class StrategyManager:
    """Manages multiple trading strategies"""
    
    def __init__(self):
        self.strategies: List[TradingStrategy] = []
        self.active_strategies: Dict[str, TradingStrategy] = {}
        self.signal_history: List[TradingSignal] = []
        
        # Initialize default strategies
        self._initialize_strategies()
    
    def _initialize_strategies(self):
        """Initialize default trading strategies"""
        self.strategies = [
            SMAStrategy(),
            RSIStrategy(),
            BollingerBandsStrategy()
        ]
        
        # Activate all strategies by default
        for strategy in self.strategies:
            self.active_strategies[strategy.name] = strategy
        
        logger.info(f"Initialized {len(self.strategies)} trading strategies")
    
    def add_strategy(self, strategy: TradingStrategy):
        """Add a new trading strategy"""
        self.strategies.append(strategy)
        self.active_strategies[strategy.name] = strategy
        logger.info(f"Added strategy: {strategy.name}")
    
    def remove_strategy(self, strategy_name: str):
        """Remove a trading strategy"""
        if strategy_name in self.active_strategies:
            del self.active_strategies[strategy_name]
            self.strategies = [s for s in self.strategies if s.name != strategy_name]
            logger.info(f"Removed strategy: {strategy_name}")
    
    def activate_strategy(self, strategy_name: str):
        """Activate a strategy"""
        for strategy in self.strategies:
            if strategy.name == strategy_name:
                self.active_strategies[strategy_name] = strategy
                logger.info(f"Activated strategy: {strategy_name}")
                return True
        return False
    
    def deactivate_strategy(self, strategy_name: str):
        """Deactivate a strategy"""
        if strategy_name in self.active_strategies:
            del self.active_strategies[strategy_name]
            logger.info(f"Deactivated strategy: {strategy_name}")
            return True
        return False
    
    async def generate_signals(self, symbol: str, data: pd.DataFrame) -> List[TradingSignal]:
        """Generate signals from all active strategies"""
        signals = []
        
        for strategy in self.active_strategies.values():
            try:
                signal = await strategy.generate_signal(symbol, data)
                if signal:
                    signals.append(signal)
                    self.signal_history.append(signal)
                    logger.info(f"Generated {signal.signal_type.value} signal for {symbol} from {strategy.name}")
            except Exception as e:
                logger.error(f"Error in strategy {strategy.name} for {symbol}: {e}")
        
        return signals
    
    def get_consensus_signal(self, signals: List[TradingSignal]) -> Optional[TradingSignal]:
        """Get consensus signal from multiple strategies"""
        if not signals:
            return None
        
        buy_signals = [s for s in signals if s.signal_type == SignalType.BUY]
        sell_signals = [s for s in signals if s.signal_type == SignalType.SELL]
        
        # Determine consensus
        if len(buy_signals) > len(sell_signals):
            # Average confidence and price for buy signals
            avg_confidence = sum(s.confidence for s in buy_signals) / len(buy_signals)
            avg_price = sum(s.price for s in buy_signals) / len(buy_signals)
            
            return TradingSignal(
                symbol=buy_signals[0].symbol,
                signal_type=SignalType.BUY,
                confidence=avg_confidence,
                price=avg_price,
                timestamp=datetime.now(),
                strategy_name="Consensus",
                reason=f"Consensus from {len(buy_signals)} buy signals vs {len(sell_signals)} sell signals"
            )
        
        elif len(sell_signals) > len(buy_signals):
            # Average confidence and price for sell signals
            avg_confidence = sum(s.confidence for s in sell_signals) / len(sell_signals)
            avg_price = sum(s.price for s in sell_signals) / len(sell_signals)
            
            return TradingSignal(
                symbol=sell_signals[0].symbol,
                signal_type=SignalType.SELL,
                confidence=avg_confidence,
                price=avg_price,
                timestamp=datetime.now(),
                strategy_name="Consensus",
                reason=f"Consensus from {len(sell_signals)} sell signals vs {len(buy_signals)} buy signals"
            )
        
        return None  # No clear consensus
    
    async def initialize(self):
        """Initialize the strategy manager"""
        logger.info("Initializing Strategy Manager...")
        logger.info(f"Active strategies: {list(self.active_strategies.keys())}")
        logger.info("Strategy Manager initialized successfully")
