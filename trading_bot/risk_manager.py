"""
Risk Manager Module
Handles risk management and position sizing
"""

import logging
from dataclasses import dataclass
from datetime import datetime, date
from typing import Dict, List, Optional

from config.settings import settings
from trading_bot.strategy_manager import TradingSignal

logger = logging.getLogger(__name__)

@dataclass
class Position:
    symbol: str
    quantity: int
    entry_price: float
    current_price: float
    unrealized_pnl: float
    realized_pnl: float
    entry_date: datetime
    last_updated: datetime

@dataclass
class RiskMetrics:
    total_portfolio_value: float
    available_cash: float
    total_risk: float
    daily_pnl: float
    max_drawdown: float
    sharpe_ratio: float
    position_count: int
    leverage: float

class RiskManager:
    """Manages trading risk and position sizing"""
    
    def __init__(self):
        self.positions: Dict[str, Position] = {}
        self.daily_pnl: Dict[date, float] = {}
        self.total_portfolio_value = settings.INITIAL_CAPITAL
        self.available_cash = settings.INITIAL_CAPITAL
        self.max_drawdown = 0.0
        self.peak_portfolio_value = settings.INITIAL_CAPITAL
        self.total_trades = 0
        self.winning_trades = 0
        
    def calculate_position_size(self, signal: TradingSignal, current_price: float) -> int:
        """Calculate optimal position size based on risk parameters"""
        try:
            # Maximum position value based on percentage of portfolio
            max_position_value = self.total_portfolio_value * settings.MAX_POSITION_SIZE
            
            # Position size based on stop loss
            stop_loss_price = current_price * (1 - settings.STOP_LOSS_PERCENTAGE)
            risk_per_share = current_price - stop_loss_price
            
            # Maximum shares based on risk
            max_shares_by_risk = int((max_position_value * 0.1) / risk_per_share) if risk_per_share > 0 else 0
            
            # Maximum shares based on position size
            max_shares_by_value = int(max_position_value / current_price)
            
            # Take the more conservative approach
            optimal_shares = min(max_shares_by_risk, max_shares_by_value)
            
            # Ensure we have enough cash
            required_cash = optimal_shares * current_price
            if required_cash > self.available_cash:
                optimal_shares = int(self.available_cash / current_price)
            
            logger.info(f"Calculated position size for {signal.symbol}: {optimal_shares} shares")
            return optimal_shares
            
        except Exception as e:
            logger.error(f"Error calculating position size: {e}")
            return 0
    
    def can_open_position(self, signal: TradingSignal, quantity: int, price: float) -> bool:
        """Check if we can open a new position"""
        try:
            # Check if we already have a position
            if signal.symbol in self.positions:
                logger.warning(f"Already have position in {signal.symbol}")
                return False
            
            # Check available cash
            required_cash = quantity * price
            if required_cash > self.available_cash:
                logger.warning(f"Insufficient cash: need ${required_cash:.2f}, available ${self.available_cash:.2f}")
                return False
            
            # Check daily loss limit
            today = date.today()
            daily_loss = self.daily_pnl.get(today, 0.0)
            if daily_loss < -settings.MAX_DAILY_LOSS * self.total_portfolio_value:
                logger.warning(f"Daily loss limit exceeded: ${daily_loss:.2f}")
                return False
            
            # Check total portfolio risk
            total_risk = self.calculate_total_portfolio_risk()
            if total_risk > settings.MAX_TOTAL_RISK * self.total_portfolio_value:
                logger.warning(f"Total portfolio risk too high: ${total_risk:.2f}")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error checking position eligibility: {e}")
            return False
    
    def calculate_total_portfolio_risk(self) -> float:
        """Calculate total portfolio risk"""
        total_risk = 0.0
        
        for position in self.positions.values():
            # Risk = position value * stop loss percentage
            position_value = position.quantity * position.current_price
            position_risk = position_value * settings.STOP_LOSS_PERCENTAGE
            total_risk += position_risk
        
        return total_risk
    
    def add_position(self, symbol: str, quantity: int, entry_price: float):
        """Add a new position"""
        try:
            position = Position(
                symbol=symbol,
                quantity=quantity,
                entry_price=entry_price,
                current_price=entry_price,
                unrealized_pnl=0.0,
                realized_pnl=0.0,
                entry_date=datetime.now(),
                last_updated=datetime.now()
            )
            
            self.positions[symbol] = position
            self.available_cash -= quantity * entry_price
            self.total_trades += 1
            
            logger.info(f"Added position: {quantity} shares of {symbol} at ${entry_price:.2f}")
            
        except Exception as e:
            logger.error(f"Error adding position: {e}")
    
    def update_position(self, symbol: str, current_price: float):
        """Update position with current price"""
        try:
            if symbol not in self.positions:
                return
            
            position = self.positions[symbol]
            position.current_price = current_price
            position.last_updated = datetime.now()
            
            # Calculate unrealized P&L
            position.unrealized_pnl = (current_price - position.entry_price) * position.quantity
            
            # Update portfolio value
            self.update_portfolio_value()
            
        except Exception as e:
            logger.error(f"Error updating position: {e}")
    
    def close_position(self, symbol: str, exit_price: float) -> float:
        """Close a position and return realized P&L"""
        try:
            if symbol not in self.positions:
                logger.warning(f"No position found for {symbol}")
                return 0.0
            
            position = self.positions[symbol]
            
            # Calculate realized P&L
            realized_pnl = (exit_price - position.entry_price) * position.quantity
            position.realized_pnl = realized_pnl
            
            # Update cash and statistics
            self.available_cash += position.quantity * exit_price
            
            if realized_pnl > 0:
                self.winning_trades += 1
            
            # Update daily P&L
            today = date.today()
            self.daily_pnl[today] = self.daily_pnl.get(today, 0.0) + realized_pnl
            
            # Remove position
            del self.positions[symbol]
            
            logger.info(f"Closed position {symbol}: P&L ${realized_pnl:.2f}")
            return realized_pnl
            
        except Exception as e:
            logger.error(f"Error closing position: {e}")
            return 0.0
    
    def check_stop_loss_take_profit(self) -> List[str]:
        """Check for stop loss and take profit conditions"""
        signals = []
        
        for symbol, position in self.positions.items():
            current_price = position.current_price
            entry_price = position.entry_price
            
            # Calculate percentage change
            pct_change = (current_price - entry_price) / entry_price
            
            # Check stop loss
            if pct_change <= -settings.STOP_LOSS_PERCENTAGE:
                signals.append(f"STOP_LOSS:{symbol}")
                logger.info(f"Stop loss triggered for {symbol} at ${current_price:.2f}")
            
            # Check take profit
            elif pct_change >= settings.TAKE_PROFIT_PERCENTAGE:
                signals.append(f"TAKE_PROFIT:{symbol}")
                logger.info(f"Take profit triggered for {symbol} at ${current_price:.2f}")
        
        return signals
    
    def update_portfolio_value(self):
        """Update total portfolio value"""
        try:
            total_position_value = 0.0
            
            for position in self.positions.values():
                position_value = position.quantity * position.current_price
                total_position_value += position_value
            
            self.total_portfolio_value = self.available_cash + total_position_value
            
            # Update drawdown
            if self.total_portfolio_value > self.peak_portfolio_value:
                self.peak_portfolio_value = self.total_portfolio_value
                self.max_drawdown = 0.0
            else:
                self.max_drawdown = (self.peak_portfolio_value - self.total_portfolio_value) / self.peak_portfolio_value
            
        except Exception as e:
            logger.error(f"Error updating portfolio value: {e}")
    
    def get_risk_metrics(self) -> RiskMetrics:
        """Get current risk metrics"""
        self.update_portfolio_value()
        
        # Calculate Sharpe ratio (simplified)
        total_pnl = sum(self.daily_pnl.values())
        trading_days = len(self.daily_pnl)
        avg_daily_return = total_pnl / trading_days if trading_days > 0 else 0
        
        # Simplified Sharpe ratio calculation
        sharpe_ratio = avg_daily_return / 0.01 if avg_daily_return != 0 else 0  # Assuming 1% daily volatility
        
        # Calculate leverage
        total_position_value = sum(p.quantity * p.current_price for p in self.positions.values())
        leverage = total_position_value / self.total_portfolio_value if self.total_portfolio_value > 0 else 0
        
        return RiskMetrics(
            total_portfolio_value=self.total_portfolio_value,
            available_cash=self.available_cash,
            total_risk=self.calculate_total_portfolio_risk(),
            daily_pnl=self.daily_pnl.get(date.today(), 0.0),
            max_drawdown=self.max_drawdown,
            sharpe_ratio=sharpe_ratio,
            position_count=len(self.positions),
            leverage=leverage
        )
    
    def get_win_rate(self) -> float:
        """Calculate win rate"""
        if self.total_trades == 0:
            return 0.0
        return self.winning_trades / self.total_trades
    
    async def initialize(self):
        """Initialize the risk manager"""
        logger.info("Initializing Risk Manager...")
        logger.info(f"Initial capital: ${settings.INITIAL_CAPITAL:,.2f}")
        logger.info(f"Max position size: {settings.MAX_POSITION_SIZE * 100}%")
        logger.info(f"Stop loss: {settings.STOP_LOSS_PERCENTAGE * 100}%")
        logger.info(f"Take profit: {settings.TAKE_PROFIT_PERCENTAGE * 100}%")
        logger.info("Risk Manager initialized successfully")
