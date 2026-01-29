#!/usr/bin/env python3
"""
Test runner for Binance Futures Bot

This script helps test various bot functionalities safely.
Always run tests on testnet first!
"""

import sys
import time
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from config import log_config, binance_config

logger = log_config.setup_logging()


def print_header(title):
    """Print formatted header."""
    print(f"\n{'='*60}")
    print(f" {title}")
    print(f"{'='*60}\n")


def test_configuration():
    """Test configuration and API connectivity."""
    print_header("Testing Configuration")
    
    try:
        # Check trading mode
        mode = binance_config.trading_mode
        print(f"✓ Trading Mode: {mode.upper()}")
        
        if mode != 'testnet':
            print("\n⚠️  WARNING: Not running on testnet!")
            print("   It's highly recommended to test on testnet first.")
            response = input("\n   Continue anyway? (yes/no): ")
            if response.lower() != 'yes':
                return False
        
        # Validate credentials
        binance_config.validate_credentials()
        print("✓ API credentials found")
        
        # Test connection
        from client_wrapper import BinanceClientWrapper
        client = BinanceClientWrapper()
        
        balance = client.check_balance()
        print(f"✓ API connection successful")
        print(f"✓ Available balance: {balance:.2f} USDT")
        
        # Get BTC price
        btc_price = client.get_current_price('BTCUSDT')
        print(f"✓ Current BTCUSDT price: {btc_price:.2f}")
        
        return True
        
    except Exception as e:
        print(f"✗ Configuration test failed: {str(e)}")
        return False


def test_market_order():
    """Test market order functionality."""
    print_header("Testing Market Orders")
    
    print("Market order test would execute: BUY 0.001 BTCUSDT")
    print("This will place a real order on your account.")
    
    response = input("\nProceed with market order test? (yes/no): ")
    if response.lower() != 'yes':
        print("Market order test skipped")
        return
    
    try:
        from market_orders import MarketOrderExecutor
        
        executor = MarketOrderExecutor()
        order = executor.execute_market_order('BTCUSDT', 'BUY', 0.001)
        
        print("\n✓ Market order test passed!")
        print(f"  Order ID: {order['orderId']}")
        print(f"  Status: {order['status']}")
        
    except Exception as e:
        print(f"\n✗ Market order test failed: {str(e)}")


def test_limit_order():
    """Test limit order functionality."""
    print_header("Testing Limit Orders")
    
    try:
        from client_wrapper import BinanceClientWrapper
        from limit_orders import LimitOrderExecutor
        
        client = BinanceClientWrapper()
        current_price = client.get_current_price('BTCUSDT')
        
        # Place limit order 5% below market
        limit_price = current_price * 0.95
        
        print(f"Limit order test would execute:")
        print(f"  BUY 0.001 BTCUSDT at {limit_price:.2f}")
        print(f"  (Current price: {current_price:.2f})")
        
        response = input("\nProceed with limit order test? (yes/no): ")
        if response.lower() != 'yes':
            print("Limit order test skipped")
            return
        
        executor = LimitOrderExecutor()
        order = executor.execute_limit_order('BTCUSDT', 'BUY', 0.001, limit_price)
        
        print("\n✓ Limit order test passed!")
        print(f"  Order ID: {order['orderId']}")
        print(f"  Status: {order['status']}")
        
        # Ask if user wants to cancel
        response = input("\nCancel this test order? (yes/no): ")
        if response.lower() == 'yes':
            executor.cancel_order('BTCUSDT', order['orderId'])
            print("✓ Order cancelled")
        
    except Exception as e:
        print(f"\n✗ Limit order test failed: {str(e)}")


def run_all_tests():
    """Run all tests sequentially."""
    print_header("Binance Futures Bot - Test Suite")
    
    print("This will test all bot functionalities.")
    print("Tests may place real orders on your account.")
    print("\n⚠️  Make sure you're on TESTNET before proceeding!")
    
    response = input("\nRun all tests? (yes/no): ")
    if response.lower() != 'yes':
        print("Tests cancelled")
        return
    
    # Run tests
    tests = [
        ("Configuration", test_configuration),
        ("Market Orders", test_market_order),
        ("Limit Orders", test_limit_order),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            if test_func():
                results.append((test_name, True))
            else:
                results.append((test_name, False))
        except Exception as e:
            logger.error(f"Test {test_name} failed: {e}")
            results.append((test_name, False))
        
        time.sleep(1)
    
    # Print results
    print_header("Test Results")
    
    for test_name, passed in results:
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"{status}: {test_name}")
    
    passed_count = sum(1 for _, p in results if p)
    total_count = len(results)
    
    print(f"\nTotal: {passed_count}/{total_count} tests passed")


def main():
    """Main menu."""
    print_header("Binance Futures Bot - Test Runner")
    
    print("Select a test to run:")
    print("1. Test Configuration & Connectivity")
    print("2. Test Market Orders")
    print("3. Test Limit Orders")
    print("4. Run All Tests")
    print("5. Exit")
    
    choice = input("\nEnter choice (1-5): ")
    
    if choice == '1':
        test_configuration()
    elif choice == '2':
        test_market_order()
    elif choice == '3':
        test_limit_order()
    elif choice == '4':
        run_all_tests()
    elif choice == '5':
        print("Exiting...")
        return
    else:
        print("Invalid choice")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nTests interrupted by user")
    except Exception as e:
        logger.error(f"Test runner error: {e}", exc_info=True)
        print(f"\nError: {str(e)}")
