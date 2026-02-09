"""
Configuration management for the POS system
"""
import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
env_path = Path(__file__).parent.parent.parent / '.env'
load_dotenv(env_path)

class Settings:
    """Application settings and configuration"""
    
    # Database
    DATABASE_PATH = os.path.join(os.path.dirname(__file__), '../../data/cafe_pos.db')
    DATABASE_URL = f'sqlite:///{DATABASE_PATH}'
    
    # Swiggy API
    SWIGGY_API_KEY = os.getenv('SWIGGY_API_KEY', '')
    SWIGGY_API_SECRET = os.getenv('SWIGGY_API_SECRET', '')
    SWIGGY_BASE_URL = os.getenv('SWIGGY_BASE_URL', 'https://api.swiggy.com')
    SWIGGY_POLL_INTERVAL = 30  # seconds
    
    # Zomato API
    ZOMATO_API_KEY = os.getenv('ZOMATO_API_KEY', '')
    ZOMATO_BASE_URL = os.getenv('ZOMATO_BASE_URL', 'https://developers.zomato.com/api/v2.1')
    ZOMATO_POLL_INTERVAL = 30  # seconds
    
    # Twilio (SMS/Email)
    TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID', '')
    TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN', '')
    TWILIO_PHONE_NUMBER = os.getenv('TWILIO_PHONE_NUMBER', '')
    
    # Webhook Server
    WEBHOOK_ENABLED = os.getenv('WEBHOOK_ENABLED', 'false').lower() == 'true'
    WEBHOOK_PORT = int(os.getenv('WEBHOOK_PORT', 5000))
    WEBHOOK_HOST = '0.0.0.0'
    
    # Notifications
    NOTIFICATION_SOUND_ENABLED = os.getenv('NOTIFICATION_SOUND_ENABLED', 'true').lower() == 'true'
    NOTIFICATION_SOUND_FILE = os.path.join(os.path.dirname(__file__), '../../assets/sounds/bell.wav')
    
    # Cloud Sync
    CLOUD_SYNC_ENABLED = os.getenv('CLOUD_SYNC_ENABLED', 'false').lower() == 'true'
    CLOUD_SYNC_URL = os.getenv('CLOUD_SYNC_URL', '')
    CLOUD_API_KEY = os.getenv('CLOUD_API_KEY', '')
    AUTO_SYNC_INTERVAL = int(os.getenv('AUTO_SYNC_INTERVAL', 300))  # seconds
    
    # Application
    APP_NAME = "Cafe POS System"
    APP_VERSION = "1.0.0"
    COMPANY_NAME = "Cafe POS"
    
    # Receipt Settings
    RECEIPT_PRINTER_NAME = os.getenv('RECEIPT_PRINTER_NAME', '')
    RECEIPT_EMAIL_ENABLED = os.getenv('RECEIPT_EMAIL_ENABLED', 'true').lower() == 'true'
    RECEIPT_SMS_ENABLED = os.getenv('RECEIPT_SMS_ENABLED', 'true').lower() == 'true'
    
    # Tax Settings
    DEFAULT_TAX_RATE = float(os.getenv('DEFAULT_TAX_RATE', 5.0))  # 5% default
    
    # Inventory
    LOW_STOCK_THRESHOLD = int(os.getenv('LOW_STOCK_THRESHOLD', 10))
    
    @staticmethod
    def ensure_data_directory():
        """Ensure data directory exists"""
        data_dir = os.path.dirname(Settings.DATABASE_PATH)
        os.makedirs(data_dir, exist_ok=True)
        
    @staticmethod
    def ensure_assets_directory():
        """Ensure assets directories exist"""
        base_dir = os.path.dirname(__file__)
        assets_dir = os.path.join(base_dir, '../../assets')
        os.makedirs(os.path.join(assets_dir, 'icons'), exist_ok=True)
        os.makedirs(os.path.join(assets_dir, 'sounds'), exist_ok=True)
        os.makedirs(os.path.join(assets_dir, 'templates'), exist_ok=True)
        os.makedirs(os.path.join(assets_dir, 'uploads'), exist_ok=True)
