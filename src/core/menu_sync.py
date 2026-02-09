"""
Menu synchronization with Swiggy and Zomato platforms
"""
from core.database import Database
from core.models import MenuItem
from webhook.api_client import SwiggyAPIClient, ZomatoAPIClient
from config.settings import Settings

class MenuSyncManager:
    """Manages menu synchronization with delivery platforms"""
    
    def __init__(self):
        self.swiggy_client = SwiggyAPIClient() if Settings.SWIGGY_API_KEY else None
        self.zomato_client = ZomatoAPIClient() if Settings.ZOMATO_API_KEY else None
    
    def sync_item_to_swiggy(self, menu_item_id, available):
        """Sync single menu item availability to Swiggy"""
        if not self.swiggy_client:
            return {'success': False, 'error': 'Swiggy API not configured'}
        
        session = Database.get_session()
        try:
            menu_item = session.query(MenuItem).filter_by(id=menu_item_id).first()
            if not menu_item:
                return {'success': False, 'error': 'Menu item not found'}
            
            # Get Swiggy item ID (assuming it's stored in menu_item or needs mapping)
            swiggy_item_id = self._get_swiggy_item_id(menu_item)
            if not swiggy_item_id:
                return {'success': False, 'error': 'Swiggy item ID not found'}
            
            result = self.swiggy_client.update_menu_item_availability(swiggy_item_id, available)
            
            if result:
                return {'success': True, 'platform': 'swiggy', 'item_id': swiggy_item_id}
            else:
                return {'success': False, 'error': 'Failed to update on Swiggy'}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}
        finally:
            session.close()
    
    def sync_item_to_zomato(self, menu_item_id, available):
        """Sync single menu item availability to Zomato"""
        if not self.zomato_client:
            return {'success': False, 'error': 'Zomato API not configured'}
        
        session = Database.get_session()
        try:
            menu_item = session.query(MenuItem).filter_by(id=menu_item_id).first()
            if not menu_item:
                return {'success': False, 'error': 'Menu item not found'}
            
            # Get Zomato item ID (assuming it's stored in menu_item or needs mapping)
            zomato_item_id = self._get_zomato_item_id(menu_item)
            if not zomato_item_id:
                return {'success': False, 'error': 'Zomato item ID not found'}
            
            result = self.zomato_client.update_menu_item_availability(zomato_item_id, available)
            
            if result:
                return {'success': True, 'platform': 'zomato', 'item_id': zomato_item_id}
            else:
                return {'success': False, 'error': 'Failed to update on Zomato'}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}
        finally:
            session.close()
    
    def sync_item_to_all_platforms(self, menu_item_id, available):
        """Sync menu item availability to all configured platforms"""
        results = {}
        
        if self.swiggy_client:
            results['swiggy'] = self.sync_item_to_swiggy(menu_item_id, available)
        
        if self.zomato_client:
            results['zomato'] = self.sync_item_to_zomato(menu_item_id, available)
        
        return results
    
    def bulk_sync_to_swiggy(self, items):
        """Bulk sync multiple items to Swiggy"""
        if not self.swiggy_client:
            return {'success': False, 'error': 'Swiggy API not configured'}
        
        try:
            # Format items for bulk update
            bulk_items = []
            session = Database.get_session()
            
            for menu_item_id, available in items:
                menu_item = session.query(MenuItem).filter_by(id=menu_item_id).first()
                if menu_item:
                    swiggy_item_id = self._get_swiggy_item_id(menu_item)
                    if swiggy_item_id:
                        bulk_items.append({
                            'item_id': swiggy_item_id,
                            'available': available
                        })
            
            session.close()
            
            if bulk_items:
                result = self.swiggy_client.bulk_update_menu_availability(bulk_items)
                return {'success': True, 'updated_count': len(bulk_items), 'result': result}
            else:
                return {'success': False, 'error': 'No items to sync'}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def bulk_sync_to_zomato(self, items):
        """Bulk sync multiple items to Zomato"""
        if not self.zomato_client:
            return {'success': False, 'error': 'Zomato API not configured'}
        
        try:
            # Format items for bulk update
            bulk_items = []
            session = Database.get_session()
            
            for menu_item_id, available in items:
                menu_item = session.query(MenuItem).filter_by(id=menu_item_id).first()
                if menu_item:
                    zomato_item_id = self._get_zomato_item_id(menu_item)
                    if zomato_item_id:
                        bulk_items.append({
                            'item_id': zomato_item_id,
                            'available': available
                        })
            
            session.close()
            
            if bulk_items:
                result = self.zomato_client.bulk_update_menu_availability(bulk_items)
                return {'success': True, 'updated_count': len(bulk_items), 'result': result}
            else:
                return {'success': False, 'error': 'No items to sync'}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def fetch_swiggy_menu(self):
        """Fetch current menu from Swiggy"""
        if not self.swiggy_client:
            return []
        
        try:
            return self.swiggy_client.get_menu_items()
        except Exception as e:
            print(f"Error fetching Swiggy menu: {e}")
            return []
    
    def fetch_zomato_menu(self):
        """Fetch current menu from Zomato"""
        if not self.zomato_client:
            return []
        
        try:
            return self.zomato_client.get_menu_items()
        except Exception as e:
            print(f"Error fetching Zomato menu: {e}")
            return []
    
    def _get_swiggy_item_id(self, menu_item):
        """Get Swiggy item ID for menu item"""
        # Use swiggy_item_id field if available
        if menu_item.swiggy_item_id:
            return menu_item.swiggy_item_id
        
        # Alternative: Use SKU as mapping (if SKU matches platform item ID)
        # This is a placeholder - adjust based on your mapping strategy
        return menu_item.sku or None
    
    def _get_zomato_item_id(self, menu_item):
        """Get Zomato item ID for menu item"""
        # Use zomato_item_id field if available
        if menu_item.zomato_item_id:
            return menu_item.zomato_item_id
        
        # Alternative: Use SKU as mapping (if SKU matches platform item ID)
        # This is a placeholder - adjust based on your mapping strategy
        return menu_item.sku or None
