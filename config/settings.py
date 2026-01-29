import os
import logging
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).parent.parent
load_dotenv(PROJECT_ROOT / '.env')


class BinanceConfig:
    """Configuration class for Binance API credentials and settings."""
    
    def __init__(self):
        self.api_key = os.getenv('BINANCE_API_KEY', '')
        self.secret_key = os.getenv('BINANCE_SECRET_KEY', '')
        self.trading_mode = os.getenv('TRADING_MODE', 'testnet')
        self.max_position_size = float(os.getenv('MAX_POSITION_SIZE', 1000))
        
        self.testnet_base_url = 'https://testnet.binancefuture.com'
        
        self.production_base_url = 'https://fapi.binance.com'
        
    def get_base_url(self):
        """Return appropriate base URL based on trading mode."""
        if self.trading_mode == 'testnet':
            return self.testnet_base_url
        return self.production_base_url
    
    def is_testnet(self):
        """Check if running in testnet mode."""
        return self.trading_mode == 'testnet'
    
    def validate_credentials(self):
        """Validate that API credentials are set."""
        if not self.api_key or not self.secret_key:
            raise ValueError(
                "API credentials not found. Please set BINANCE_API_KEY and "
                "BINANCE_SECRET_KEY in .env file"
            )
        return True


class LogConfig:
    """Logging configuration."""
    
    def __init__(self):
        self.log_level = os.getenv('LOG_LEVEL', 'INFO')
        self.log_file = PROJECT_ROOT / os.getenv('LOG_FILE', 'logs/bot.log')
        self.log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        self.date_format = '%Y-%m-%d %H:%M:%S'
        
    def setup_logging(self):
        """Configure logging for the application."""
    
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        
        logging.basicConfig(
            level=getattr(logging, self.log_level),
            format=self.log_format,
            datefmt=self.date_format,
            handlers=[
                logging.FileHandler(self.log_file),
                logging.StreamHandler()
            ]
        )
        
        return logging.getLogger(__name__)


binance_config = BinanceConfig()
log_config = LogConfig()
