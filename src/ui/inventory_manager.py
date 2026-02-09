"""
Inventory management screen
"""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QDialog, QSpinBox,
    QMessageBox, QHeaderView, QGroupBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from core.database import Database
from core.models import Inventory, MenuItem
from core.notification import NotificationManager
from config.settings import Settings

class InventoryManager(QWidget):
    """Inventory management interface"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        self.load_inventory()
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Header
        header_layout = QHBoxLayout()
        title = QLabel("Inventory Management")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.load_inventory)
        header_layout.addWidget(refresh_btn)
        
        layout.addLayout(header_layout)
        
        # Low stock alert
        self.low_stock_label = QLabel()
        self.low_stock_label.setStyleSheet("color: red; font-weight: bold;")
        layout.addWidget(self.low_stock_label)
        
        # Inventory table
        self.inventory_table = QTableWidget()
        self.inventory_table.setColumnCount(6)
        self.inventory_table.setHorizontalHeaderLabels([
            "Item", "Current Stock", "Min Stock", "Max Stock", "Status", "Actions"
        ])
        self.inventory_table.horizontalHeader().setStretchLastSection(True)
        self.inventory_table.setSelectionBehavior(QTableWidget.SelectRows)
        layout.addWidget(self.inventory_table)
        
        self.setLayout(layout)
    
    def load_inventory(self):
        """Load inventory from database"""
        session = Database.get_session()
        try:
            inventory_items = session.query(Inventory).join(MenuItem).all()
            
            self.inventory_table.setRowCount(len(inventory_items))
            low_stock_count = 0
            
            for row, inv in enumerate(inventory_items):
                self.inventory_table.setItem(row, 0, QTableWidgetItem(inv.menu_item.name))
                self.inventory_table.setItem(row, 1, QTableWidgetItem(str(inv.current_stock)))
                self.inventory_table.setItem(row, 2, QTableWidgetItem(str(inv.min_stock)))
                self.inventory_table.setItem(row, 3, QTableWidgetItem(str(inv.max_stock)))
                
                # Status
                if inv.current_stock <= inv.min_stock:
                    status = "Low Stock"
                    status_item = QTableWidgetItem(status)
                    status_item.setForeground(Qt.red)
                    low_stock_count += 1
                elif inv.current_stock >= inv.max_stock * 0.9:
                    status = "High Stock"
                    status_item = QTableWidgetItem(status)
                    status_item.setForeground(Qt.green)
                else:
                    status = "Normal"
                    status_item = QTableWidgetItem(status)
                
                self.inventory_table.setItem(row, 4, status_item)
                
                # Action buttons
                button_layout = QHBoxLayout()
                button_widget = QWidget()
                
                update_btn = QPushButton("Update Stock")
                update_btn.clicked.connect(lambda checked, inv_id=inv.id: self.update_stock(inv_id))
                button_layout.addWidget(update_btn)
                
                button_widget.setLayout(button_layout)
                self.inventory_table.setCellWidget(row, 5, button_widget)
            
            # Update low stock label
            if low_stock_count > 0:
                self.low_stock_label.setText(f"⚠️ {low_stock_count} item(s) are low on stock!")
            else:
                self.low_stock_label.setText("")
                
        finally:
            session.close()
    
    def update_stock(self, inventory_id):
        """Update stock for inventory item"""
        dialog = UpdateStockDialog(self, inventory_id)
        if dialog.exec_() == QDialog.Accepted:
            self.load_inventory()


class UpdateStockDialog(QDialog):
    """Dialog for updating stock"""
    
    def __init__(self, parent=None, inventory_id=None):
        super().__init__(parent)
        self.inventory_id = inventory_id
        self.init_ui()
        self.load_inventory_data()
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle("Update Stock")
        self.setFixedSize(400, 200)
        
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        self.item_label = QLabel()
        layout.addWidget(self.item_label)
        
        current_stock_label = QLabel("Current Stock:")
        self.current_stock_input = QSpinBox()
        self.current_stock_input.setMinimum(0)
        self.current_stock_input.setMaximum(99999)
        layout.addWidget(current_stock_label)
        layout.addWidget(self.current_stock_input)
        
        min_stock_label = QLabel("Min Stock:")
        self.min_stock_input = QSpinBox()
        self.min_stock_input.setMinimum(0)
        self.min_stock_input.setMaximum(99999)
        layout.addWidget(min_stock_label)
        layout.addWidget(self.min_stock_input)
        
        max_stock_label = QLabel("Max Stock:")
        self.max_stock_input = QSpinBox()
        self.max_stock_input.setMinimum(0)
        self.max_stock_input.setMaximum(99999)
        layout.addWidget(max_stock_label)
        layout.addWidget(self.max_stock_input)
        
        button_layout = QHBoxLayout()
        
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.save_stock)
        button_layout.addWidget(save_btn)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    def load_inventory_data(self):
        """Load inventory data"""
        session = Database.get_session()
        try:
            inv = session.query(Inventory).filter_by(id=self.inventory_id).first()
            if inv:
                self.item_label.setText(f"Item: {inv.menu_item.name}")
                self.current_stock_input.setValue(inv.current_stock)
                self.min_stock_input.setValue(inv.min_stock)
                self.max_stock_input.setValue(inv.max_stock)
        finally:
            session.close()
    
    def save_stock(self):
        """Save stock update"""
        session = Database.get_session()
        try:
            inv = session.query(Inventory).filter_by(id=self.inventory_id).first()
            if inv:
                old_stock = inv.current_stock
                inv.current_stock = self.current_stock_input.value()
                inv.min_stock = self.min_stock_input.value()
                inv.max_stock = self.max_stock_input.value()
                
                # Check for low stock and notify
                if inv.current_stock <= inv.min_stock:
                    NotificationManager.notify_low_stock(
                        inv.menu_item.name,
                        inv.current_stock
                    )
                
                session.commit()
                self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to update stock: {str(e)}")
            session.rollback()
        finally:
            session.close()
