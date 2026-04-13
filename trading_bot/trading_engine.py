"""
Trading Engine Module
Core trading engine that coordinates all components
"""

import asyncio
import logging
import schedule
import time
from datetime import datetime, time as dt_time
from typing import Dict, List, Optional

from config.settings import settings
from trading_bot.data_manager import DataManager, StockData
from trading_bot.strategy_manager import StrategyManager, TradingSignal, SignalType
from trading_bot.risk_manager import RiskManager
from trading_bot.notification_manager import NotificationManager

logger = logging.getLogger(__name__)

class TradingEngine:
    """Main trading engine that coordinates all trading activities"""
    
    def __init__(self, data_manager: DataManager, strategy_manager: StrategyManager, 
                 risk_manager: RiskManager, notification_manager: NotificationManager):
        self.data_manager = data_manager
        self.strategy_manager = strategy_manager
        self.risk_manager = risk_manager
        self.notification_manager = notification_manager
        
        self.running = False
        self.market_open = False
        self.last_signal_time: Dict[str, datetime] = {}
        self.signal_cooldown = 300  # 5 minutes cooldown between signals for same symbol
    
    async def initialize(self):
        """Initialize all components"""
        logger.info("Initializing Trading Engine...")
        
        # Initialize all components
        await self.data_manager.initialize()
        await self.strategy_manager.initialize()
        await self.risk_manager.initialize()
        await self.notification_manager.initialize()
        
        # Setup scheduler
        self._setup_scheduler()
        
        logger.info("Trading Engine initialized successfully")
    
    def _setup_scheduler(self):
        """Setup trading schedule"""
        # Market open check (every minute during market hours)
        schedule.every(1).minutes.do(self._check_market_status)
        
        # Data update (every 5 minutes during market hours)
        schedule.every(5).minutes.do(self._update_market_data)
        
        # Strategy execution (every 10 minutes during market hours)
        schedule.every(10).minutes.do(self._execute_strategies)
        
        # Risk management check (every 2 minutes during market hours)
        schedule.every(2).minutes.do(self._risk_management_check)
        
        # Daily summary (at market close)
        schedule.every().day.at("16:05").do(self._send_daily_summary)
        
        logger.info("Trading scheduler configured")
    
    def _is_market_hours(self) -> bool:
        """Check if current time is within market hours"""
        now = datetime.now().time()
        market_open = dt_time.fromisoformat(settings.MARKET_OPEN_TIME)
        market_close = dt_time.fromisoformat(settings.MARKET_CLOSE_TIME)
        
        return market_open <= now <= market_close
    
    async def _check_market_status(self):
        """Check market status and send notification"""
        was_open = self.market_open
        self.market_open = self._is_market_hours()
        
        if was_open != self.market_open:
            await self.notification_manager.send_market_status(self.market_open)
            logger.info(f"Market status changed: {'OPEN' if self.market_open else 'CLOSED'}")
    
    async def _update_market_data(self):
        """Update market data for watchlist"""
        if not self.market_open:
            return
        
        try:
            await self.data_manager.update_watchlist_data()
            logger.info("Market data updated")
        except Exception as e:
            logger.error(f"Error updating market data: {e}")
            await self.notification_manager.send_error_alert(f"Market data update failed: {e}")
    
    async def _execute_strategies(self):
        """Execute trading strategies"""
        if not self.market_open:
            return
        
        try:
            logger.info("Executing trading strategies...")
            
            # Get symbols from watchlist
            symbols = self.data_manager.watchlist.copy()
            
            for symbol in symbols:
                await self._process_symbol(symbol)
            
            logger.info("Strategy execution completed")
            
        except Exception as e:
            logger.error(f"Error executing strategies: {e}")
            await self.notification_manager.send_error_alert(f"Strategy execution failed: {e}")
    
    async def _process_symbol(self, symbol: str):
        """Process a single symbol through all strategies"""
        try:
            # Check signal cooldown
            if symbol in self.last_signal_time:
                time_since_last = (datetime.now() - self.last_signal_time[symbol]).total_seconds()
                if time_since_last < self.signal_cooldown:
                    return
            
            # Get historical data
            data = await self.data_manager.get_stock_data(symbol, period="60d")
            if data is None or data.empty:
                return
            
            # Calculate technical indicators
            data = self.data_manager.calculate_technical_indicators(data)
            
            # Generate signals from all strategies
            signals = await self.strategy_manager.generate_signals(symbol, data)
            
            if not signals:
                return
            
            # Get consensus signal
            consensus_signal = self.strategy_manager.get_consensus_signal(signals)
            
            if consensus_signal and consensus_signal.confidence > 0.6:
                await self._handle_trading_signal(consensus_signal)
                self.last_signal_time[symbol] = datetime.now()
            
        except Exception as e:
            logger.error(f"Error processing symbol {symbol}: {e}")
    
    async def _handle_trading_signal(self, signal: TradingSignal):
        """Handle a trading signal"""
        try:
            logger.info(f"Handling {signal.signal_type.value} signal for {signal.symbol}")
            
            # Send signal notification
            await self.notification_manager.send_trade_signal(signal)
            
            if signal.signal_type == SignalType.BUY:
                await self._execute_buy_signal(signal)
            elif signal.signal_type == SignalType.SELL:
                await self._execute_sell_signal(signal)
            
        except Exception as e:
            logger.error(f"Error handling trading signal: {e}")
            await self.notification_manager.send_error_alert(f"Signal handling failed: {e}")
    
    async def _execute_buy_signal(self, signal: TradingSignal):
        """Execute a buy signal"""
        try:
            # Get current price
            current_data = await self.data_manager.get_real_time_price(signal.symbol)
            if not current_data:
                return
            
            current_price = current_data.price
            
            # Calculate position size
            quantity = self.risk_manager.calculate_position_size(signal, current_price)
            
            if quantity <= 0:
                logger.warning(f"Position size calculated as 0 for {signal.symbol}")
                return
            
            # Check if we can open position
            if not self.risk_manager.can_open_position(signal, quantity, current_price):
                logger.warning(f"Cannot open position for {signal.symbol}")
                return
            
            # Execute trade (simulated)
            self.risk_manager.add_position(signal.symbol, quantity, current_price)
            
            # Send notification
            await self.notification_manager.send_trade_executed(
                signal.symbol, "BUY", quantity, current_price
            )
            
            logger.info(f"Executed BUY: {quantity} shares of {signal.symbol} at ${current_price:.2f}")
            
        except Exception as e:
            logger.error(f"Error executing buy signal: {e}")
    
    async def _execute_sell_signal(self, signal: TradingSignal):
        """Execute a sell signal"""
        try:
            # Check if we have a position
            if signal.symbol not in self.risk_manager.positions:
                logger.warning(f"No position to sell for {signal.symbol}")
                return
            
            # Get current price
            current_data = await self.data_manager.get_real_time_price(signal.symbol)
            if not current_data:
                return
            
            current_price = current_data.price
            position = self.risk_manager.positions[signal.symbol]
            
            # Close position
            pnl = self.risk_manager.close_position(signal.symbol, current_price)
            
            # Send notification
            await self.notification_manager.send_position_closed(signal.symbol, pnl, current_price)
            
            logger.info(f"Executed SELL: {position.quantity} shares of {signal.symbol} at ${current_price:.2f}, P&L: ${pnl:.2f}")
            
        except Exception as e:
            logger.error(f"Error executing sell signal: {e}")
    
    async def _risk_management_check(self):
        """Perform risk management checks"""
        if not self.market_open:
            return
        
        try:
            # Update all positions with current prices
            for symbol in list(self.risk_manager.positions.keys()):
                current_data = await self.data_manager.get_real_time_price(symbol)
                if current_data:
                    self.risk_manager.update_position(symbol, current_data.price)
            
            # Check stop loss and take profit
            risk_signals = self.risk_manager.check_stop_loss_take_profit()
            
            for signal in risk_signals:
                if signal.startswith("STOP_LOSS:") or signal.startswith("TAKE_PROFIT:"):
                    symbol = signal.split(":")[1]
                    await self._execute_sell_signal_for_risk(symbol)
            
            # Check overall risk metrics
            risk_metrics = self.risk_manager.get_risk_metrics()
            
            # Send risk alert if leverage is too high
            if risk_metrics.leverage > 1.5:
                await self.notification_manager.send_risk_alert(
                    f"High leverage detected: {risk_metrics.leverage:.1%}"
                )
            
            # Send risk alert if drawdown is too high
            if risk_metrics.max_drawdown > 0.15:
                await self.notification_manager.send_risk_alert(
                    f"High drawdown detected: {risk_metrics.max_drawdown:.1%}"
                )
            
        except Exception as e:
            logger.error(f"Error in risk management check: {e}")
    
    async def _execute_sell_signal_for_risk(self, symbol: str):
        """Execute sell signal for risk management"""
        try:
            if symbol not in self.risk_manager.positions:
                return
            
            current_data = await self.data_manager.get_real_time_price(symbol)
            if not current_data:
                return
            
            current_price = current_data.price
            position = self.risk_manager.positions[symbol]
            
            # Determine if it's stop loss or take profit
            pct_change = (current_price - position.entry_price) / position.entry_price
            
            if pct_change <= -settings.STOP_LOSS_PERCENTAGE:
                reason = "Stop Loss"
            elif pct_change >= settings.TAKE_PROFIT_PERCENTAGE:
                reason = "Take Profit"
            else:
                reason = "Risk Management"
            
            # Close position
            pnl = self.risk_manager.close_position(symbol, current_price)
            
            # Send notification
            await self.notification_manager.send_position_closed(symbol, pnl, current_price)
            
            logger.info(f"Executed {reason}: {position.quantity} shares of {symbol} at ${current_price:.2f}, P&L: ${pnl:.2f}")
            
        except Exception as e:
            logger.error(f"Error executing risk-based sell: {e}")
    
    async def _send_daily_summary(self):
        """Send daily trading summary"""
        try:
            risk_metrics = self.risk_manager.get_risk_metrics()
            
            await self.notification_manager.send_daily_summary(
                risk_metrics.total_portfolio_value,
                risk_metrics.daily_pnl,
                risk_metrics.position_count
            )
            
            logger.info("Daily summary sent")
            
        except Exception as e:
            logger.error(f"Error sending daily summary: {e}")
    
    async def run(self):
        """Main trading loop"""
        logger.info("Starting Trading Engine...")
        
        while self.running:
            try:
                # Run scheduled tasks
                schedule.run_pending()
                
                # Sleep for a short interval
                await asyncio.sleep(10)
                
            except KeyboardInterrupt:
                logger.info("Received interrupt signal")
                break
            except Exception as e:
                logger.error(f"Error in main trading loop: {e}")
                await asyncio.sleep(30)  # Wait longer on error
    
    async def shutdown(self):
        """Graceful shutdown"""
        logger.info("Shutting down Trading Engine...")
        self.running = False
        
        # Close all positions at market close
        if self.market_open:
            logger.info("Closing all positions...")
            for symbol in list(self.risk_manager.positions.keys()):
                current_data = await self.data_manager.get_real_time_price(symbol)
                if current_data:
                    await self._execute_sell_signal_for_risk(symbol)
        
        logger.info("Trading Engine shutdown complete")
