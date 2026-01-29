
"""
OCO (One-Cancels-the-Other) Order Module

OCO orders allow you to place a take-profit and stop-loss order simultaneously.
When one order is executed, the other is automatically cancelled.

Note: Binance Futures doesn't support native OCO orders, so we implement
a custom solution using stop-limit and take-profit limit orders.

Usage:
    python src/advanced/oco.py <SYMBOL> <SIDE> <QUANTITY> <TAKE_PROFIT_PRICE> <STOP_PRICE> <STOP_LIMIT_PRICE>
    
Example:
    python src/advanced/oco.py BTCUSDT SELL 0.001 98000 94000 93900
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


class OCOOrderExecutor:
    """
    Execute OCO-style orders on Binance Futures.
    
    Since Futures doesn't support native OCO, we place both orders
    and monitor them manually.
    """
    
    def __init__(self):
        """Initialize OCO order executor."""
        self.client_wrapper = BinanceClientWrapper()
        self.client = self.client_wrapper.client
        logger.info("OCOOrderExecutor initialized")
    
    def execute_oco_order(self, symbol, side, quantity, 
                          take_profit_price, stop_price, stop_limit_price):
        """
        Execute an OCO-style order pair.
        
        Args:
            symbol (str): Trading pair
            side (str): Order side (BUY for closing short, SELL for closing long)
            quantity (float): Order quantity
            take_profit_price (float): Take profit limit price
            stop_price (float): Stop trigger price
            stop_limit_price (float): Stop limit order price
            
        Returns:
            dict: Both order details
        """
        logger.info(
            f"Preparing OCO orders: {side} {quantity} {symbol}"
        )
        logger.info(
            f"Take Profit: {take_profit_price}, "
            f"Stop: {stop_price}/{stop_limit_price}"
        )
        
        try:
            
            current_price = self.client_wrapper.get_current_price(symbol)
            logger.info(f"Current price: {current_price}")
            
            if side == 'SELL':  
                if take_profit_price <= current_price:
                    raise ValueError(
                        f"Take profit price {take_profit_price} should be "
                        f"above current price {current_price} for SELL"
                    )
                if stop_price >= current_price:
                    raise ValueError(
                        f"Stop price {stop_price} should be below current "
                        f"price {current_price} for SELL"
                    )
            else:  
                if take_profit_price >= current_price:
                    raise ValueError(
                        f"Take profit price {take_profit_price} should be "
                        f"below current price {current_price} for BUY"
                    )
                if stop_price <= current_price:
                    raise ValueError(
                        f"Stop price {stop_price} should be above current "
                        f"price {current_price} for BUY"
                    )
            
            self.client_wrapper.validate_order_params(
                symbol, side, quantity, take_profit_price
            )
            
            # Round to valid precisions
            price_precision = self.client_wrapper.get_price_precision(symbol)
            qty_precision = self.client_wrapper.get_quantity_precision(symbol)
            
            quantity = round(quantity, qty_precision)
            take_profit_price = round(take_profit_price, price_precision)
            stop_price = round(stop_price, price_precision)
            stop_limit_price = round(stop_limit_price, price_precision)
            
            orders = {}
            
            # Place take profit limit order
            logger.info(
                f"Placing take profit order at {take_profit_price}"
            )
            
            tp_order = self.client.futures_create_order(
                symbol=symbol,
                side=side,
                type='TAKE_PROFIT',
                timeInForce='GTC',
                quantity=quantity,
                price=take_profit_price,
                stopPrice=take_profit_price,
                reduceOnly='true'  # Ensure it only closes position
            )
            
            orders['take_profit'] = tp_order
            logger.info(
                f"Take profit order placed: ID {tp_order['orderId']}"
            )
            
            # Small delay to avoid rate limits
            time.sleep(0.2)
            
            # Place stop loss order
            logger.info(
                f"Placing stop loss order at {stop_price}/{stop_limit_price}"
            )
            
            sl_order = self.client.futures_create_order(
                symbol=symbol,
                side=side,
                type='STOP',
                timeInForce='GTC',
                quantity=quantity,
                price=stop_limit_price,
                stopPrice=stop_price,
                reduceOnly='true'
            )
            
            orders['stop_loss'] = sl_order
            logger.info(
                f"Stop loss order placed: ID {sl_order['orderId']}"
            )
            
            logger.info(
                f"OCO-style orders placed successfully! "
                f"TP: {tp_order['orderId']}, SL: {sl_order['orderId']}"
            )
            
            # Note: Manual monitoring required to cancel the other order
            # when one fills
            logger.warning(
                "Note: These orders are NOT linked. You must manually cancel "
                "the remaining order if one fills."
            )
            
            return orders
            
        except BinanceOrderException as e:
            logger.error(
                f"Order placement failed: {e.message} (Code: {e.code})"
            )
            # Try to cancel any placed orders
            if 'take_profit' in orders:
                try:
                    self.client.futures_cancel_order(
                        symbol=symbol,
                        orderId=orders['take_profit']['orderId']
                    )
                    logger.info("Cancelled take profit order")
                except:
                    pass
            raise
        except BinanceAPIException as e:
            logger.error(
                f"Binance API error: {e.message} (Code: {e.code})"
            )
            raise
        except Exception as e:
            logger.error(
                f"Unexpected error: {str(e)}",
                exc_info=True
            )
            raise
    
    def monitor_oco_orders(self, symbol, tp_order_id, sl_order_id):
        """
        Monitor OCO orders and cancel the opposite when one fills.
        
        Args:
            symbol (str): Trading pair
            tp_order_id (int): Take profit order ID
            sl_order_id (int): Stop loss order ID
        """
        logger.info(
            f"Monitoring OCO orders: TP={tp_order_id}, SL={sl_order_id}"
        )
        
        while True:
            try:
                # Check take profit status
                tp_order = self.client.futures_get_order(
                    symbol=symbol,
                    orderId=tp_order_id
                )
                
                # Check stop loss status
                sl_order = self.client.futures_get_order(
                    symbol=symbol,
                    orderId=sl_order_id
                )
                
                # If TP filled, cancel SL
                if tp_order['status'] == 'FILLED':
                    logger.info("Take profit order filled! Cancelling stop loss...")
                    try:
                        self.client.futures_cancel_order(
                            symbol=symbol,
                            orderId=sl_order_id
                        )
                        logger.info("Stop loss order cancelled")
                    except:
                        logger.warning("Stop loss already cancelled or filled")
                    break
                
                # If SL filled, cancel TP
                if sl_order['status'] == 'FILLED':
                    logger.info("Stop loss order filled! Cancelling take profit...")
                    try:
                        self.client.futures_cancel_order(
                            symbol=symbol,
                            orderId=tp_order_id
                        )
                        logger.info("Take profit order cancelled")
                    except:
                        logger.warning("Take profit already cancelled or filled")
                    break
                
                # Wait before next check
                time.sleep(2)
                
            except KeyboardInterrupt:
                logger.info("Monitoring stopped by user")
                break
            except Exception as e:
                logger.error(f"Error monitoring orders: {e}")
                time.sleep(5)


def main():
    """Main entry point for CLI execution."""
    if len(sys.argv) != 7:
        print("Usage: python oco.py <SYMBOL> <SIDE> <QUANTITY> <TP_PRICE> <STOP_PRICE> <STOP_LIMIT_PRICE>")
        print("Example: python oco.py BTCUSDT SELL 0.001 98000 94000 93900")
        sys.exit(1)
    
    symbol = sys.argv[1].upper()
    side = sys.argv[2].upper()
    
    try:
        quantity = float(sys.argv[3])
        tp_price = float(sys.argv[4])
        stop_price = float(sys.argv[5])
        stop_limit_price = float(sys.argv[6])
    except ValueError as e:
        logger.error(f"Invalid numeric input: {e}")
        sys.exit(1)
    
    executor = OCOOrderExecutor()
    
    try:
        orders = executor.execute_oco_order(
            symbol, side, quantity, tp_price, stop_price, stop_limit_price
        )
        
        print(f"\n{'='*60}")
        print(f"OCO Orders Placed Successfully!")
        print(f"{'='*60}")
        print(f"Take Profit Order:")
        print(f"  Order ID: {orders['take_profit']['orderId']}")
        print(f"  Price: {orders['take_profit']['stopPrice']}")
        print(f"\nStop Loss Order:")
        print(f"  Order ID: {orders['stop_loss']['orderId']}")
        print(f"  Stop Price: {orders['stop_loss']['stopPrice']}")
        print(f"  Limit Price: {orders['stop_loss']['price']}")
        print(f"{'='*60}\n")
        
        # Offer to monitor
        response = input("Monitor orders automatically? (y/n): ")
        if response.lower() == 'y':
            executor.monitor_oco_orders(
                symbol,
                orders['take_profit']['orderId'],
                orders['stop_loss']['orderId']
            )
        
    except Exception as e:
        print(f"\nOCO order placement failed: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
