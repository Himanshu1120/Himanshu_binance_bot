from binance.client import Client

# ⚠️ REPLACE THESE WITH YOUR ACTUAL KEYS ⚠️
BINANCE_API_KEY = "uuhRAcvmG2WnHujpKzNnI89dw9nhas3fDUD3N5WgtJpDz7rMJq1Fb2KwP3tfY74S"  # Example - use YOUR key
BINANCE_SECRET_KEY = "kMXD67JdX2hfDA75dxJjCtlgzaoySQ3nolTaVaTH2HW1ZMRyMbNfaTkKUYeptGiN"  # Example - use YOUR secret

print("Testing connection to Binance Testnet...")
print(f"Key (first 10 chars): {BINANCE_API_KEY[:10]}...")
print(f"Key length: {len(BINANCE_API_KEY)} chars")

try:
    # Method 1: Using testnet=True flag
    client = Client(BINANCE_API_KEY, BINANCE_SECRET_KEY, testnet=True)
    
    # Test server time first (no authentication needed)
    server_time = client.get_server_time()
    print(f"✅ Server time test passed: {server_time['serverTime']}")
    
    # Test futures connection
    account = client.futures_account()
    print("✅ SUCCESS! Connected to Testnet")
    print(f"Account Balance: {account['availableBalance']}")
    print(f"Can Trade: {account['canTrade']}")
    
    # Test getting ticker
    ticker = client.futures_symbol_ticker(symbol='BTCUSDT')
    print(f"BTC Price: {ticker['price']}")
    
except Exception as e:
    print(f"\n❌ ERROR: {type(e).__name__}: {e}")
    
    if "format invalid" in str(e):
        print("\n🔴 CRITICAL: Your API key is invalid!")
        print(f"Current key: '{BINANCE_API_KEY}'")
        print("This is a PLACEHOLDER - not a real key!")
        print("\n🔧 ACTION REQUIRED:")
        print("1. Visit: https://testnet.binancefuture.com")
        print("2. Create REAL API keys")
        print("3. Copy-paste them into this script")