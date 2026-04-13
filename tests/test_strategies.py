"""
Test suite for trading strategies
"""

import pytest
import pandas as pd
import asyncio
from datetime import datetime

from trading_bot.strategy_manager import SMAStrategy, RSIStrategy, BollingerBandsStrategy, SignalType

@pytest.fixture
def sample_data():
    """Create sample stock data for testing"""
    dates = pd.date_range(start='2023-01-01', end='2023-12-31', freq='D')
    prices = [100 + i * 0.5 + (i % 10) * 2 for i in range(len(dates))]
    
    data = pd.DataFrame({
        'Open': prices,
        'High': [p * 1.02 for p in prices],
        'Low': [p * 0.98 for p in prices],
        'Close': prices,
        'Volume': [1000000] * len(dates)
    }, index=dates)
    
    return data

@pytest.mark.asyncio
async def test_sma_strategy(sample_data):
    """Test SMA Crossover Strategy"""
    strategy = SMAStrategy()
    
    # Test signal generation
    signal = await strategy.generate_signal("AAPL", sample_data)
    
    assert signal is not None
    assert signal.symbol == "AAPL"
    assert signal.strategy_name == "SMA_Crossover"
    assert signal.signal_type in [SignalType.BUY, SignalType.SELL, SignalType.HOLD]
    assert 0 <= signal.confidence <= 1

@pytest.mark.asyncio
async def test_rsi_strategy(sample_data):
    """Test RSI Mean Reversion Strategy"""
    strategy = RSIStrategy()
    
    # Test signal generation
    signal = await strategy.generate_signal("AAPL", sample_data)
    
    assert signal is not None
    assert signal.symbol == "AAPL"
    assert signal.strategy_name == "RSI_Mean_Reversion"
    assert signal.signal_type in [SignalType.BUY, SignalType.SELL, SignalType.HOLD]

@pytest.mark.asyncio
async def test_bollinger_bands_strategy(sample_data):
    """Test Bollinger Bands Strategy"""
    strategy = BollingerBandsStrategy()
    
    # Test signal generation
    signal = await strategy.generate_signal("AAPL", sample_data)
    
    assert signal is not None
    assert signal.symbol == "AAPL"
    assert signal.strategy_name == "Bollinger_Bands"
    assert signal.signal_type in [SignalType.BUY, SignalType.SELL, SignalType.HOLD]

def test_strategy_required_periods():
    """Test that strategies return correct required data periods"""
    sma_strategy = SMAStrategy()
    rsi_strategy = RSIStrategy()
    bb_strategy = BollingerBandsStrategy()
    
    assert sma_strategy.get_required_data_period() == "60d"
    assert rsi_strategy.get_required_data_period() == "30d"
    assert bb_strategy.get_required_data_period() == "30d"

@pytest.mark.asyncio
async def test_empty_data():
    """Test strategies with empty data"""
    strategies = [SMAStrategy(), RSIStrategy(), BollingerBandsStrategy()]
    empty_data = pd.DataFrame()
    
    for strategy in strategies:
        signal = await strategy.generate_signal("AAPL", empty_data)
        assert signal is None

@pytest.mark.asyncio
async def test_insufficient_data():
    """Test strategies with insufficient data"""
    strategies = [SMAStrategy(), RSIStrategy(), BollingerBandsStrategy()]
    
    # Create data with only 10 rows (insufficient for most strategies)
    dates = pd.date_range(start='2023-01-01', periods=10, freq='D')
    insufficient_data = pd.DataFrame({
        'Open': [100] * 10,
        'High': [102] * 10,
        'Low': [98] * 10,
        'Close': [100] * 10,
        'Volume': [1000000] * 10
    }, index=dates)
    
    for strategy in strategies:
        signal = await strategy.generate_signal("AAPL", insufficient_data)
        # Most strategies should return None with insufficient data
        assert signal is None or signal.signal_type == SignalType.HOLD

if __name__ == "__main__":
    pytest.main([__file__])
