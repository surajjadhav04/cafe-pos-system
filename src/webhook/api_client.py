"""
API clients for Swiggy and Zomato
"""
import requests
from config.settings import Settings
from datetime import datetime, timedelta

class SwiggyAPIClient:
    """Client for Swiggy API"""
    
    def __init__(self):
        self.base_url = Settings.SWIGGY_BASE_URL
        self.api_key = Settings.SWIGGY_API_KEY
        self.api_secret = Settings.SWIGGY_API_SECRET
        self.headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
    
    def get_new_orders(self):
        """Fetch new orders from Swiggy API"""
        try:
            # This is a placeholder - adjust based on actual Swiggy API
            # Swiggy API endpoint structure may vary
            url = f"{self.base_url}/orders"
            params = {
                'status': 'new',
                'from_time': (datetime.now() - timedelta(hours=1)).isoformat()
            }
            
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            # Adjust based on actual API response structure
            return data.get('orders', [])
            
        except Exception as e:
            print(f"Error fetching Swiggy orders: {e}")
            return []
    
    def update_order_status(self, order_id, status):
        """Update order status on Swiggy"""
        try:
            url = f"{self.base_url}/orders/{order_id}/status"
            data = {'status': status}
            
            response = requests.put(url, headers=self.headers, json=data, timeout=10)
            response.raise_for_status()
            
            return response.json()
        except Exception as e:
            print(f"Error updating Swiggy order status: {e}")
            return None
    
    def get_menu_items(self):
        """Get all menu items from Swiggy"""
        try:
            url = f"{self.base_url}/menu/items"
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            return data.get('items', [])
        except Exception as e:
            print(f"Error fetching Swiggy menu items: {e}")
            return []
    
    def update_menu_item_availability(self, item_id, available):
        """Update menu item availability on Swiggy"""
        try:
            url = f"{self.base_url}/menu/items/{item_id}/availability"
            data = {'available': available}
            
            response = requests.put(url, headers=self.headers, json=data, timeout=10)
            response.raise_for_status()
            
            return response.json()
        except Exception as e:
            print(f"Error updating Swiggy menu item availability: {e}")
            return None
    
    def bulk_update_menu_availability(self, items):
        """Bulk update multiple menu items availability on Swiggy"""
        try:
            url = f"{self.base_url}/menu/items/bulk-availability"
            data = {'items': items}  # items: [{'item_id': '...', 'available': True/False}, ...]
            
            response = requests.put(url, headers=self.headers, json=data, timeout=10)
            response.raise_for_status()
            
            return response.json()
        except Exception as e:
            print(f"Error bulk updating Swiggy menu availability: {e}")
            return None


class ZomatoAPIClient:
    """Client for Zomato API"""
    
    def __init__(self):
        self.base_url = Settings.ZOMATO_BASE_URL
        self.api_key = Settings.ZOMATO_API_KEY
        self.headers = {
            'user-key': self.api_key,
            'Accept': 'application/json'
        }
    
    def get_new_orders(self):
        """Fetch new orders from Zomato API"""
        try:
            # This is a placeholder - adjust based on actual Zomato API
            # Zomato API endpoint structure may vary
            url = f"{self.base_url}/orders"
            params = {
                'status': 'new',
                'from_time': (datetime.now() - timedelta(hours=1)).isoformat()
            }
            
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            # Adjust based on actual API response structure
            return data.get('orders', [])
            
        except Exception as e:
            print(f"Error fetching Zomato orders: {e}")
            return []
    
    def update_order_status(self, order_id, status):
        """Update order status on Zomato"""
        try:
            url = f"{self.base_url}/orders/{order_id}/status"
            data = {'status': status}
            
            response = requests.put(url, headers=self.headers, json=data, timeout=10)
            response.raise_for_status()
            
            return response.json()
        except Exception as e:
            print(f"Error updating Zomato order status: {e}")
            return None
    
    def get_menu_items(self):
        """Get all menu items from Zomato"""
        try:
            url = f"{self.base_url}/menu/items"
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            return data.get('items', [])
        except Exception as e:
            print(f"Error fetching Zomato menu items: {e}")
            return []
    
    def update_menu_item_availability(self, item_id, available):
        """Update menu item availability on Zomato"""
        try:
            url = f"{self.base_url}/menu/items/{item_id}/availability"
            data = {'available': available}
            
            response = requests.put(url, headers=self.headers, json=data, timeout=10)
            response.raise_for_status()
            
            return response.json()
        except Exception as e:
            print(f"Error updating Zomato menu item availability: {e}")
            return None
    
    def bulk_update_menu_availability(self, items):
        """Bulk update multiple menu items availability on Zomato"""
        try:
            url = f"{self.base_url}/menu/items/bulk-availability"
            data = {'items': items}  # items: [{'item_id': '...', 'available': True/False}, ...]
            
            response = requests.put(url, headers=self.headers, json=data, timeout=10)
            response.raise_for_status()
            
            return response.json()
        except Exception as e:
            print(f"Error bulk updating Zomato menu availability: {e}")
            return None