# Stock Automation Trading Bot

A comprehensive stock trading automation application with multiple trading strategies, risk management, and real-time monitoring capabilities.

## Features

### 🚀 Core Trading Features
- **Multiple Trading Strategies**: SMA Crossover, RSI Mean Reversion, Bollinger Bands
- **Real-time Market Data**: Integration with Yahoo Finance API
- **Automated Execution**: Buy/sell signals with position sizing
- **Risk Management**: Stop loss, take profit, position sizing, portfolio risk limits
- **Portfolio Management**: Track positions, P&L, and performance metrics

### 📊 Monitoring & Analytics
- **Web Dashboard**: Real-time Streamlit dashboard for monitoring
- **Performance Metrics**: Sharpe ratio, win rate, drawdown tracking
- **Trade History**: Complete audit trail of all trades
- **Risk Alerts**: Telegram notifications for important events

### 🛡️ Risk Management
- **Position Sizing**: Based on risk parameters and portfolio size
- **Stop Loss/Take Profit**: Automatic position closing
- **Daily Loss Limits**: Prevent excessive daily losses
- **Portfolio Risk Limits**: Control total portfolio exposure
- **Leverage Monitoring**: Track and alert on high leverage

### 📱 Notifications
- **Telegram Integration**: Real-time trade notifications
- **Risk Alerts**: Immediate alerts for risk events
- **Daily Summaries**: End-of-day performance reports
- **Error Notifications**: System error alerts

## Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd stock-trading-bot
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Setup environment variables**
```bash
cp .env.example .env
# Edit .env with your API keys and configuration
```

4. **Install TA-Lib (for technical indicators)**
```bash
# On Ubuntu/Debian:
sudo apt-get install ta-lib-dev

# On macOS:
brew install ta-lib

# On Windows: Download from https://www.ta-lib.org/hdr_dw.html
```

## Configuration

### Environment Variables

Edit the `.env` file with your settings:

```env
# Alpaca API Configuration
ALPACA_API_KEY=your_alpaca_api_key_here
ALPACA_SECRET_KEY=your_alpaca_secret_key_here
ALPACA_BASE_URL=https://paper-api.alpaca.markets  # Use paper trading for testing

# Database Configuration
DATABASE_URL=sqlite:///trading_bot.db

# Telegram Bot (for notifications)
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
TELEGRAM_CHAT_ID=your_chat_id_here

# Trading Configuration
INITIAL_CAPITAL=10000
MAX_POSITION_SIZE=0.1  # 10% of portfolio per trade
STOP_LOSS_PERCENTAGE=0.02  # 2% stop loss
TAKE_PROFIT_PERCENTAGE=0.05  # 5% take profit

# Risk Management
MAX_DAILY_LOSS=0.05  # 5% max daily loss
MAX_TOTAL_RISK=0.2  # 20% max total portfolio risk
```

### Trading Parameters

Modify `config/settings.py` to adjust:

- **Strategy Parameters**: SMA periods, RSI thresholds, Bollinger Band settings
- **Trading Hours**: Market open/close times
- **Risk Limits**: Position sizes, stop loss levels
- **Watchlist**: Default stocks to monitor

## Usage

### 1. Start the Trading Bot

```bash
python main.py
```

The bot will:
- Initialize all components
- Start monitoring the market
- Execute trades based on strategy signals
- Send notifications for important events

### 2. Monitor via Dashboard

Open a new terminal and run:

```bash
streamlit run dashboard/app.py
```

Access the dashboard at `http://localhost:8501`

### 3. Paper Trading (Recommended)

The bot is configured for paper trading by default using Alpaca's paper trading API. This allows you to test strategies without real money.

### 4. Live Trading

To switch to live trading:

1. Change `ALPACA_BASE_URL` to `https://api.alpaca.markets`
2. Ensure you have sufficient funds in your Alpaca account
3. Start with small position sizes

## Trading Strategies

### 1. SMA Crossover Strategy
- **Signal**: Buy when short SMA crosses above long SMA
- **Exit**: Sell when short SMA crosses below long SMA
- **Parameters**: 20-day and 50-day SMAs

### 2. RSI Mean Reversion Strategy
- **Signal**: Buy when RSI < 30 (oversold), Sell when RSI > 70 (overbought)
- **Exit**: Opposite RSI condition or stop loss/take profit
- **Parameters**: 14-period RSI

### 3. Bollinger Bands Strategy
- **Signal**: Buy when price below lower band, Sell when price above upper band
- **Exit**: Price returns to middle band or stop loss/take profit
- **Parameters**: 20-period SMA with 2 standard deviations

## Risk Management

### Position Sizing
- Maximum 10% of portfolio per position
- Based on stop loss distance
- Considers available cash

### Stop Loss & Take Profit
- Automatic position closing at predefined levels
- Stop loss: 2% below entry price
- Take profit: 5% above entry price

### Portfolio Risk Limits
- Maximum 5% daily loss
- Maximum 20% total portfolio risk
- Leverage monitoring and alerts

## Database Schema

The bot uses SQLAlchemy with SQLite (default) for data persistence:

- **Trades**: All executed trades
- **Positions**: Current and historical positions
- **Portfolio Snapshots**: Hourly portfolio state
- **Signals**: Generated trading signals
- **Daily Performance**: Daily performance metrics

## Monitoring & Alerts

### Telegram Notifications
Set up a Telegram bot to receive:
- Trade execution notifications
- Risk alerts
- Daily summaries
- System errors

### Dashboard Features
- Real-time portfolio value
- Position tracking
- Performance charts
- Trade history
- Strategy performance

## Development

### Adding New Strategies

1. Create a new strategy class inheriting from `TradingStrategy`
2. Implement the `generate_signal` method
3. Add the strategy to `StrategyManager`

Example:
```python
class MyStrategy(TradingStrategy):
    def __init__(self):
        super().__init__("My_Custom_Strategy")
    
    async def generate_signal(self, symbol: str, data: pd.DataFrame) -> Optional[TradingSignal]:
        # Your strategy logic here
        pass
```

### Testing

Run tests with:
```bash
pytest tests/
```

### Logging

Logs are stored in the `logs/` directory with daily rotation.

## Security & Best Practices

1. **API Keys**: Never commit API keys to version control
2. **Paper Trading**: Always test with paper trading first
3. **Position Limits**: Start with small position sizes
4. **Monitoring**: Regularly monitor bot performance
5. **Backups**: Backup your database regularly

## Disclaimer

⚠️ **Warning**: This is an educational project. Trading stocks involves substantial risk of loss. Use at your own risk and never invest more than you can afford to lose. Always test thoroughly with paper trading before using real money.

## License

This project is for educational purposes. Use responsibly and in accordance with applicable laws and regulations.

## Support

For issues and questions:
1. Check the logs in the `logs/` directory
2. Review the configuration settings
3. Ensure all dependencies are properly installed
4. Test with paper trading before live trading

---

**Happy Trading! 🚀**
