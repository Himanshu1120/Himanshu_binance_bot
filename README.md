<<<<<<< HEAD
# Himanshu_binance_bot
=======
# Binance Futures Trading Bot

A professional CLI-based trading bot for Binance USDT-M Futures with support for basic and advanced order types, comprehensive logging, and robust error handling.

## Features

### Core Orders (Mandatory)
- **Market Orders**: Execute immediate trades at current market price
- **Limit Orders**: Place orders at specific price levels with customizable time-in-force

### Advanced Orders (High Priority)
- **OCO (One-Cancels-the-Other)**: Simultaneously place take-profit and stop-loss orders
- **TWAP (Time-Weighted Average Price)**: Split large orders into smaller chunks over time to minimize market impact
- **Grid Trading Strategy**: Automated buy-low/sell-high strategy within a defined price range

### Additional Features
- Comprehensive input validation (symbol, quantity, price thresholds)
- Real-time balance checking
- Precise tick size and lot size handling
- Structured logging with timestamps
- Error tracking and exception handling
- Testnet support for safe testing

## Project Structure

```
binance-futures-bot/
│
├── src/
│   ├── market_orders.py       # Market order execution
│   ├── limit_orders.py         # Limit order execution
│   ├── client_wrapper.py       # Binance API wrapper with utilities
│   │
│   └── advanced/
│       ├── oco.py              # OCO order implementation
│       ├── twap.py             # TWAP strategy
│       └── grid_strategy.py    # Grid trading strategy
│
├── config/
│   └── settings.py             # Configuration and logging setup
│
├── logs/
│   └── bot.log                 # Application logs (auto-generated)
│
├── .env.example                # Environment variables template
├── .gitignore                  # Git ignore rules
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Prerequisites

- Python 3.8 or higher
- Binance Futures account (testnet or production)
- API keys with Futures trading permissions

## Installation
### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd binance-futures-bot
```
### 2. Create Virtual Environment
```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure API Credentials

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env with your credentials
nano .env  # or use any text editor
```

**.env Configuration:**

```env
# Binance API Configuration
BINANCE_API_KEY=your_api_key_here
BINANCE_SECRET_KEY=your_secret_key_here

# Trading Configuration
TRADING_MODE=testnet  # Options: testnet, production
MAX_POSITION_SIZE=1000  # Maximum position size in USDT

# Logging
LOG_LEVEL=INFO  # Options: DEBUG, INFO, WARNING, ERROR
LOG_FILE=logs/bot.log
```

## Getting API Keys

### Testnet (Recommended for Testing)

1. Visit [Binance Testnet](https://testnet.binancefuture.com/)
2. Log in with GitHub/Google
3. Navigate to API Keys section
4. Generate new API key and secret
5. Enable Futures trading permissions

### Production (Use with Caution)

1. Visit [Binance](https://www.binance.com/)
2. Log in to your account
3. Go to API Management
4. Create new API key
5. Enable "Enable Futures" permission
6. Restrict API to your IP address (recommended)


## Usage

### Basic Orders

#### Market Orders

Execute immediate trades at current market price:

```bash
python src/market_orders.py <SYMBOL> <SIDE> <QUANTITY>
```

**Examples:**

```bash
# Buy 0.001 BTC at market price
python src/market_orders.py BTCUSDT BUY 0.001

# Sell 0.002 ETH at market price
python src/market_orders.py ETHUSDT SELL 0.002
```

#### Limit Orders

Place orders at specific price levels:

```bash
python src/limit_orders.py <SYMBOL> <SIDE> <QUANTITY> <PRICE>
```

**Examples:**

```bash
# Buy 0.001 BTC at $95,000
python src/limit_orders.py BTCUSDT BUY 0.001 95000

# Sell 0.5 ETH at $3,500
python src/limit_orders.py ETHUSDT SELL 0.5 3500
```

### Advanced Orders

#### OCO (One-Cancels-the-Other)

Place take-profit and stop-loss orders simultaneously:

```bash
python src/advanced/oco.py <SYMBOL> <SIDE> <QUANTITY> <TP_PRICE> <STOP_PRICE> <STOP_LIMIT_PRICE>
```

**Example:**

```bash
# Close long position with TP at 98k and SL at 94k
python src/advanced/oco.py BTCUSDT SELL 0.001 98000 94000 93900
```

**Parameters:**
- `TP_PRICE`: Take profit limit price
- `STOP_PRICE`: Stop trigger price
- `STOP_LIMIT_PRICE`: Limit price when stop is triggered

#### TWAP (Time-Weighted Average Price)

Split large orders into smaller chunks over time:

```bash
python src/advanced/twap.py <SYMBOL> <SIDE> <TOTAL_QUANTITY> <DURATION_MINUTES> <NUM_ORDERS>
```

**Example:**

```bash
# Buy 0.1 BTC split into 10 orders over 30 minutes
python src/advanced/twap.py BTCUSDT BUY 0.1 30 10
```

**Use Cases:**
- Minimize market impact for large orders
- Achieve better average execution price
- Avoid slippage on illiquid pairs

#### Grid Trading Strategy

Automated buy-low/sell-high within a price range:

```bash
python src/advanced/grid_strategy.py <SYMBOL> <LOWER_PRICE> <UPPER_PRICE> <NUM_GRIDS> <QUANTITY_PER_GRID>
```

**Example:**

```bash
# Create 10 grid levels between 90k-100k with 0.001 BTC each
python src/advanced/grid_strategy.py BTCUSDT 90000 100000 10 0.001
```

**How It Works:**
1. Places buy orders below current price
2. Places sell orders above current price
3. When buy order fills, places sell order at same level
4. When sell order fills, places buy order at same level
5. Profits from price oscillations

## Logging

All bot activities are logged to `logs/bot.log` with the following information:

- Timestamps for all events
- Order placements and executions
- API responses
- Balance checks
- Error traces with full exception details
- Price validations

**Log Format:**
```
2025-01-28 14:30:25 - module_name - INFO - Market order executed successfully! Order ID: 12345
```

**View Logs:**

```bash
# View entire log file
cat logs/bot.log

# View last 50 lines
tail -n 50 logs/bot.log

# Follow log in real-time
tail -f logs/bot.log
```

## Input Validation

The bot validates all inputs before placing orders:

### Symbol Validation
- Checks if symbol exists on Binance Futures
- Retrieves symbol-specific trading rules

### Quantity Validation
- Minimum quantity requirements
- Maximum quantity limits
- Step size compliance (lot size filter)
- Automatic rounding to valid precision

### Price Validation
- Minimum/maximum price bounds
- Tick size compliance (price filter)
- Market price comparison and warnings

### Balance Validation
- Checks available USDT balance
- Warns if insufficient funds
- Calculates estimated costs

## Error Handling

The bot handles various error scenarios:

- **BinanceAPIException**: API-level errors (rate limits, permissions)
- **BinanceOrderException**: Order-specific errors (invalid params, insufficient balance)
- **Connection Errors**: Network issues, timeouts
- **Validation Errors**: Invalid input parameters

All errors are logged with full stack traces for debugging.

## Best Practices

### 1. Always Test on Testnet First

```bash
# Ensure .env has TRADING_MODE=testnet
python src/market_orders.py BTCUSDT BUY 0.001
```

### 2. Start with Small Quantities

Test with minimal quantities to understand bot behavior:

```bash
# Small test order
python src/market_orders.py BTCUSDT BUY 0.001
```

### 3. Monitor Logs

Keep an eye on `logs/bot.log` during execution:

```bash
tail -f logs/bot.log
```

### 4. Use Limit Orders for Better Prices

Limit orders often get better fills than market orders:

```bash
# Check current price first, then place limit order slightly better
python src/limit_orders.py BTCUSDT BUY 0.001 <price>
```

### 5. Set Reasonable Grid Ranges

For grid trading, use ranges where price actually oscillates:

```bash
# Check 24h high/low, then set grid within that range
python src/advanced/grid_strategy.py BTCUSDT <low> <high> 10 0.001
```

## Troubleshooting

### API Key Errors

```
Error: API credentials not found
```

**Solution:** Ensure `.env` file exists with valid API keys.

### Permission Errors

```
Error: This action is not authorized for this account
```

**Solution:** Enable Futures trading permission for your API key.

### Insufficient Balance

```
Error: Account has insufficient balance
```

**Solution:** Deposit USDT or reduce order quantity.

### Invalid Symbol

```
Error: Symbol BTCUSD not found
```

**Solution:** Use correct Futures symbols (e.g., BTCUSDT, ETHUSDT).

### Rate Limit Errors

```
Error: Rate limit exceeded
```

**Solution:** Reduce order frequency. The bot includes delays, but aggressive manual usage may still hit limits.

## Advanced Configuration

### Custom Logging Levels

Edit `.env`:

```env
LOG_LEVEL=DEBUG  # More detailed logs
LOG_LEVEL=WARNING  # Only warnings and errors
```

### Production Mode

**⚠️ Warning:** Only use production mode after thorough testing!

```env
TRADING_MODE=production
```

### Adjust Rate Limiting

Modify sleep intervals in the code:

```python
# In grid_strategy.py
time.sleep(0.1)  # Increase to avoid rate limits
```

## Bonus: Fear & Greed Index Integration

To integrate sentiment analysis using the Fear & Greed Index:

### Implementation Approach

1. **Fetch Index Data:**

```python
import requests

def get_fear_greed_index():
    """Fetch current Fear & Greed Index."""
    url = "https://api.alternative.me/fng/"
    response = requests.get(url)
    data = response.json()
    return int(data['data'][0]['value'])
```

2. **Trading Logic:**

```python
def should_enter_trade(index_value):
    """
    Determine if conditions favor entering a trade.
    
    Index ranges:
    - 0-25: Extreme Fear (consider buying)
    - 25-45: Fear (cautious buying)
    - 45-55: Neutral
    - 55-75: Greed (consider selling)
    - 75-100: Extreme Greed (strong selling signal)
    """
    if index_value < 25:
        return 'BUY', 'Extreme Fear'
    elif index_value > 75:
        return 'SELL', 'Extreme Greed'
    return None, 'Neutral'
```

3. **Integration with Grid Strategy:**

Adjust grid bounds based on sentiment:

```python
# In grid_strategy.py
index = get_fear_greed_index()
if index < 30:
    # Widen grid range in extreme fear (expect bigger moves)
    range_multiplier = 1.2
elif index > 70:
    # Tighten grid in extreme greed (expect reversal)
    range_multiplier = 0.8
```

## Contributing

This project is for educational purposes. Contributions welcome:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Disclaimer

⚠️ **Important:** This bot is for educational purposes only. 

- Cryptocurrency trading involves substantial risk
- Past performance does not guarantee future results
- Never trade with money you cannot afford to lose
- Always test on testnet before using real funds
- The authors are not responsible for any trading losses

## License

MIT License - See LICENSE file for details

## Support

For issues or questions:

1. Check the logs: `logs/bot.log`
2. Review Binance API docs: https://binance-docs.github.io/apidocs/futures/en/
3. Open an issue on GitHub

## Acknowledgments

- Binance for providing comprehensive API documentation
- python-binance library maintainers
- Open-source trading community

---

>>>>>>> 8088bcf (Initial commit)
