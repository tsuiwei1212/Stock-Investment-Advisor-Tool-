# 🚀 Quick Start Guide

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Configure Your Bot

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Edit `.env` with your credentials:
```env
# Required: Robinhood Account
ROBINHOOD_USERNAME=your_username
ROBINHOOD_PASSWORD=your_password

# Optional but Recommended: Telegram Bot
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
```

## Step 3: Review Trading Strategy

Read `TRADING_STRATEGY.txt` to understand:
- Long-term value investing approach
- Fear & Greed Index usage
- Stock valuation methods
- Risk management rules

**Customize if needed** by editing parameters in `.env`

## Step 4: Start the Bot

```bash
python main.py
```

The bot will:
- ✅ Login to Robinhood
- ✅ Fetch Fear & Greed Index
- ✅ Start Telegram bot (if configured)
- ✅ Begin monitoring markets

## Step 5: Open the Dashboard

In a new terminal:
```bash
python run_enhanced_dashboard.py
```

Access at: **http://localhost:8501**

## Step 6: Use Telegram Commands

Send these commands to your Telegram bot:

```
/start       - Get started
/portfolio   - View portfolio
/positions   - List positions
/quote AAPL  - Get stock quote
/fear        - Check Fear & Greed Index
/help        - Show all commands
```

## 📊 Dashboard Features

### Portfolio Tab
- Real-time portfolio value
- Daily P&L charts
- Open positions

### Stock Search Tab
- Search any stock symbol
- Comprehensive valuation analysis
- Price chart with cheap/expensive zones
- Investment recommendations

### Market Sentiment Tab
- Live Fear & Greed Index
- Historical trends
- Investment recommendations

## 🎯 Key Settings to Adjust

In `.env` file:

```env
# How much cash to keep (20% = conservative)
CASH_PORTFOLIO_RATIO=0.2

# Maximum per position (15% = diversified)
MAX_POSITION_SIZE=0.15

# When to buy based on Fear & Greed (30 = extreme fear)
FEAR_GREED_BUY_THRESHOLD=30

# When to sell based on Fear & Greed (75 = extreme greed)
FEAR_GREED_SELL_THRESHOLD=75

# Minimum days to hold a position (30 = long-term)
HOLDING_PERIOD_MIN_DAYS=30
```

## ⚠️ Important Notes

1. **Start Small**: Test with small amounts first
2. **Long-Term Focus**: This is NOT a day trading bot
3. **Monitor Regularly**: Check dashboard and Telegram notifications
4. **Read Strategy**: Understand the approach in `TRADING_STRATEGY.txt`
5. **Paper Trade First**: If possible, test before using real money

## 🔍 Stock Search Example

1. Go to dashboard → Stock Search tab
2. Enter symbol: `AAPL`
3. Click "Search"
4. View:
   - Current valuation (Cheap/Fair/Expensive)
   - Price chart with color zones
   - P/E, P/B ratios
   - Investment recommendation

## 💬 Telegram Bot Example

```
You: /portfolio

Bot: 📊 Portfolio Summary
💰 Total Value: $10,500.00
💵 Available Cash: $2,100.00
📈 Daily P&L: $150.00
📊 Positions: 3
🎯 Win Rate: 66.7%

You: /quote TSLA

Bot: 🟢 TSLA Quote
💰 Price: $245.50
📊 Change: +$5.20 (+2.16%)
📈 High: $248.00
📉 Low: $240.30

You: /fear

Bot: 😱 Fear & Greed Index
📊 Current Value: 28
📈 Classification: Fear
💡 Recommendation: Buy - Market sentiment is fearful, good long-term entry point
```

## 🛠️ Troubleshooting

**Bot won't start?**
- Check Robinhood credentials in `.env`
- Verify internet connection
- Review logs in `logs/` folder

**Dashboard not loading?**
- Ensure Streamlit is installed: `pip install streamlit`
- Check port 8501 is available
- Try: `streamlit run dashboard/enhanced_app.py`

**Telegram bot not responding?**
- Verify bot token and chat ID in `.env`
- Check bot is running (look for startup message)
- Send `/start` command to initialize

## 📚 Next Steps

1. ✅ Read `TRADING_STRATEGY.txt` for detailed strategy
2. ✅ Review `README_ENHANCED.md` for full documentation
3. ✅ Customize settings in `.env` to match your risk tolerance
4. ✅ Monitor the bot through dashboard and Telegram
5. ✅ Review trades and adjust strategy as needed

---

**Ready to start? Run `python main.py` and `python run_enhanced_dashboard.py`**

Good luck with your long-term investing! 📈💰
