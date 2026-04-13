"""
Notification Manager Module
Handles sending notifications via various channels
"""

import asyncio
import logging
from datetime import datetime
from typing import Optional

from config.settings import settings
from trading_bot.strategy_manager import TradingSignal

logger = logging.getLogger(__name__)

class NotificationManager:
    """Manages notifications through various channels"""
    
    def __init__(self):
        self.telegram_enabled = bool(settings.TELEGRAM_BOT_TOKEN and settings.TELEGRAM_CHAT_ID)
        self.telegram_bot = None
        
        if self.telegram_enabled:
            try:
                import telegram
                self.telegram_bot = telegram.Bot(token=settings.TELEGRAM_BOT_TOKEN)
                logger.info("Telegram notifications enabled")
            except ImportError:
                logger.warning("Telegram library not installed, notifications disabled")
                self.telegram_enabled = False
            except Exception as e:
                logger.error(f"Failed to initialize Telegram bot: {e}")
                self.telegram_enabled = False
    
    async def send_trade_signal(self, signal: TradingSignal):
        """Send trading signal notification"""
        message = f"""
📊 **Trading Signal**

🔸 **Symbol**: {signal.symbol}
🔸 **Action**: {signal.signal_type.value}
🔸 **Price**: ${signal.price:.2f}
🔸 **Confidence**: {signal.confidence:.1%}
🔸 **Strategy**: {signal.strategy_name}
🔸 **Reason**: {signal.reason}
🔸 **Time**: {signal.timestamp.strftime('%Y-%m-%d %H:%M:%S')}
        """
        
        await self._send_message(f"🚨 {signal.signal_type.value} Signal", message)
    
    async def send_trade_executed(self, symbol: str, action: str, quantity: int, price: float):
        """Send trade execution notification"""
        message = f"""
✅ **Trade Executed**

🔸 **Symbol**: {symbol}
🔸 **Action**: {action}
🔸 **Quantity**: {quantity:,}
🔸 **Price**: ${price:.2f}
🔸 **Total**: ${quantity * price:.2f}
🔸 **Time**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        """
        
        await self._send_message(f"✅ Trade Executed: {action} {symbol}", message)
    
    async def send_position_closed(self, symbol: str, pnl: float, exit_price: float):
        """Send position closed notification"""
        emoji = "🟢" if pnl > 0 else "🔴"
        message = f"""
{emoji} **Position Closed**

🔸 **Symbol**: {symbol}
🔸 **Exit Price**: ${exit_price:.2f}
🔸 **P&L**: ${pnl:.2f}
🔸 **Time**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        """
        
        await self._send_message(f"{emoji} Position Closed: {symbol}", message)
    
    async def send_risk_alert(self, message: str):
        """Send risk management alert"""
        alert_message = f"""
⚠️ **Risk Alert**

{message}
🔸 **Time**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        """
        
        await self._send_message("⚠️ Risk Alert", alert_message)
    
    async def send_daily_summary(self, portfolio_value: float, daily_pnl: float, positions_count: int):
        """Send daily trading summary"""
        emoji = "🟢" if daily_pnl > 0 else "🔴"
        message = f"""
📈 **Daily Trading Summary**

{emoji} **Portfolio Value**: ${portfolio_value:,.2f}
{emoji} **Daily P&L**: ${daily_pnl:.2f}
📊 **Open Positions**: {positions_count}
📅 **Date**: {datetime.now().strftime('%Y-%m-%d')}
        """
        
        await self._send_message("📈 Daily Summary", message)
    
    async def send_error_alert(self, error_message: str):
        """Send error alert"""
        message = f"""
🚨 **System Error**

{error_message}
🔸 **Time**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        """
        
        await self._send_message("🚨 System Error", message)
    
    async def send_market_status(self, is_open: bool):
        """Send market status notification"""
        status = "🟢 OPEN" if is_open else "🔴 CLOSED"
        message = f"""
📊 **Market Status**

{status}
🔸 **Time**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        """
        
        await self._send_message("📊 Market Status", message)
    
    async def _send_message(self, title: str, message: str):
        """Send message through all enabled channels"""
        # Always log the message
        logger.info(f"{title}: {message.replace(chr(10), ' ')}")
        
        # Send via Telegram if enabled
        if self.telegram_enabled and self.telegram_bot:
            try:
                full_message = f"*{title}*\n{message}"
                await self.telegram_bot.send_message(
                    chat_id=settings.TELEGRAM_CHAT_ID,
                    text=full_message,
                    parse_mode='Markdown'
                )
            except Exception as e:
                logger.error(f"Failed to send Telegram message: {e}")
    
    async def test_notifications(self):
        """Test notification system"""
        logger.info("Testing notification system...")
        
        await self._send_message(
            "🧪 Test Notification",
            "This is a test message to verify the notification system is working correctly."
        )
        
        logger.info("Notification test completed")
    
    async def initialize(self):
        """Initialize the notification manager"""
        logger.info("Initializing Notification Manager...")
        
        if self.telegram_enabled:
            await self.test_notifications()
        else:
            logger.info("Telegram notifications disabled")
        
        logger.info("Notification Manager initialized successfully")
