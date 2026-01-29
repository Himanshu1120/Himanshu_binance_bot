#!/usr/bin/env python3
"""
Market Order Execution Module

This module handles market order execution on Binance Futures.
Market orders are executed immediately at the best available price.

Usage:
    python src/market_orders.py <SYMBOL> <SIDE> <QUANTITY>
    
Example:
    python src/market_orders.py BTCUSDT BUY 0.001
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))


import logging
from binance.exceptions import BinanceAPIException, BinanceOrderException
from client_wrapper import BinanceClientWrapper
from config import log_config

# Setup logging
logger = log_config.setup_logging()


class MarketOrderExecutor:
    """Execute market orders on Binance Futures."""
    
    def __init__(self):
        """Initialize the market order executor."""
        self.client_wrapper = BinanceClientWrapper()
        self.client = self.client_wrapper.client
        logger.info("MarketOrderExecutor initialized")
    
    def execute_market_order(self, symbol, side, quantity):
        """
        Execute a market order.
        
        Args:
            symbol (str): Trading pair (e.g., 'BTCUSDT')
            side (str): Order side ('BUY' or 'SELL')
            quantity (float): Order quantity
            
        Returns:
            dict: Order response from Binance
        """
        logger.info(
            f"Preparing market order: {side} {quantity} {symbol}"
        )
        
        try:
            # Validate order parameters
            self.client_wrapper.validate_order_params(symbol, side, quantity)
            
            # Get current price for logging
            current_price = self.client_wrapper.get_current_price(symbol)
            estimated_cost = quantity * current_price
            
            logger.info(
                f"Current {symbol} price: {current_price} USDT"
            )
            logger.info(
                f"Estimated cost: {estimated_cost:.2f} USDT"
            )
            
            # Check balance
            available_balance = self.client_wrapper.check_balance()
            logger.info(f"Available balance: {available_balance:.2f} USDT")
            
            if side == 'BUY' and estimated_cost > available_balance:
                logger.warning(
                    f"Insufficient balance! Required: {estimated_cost:.2f}, "
                    f"Available: {available_balance:.2f}"
                )
                # Don't raise exception - let it fail naturally or proceed with leverage
            
            # Round quantity to valid precision
            qty_precision = self.client_wrapper.get_quantity_precision(symbol)
            quantity = round(quantity, qty_precision)
            
            # Place market order
            logger.info(
                f"Placing market order: {side} {quantity} {symbol}"
            )
            
            order = self.client.futures_create_order(
                symbol=symbol,
                side=side,
                type='MARKET',
                quantity=quantity
            )
            
            logger.info(
                f"Market order executed successfully! "
                f"Order ID: {order['orderId']}"
            )
            logger.info(f"Order details: {order}")
            
            return order
            
        except BinanceOrderException as e:
            logger.error(
                f"Order placement failed: {e.message} (Code: {e.code})"
            )
            raise
        except BinanceAPIException as e:
            logger.error(
                f"Binance API error: {e.message} (Code: {e.code})"
            )
            raise
        except Exception as e:
            logger.error(
                f"Unexpected error during order execution: {str(e)}",
                exc_info=True
            )
            raise
    
    def get_order_status(self, symbol, order_id):
        """
        Check status of an existing order.
        
        Args:
            symbol (str): Trading pair
            order_id (int): Order ID
            
        Returns:
            dict: Order status
        """
        try:
            order = self.client.futures_get_order(
                symbol=symbol,
                orderId=order_id
            )
            logger.info(f"Order {order_id} status: {order['status']}")
            return order
        except BinanceAPIException as e:
            logger.error(f"Failed to fetch order status: {e}")
            raise


def main():
    """Main entry point for CLI execution."""
    if len(sys.argv) != 4:
        print("Usage: python market_orders.py <SYMBOL> <SIDE> <QUANTITY>")
        print("Example: python market_orders.py BTCUSDT BUY 0.001")
        sys.exit(1)
    
    symbol = sys.argv[1].upper()
    side = sys.argv[2].upper()
    
    try:
        quantity = float(sys.argv[3])
    except ValueError:
        logger.error(f"Invalid quantity: {sys.argv[3]}")
        sys.exit(1)
    
    # Execute order
    executor = MarketOrderExecutor()
    
    try:
        order = executor.execute_market_order(symbol, side, quantity)
        print(f"\n{'='*50}")
        print(f"Market Order Executed Successfully!")
        print(f"{'='*50}")
        print(f"Order ID: {order['orderId']}")
        print(f"Symbol: {order['symbol']}")
        print(f"Side: {order['side']}")
        print(f"Quantity: {order['executedQty']}")
        print(f"Status: {order['status']}")
        print(f"{'='*50}\n")
    except Exception as e:
        print(f"\nOrder execution failed: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()