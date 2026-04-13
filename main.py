#!/usr/bin/env python3
"""
Stock Automation Trading Bot
Main entry point for the trading application
"""

import asyncio
import logging
import signal
import sys
from datetime import datetime
from typing import Dict, Any

from config.settings import settings
from trading_bot.trading_engine import TradingEngine
from trading_bot.data_manager import DataManager
from trading_bot.strategy_manager import StrategyManager
from trading_bot.risk_manager import RiskManager
from trading_bot.notification_manager import NotificationManager
from trading_bot.robinhood_broker import RobinhoodBroker
from trading_bot.fear_greed_index import FearGreedIndex
from trading_bot.telegram_bot import TelegramBot
from utils.logger import setup_logger

logger = setup_logger(__name__)

class TradingBot:
    def __init__(self):
        self.data_manager = DataManager()
        self.strategy_manager = StrategyManager()
        self.risk_manager = RiskManager()
        self.notification_manager = NotificationManager()
        self.robinhood_broker = RobinhoodBroker()
        self.fear_greed_index = FearGreedIndex()
        self.telegram_bot = TelegramBot(
            risk_manager=self.risk_manager,
            data_manager=self.data_manager
        )
        self.trading_engine = TradingEngine(
            data_manager=self.data_manager,
            strategy_manager=self.strategy_manager,
            risk_manager=self.risk_manager,
            notification_manager=self.notification_manager
        )
        self.running = False

    async def start(self):
        """Start the trading bot"""
        logger.info("Starting Stock Trading Bot...")
        logger.info("="*80)
        logger.info("ROBINHOOD LONG-TERM TRADING BOT")
        logger.info("Strategy: Value Investing with Fear & Greed Index")
        logger.info("="*80)
        self.running = True
        
        try:
            # Initialize components
            await self.robinhood_broker.initialize()
            await self.fear_greed_index.initialize()
            await self.telegram_bot.initialize()
            await self.trading_engine.initialize()
            
            # Start main trading loop
            await self.trading_engine.run()
            
        except KeyboardInterrupt:
            logger.info("Received interrupt signal, shutting down...")
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            await self.notification_manager.send_error_alert(str(e))
        finally:
            await self.shutdown()

    async def shutdown(self):
        """Graceful shutdown"""
        logger.info("Shutting down trading bot...")
        self.running = False
        await self.trading_engine.shutdown()
        await self.telegram_bot.shutdown()
        await self.robinhood_broker.shutdown()
        logger.info("Trading bot shutdown complete")

def signal_handler(signum, frame):
    """Handle shutdown signals"""
    logger.info(f"Received signal {signum}")
    sys.exit(0)

async def main():
    """Main entry point"""
    # Setup signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Create and start bot
    bot = TradingBot()
    await bot.start()

if __name__ == "__main__":
    asyncio.run(main())
