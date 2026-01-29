#!/usr/bin/env python3
"""
Limit Order Execution Module

This module handles limit order execution on Binance Futures.
Limit orders are placed at a specific price and wait for execution.

Usage:
    python src/limit_orders.py <SYMBOL> <SIDE> <QUANTITY> <PRICE>
    
Example:
    python src/limit_orders.py BTCUSDT BUY 0.001 95000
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


class LimitOrderExecutor:
    """Execute limit orders on Binance Futures."""
    
    def __init__(self):
        """Initialize the limit order executor."""
        self.client_wrapper = BinanceClientWrapper()
        self.client = self.client_wrapper.client
        logger.info("LimitOrderExecutor initialized")
    
    def execute_limit_order(self, symbol, side, quantity, price, 
                           time_in_force='GTC'):
        """
        Execute a limit order.
        
        Args:
            symbol (str): Trading pair (e.g., 'BTCUSDT')
            side (str): Order side ('BUY' or 'SELL')
            quantity (float): Order quantity
            price (float): Limit price
            time_in_force (str): Time in force (GTC, IOC, FOK)
            
        Returns:
            dict: Order response from Binance
        """
        logger.info(
            f"Preparing limit order: {side} {quantity} {symbol} @ {price}"
        )
        
        try:
            # Validate order parameters
            self.client_wrapper.validate_order_params(
                symbol, side, quantity, price
            )
            
            # Get current market price for comparison
            current_price = self.client_wrapper.get_current_price(symbol)
            price_diff_pct = ((price - current_price) / current_price) * 100
            
            logger.info(f"Current market price: {current_price}")
            logger.info(
                f"Limit price is {price_diff_pct:+.2f}% from market"
            )
            
            # Warn if limit price is far from market
            if abs(price_diff_pct) > 5:
                logger.warning(
                    f"Limit price is {abs(price_diff_pct):.2f}% away from "
                    f"market - order may not fill soon"
                )
            
            # Check balance
            estimated_cost = quantity * price
            available_balance = self.client_wrapper.check_balance()
            logger.info(
                f"Estimated cost: {estimated_cost:.2f} USDT, "
                f"Available: {available_balance:.2f} USDT"
            )
            
            # Round to valid precisions
            price_precision = self.client_wrapper.get_price_precision(symbol)
            qty_precision = self.client_wrapper.get_quantity_precision(symbol)
            
            price = round(price, price_precision)
            quantity = round(quantity, qty_precision)
            
            logger.info(
                f"Placing limit order: {side} {quantity} {symbol} @ {price} "
                f"(TIF: {time_in_force})"
            )
            
            # Place limit order
            order = self.client.futures_create_order(
                symbol=symbol,
                side=side,
                type='LIMIT',
                timeInForce=time_in_force,
                quantity=quantity,
                price=price
            )
            
            logger.info(
                f"Limit order placed successfully! "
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
    
    def cancel_order(self, symbol, order_id):
        """
        Cancel an existing order.
        
        Args:
            symbol (str): Trading pair
            order_id (int): Order ID to cancel
            
        Returns:
            dict: Cancellation response
        """
        try:
            logger.info(f"Cancelling order {order_id} for {symbol}")
            
            result = self.client.futures_cancel_order(
                symbol=symbol,
                orderId=order_id
            )
            
            logger.info(f"Order {order_id} cancelled successfully")
            return result
            
        except BinanceAPIException as e:
            logger.error(f"Failed to cancel order: {e}")
            raise
    
    def get_open_orders(self, symbol=None):
        """
        Get all open orders.
        
        Args:
            symbol (str, optional): Filter by symbol
            
        Returns:
            list: List of open orders
        """
        try:
            if symbol:
                orders = self.client.futures_get_open_orders(symbol=symbol)
                logger.info(
                    f"Found {len(orders)} open orders for {symbol}"
                )
            else:
                orders = self.client.futures_get_open_orders()
                logger.info(f"Found {len(orders)} total open orders")
            
            return orders
            
        except BinanceAPIException as e:
            logger.error(f"Failed to fetch open orders: {e}")
            raise


def main():
    """Main entry point for CLI execution."""
    if len(sys.argv) != 5:
        print("Usage: python limit_orders.py <SYMBOL> <SIDE> <QUANTITY> <PRICE>")
        print("Example: python limit_orders.py BTCUSDT BUY 0.001 95000")
        sys.exit(1)
    
    symbol = sys.argv[1].upper()
    side = sys.argv[2].upper()
    
    try:
        quantity = float(sys.argv[3])
        price = float(sys.argv[4])
    except ValueError as e:
        logger.error(f"Invalid numeric input: {e}")
        sys.exit(1)
    
    # Execute order
    executor = LimitOrderExecutor()
    
    try:
        order = executor.execute_limit_order(symbol, side, quantity, price)
        print(f"\n{'='*50}")
        print(f"Limit Order Placed Successfully!")
        print(f"{'='*50}")
        print(f"Order ID: {order['orderId']}")
        print(f"Symbol: {order['symbol']}")
        print(f"Side: {order['side']}")
        print(f"Quantity: {order['origQty']}")
        print(f"Price: {order['price']}")
        print(f"Status: {order['status']}")
        print(f"{'='*50}\n")
        print("Monitor order status with: python src/limit_orders.py --status")
    except Exception as e:
        print(f"\nOrder placement failed: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
