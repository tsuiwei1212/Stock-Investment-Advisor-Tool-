# 🚀 Robinhood Long-Term Trading Bot

A comprehensive automated trading bot for Robinhood with long-term value investing strategy, Fear & Greed Index integration, stock valuation analysis, and two-way Telegram communication.

## 🌟 Key Features

### 📈 **Trading Platform**
- **Robinhood Integration**: Direct trading through Robinhood API
- **Long-term Strategy**: Focus on value investing, not day trading
- **Fear & Greed Index**: Market sentiment-based decision making
- **Smart Valuation**: Multi-metric analysis to identify cheap/expensive stocks

### 🤖 **Automated Trading**
- **Multiple Strategies**: SMA Crossover, RSI, Bollinger Bands (adapted for long-term)
- **Position Management**: Automatic position sizing based on portfolio ratio
- **Risk Controls**: 15% stop loss, 30% take profit, 20% cash reserve
- **Minimum Holding**: 30-day minimum holding period to avoid short-term noise

### 📊 **Advanced Dashboard**
- **Stock Search**: Search any stock with comprehensive analysis
- **Valuation Visualization**: Color-coded price zones (cheap/fair/expensive)
- **Portfolio Tracking**: Real-time portfolio value and performance
- **Market Sentiment**: Live Fear & Greed Index with recommendations

### 💬 **Two-Way Telegram Bot**
- **Interactive Commands**: Query portfolio, positions, quotes on-demand
- **/portfolio** - View portfolio summary
- **/positions** - List all open positions
- **/quote SYMBOL** - Get real-time stock quote
- **/fear** - Check Fear & Greed Index
- **/performance** - View performance metrics
- **Notifications**: Automatic alerts for trades, risks, and daily summaries

### 🛡️ **Risk Management**
- **Cash Reserve**: Maintain 20% cash ratio automatically
- **Position Limits**: 5-15% per position, max 30% total risk
- **Stop Loss/Take Profit**: Wider stops (15%) for long-term holds
- **Daily Loss Limits**: 5% maximum daily loss protection

## 📋 Prerequisites

1. **Robinhood Account**
   - Active Robinhood account
   - Username and password
   - MFA setup (optional but recommended)

2. **Telegram Bot** (Optional but recommended)
   - Create bot via @BotFather on Telegram
   - Get bot token and your chat ID

3. **Python 3.8+**
   - Required for running the bot

## 🔧 Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` file with your credentials:

```env
# Robinhood Credentials
ROBINHOOD_USERNAME=your_username
ROBINHOOD_PASSWORD=your_password
ROBINHOOD_MFA_CODE=  # Leave empty or set to SMS/APP

# Telegram Bot (for notifications and commands)
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id

# Trading Configuration
INITIAL_CAPITAL=10000
CASH_PORTFOLIO_RATIO=0.2  # Keep 20% in cash
MAX_POSITION_SIZE=0.15     # 15% max per position
STOP_LOSS_PERCENTAGE=0.15  # 15% stop loss
TAKE_PROFIT_PERCENTAGE=0.30 # 30% take profit

# Long-term Strategy Settings
FEAR_GREED_BUY_THRESHOLD=30   # Buy when < 30 (Fear)
FEAR_GREED_SELL_THRESHOLD=75  # Sell when > 75 (Greed)
HOLDING_PERIOD_MIN_DAYS=30    # Minimum 30-day hold
```

## 🚀 Usage

### Start the Trading Bot

```bash
python main.py
```

The bot will:
1. Login to Robinhood
2. Fetch Fear & Greed Index
3. Start Telegram bot for commands
4. Begin monitoring markets
5. Execute trades based on strategy

### Launch the Dashboard

```bash
python run_dashboard.py
# or
streamlit run dashboard/enhanced_app.py
```

Access at: `http://localhost:8501`

Dashboard features:
- **Portfolio Tab**: View portfolio performance and positions
- **Stock Search Tab**: Search and analyze any stock with valuation zones
- **Market Sentiment Tab**: Live Fear & Greed Index with gauge

### Telegram Commands

Once the bot is running, use these commands in Telegram:

```
/start - Get started and see all commands
/portfolio - View portfolio summary
/positions - List all open positions
/cash - Check available cash
/performance - View performance metrics
/quote AAPL - Get stock quote for AAPL
/fear - Check Fear & Greed Index
/watchlist - View current watchlist
/status - Check bot status
/help - Show help message
```

## 📊 Trading Strategy

The bot uses a **long-term value investing** approach. See `TRADING_STRATEGY.txt` for full details.

### When to BUY:
- Fear & Greed Index < 30 (Extreme Fear)
- Stock valuation is "Cheap" (multiple metrics)
- Technical indicators confirm (Golden Cross, RSI oversold)
- Price in bottom 25% of historical range

### When to SELL:
- Fear & Greed Index > 75 (Extreme Greed)
- 30% profit target reached
- 15% stop loss triggered
- Stock becomes overvalued
- Minimum 30-day holding period met

### Stock Valuation Methods:

The bot determines if a stock is cheap or expensive using:

1. **P/E Ratio**
   - Cheap: < 15
   - Expensive: > 25

2. **P/B Ratio**
   - Cheap: < 1.5
   - Expensive: > 3.0

3. **Historical Price Percentile**
   - Cheap: Bottom 25% of 365-day range
   - Expensive: Top 25% of 365-day range

4. **200-day SMA Distance**
   - Cheap: > 10% below SMA
   - Expensive: > 10% above SMA

5. **Bollinger Bands**
   - Cheap: Near/below lower band
   - Expensive: Near/above upper band

### Valuation Visualization

The dashboard shows price charts with color-coded zones:
- 🟢 **Green Zone**: Cheap (good buying opportunity)
- 🟡 **Yellow Zone**: Fair value (hold)
- 🔴 **Red Zone**: Expensive (consider selling)

## 🎯 Configuration Options

### Portfolio Settings

```env
CASH_PORTFOLIO_RATIO=0.2  # 20% cash, 80% invested
MAX_POSITION_SIZE=0.15    # Max 15% per position
MIN_POSITION_SIZE=0.05    # Min 5% per position
```

### Risk Management

```env
STOP_LOSS_PERCENTAGE=0.15      # 15% stop loss
TAKE_PROFIT_PERCENTAGE=0.30    # 30% take profit
MAX_DAILY_LOSS=0.05            # 5% max daily loss
MAX_TOTAL_RISK=0.3             # 30% max portfolio risk
```

### Strategy Parameters

```env
FEAR_GREED_BUY_THRESHOLD=30    # Buy threshold
FEAR_GREED_SELL_THRESHOLD=75   # Sell threshold
VALUATION_LOOKBACK_DAYS=365    # Historical lookback
HOLDING_PERIOD_MIN_DAYS=30     # Minimum hold period
```

### Valuation Thresholds

```env
PE_RATIO_CHEAP=15.0           # P/E < 15 is cheap
PE_RATIO_EXPENSIVE=25.0       # P/E > 25 is expensive
PB_RATIO_CHEAP=1.5            # P/B < 1.5 is cheap
PB_RATIO_EXPENSIVE=3.0        # P/B > 3.0 is expensive
```

## 📁 Project Structure

```
windsurf-project/
├── main.py                      # Main bot entry point
├── TRADING_STRATEGY.txt         # Detailed strategy documentation
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment template
│
├── config/
│   └── settings.py              # Configuration management
│
├── trading_bot/
│   ├── robinhood_broker.py      # Robinhood API integration
│   ├── fear_greed_index.py      # Fear & Greed Index fetcher
│   ├── stock_valuation.py       # Stock valuation analysis
│   ├── telegram_bot.py          # Two-way Telegram bot
│   ├── data_manager.py          # Market data management
│   ├── strategy_manager.py      # Trading strategies
│   ├── risk_manager.py          # Risk management
│   ├── trading_engine.py        # Core trading engine
│   └── notification_manager.py  # Notifications
│
├── dashboard/
│   ├── enhanced_app.py          # Enhanced Streamlit dashboard
│   └── app.py                   # Original dashboard
│
├── database/
│   ├── models.py                # Database models
│   └── database.py              # Database management
│
└── utils/
    └── logger.py                # Logging utilities
```

## 🔍 Stock Search Feature

The enhanced dashboard includes a powerful stock search feature:

1. **Enter any stock symbol** (e.g., AAPL, TSLA, MSFT)
2. **View comprehensive information**:
   - Current price, market cap, P/E, P/B ratios
   - Sector, industry, dividend yield, beta
   - Company description
3. **Valuation Analysis**:
   - Overall valuation score (0-100)
   - Classification (Very Cheap to Very Expensive)
   - Price percentile in historical range
   - Distance from 200-day SMA
4. **Visual Price Chart**:
   - Historical price with color-coded zones
   - Green = Cheap buying opportunity
   - Yellow = Fair value
   - Red = Expensive, consider selling
5. **Investment Recommendation**:
   - Clear BUY/HOLD/SELL signal
   - Based on multiple valuation metrics

## 📱 Telegram Bot Features

### Query Commands
- Get instant portfolio updates
- Check individual stock quotes
- Monitor Fear & Greed Index
- View all positions and P&L
- Check available cash and buying power

### Notifications
- Trade execution alerts
- Risk management warnings
- Daily performance summaries
- Market sentiment updates
- System error alerts

## ⚠️ Important Notes

### Long-Term Focus
- This bot is **NOT for day trading**
- Designed for holding periods of 30+ days
- Focuses on value investing principles
- Uses Fear & Greed Index for market timing

### Risk Disclaimer
- Trading involves substantial risk of loss
- Past performance doesn't guarantee future results
- Start with small amounts to test
- Never invest more than you can afford to lose
- This is educational software, not financial advice

### Robinhood Limitations
- Robinhood API is unofficial (uses robin-stocks library)
- May have rate limits or restrictions
- Test thoroughly before live trading
- Consider using paper trading first if available

## 🔒 Security Best Practices

1. **Never commit credentials** to version control
2. **Use strong passwords** for Robinhood account
3. **Enable MFA** on Robinhood for security
4. **Keep .env file secure** and private
5. **Regularly update** dependencies
6. **Monitor bot activity** through logs and Telegram

## 📈 Performance Monitoring

### Dashboard Metrics
- Total portfolio value
- Daily/total P&L
- Win rate and Sharpe ratio
- Maximum drawdown
- Position count and leverage

### Telegram Queries
- Real-time portfolio summary
- Individual position details
- Performance metrics on-demand
- Market sentiment analysis

### Log Files
- All trades logged in `logs/` directory
- Daily log rotation
- Error tracking and debugging

## 🛠️ Customization

### Modify Strategy
Edit `TRADING_STRATEGY.txt` to document your custom approach, then adjust parameters in `.env` file.

### Add Custom Indicators
Extend `strategy_manager.py` with new `TradingStrategy` classes.

### Adjust Valuation Metrics
Modify thresholds in `config/settings.py` or `.env` file.

### Change Watchlist
Edit `data_manager.py` to add/remove default stocks.

## 🐛 Troubleshooting

### Robinhood Login Issues
- Check username/password in `.env`
- Verify MFA code if enabled
- Check Robinhood account status
- Review logs for error messages

### Telegram Bot Not Responding
- Verify bot token and chat ID
- Check bot is running (`/status` command)
- Review Telegram bot logs
- Ensure internet connection

### Dashboard Not Loading
- Check if Streamlit is installed
- Verify port 8501 is available
- Try `streamlit run dashboard/enhanced_app.py` directly
- Check for Python errors in console

### Data Fetching Errors
- Verify internet connection
- Check Yahoo Finance API status
- Review symbol format (uppercase)
- Check logs for specific errors

## 📚 Additional Resources

- **Strategy Guide**: See `TRADING_STRATEGY.txt`
- **Configuration**: See `.env.example`
- **Logs**: Check `logs/` directory
- **Database**: SQLite database in project root

## 🤝 Support

For issues:
1. Check logs in `logs/` directory
2. Review configuration in `.env`
3. Test with paper trading first
4. Consult `TRADING_STRATEGY.txt`

## 📄 License

Educational use only. Use at your own risk.

---

**Happy Long-Term Investing! 📈💰**

*Remember: Patience and discipline are key to successful long-term investing.*
