"""
Barcode scanning utility
"""
import cv2
from pyzbar import pyzbar
from core.database import Database
from core.models import MenuItem

class BarcodeScanner:
    """Handles barcode scanning for menu items"""
    
    @staticmethod
    def scan_from_image(image_path):
        """Scan barcode from image file"""
        try:
            image = cv2.imread(image_path)
            barcodes = pyzbar.decode(image)
            
            if barcodes:
                return barcodes[0].data.decode('utf-8')
            return None
        except Exception as e:
            print(f"Error scanning barcode: {e}")
            return None
    
    @staticmethod
    def scan_from_camera():
        """Scan barcode from camera (real-time)"""
        cap = cv2.VideoCapture(0)
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                barcodes = pyzbar.decode(frame)
                
                for barcode in barcodes:
                    barcode_data = barcode.data.decode('utf-8')
                    barcode_type = barcode.type
                    
                    # Draw barcode on frame
                    (x, y, w, h) = barcode.rect
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                    text = f"{barcode_data} ({barcode_type})"
                    cv2.putText(frame, text, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                    
                    # Return first barcode found
                    cap.release()
                    cv2.destroyAllWindows()
                    return barcode_data
                
                cv2.imshow('Barcode Scanner', frame)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            
            cap.release()
            cv2.destroyAllWindows()
            return None
            
        except Exception as e:
            print(f"Error scanning barcode: {e}")
            cap.release()
            cv2.destroyAllWindows()
            return None
    
    @staticmethod
    def find_menu_item_by_barcode(barcode):
        """Find menu item by barcode"""
        session = Database.get_session()
        try:
            item = session.query(MenuItem).filter_by(barcode=barcode, available=True).first()
            return item.id if item else None
        finally:
            session.close()
    
    @staticmethod
    def handle_barcode_input(barcode_data):
        """Handle barcode input from scanner (keyboard wedge mode)"""
        # When barcode scanner is in keyboard wedge mode, it acts like keyboard input
        # This method can be called when barcode is detected in text input field
        return BarcodeScanner.find_menu_item_by_barcode(barcode_data.strip())
