# Quick Start Guide

## 5-Minute Setup

### 1. Get Testnet API Keys (2 minutes)

1. Visit https://testnet.binancefuture.com/
2. Login with GitHub or Google
3. Click "API Key" in top right
4. Generate new API key
5. Copy both API Key and Secret Key

### 2. Configure Bot (1 minute)

```bash
# Clone/download the project
cd binance-futures-bot

# Copy environment template
cp .env.example .env

# Edit .env with your keys
nano .env
```

Paste your keys:
```
BINANCE_API_KEY=your_key_here
BINANCE_SECRET_KEY=your_secret_here
TRADING_MODE=testnet
```

### 3. Install Dependencies (1 minute)

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # On Linux/Mac
# OR
venv\Scripts\activate  # On Windows

# Install packages
pip install -r requirements.txt
```

### 4. Run Your First Trade (1 minute)

```bash
# Check balance and connection
python test_runner.py

# Place a small market order
python src/market_orders.py BTCUSDT BUY 0.001

# Check the logs
cat logs/bot.log
```

## Common First Commands

```bash
# Market Orders
python src/market_orders.py BTCUSDT BUY 0.001
python src/market_orders.py ETHUSDT SELL 0.01

# Limit Orders  
python src/limit_orders.py BTCUSDT BUY 0.001 95000
python src/limit_orders.py ETHUSDT SELL 0.01 3500

# TWAP (split into 5 orders over 10 minutes)
python src/advanced/twap.py BTCUSDT BUY 0.01 10 5

# Grid Trading (10 levels from 90k-100k)
python src/advanced/grid_strategy.py BTCUSDT 90000 100000 10 0.001

# OCO (take profit at 98k, stop at 94k)
python src/advanced/oco.py BTCUSDT SELL 0.001 98000 94000 93900
```

## Troubleshooting

### "API credentials not found"
→ Make sure .env file exists with your keys

### "Invalid symbol"
→ Use BTCUSDT, ETHUSDT (with USDT, not USD)

### "Insufficient balance"
→ Get testnet funds from faucet at testnet.binancefuture.com

### "Rate limit exceeded"
→ Wait a minute and try again

## Next Steps

1. Read the full [README.md](README.md)
2. Test different order types
3. Monitor logs: `tail -f logs/bot.log`
4. Create your report using [REPORT_TEMPLATE.md](REPORT_TEMPLATE.md)
5. Take screenshots for documentation

## Safety Reminders

✅ Always test on testnet first  
✅ Start with tiny quantities  
✅ Monitor logs for errors  
✅ Never commit .env to git  
✅ Keep API keys secure  

## Getting Help

- Check logs: `logs/bot.log`
- Review Binance docs: https://binance-docs.github.io/apidocs/futures/en/
- Re-read README.md for detailed info

Happy trading! 🚀
