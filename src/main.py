"""
Main application entry point
"""
import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from ui.login_dialog import LoginDialog
from ui.main_window import MainWindow
from core.database import Database
from config.settings import Settings
from webhook.server import start_webhook_server
from webhook.swiggy_handler import SwiggyHandler
from webhook.zomato_handler import ZomatoHandler

class MainApp:
    """Main application class"""
    
    def __init__(self):
        # Initialize settings
        Settings.ensure_data_directory()
        Settings.ensure_assets_directory()
        
        # Initialize database
        Database.initialize()
        
        # Initialize Qt application
        self.app = QApplication(sys.argv)
        self.app.setApplicationName(Settings.APP_NAME)
        self.app.setApplicationVersion(Settings.APP_VERSION)
        
        # Start webhook server (optional)
        self.webhook_thread = None
        if Settings.WEBHOOK_ENABLED:
            try:
                self.webhook_thread = start_webhook_server()
            except Exception as e:
                print(f"Warning: Webhook server not started: {e}")
        
        # Initialize API handlers (only if credentials exist)
        self.swiggy_handler = None
        self.zomato_handler = None
        
        if Settings.SWIGGY_API_KEY:
            try:
                self.swiggy_handler = SwiggyHandler()
                self.swiggy_handler.start_polling()
            except Exception as e:
                print(f"Warning: Swiggy integration not started: {e}")
        
        if Settings.ZOMATO_API_KEY:
            try:
                self.zomato_handler = ZomatoHandler()
                self.zomato_handler.start_polling()
            except Exception as e:
                print(f"Warning: Zomato integration not started: {e}")
    
    def run(self):
        """Run the application"""
        # Show login dialog
        login_dialog = LoginDialog()
        
        if login_dialog.exec_() == LoginDialog.Accepted:
            current_user = login_dialog.current_user
            
            # Create and show main window
            main_window = MainWindow(current_user)
            main_window.show()
            
            # Run application
            sys.exit(self.app.exec_())
        else:
            sys.exit(0)

if __name__ == '__main__':
    app = MainApp()
    app.run()
