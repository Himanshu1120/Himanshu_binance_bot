#!/usr/bin/env python3
"""
TWAP (Time-Weighted Average Price) Strategy Module

TWAP breaks large orders into smaller chunks executed over a time period
to minimize market impact and achieve average execution price.

Usage:
    python src/advanced/twap.py <SYMBOL> <SIDE> <TOTAL_QUANTITY> <DURATION_MINUTES> <NUM_ORDERS>
    
Example:
    python src/advanced/twap.py BTCUSDT BUY 0.1 30 10
    (Splits 0.1 BTC into 10 orders over 30 minutes)
"""

import sys
import time
import logging
from pathlib import Path
from datetime import datetime, timedelta

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from binance.exceptions import BinanceAPIException, BinanceOrderException
from src.client_wrapper import BinanceClientWrapper
from config import log_config

logger = log_config.setup_logging()


class TWAPExecutor:
    """Execute TWAP (Time-Weighted Average Price) orders."""
    
    def __init__(self):
        """Initialize TWAP executor."""
        self.client_wrapper = BinanceClientWrapper()
        self.client = self.client_wrapper.client
        logger.info("TWAPExecutor initialized")
    
    def execute_twap(self, symbol, side, total_quantity, 
                     duration_minutes, num_orders):
        """
        Execute a TWAP strategy by splitting orders over time.
        
        Args:
            symbol (str): Trading pair
            side (str): Order side (BUY/SELL)
            total_quantity (float): Total quantity to trade
            duration_minutes (int): Duration to spread orders over (minutes)
            num_orders (int): Number of orders to split into
            
        Returns:
            list: Executed orders
        """
        logger.info(f"Starting TWAP execution for {symbol}")
        logger.info(
            f"Total: {total_quantity}, Duration: {duration_minutes}min, "
            f"Orders: {num_orders}"
        )
        
        
        quantity_per_order = total_quantity / num_orders
        interval_seconds = (duration_minutes * 60) / num_orders
        
        logger.info(
            f"Each order: {quantity_per_order:.8f} {symbol}, "
            f"Interval: {interval_seconds:.1f}s"
        )
        
        
        try:
            self.client_wrapper.validate_order_params(
                symbol, side, quantity_per_order
            )
        except Exception as e:
            logger.error(f"Validation failed: {e}")
            raise
        
        
        initial_balance = self.client_wrapper.check_balance()
        current_price = self.client_wrapper.get_current_price(symbol)
        estimated_total_cost = total_quantity * current_price
        
        logger.info(f"Current price: {current_price}")
        logger.info(
            f"Estimated total cost: {estimated_total_cost:.2f} USDT"
        )
        logger.info(f"Available balance: {initial_balance:.2f} USDT")
        
        if side == 'BUY' and estimated_total_cost > initial_balance * 0.9:
            logger.warning(
                "Total cost may exceed available balance. "
                "Consider reducing quantity or using leverage."
            )
        
        qty_precision = self.client_wrapper.get_quantity_precision(symbol)
        quantity_per_order = round(quantity_per_order, qty_precision)
        
        executed_orders = []
        start_time = datetime.now()
        
        for i in range(num_orders):
            try:
                order_num = i + 1
                current_time = datetime.now()
                elapsed = (current_time - start_time).total_seconds()
                
                logger.info(
                    f"\n{'='*50}"
                )
                logger.info(
                    f"Executing TWAP order {order_num}/{num_orders}"
                )
                logger.info(
                    f"Elapsed time: {elapsed:.1f}s / "
                    f"{duration_minutes * 60}s"
                )
                
                # Get fresh price before each order
                current_price = self.client_wrapper.get_current_price(symbol)
                logger.info(f"Current market price: {current_price}")
                
                # Place market order
                order = self.client.futures_create_order(
                    symbol=symbol,
                    side=side,
                    type='MARKET',
                    quantity=quantity_per_order
                )
                
                executed_orders.append(order)
                
                # Calculate average price so far
                total_qty = sum(
                    float(o.get('executedQty', 0)) for o in executed_orders
                )
                
                # Extract fill prices from orders
                avg_price = self._calculate_average_fill_price(executed_orders)
                
                logger.info(
                    f"Order {order_num} filled! "
                    f"ID: {order['orderId']}, "
                    f"Qty: {order.get('executedQty', quantity_per_order)}"
                )
                logger.info(
                    f"Running average price: {avg_price:.2f}, "
                    f"Total filled: {total_qty:.8f}"
                )
                
                # Wait for next interval (unless last order)
                if i < num_orders - 1:
                    logger.info(
                        f"Waiting {interval_seconds:.1f}s until next order..."
                    )
                    time.sleep(interval_seconds)
                
            except BinanceOrderException as e:
                logger.error(
                    f"Order {order_num} failed: {e.message} (Code: {e.code})"
                )
                # Continue with remaining orders
                continue
                
            except Exception as e:
                logger.error(
                    f"Unexpected error on order {order_num}: {str(e)}"
                )
                # Continue with remaining orders
                continue
        
        # Final summary
        end_time = datetime.now()
        total_duration = (end_time - start_time).total_seconds()
        
        logger.info(f"\n{'='*60}")
        logger.info("TWAP Execution Complete")
        logger.info(f"{'='*60}")
        logger.info(f"Total orders executed: {len(executed_orders)}/{num_orders}")
        logger.info(f"Total duration: {total_duration:.1f}s")
        
        if executed_orders:
            final_avg_price = self._calculate_average_fill_price(executed_orders)
            total_filled = sum(
                float(o.get('executedQty', 0)) for o in executed_orders
            )
            logger.info(f"Total quantity filled: {total_filled:.8f}")
            logger.info(f"Average execution price: {final_avg_price:.2f}")
            logger.info(
                f"Total cost: {total_filled * final_avg_price:.2f} USDT"
            )
        
        return executed_orders
    
    def _calculate_average_fill_price(self, orders):
        """
        Calculate volume-weighted average fill price.
        
        Args:
            orders (list): List of executed orders
            
        Returns:
            float: Average fill price
        """
        total_value = 0
        total_qty = 0
        
        for order in orders:
            qty = float(order.get('executedQty', 0))
            
            
            if 'avgPrice' in order:
                price = float(order['avgPrice'])
            elif 'price' in order and order['price']:
                price = float(order['price'])
            else:
                
                try:
                    price = self.client_wrapper.get_current_price(
                        order['symbol']
                    )
                except:
                    price = 0
            
            total_value += qty * price
            total_qty += qty
        
        if total_qty > 0:
            return total_value / total_qty
        return 0


def main():
    """Main entry point for CLI execution."""
    if len(sys.argv) != 6:
        print("Usage: python twap.py <SYMBOL> <SIDE> <TOTAL_QUANTITY> <DURATION_MINUTES> <NUM_ORDERS>")
        print("Example: python twap.py BTCUSDT BUY 0.1 30 10")
        print("  (Splits 0.1 BTC into 10 orders over 30 minutes)")
        sys.exit(1)
    
    symbol = sys.argv[1].upper()
    side = sys.argv[2].upper()
    
    try:
        total_quantity = float(sys.argv[3])
        duration_minutes = int(sys.argv[4])
        num_orders = int(sys.argv[5])
    except ValueError as e:
        logger.error(f"Invalid numeric input: {e}")
        sys.exit(1)
    
    # Validation
    if num_orders <= 0:
        print("Error: Number of orders must be positive")
        sys.exit(1)
    
    if duration_minutes <= 0:
        print("Error: Duration must be positive")
        sys.exit(1)
    
    if total_quantity <= 0:
        print("Error: Quantity must be positive")
        sys.exit(1)
    
    # Confirmation
    print(f"\n{'='*60}")
    print("TWAP Order Configuration")
    print(f"{'='*60}")
    print(f"Symbol: {symbol}")
    print(f"Side: {side}")
    print(f"Total Quantity: {total_quantity}")
    print(f"Duration: {duration_minutes} minutes")
    print(f"Number of Orders: {num_orders}")
    print(f"Quantity per Order: {total_quantity / num_orders:.8f}")
    print(f"Interval: {(duration_minutes * 60) / num_orders:.1f} seconds")
    print(f"{'='*60}\n")
    
    response = input("Proceed with TWAP execution? (yes/no): ")
    if response.lower() != 'yes':
        print("TWAP execution cancelled")
        sys.exit(0)
    
    # Execute TWAP
    executor = TWAPExecutor()
    
    try:
        orders = executor.execute_twap(
            symbol, side, total_quantity, duration_minutes, num_orders
        )
        
        print(f"\n{'='*60}")
        print(f"TWAP Execution Summary")
        print(f"{'='*60}")
        print(f"Successfully executed: {len(orders)} orders")
        
        if orders:
            avg_price = executor._calculate_average_fill_price(orders)
            total_qty = sum(float(o.get('executedQty', 0)) for o in orders)
            print(f"Total quantity: {total_qty:.8f}")
            print(f"Average price: {avg_price:.2f}")
        
        print(f"{'='*60}\n")
        
    except KeyboardInterrupt:
        print("\n\nTWAP execution interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nTWAP execution failed: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
