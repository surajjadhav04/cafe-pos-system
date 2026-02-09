"""
Notification system for incoming orders and alerts
"""
import winsound
import os
from plyer import notification
from config.settings import Settings
from threading import Thread

class NotificationManager:
    """Manages notifications and sound alerts"""
    
    @staticmethod
    def play_bell_sound():
        """Play bell sound for incoming orders"""
        if not Settings.NOTIFICATION_SOUND_ENABLED:
            return
        
        try:
            # Try to play custom sound file
            if os.path.exists(Settings.NOTIFICATION_SOUND_FILE):
                winsound.PlaySound(Settings.NOTIFICATION_SOUND_FILE, winsound.SND_FILENAME | winsound.SND_ASYNC)
            else:
                # Fallback to system beep
                winsound.Beep(1000, 500)  # Frequency 1000Hz, duration 500ms
        except Exception as e:
            print(f"Error playing sound: {e}")
            # Fallback to simple beep
            try:
                winsound.Beep(1000, 500)
            except:
                pass
    
    @staticmethod
    def show_order_notification(title, message, order_info=None):
        """Show desktop notification for new order"""
        try:
            notification.notify(
                title=title,
                message=message,
                app_name=Settings.APP_NAME,
                timeout=10
            )
        except Exception as e:
            print(f"Error showing notification: {e}")
    
    @staticmethod
    def notify_new_delivery_order(platform, order_number, customer_name=None):
        """Notify about new delivery order with sound and notification"""
        title = f"New {platform.upper()} Order"
        message = f"Order #{order_number}"
        if customer_name:
            message += f" - {customer_name}"
        
        # Play bell sound
        NotificationManager.play_bell_sound()
        
        # Show notification
        NotificationManager.show_order_notification(title, message)
    
    @staticmethod
    def notify_low_stock(item_name, current_stock):
        """Notify about low stock"""
        title = "Low Stock Alert"
        message = f"{item_name} is running low. Current stock: {current_stock}"
        NotificationManager.show_order_notification(title, message)
    
    @staticmethod
    def notify_order_status_change(order_number, new_status):
        """Notify about order status change"""
        title = "Order Status Updated"
        message = f"Order #{order_number} is now {new_status.value}"
        NotificationManager.show_order_notification(title, message)
