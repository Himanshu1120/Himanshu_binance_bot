import logging
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException
from config import binance_config

logger = logging.getLogger(__name__)


class BinanceClientWrapper:
    """Wrapper class for Binance Futures client with error handling."""
    
    def __init__(self):
        """Initialize Binance Futures client."""
        binance_config.validate_credentials()
        
        # Create client without built-in testnet parameter
        self.client = Client(
            binance_config.api_key,
            binance_config.secret_key
        )
        
        # Manually configure for testnet
        if binance_config.is_testnet():
            self.client.API_URL = 'https://testnet.binancefuture.com'
            self.client.FUTURES_URL = 'https://testnet.binancefuture.com/fapi'
            self.client.FUTURES_DATA_URL = 'https://testnet.binancefuture.com/fapi'
            logger.info("Initialized Binance client in TESTNET mode")
            logger.info(f"Using endpoint: {self.client.FUTURES_URL}")
        else:
            logger.warning("Initialized Binance client in PRODUCTION mode")
    
    def get_symbol_info(self, symbol):
        """
        Fetch symbol information including tick size and lot size.
        
        Args:
            symbol (str): Trading pair symbol (e.g., 'BTCUSDT')
            
        Returns:
            dict: Symbol information
        """
        try:
            exchange_info = self.client.futures_exchange_info()
            for s in exchange_info['symbols']:
                if s['symbol'] == symbol:
                    return s
            raise ValueError(f"Symbol {symbol} not found")
        except BinanceAPIException as e:
            logger.error(f"Failed to fetch symbol info: {e}")
            raise
    
    def get_price_precision(self, symbol):
        """Get price precision for a symbol."""
        info = self.get_symbol_info(symbol)
        for f in info['filters']:
            if f['filterType'] == 'PRICE_FILTER':
                tick_size = float(f['tickSize'])
                # Count decimal places
                return len(str(tick_size).rstrip('0').split('.')[-1])
        return 2  # default
    
    def get_quantity_precision(self, symbol):
        """Get quantity precision for a symbol."""
        info = self.get_symbol_info(symbol)
        for f in info['filters']:
            if f['filterType'] == 'LOT_SIZE':
                step_size = float(f['stepSize'])
                return len(str(step_size).rstrip('0').split('.')[-1])
        return 3  # default
    
    def round_step_size(self, quantity, step_size):
        """Round quantity to valid step size."""
        precision = len(str(step_size).rstrip('0').split('.')[-1])
        return round(quantity, precision)
    
    def check_balance(self, asset='USDT'):
        """
        Check available balance for an asset.
        
        Args:
            asset (str): Asset symbol (default: 'USDT')
            
        Returns:
            float: Available balance
        """
        try:
            account = self.client.futures_account()
            for balance in account['assets']:
                if balance['asset'] == asset:
                    return float(balance['availableBalance'])
            return 0.0
        except BinanceAPIException as e:
            logger.error(f"Failed to fetch balance: {e}")
            raise
    
    def get_current_price(self, symbol):
        """
        Get current market price for a symbol.
        
        Args:
            symbol (str): Trading pair symbol
            
        Returns:
            float: Current price
        """
        try:
            ticker = self.client.futures_symbol_ticker(symbol=symbol)
            return float(ticker['price'])
        except BinanceAPIException as e:
            logger.error(f"Failed to fetch price for {symbol}: {e}")
            raise
    
    def validate_order_params(self, symbol, side, quantity, price=None):
        """
        Validate order parameters before placing order.
        
        Args:
            symbol (str): Trading pair symbol
            side (str): Order side (BUY/SELL)
            quantity (float): Order quantity
            price (float, optional): Order price for limit orders
            
        Returns:
            bool: True if valid, raises exception otherwise
        """
        # Check symbol exists
        info = self.get_symbol_info(symbol)
        
        # Validate side
        if side not in ['BUY', 'SELL']:
            raise ValueError(f"Invalid side: {side}. Must be BUY or SELL")
        
        # Validate quantity against lot size filter
        for f in info['filters']:
            if f['filterType'] == 'LOT_SIZE':
                min_qty = float(f['minQty'])
                max_qty = float(f['maxQty'])
                step_size = float(f['stepSize'])
                
                if quantity < min_qty:
                    raise ValueError(
                        f"Quantity {quantity} is below minimum {min_qty}"
                    )
                if quantity > max_qty:
                    raise ValueError(
                        f"Quantity {quantity} exceeds maximum {max_qty}"
                    )
                
                # Check if quantity is valid step
                if (quantity - min_qty) % step_size != 0:
                    rounded = self.round_step_size(quantity, step_size)
                    logger.warning(
                        f"Quantity {quantity} not valid step size. "
                        f"Rounded to {rounded}"
                    )
        
        # Validate price if provided
        if price:
            for f in info['filters']:
                if f['filterType'] == 'PRICE_FILTER':
                    min_price = float(f['minPrice'])
                    max_price = float(f['maxPrice'])
                    
                    if price < min_price or price > max_price:
                        raise ValueError(
                            f"Price {price} outside valid range "
                            f"[{min_price}, {max_price}]"
                        )
        
        return True