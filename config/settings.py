import os
from dotenv import load_dotenv
from typing import Optional

load_dotenv()

class Settings:
    # Robinhood API Configuration
    ROBINHOOD_USERNAME: str = os.getenv("ROBINHOOD_USERNAME", "")
    ROBINHOOD_PASSWORD: str = os.getenv("ROBINHOOD_PASSWORD", "")
    ROBINHOOD_MFA_CODE: Optional[str] = os.getenv("ROBINHOOD_MFA_CODE")
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///trading_bot.db")
    
    # Telegram
    TELEGRAM_BOT_TOKEN: Optional[str] = os.getenv("TELEGRAM_BOT_TOKEN")
    TELEGRAM_CHAT_ID: Optional[str] = os.getenv("TELEGRAM_CHAT_ID")
    
    # Trading Configuration
    INITIAL_CAPITAL: float = float(os.getenv("INITIAL_CAPITAL", "10000"))
    CASH_PORTFOLIO_RATIO: float = float(os.getenv("CASH_PORTFOLIO_RATIO", "0.2"))
    MAX_POSITION_SIZE: float = float(os.getenv("MAX_POSITION_SIZE", "0.15"))
    MIN_POSITION_SIZE: float = float(os.getenv("MIN_POSITION_SIZE", "0.05"))
    STOP_LOSS_PERCENTAGE: float = float(os.getenv("STOP_LOSS_PERCENTAGE", "0.15"))
    TAKE_PROFIT_PERCENTAGE: float = float(os.getenv("TAKE_PROFIT_PERCENTAGE", "0.30"))
    
    # Risk Management
    MAX_DAILY_LOSS: float = float(os.getenv("MAX_DAILY_LOSS", "0.05"))
    MAX_TOTAL_RISK: float = float(os.getenv("MAX_TOTAL_RISK", "0.3"))
    REBALANCE_THRESHOLD: float = float(os.getenv("REBALANCE_THRESHOLD", "0.05"))
    
    # Long-term Strategy Settings
    FEAR_GREED_BUY_THRESHOLD: int = int(os.getenv("FEAR_GREED_BUY_THRESHOLD", "30"))
    FEAR_GREED_SELL_THRESHOLD: int = int(os.getenv("FEAR_GREED_SELL_THRESHOLD", "75"))
    VALUATION_LOOKBACK_DAYS: int = int(os.getenv("VALUATION_LOOKBACK_DAYS", "365"))
    HOLDING_PERIOD_MIN_DAYS: int = int(os.getenv("HOLDING_PERIOD_MIN_DAYS", "30"))
    
    # Trading Hours
    MARKET_OPEN_TIME: str = "09:30"
    MARKET_CLOSE_TIME: str = "16:00"
    TIMEZONE: str = "America/New_York"
    
    # Strategy Parameters (Long-term focused)
    SMA_SHORT_PERIOD: int = 50   # Increased for long-term
    SMA_LONG_PERIOD: int = 200   # 200-day SMA for long-term trend
    RSI_PERIOD: int = 14
    RSI_OVERSOLD: float = 30.0
    RSI_OVERBOUGHT: float = 70.0
    
    # Valuation Parameters
    PE_RATIO_CHEAP: float = 15.0  # P/E ratio below this is considered cheap
    PE_RATIO_EXPENSIVE: float = 25.0  # P/E ratio above this is considered expensive
    PB_RATIO_CHEAP: float = 1.5
    PB_RATIO_EXPENSIVE: float = 3.0

settings = Settings()
