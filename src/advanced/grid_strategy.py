
"""
Grid Trading Strategy Module

Grid trading places multiple buy and sell orders at predetermined price levels,
profiting from price oscillations within a range.

Usage:
    python src/advanced/grid_strategy.py <SYMBOL> <LOWER_PRICE> <UPPER_PRICE> <NUM_GRIDS> <QUANTITY_PER_GRID>
    
Example:
    python src/advanced/grid_strategy.py BTCUSDT 90000 100000 10 0.001
    (Creates 10 grid levels between 90k-100k, each with 0.001 BTC)
"""

import sys
import time
import logging
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from binance.exceptions import BinanceAPIException, BinanceOrderException
from src.client_wrapper import BinanceClientWrapper
from config import log_config

logger = log_config.setup_logging()


class GridTradingStrategy:
    """
    Implement grid trading strategy on Binance Futures.
    
    Grid trading works by:
    1. Defining a price range (lower to upper bound)
    2. Creating equally-spaced price levels (grids)
    3. Placing buy orders below current price and sell orders above
    4. When buy orders fill, place sell orders; when sells fill, place buys
    """
    
    def __init__(self):
        """Initialize grid trading strategy."""
        self.client_wrapper = BinanceClientWrapper()
        self.client = self.client_wrapper.client
        self.active_orders = {}
        logger.info("GridTradingStrategy initialized")
    
    def setup_grid(self, symbol, lower_price, upper_price, 
                   num_grids, quantity_per_grid):
        """
        Set up initial grid of orders.
        
        Args:
            symbol (str): Trading pair
            lower_price (float): Lower bound of grid
            upper_price (float): Upper bound of grid
            num_grids (int): Number of grid levels
            quantity_per_grid (float): Quantity for each grid order
            
        Returns:
            dict: Placed orders by grid level
        """
        logger.info(f"Setting up grid for {symbol}")
        logger.info(
            f"Range: {lower_price} - {upper_price}, "
            f"Grids: {num_grids}, Qty: {quantity_per_grid}"
        )
        
        if lower_price >= upper_price:
            raise ValueError("Lower price must be less than upper price")
        
        if num_grids < 2:
            raise ValueError("Must have at least 2 grid levels")
        
        
        current_price = self.client_wrapper.get_current_price(symbol)
        logger.info(f"Current market price: {current_price}")
        
        if current_price < lower_price or current_price > upper_price:
            logger.warning(
                f"Current price {current_price} is outside grid range "
                f"[{lower_price}, {upper_price}]"
            )
        
       
        price_step = (upper_price - lower_price) / (num_grids - 1)
        grid_levels = [
            lower_price + (i * price_step) for i in range(num_grids)
        ]
        
        logger.info(f"Grid price levels: {grid_levels}")
        
        
        self.client_wrapper.validate_order_params(
            symbol, 'BUY', quantity_per_grid, lower_price
        )
        
        
        price_precision = self.client_wrapper.get_price_precision(symbol)
        qty_precision = self.client_wrapper.get_quantity_precision(symbol)
        
        quantity_per_grid = round(quantity_per_grid, qty_precision)
        
        
        total_buy_orders = sum(1 for level in grid_levels if level < current_price)
        total_capital_needed = total_buy_orders * quantity_per_grid * current_price
        
        available_balance = self.client_wrapper.check_balance()
        logger.info(
            f"Estimated capital needed: {total_capital_needed:.2f} USDT"
        )
        logger.info(f"Available balance: {available_balance:.2f} USDT")
        
        if total_capital_needed > available_balance * 0.9:
            logger.warning(
                "May not have sufficient balance for all buy orders"
            )
        
        placed_orders = {}
        
        for i, price in enumerate(grid_levels):
            price = round(price, price_precision)
            
            try:
                
                if price < current_price:
                    logger.info(
                        f"Placing BUY order at grid level {i+1}: {price}"
                    )
                    
                    order = self.client.futures_create_order(
                        symbol=symbol,
                        side='BUY',
                        type='LIMIT',
                        timeInForce='GTC',
                        quantity=quantity_per_grid,
                        price=price
                    )
                    
                    placed_orders[price] = {
                        'order': order,
                        'side': 'BUY',
                        'grid_level': i + 1
                    }
                    
                    logger.info(
                        f"Buy order placed: ID {order['orderId']}"
                    )
                
                
                elif price > current_price:
                    logger.info(
                        f"Placing SELL order at grid level {i+1}: {price}"
                    )
                    
                    order = self.client.futures_create_order(
                        symbol=symbol,
                        side='SELL',
                        type='LIMIT',
                        timeInForce='GTC',
                        quantity=quantity_per_grid,
                        price=price
                    )
                    
                    placed_orders[price] = {
                        'order': order,
                        'side': 'SELL',
                        'grid_level': i + 1
                    }
                    
                    logger.info(
                        f"Sell order placed: ID {order['orderId']}"
                    )
                
                else:
                    logger.info(
                        f"Skipping grid level {i+1} at current price {price}"
                    )
                
                
                time.sleep(0.1)
                
            except BinanceOrderException as e:
                logger.error(
                    f"Failed to place order at {price}: "
                    f"{e.message} (Code: {e.code})"
                )
            except Exception as e:
                logger.error(
                    f"Unexpected error placing order at {price}: {str(e)}"
                )
        
        self.active_orders = placed_orders
        
        logger.info(
            f"Grid setup complete! Placed {len(placed_orders)} orders"
        )
        
        return placed_orders
    
    def monitor_and_rebalance(self, symbol, grid_levels, quantity_per_grid):
        """
        Monitor grid orders and rebalance when filled.
        
        Args:
            symbol (str): Trading pair
            grid_levels (list): List of grid price levels
            quantity_per_grid (float): Quantity per grid order
        """
        logger.info("Starting grid monitoring and rebalancing...")
        
        price_precision = self.client_wrapper.get_price_precision(symbol)
        qty_precision = self.client_wrapper.get_quantity_precision(symbol)
        
        while True:
            try:
                current_price = self.client_wrapper.get_current_price(symbol)
                
                for price, order_info in list(self.active_orders.items()):
                    order_id = order_info['order']['orderId']
                    
                    try:
                        
                        order_status = self.client.futures_get_order(
                            symbol=symbol,
                            orderId=order_id
                        )
                        
                        if order_status['status'] == 'FILLED':
                            filled_side = order_info['side']
                            grid_level = order_info['grid_level']
                            
                            logger.info(
                                f"Grid order filled! "
                                f"Level {grid_level}, Side: {filled_side}, "
                                f"Price: {price}"
                            )
                            
                            del self.active_orders[price]
                            
                            
                            opposite_side = 'SELL' if filled_side == 'BUY' else 'BUY'
                            
                            logger.info(
                                f"Placing {opposite_side} order at {price}"
                            )
                            
                            new_order = self.client.futures_create_order(
                                symbol=symbol,
                                side=opposite_side,
                                type='LIMIT',
                                timeInForce='GTC',
                                quantity=round(quantity_per_grid, qty_precision),
                                price=round(price, price_precision)
                            )
                            
                            # Add to active orders
                            self.active_orders[price] = {
                                'order': new_order,
                                'side': opposite_side,
                                'grid_level': grid_level
                            }
                            
                            logger.info(
                                f"Rebalance order placed: ID {new_order['orderId']}"
                            )
                        
                    except Exception as e:
                        logger.error(
                            f"Error checking order {order_id}: {str(e)}"
                        )
                
                # Log status
                buy_orders = sum(
                    1 for o in self.active_orders.values() if o['side'] == 'BUY'
                )
                sell_orders = sum(
                    1 for o in self.active_orders.values() if o['side'] == 'SELL'
                )
                
                logger.info(
                    f"Active orders: {buy_orders} BUY, {sell_orders} SELL | "
                    f"Current price: {current_price}"
                )
                
                # Wait before next check
                time.sleep(10)
                
            except KeyboardInterrupt:
                logger.info("Grid monitoring stopped by user")
                break
            except Exception as e:
                logger.error(f"Error in monitoring loop: {str(e)}")
                time.sleep(30)
    
    def cancel_all_orders(self, symbol):
        """Cancel all active grid orders."""
        logger.info("Cancelling all grid orders...")
        
        cancelled_count = 0
        for price, order_info in self.active_orders.items():
            try:
                self.client.futures_cancel_order(
                    symbol=symbol,
                    orderId=order_info['order']['orderId']
                )
                cancelled_count += 1
                logger.info(
                    f"Cancelled order at {price}: {order_info['order']['orderId']}"
                )
            except Exception as e:
                logger.error(f"Failed to cancel order at {price}: {e}")
        
        self.active_orders.clear()
        logger.info(f"Cancelled {cancelled_count} orders")


def main():
    """Main entry point for CLI execution."""
    if len(sys.argv) != 6:
        print("Usage: python grid_strategy.py <SYMBOL> <LOWER_PRICE> <UPPER_PRICE> <NUM_GRIDS> <QUANTITY_PER_GRID>")
        print("Example: python grid_strategy.py BTCUSDT 90000 100000 10 0.001")
        sys.exit(1)
    
    symbol = sys.argv[1].upper()
    
    try:
        lower_price = float(sys.argv[2])
        upper_price = float(sys.argv[3])
        num_grids = int(sys.argv[4])
        quantity_per_grid = float(sys.argv[5])
    except ValueError as e:
        logger.error(f"Invalid numeric input: {e}")
        sys.exit(1)
    
    # Display configuration
    print(f"\n{'='*60}")
    print("Grid Trading Configuration")
    print(f"{'='*60}")
    print(f"Symbol: {symbol}")
    print(f"Price Range: {lower_price} - {upper_price}")
    print(f"Number of Grids: {num_grids}")
    print(f"Quantity per Grid: {quantity_per_grid}")
    print(f"Grid Spacing: {(upper_price - lower_price) / (num_grids - 1):.2f}")
    print(f"{'='*60}\n")
    
    response = input("Set up grid trading strategy? (yes/no): ")
    if response.lower() != 'yes':
        print("Grid setup cancelled")
        sys.exit(0)
    
    strategy = GridTradingStrategy()
    
    try:
        # Set up grid
        orders = strategy.setup_grid(
            symbol, lower_price, upper_price, num_grids, quantity_per_grid
        )
        
        print(f"\n{'='*60}")
        print(f"Grid Setup Complete!")
        print(f"{'='*60}")
        print(f"Placed {len(orders)} initial orders")
        
        buy_orders = sum(1 for o in orders.values() if o['side'] == 'BUY')
        sell_orders = sum(1 for o in orders.values() if o['side'] == 'SELL')
        print(f"Buy orders: {buy_orders}")
        print(f"Sell orders: {sell_orders}")
        print(f"{'='*60}\n")
        
        # Ask if user wants to monitor
        response = input("Start monitoring and auto-rebalancing? (yes/no): ")
        if response.lower() == 'yes':
            grid_levels = [
                lower_price + (i * (upper_price - lower_price) / (num_grids - 1))
                for i in range(num_grids)
            ]
            strategy.monitor_and_rebalance(symbol, grid_levels, quantity_per_grid)
        
    except KeyboardInterrupt:
        print("\n\nGrid strategy interrupted")
        response = input("Cancel all grid orders? (yes/no): ")
        if response.lower() == 'yes':
            strategy.cancel_all_orders(symbol)
    except Exception as e:
        print(f"\nGrid strategy failed: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
