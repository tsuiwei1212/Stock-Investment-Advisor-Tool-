"""
Two-Way Telegram Bot Module
Handles interactive commands and notifications via Telegram
"""

import asyncio
import logging
from datetime import datetime
from typing import Optional, Dict, Any
from telegram import Update, Bot
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

from config.settings import settings
from trading_bot.risk_manager import RiskManager
from trading_bot.data_manager import DataManager

logger = logging.getLogger(__name__)

class TelegramBot:
    """Two-way Telegram bot for notifications and commands"""
    
    def __init__(self, risk_manager: RiskManager = None, data_manager: DataManager = None):
        self.bot_token = settings.TELEGRAM_BOT_TOKEN
        self.chat_id = settings.TELEGRAM_CHAT_ID
        self.enabled = bool(self.bot_token and self.chat_id)
        self.application = None
        self.bot = None
        self.risk_manager = risk_manager
        self.data_manager = data_manager
        
        if self.enabled:
            self.bot = Bot(token=self.bot_token)
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        welcome_message = """
🤖 **Trading Bot Commands**

📊 **Portfolio Commands:**
/portfolio - View current portfolio summary
/positions - List all open positions
/cash - Check available cash
/performance - View performance metrics

📈 **Market Commands:**
/quote <SYMBOL> - Get stock quote
/fear - Check Fear & Greed Index
/watchlist - View watchlist

⚙️ **Bot Commands:**
/status - Check bot status
/help - Show this help message

💡 **Example:**
/quote AAPL
/positions
        """
        await update.message.reply_text(welcome_message, parse_mode='Markdown')
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        await self.start_command(update, context)
    
    async def portfolio_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /portfolio command - show portfolio summary"""
        try:
            if not self.risk_manager:
                await update.message.reply_text("❌ Risk manager not available")
                return
            
            metrics = self.risk_manager.get_risk_metrics()
            win_rate = self.risk_manager.get_win_rate()
            
            message = f"""
📊 **Portfolio Summary**

💰 **Total Value:** ${metrics.total_portfolio_value:,.2f}
💵 **Available Cash:** ${metrics.available_cash:,.2f}
📈 **Daily P&L:** ${metrics.daily_pnl:,.2f}
📉 **Max Drawdown:** {metrics.max_drawdown:.2%}

📊 **Positions:** {metrics.position_count}
⚖️ **Leverage:** {metrics.leverage:.2%}
🎯 **Win Rate:** {win_rate:.1%}

📅 **Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            """
            
            await update.message.reply_text(message, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in portfolio command: {e}")
            await update.message.reply_text(f"❌ Error: {str(e)}")
    
    async def positions_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /positions command - list all positions"""
        try:
            if not self.risk_manager:
                await update.message.reply_text("❌ Risk manager not available")
                return
            
            positions = self.risk_manager.positions
            
            if not positions:
                await update.message.reply_text("📭 No open positions")
                return
            
            message = "📊 **Open Positions:**\n\n"
            
            for symbol, position in positions.items():
                pnl_pct = (position.current_price - position.entry_price) / position.entry_price * 100
                pnl_emoji = "🟢" if position.unrealized_pnl > 0 else "🔴"
                
                message += f"""
{pnl_emoji} **{symbol}**
• Qty: {position.quantity:,}
• Entry: ${position.entry_price:.2f}
• Current: ${position.current_price:.2f}
• P&L: ${position.unrealized_pnl:.2f} ({pnl_pct:+.2f}%)
• Days Held: {(datetime.now() - position.entry_date).days}
---
                """
            
            await update.message.reply_text(message, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in positions command: {e}")
            await update.message.reply_text(f"❌ Error: {str(e)}")
    
    async def cash_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /cash command - show available cash"""
        try:
            if not self.risk_manager:
                await update.message.reply_text("❌ Risk manager not available")
                return
            
            metrics = self.risk_manager.get_risk_metrics()
            cash_ratio = metrics.available_cash / metrics.total_portfolio_value if metrics.total_portfolio_value > 0 else 0
            
            message = f"""
💵 **Cash Summary**

💰 **Available Cash:** ${metrics.available_cash:,.2f}
📊 **Total Portfolio:** ${metrics.total_portfolio_value:,.2f}
📈 **Cash Ratio:** {cash_ratio:.1%}
🎯 **Target Ratio:** {settings.CASH_PORTFOLIO_RATIO:.1%}

💡 **Buying Power:** ${metrics.available_cash:,.2f}
            """
            
            await update.message.reply_text(message, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in cash command: {e}")
            await update.message.reply_text(f"❌ Error: {str(e)}")
    
    async def performance_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /performance command - show performance metrics"""
        try:
            if not self.risk_manager:
                await update.message.reply_text("❌ Risk manager not available")
                return
            
            metrics = self.risk_manager.get_risk_metrics()
            win_rate = self.risk_manager.get_win_rate()
            
            total_return = (metrics.total_portfolio_value - settings.INITIAL_CAPITAL) / settings.INITIAL_CAPITAL * 100
            
            message = f"""
📈 **Performance Metrics**

💰 **Initial Capital:** ${settings.INITIAL_CAPITAL:,.2f}
📊 **Current Value:** ${metrics.total_portfolio_value:,.2f}
📈 **Total Return:** {total_return:+.2f}%

📉 **Max Drawdown:** {metrics.max_drawdown:.2%}
📊 **Sharpe Ratio:** {metrics.sharpe_ratio:.2f}
🎯 **Win Rate:** {win_rate:.1%}

📅 **Total Trades:** {self.risk_manager.total_trades}
✅ **Winning Trades:** {self.risk_manager.winning_trades}
❌ **Losing Trades:** {self.risk_manager.total_trades - self.risk_manager.winning_trades}
            """
            
            await update.message.reply_text(message, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in performance command: {e}")
            await update.message.reply_text(f"❌ Error: {str(e)}")
    
    async def quote_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /quote command - get stock quote"""
        try:
            if not context.args or len(context.args) == 0:
                await update.message.reply_text("❌ Please provide a symbol: /quote AAPL")
                return
            
            symbol = context.args[0].upper()
            
            if not self.data_manager:
                await update.message.reply_text("❌ Data manager not available")
                return
            
            stock_data = await self.data_manager.get_real_time_price(symbol)
            
            if not stock_data:
                await update.message.reply_text(f"❌ Could not fetch data for {symbol}")
                return
            
            change = stock_data.close_price - stock_data.open_price
            change_pct = (change / stock_data.open_price * 100) if stock_data.open_price > 0 else 0
            emoji = "🟢" if change >= 0 else "🔴"
            
            message = f"""
{emoji} **{symbol}** Quote

💰 **Price:** ${stock_data.price:.2f}
📊 **Change:** ${change:+.2f} ({change_pct:+.2f}%)

📈 **High:** ${stock_data.high_price:.2f}
📉 **Low:** ${stock_data.low_price:.2f}
🔓 **Open:** ${stock_data.open_price:.2f}
🔒 **Close:** ${stock_data.close_price:.2f}

📊 **Volume:** {stock_data.volume:,}
🕐 **Time:** {stock_data.timestamp.strftime('%H:%M:%S')}
            """
            
            await update.message.reply_text(message, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in quote command: {e}")
            await update.message.reply_text(f"❌ Error: {str(e)}")
    
    async def fear_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /fear command - show Fear & Greed Index"""
        try:
            from trading_bot.fear_greed_index import FearGreedIndex
            
            fear_greed = FearGreedIndex()
            summary = fear_greed.get_market_sentiment_summary()
            
            if not summary.get('available'):
                await update.message.reply_text("❌ Fear & Greed Index data unavailable")
                return
            
            value = summary['current_value']
            classification = summary['classification']
            
            # Emoji based on classification
            if value <= 25:
                emoji = "😱"
            elif value <= 45:
                emoji = "😰"
            elif value <= 55:
                emoji = "😐"
            elif value <= 75:
                emoji = "😊"
            else:
                emoji = "🤑"
            
            message = f"""
{emoji} **Fear & Greed Index**

📊 **Current Value:** {value}
📈 **Classification:** {classification}
📉 **Trend:** {summary['trend']}

📅 **Previous Close:** {summary['previous_close']}
📅 **Previous Week:** {summary['previous_week']}
📅 **Previous Month:** {summary['previous_month']}

💡 **Recommendation:**
{summary['recommendation']}

🕐 **Updated:** {summary['timestamp']}
            """
            
            await update.message.reply_text(message, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in fear command: {e}")
            await update.message.reply_text(f"❌ Error: {str(e)}")
    
    async def watchlist_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /watchlist command - show watchlist"""
        try:
            if not self.data_manager:
                await update.message.reply_text("❌ Data manager not available")
                return
            
            watchlist = self.data_manager.watchlist
            
            if not watchlist:
                await update.message.reply_text("📭 Watchlist is empty")
                return
            
            message = "📋 **Watchlist:**\n\n"
            message += ", ".join(watchlist)
            
            await update.message.reply_text(message, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in watchlist command: {e}")
            await update.message.reply_text(f"❌ Error: {str(e)}")
    
    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /status command - show bot status"""
        try:
            message = f"""
🤖 **Bot Status**

✅ **Status:** Running
🕐 **Uptime:** Active
📊 **Market:** {'Open' if datetime.now().hour >= 9 and datetime.now().hour < 16 else 'Closed'}

⚙️ **Configuration:**
• Max Position: {settings.MAX_POSITION_SIZE:.1%}
• Stop Loss: {settings.STOP_LOSS_PERCENTAGE:.1%}
• Take Profit: {settings.TAKE_PROFIT_PERCENTAGE:.1%}
• Cash Ratio: {settings.CASH_PORTFOLIO_RATIO:.1%}

🎯 **Strategy:** Long-term Value Investing
📈 **Fear & Greed Thresholds:** {settings.FEAR_GREED_BUY_THRESHOLD}/{settings.FEAR_GREED_SELL_THRESHOLD}
            """
            
            await update.message.reply_text(message, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in status command: {e}")
            await update.message.reply_text(f"❌ Error: {str(e)}")
    
    async def send_message(self, message: str):
        """Send a message to the configured chat"""
        if not self.enabled or not self.bot:
            logger.warning("Telegram bot not enabled")
            return
        
        try:
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=message,
                parse_mode='Markdown'
            )
        except Exception as e:
            logger.error(f"Error sending Telegram message: {e}")
    
    async def initialize(self):
        """Initialize the Telegram bot"""
        if not self.enabled:
            logger.info("Telegram bot disabled (no token/chat_id configured)")
            return
        
        logger.info("Initializing Two-Way Telegram Bot...")
        
        try:
            # Create application
            self.application = Application.builder().token(self.bot_token).build()
            
            # Add command handlers
            self.application.add_handler(CommandHandler("start", self.start_command))
            self.application.add_handler(CommandHandler("help", self.help_command))
            self.application.add_handler(CommandHandler("portfolio", self.portfolio_command))
            self.application.add_handler(CommandHandler("positions", self.positions_command))
            self.application.add_handler(CommandHandler("cash", self.cash_command))
            self.application.add_handler(CommandHandler("performance", self.performance_command))
            self.application.add_handler(CommandHandler("quote", self.quote_command))
            self.application.add_handler(CommandHandler("fear", self.fear_command))
            self.application.add_handler(CommandHandler("watchlist", self.watchlist_command))
            self.application.add_handler(CommandHandler("status", self.status_command))
            
            # Initialize and start polling in background
            await self.application.initialize()
            await self.application.start()
            await self.application.updater.start_polling()
            
            # Send startup message
            await self.send_message("🤖 Trading Bot started! Use /help to see available commands.")
            
            logger.info("Two-Way Telegram Bot initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing Telegram bot: {e}")
    
    async def shutdown(self):
        """Shutdown the Telegram bot"""
        if not self.enabled or not self.application:
            return
        
        logger.info("Shutting down Telegram Bot...")
        
        try:
            await self.send_message("🤖 Trading Bot shutting down...")
            await self.application.updater.stop()
            await self.application.stop()
            await self.application.shutdown()
            logger.info("Telegram Bot shutdown complete")
        except Exception as e:
            logger.error(f"Error shutting down Telegram bot: {e}")
