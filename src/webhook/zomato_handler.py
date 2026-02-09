"""
Zomato API integration and order handler
"""
import requests
import threading
import time
from datetime import datetime
from core.database import Database
from core.models import Order, OrderType, OrderStatus, DeliveryOrder, DeliveryPlatform, Customer, MenuItem
from core.order_manager import OrderManager
from core.notification import NotificationManager
from config.settings import Settings
from webhook.api_client import ZomatoAPIClient

class ZomatoHandler:
    """Handles Zomato orders via API polling and webhooks"""
    
    def __init__(self):
        self.api_client = ZomatoAPIClient()
        self.last_order_id = None
        self.polling_active = False
        self.polling_thread = None
    
    def start_polling(self):
        """Start polling Zomato API for new orders"""
        if self.polling_active:
            return
        
        self.polling_active = True
        self.polling_thread = threading.Thread(target=self._poll_orders, daemon=True)
        self.polling_thread.start()
    
    def stop_polling(self):
        """Stop polling Zomato API"""
        self.polling_active = False
    
    def _poll_orders(self):
        """Poll for new orders"""
        while self.polling_active:
            try:
                orders = self.api_client.get_new_orders()
                
                for order_data in orders:
                    order_id = order_data.get('order_id')
                    
                    # Check if we've already processed this order
                    if order_id == self.last_order_id:
                        continue
                    
                    # Process new order
                    self.process_order(order_data)
                    self.last_order_id = order_id
                
            except Exception as e:
                print(f"Error polling Zomato orders: {e}")
            
            time.sleep(Settings.ZOMATO_POLL_INTERVAL)
    
    def process_webhook(self, data):
        """Process webhook payload from Zomato"""
        try:
            # Extract order data from webhook
            order_data = self._parse_webhook_data(data)
            result = self.process_order(order_data)
            return {'success': True, 'order_id': result.get('order_id')}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def process_order(self, order_data):
        """Process order from Zomato"""
        session = Database.get_session()
        try:
            # Check if order already exists
            external_order_id = order_data.get('order_id')
            existing = session.query(DeliveryOrder).filter_by(
                platform=DeliveryPlatform.ZOMATO,
                external_order_id=str(external_order_id)
            ).first()
            
            if existing:
                # Update existing order
                return {'order_id': existing.order_id, 'status': 'updated'}
            
            # Create customer if needed
            customer = self._get_or_create_customer(order_data)
            
            # Create order
            order = OrderManager.create_order(
                order_type=OrderType.DELIVERY,
                customer_id=customer.id if customer else None
            )
            
            # Add order items
            items = order_data.get('items', [])
            for item_data in items:
                menu_item_id = self._find_menu_item(item_data.get('name'))
                if menu_item_id:
                    OrderManager.add_item_to_order(
                        order.id,
                        menu_item_id,
                        quantity=item_data.get('quantity', 1)
                    )
            
            # Create delivery order record
            delivery_order = DeliveryOrder(
                order_id=order.id,
                platform=DeliveryPlatform.ZOMATO,
                external_order_id=str(external_order_id),
                customer_name=order_data.get('customer_name'),
                customer_phone=order_data.get('customer_phone'),
                customer_address=order_data.get('delivery_address'),
                delivery_instructions=order_data.get('special_instructions'),
                estimated_delivery_time=order_data.get('estimated_delivery_time')
            )
            session.add(delivery_order)
            session.commit()
            
            # Update order status
            OrderManager.update_order_status(order.id, OrderStatus.CONFIRMED)
            
            # Notify
            NotificationManager.notify_new_delivery_order(
                'zomato',
                order.order_number,
                order_data.get('customer_name')
            )
            
            return {'order_id': order.id, 'status': 'created'}
            
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def _parse_webhook_data(self, data):
        """Parse webhook data into order format"""
        # Adjust based on actual Zomato webhook format
        return {
            'order_id': data.get('order_id') or data.get('id'),
            'customer_name': data.get('customer', {}).get('name') or data.get('customer_name'),
            'customer_phone': data.get('customer', {}).get('phone') or data.get('customer_phone'),
            'delivery_address': data.get('delivery_address') or data.get('address'),
            'items': data.get('items', []),
            'special_instructions': data.get('special_instructions') or data.get('instructions'),
            'estimated_delivery_time': data.get('estimated_delivery_time')
        }
    
    def _get_or_create_customer(self, order_data):
        """Get or create customer from order data"""
        session = Database.get_session()
        try:
            phone = order_data.get('customer_phone')
            if not phone:
                return None
            
            customer = session.query(Customer).filter_by(phone=phone).first()
            if not customer:
                customer = Customer(
                    name=order_data.get('customer_name', 'Unknown'),
                    phone=phone
                )
                session.add(customer)
                session.commit()
                session.refresh(customer)
            
            return customer
        finally:
            session.close()
    
    def _find_menu_item(self, item_name):
        """Find menu item by name (fuzzy matching)"""
        session = Database.get_session()
        try:
            # Try exact match first
            item = session.query(MenuItem).filter_by(name=item_name, available=True).first()
            if item:
                return item.id
            
            # Try case-insensitive match
            item = session.query(MenuItem).filter(
                MenuItem.name.ilike(f'%{item_name}%'),
                MenuItem.available == True
            ).first()
            
            return item.id if item else None
        finally:
            session.close()
