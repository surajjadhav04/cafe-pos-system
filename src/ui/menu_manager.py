"""
Menu management screen
"""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QDialog, QLineEdit, QTextEdit,
    QDoubleSpinBox, QComboBox, QCheckBox, QMessageBox, QHeaderView,
    QFileDialog, QGroupBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from core.database import Database
from core.models import MenuItem, ProductVariant, Inventory
from core.menu_sync import MenuSyncManager
from utils.helpers import format_currency
from config.settings import Settings
import os

class MenuManager(QWidget):
    """Menu management interface"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.menu_sync = MenuSyncManager()
        self.init_ui()
        self.load_menu_items()
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Header
        header_layout = QHBoxLayout()
        title = QLabel("Menu Management")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        sync_swiggy_btn = QPushButton("Sync to Swiggy")
        sync_swiggy_btn.clicked.connect(self.sync_all_to_swiggy)
        header_layout.addWidget(sync_swiggy_btn)
        
        sync_zomato_btn = QPushButton("Sync to Zomato")
        sync_zomato_btn.clicked.connect(self.sync_all_to_zomato)
        header_layout.addWidget(sync_zomato_btn)
        
        add_btn = QPushButton("Add Item")
        add_btn.clicked.connect(self.add_menu_item)
        header_layout.addWidget(add_btn)
        
        layout.addLayout(header_layout)
        
        # Menu items table
        self.menu_table = QTableWidget()
        self.menu_table.setColumnCount(9)
        self.menu_table.setHorizontalHeaderLabels([
            "Name", "Category", "Price", "SKU", "Barcode", "Available", "Swiggy", "Zomato", "Actions"
        ])
        self.menu_table.horizontalHeader().setStretchLastSection(True)
        self.menu_table.setSelectionBehavior(QTableWidget.SelectRows)
        layout.addWidget(self.menu_table)
        
        self.setLayout(layout)
    
    def load_menu_items(self):
        """Load menu items from database"""
        session = Database.get_session()
        try:
            items = session.query(MenuItem).all()
            
            self.menu_table.setRowCount(len(items))
            
            for row, item in enumerate(items):
                self.menu_table.setItem(row, 0, QTableWidgetItem(item.name))
                self.menu_table.setItem(row, 1, QTableWidgetItem(item.category or ""))
                self.menu_table.setItem(row, 2, QTableWidgetItem(format_currency(item.price)))
                self.menu_table.setItem(row, 3, QTableWidgetItem(item.sku or ""))
                self.menu_table.setItem(row, 4, QTableWidgetItem(item.barcode or ""))
                
                available_item = QTableWidgetItem("Yes" if item.available else "No")
                available_item.setTextAlignment(Qt.AlignCenter)
                self.menu_table.setItem(row, 5, available_item)
                
                # Swiggy sync button
                swiggy_widget = QWidget()
                swiggy_layout = QHBoxLayout()
                swiggy_layout.setContentsMargins(2, 2, 2, 2)
                if Settings.SWIGGY_API_KEY:
                    swiggy_toggle_btn = QPushButton("ON" if item.available else "OFF")
                    swiggy_toggle_btn.setMaximumWidth(50)
                    swiggy_toggle_btn.setStyleSheet(
                        "background-color: #4CAF50;" if item.available else "background-color: #f44336;"
                    )
                    swiggy_toggle_btn.clicked.connect(
                        lambda checked, item_id=item.id, current=item.available: 
                        self.toggle_swiggy_availability(item_id, not current)
                    )
                    swiggy_layout.addWidget(swiggy_toggle_btn)
                else:
                    swiggy_label = QLabel("N/A")
                    swiggy_label.setAlignment(Qt.AlignCenter)
                    swiggy_layout.addWidget(swiggy_label)
                swiggy_widget.setLayout(swiggy_layout)
                self.menu_table.setCellWidget(row, 6, swiggy_widget)
                
                # Zomato sync button
                zomato_widget = QWidget()
                zomato_layout = QHBoxLayout()
                zomato_layout.setContentsMargins(2, 2, 2, 2)
                if Settings.ZOMATO_API_KEY:
                    zomato_toggle_btn = QPushButton("ON" if item.available else "OFF")
                    zomato_toggle_btn.setMaximumWidth(50)
                    zomato_toggle_btn.setStyleSheet(
                        "background-color: #4CAF50;" if item.available else "background-color: #f44336;"
                    )
                    zomato_toggle_btn.clicked.connect(
                        lambda checked, item_id=item.id, current=item.available: 
                        self.toggle_zomato_availability(item_id, not current)
                    )
                    zomato_layout.addWidget(zomato_toggle_btn)
                else:
                    zomato_label = QLabel("N/A")
                    zomato_label.setAlignment(Qt.AlignCenter)
                    zomato_layout.addWidget(zomato_label)
                zomato_widget.setLayout(zomato_layout)
                self.menu_table.setCellWidget(row, 7, zomato_widget)
                
                # Action buttons
                button_layout = QHBoxLayout()
                button_widget = QWidget()
                
                edit_btn = QPushButton("Edit")
                edit_btn.clicked.connect(lambda checked, item_id=item.id: self.edit_menu_item(item_id))
                button_layout.addWidget(edit_btn)
                
                delete_btn = QPushButton("Delete")
                delete_btn.clicked.connect(lambda checked, item_id=item.id: self.delete_menu_item(item_id))
                button_layout.addWidget(delete_btn)
                
                button_widget.setLayout(button_layout)
                self.menu_table.setCellWidget(row, 8, button_widget)
                
        finally:
            session.close()
    
    def add_menu_item(self):
        """Open dialog to add new menu item"""
        dialog = MenuItemDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            self.load_menu_items()
    
    def edit_menu_item(self, item_id):
        """Open dialog to edit menu item"""
        dialog = MenuItemDialog(self, item_id)
        if dialog.exec_() == QDialog.Accepted:
            self.load_menu_items()
    
    def delete_menu_item(self, item_id):
        """Delete menu item"""
        reply = QMessageBox.question(
            self, "Confirm Delete",
            "Are you sure you want to delete this menu item?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            session = Database.get_session()
            try:
                item = session.query(MenuItem).filter_by(id=item_id).first()
                if item:
                    session.delete(item)
                    session.commit()
                    self.load_menu_items()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete item: {str(e)}")
                session.rollback()
            finally:
                session.close()
    
    def toggle_swiggy_availability(self, item_id, available):
        """Toggle menu item availability on Swiggy"""
        result = self.menu_sync.sync_item_to_swiggy(item_id, available)
        if result.get('success'):
            status = "enabled" if available else "disabled"
            QMessageBox.information(self, "Success", f"Item {status} on Swiggy successfully")
        else:
            QMessageBox.warning(self, "Error", f"Failed to update Swiggy: {result.get('error', 'Unknown error')}")
        self.load_menu_items()
    
    def toggle_zomato_availability(self, item_id, available):
        """Toggle menu item availability on Zomato"""
        result = self.menu_sync.sync_item_to_zomato(item_id, available)
        if result.get('success'):
            status = "enabled" if available else "disabled"
            QMessageBox.information(self, "Success", f"Item {status} on Zomato successfully")
        else:
            QMessageBox.warning(self, "Error", f"Failed to update Zomato: {result.get('error', 'Unknown error')}")
        self.load_menu_items()
    
    def sync_all_to_swiggy(self):
        """Sync all menu items to Swiggy"""
        reply = QMessageBox.question(
            self, "Confirm Sync",
            "Sync all menu items to Swiggy? This will update availability for all items.",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            session = Database.get_session()
            try:
                items = session.query(MenuItem).all()
                sync_items = [(item.id, item.available) for item in items]
                result = self.menu_sync.bulk_sync_to_swiggy(sync_items)
                
                if result.get('success'):
                    QMessageBox.information(
                        self, "Success",
                        f"Synced {result.get('updated_count', 0)} items to Swiggy"
                    )
                else:
                    QMessageBox.warning(self, "Error", f"Sync failed: {result.get('error', 'Unknown error')}")
                
                self.load_menu_items()
            finally:
                session.close()
    
    def sync_all_to_zomato(self):
        """Sync all menu items to Zomato"""
        reply = QMessageBox.question(
            self, "Confirm Sync",
            "Sync all menu items to Zomato? This will update availability for all items.",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            session = Database.get_session()
            try:
                items = session.query(MenuItem).all()
                sync_items = [(item.id, item.available) for item in items]
                result = self.menu_sync.bulk_sync_to_zomato(sync_items)
                
                if result.get('success'):
                    QMessageBox.information(
                        self, "Success",
                        f"Synced {result.get('updated_count', 0)} items to Zomato"
                    )
                else:
                    QMessageBox.warning(self, "Error", f"Sync failed: {result.get('error', 'Unknown error')}")
                
                self.load_menu_items()
            finally:
                session.close()


class MenuItemDialog(QDialog):
    """Dialog for adding/editing menu items"""
    
    def __init__(self, parent=None, item_id=None):
        super().__init__(parent)
        self.item_id = item_id
        self.menu_sync = MenuSyncManager()
        self.init_ui()
        if item_id:
            self.load_item_data()
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle("Add Menu Item" if not self.item_id else "Edit Menu Item")
        self.setFixedSize(500, 600)
        
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Name
        name_label = QLabel("Name:")
        self.name_input = QLineEdit()
        layout.addWidget(name_label)
        layout.addWidget(self.name_input)
        
        # Category
        category_label = QLabel("Category:")
        self.category_input = QComboBox()
        self.category_input.setEditable(True)
        self.category_input.addItems(["Beverages", "Food", "Desserts", "Snacks"])
        layout.addWidget(category_label)
        layout.addWidget(self.category_input)
        
        # Description
        desc_label = QLabel("Description:")
        self.desc_input = QTextEdit()
        self.desc_input.setMaximumHeight(80)
        layout.addWidget(desc_label)
        layout.addWidget(self.desc_input)
        
        # Price
        price_label = QLabel("Price:")
        self.price_input = QDoubleSpinBox()
        self.price_input.setMaximum(99999.99)
        self.price_input.setPrefix("₹ ")
        layout.addWidget(price_label)
        layout.addWidget(self.price_input)
        
        # Cost Price
        cost_price_label = QLabel("Cost Price:")
        self.cost_price_input = QDoubleSpinBox()
        self.cost_price_input.setMaximum(99999.99)
        self.cost_price_input.setPrefix("₹ ")
        layout.addWidget(cost_price_label)
        layout.addWidget(self.cost_price_input)
        
        # SKU
        sku_label = QLabel("SKU:")
        self.sku_input = QLineEdit()
        layout.addWidget(sku_label)
        layout.addWidget(self.sku_input)
        
        # Barcode
        barcode_label = QLabel("Barcode:")
        barcode_layout = QHBoxLayout()
        self.barcode_input = QLineEdit()
        generate_barcode_btn = QPushButton("Generate")
        generate_barcode_btn.clicked.connect(self.generate_barcode)
        barcode_layout.addWidget(self.barcode_input)
        barcode_layout.addWidget(generate_barcode_btn)
        layout.addWidget(barcode_label)
        layout.addLayout(barcode_layout)
        
        # Tax Rate
        tax_label = QLabel("Tax Rate (%):")
        self.tax_input = QDoubleSpinBox()
        self.tax_input.setMaximum(100.0)
        self.tax_input.setValue(5.0)
        layout.addWidget(tax_label)
        layout.addWidget(self.tax_input)
        
        # Available
        self.available_check = QCheckBox("Available")
        self.available_check.setChecked(True)
        layout.addWidget(self.available_check)
        
        # Inventory settings
        inventory_group = QGroupBox("Inventory Settings")
        inventory_layout = QVBoxLayout()
        
        min_stock_label = QLabel("Min Stock:")
        self.min_stock_input = QDoubleSpinBox()
        self.min_stock_input.setMaximum(99999)
        self.min_stock_input.setValue(10)
        inventory_layout.addWidget(min_stock_label)
        inventory_layout.addWidget(self.min_stock_input)
        
        current_stock_label = QLabel("Current Stock:")
        self.current_stock_input = QDoubleSpinBox()
        self.current_stock_input.setMaximum(99999)
        inventory_layout.addWidget(current_stock_label)
        inventory_layout.addWidget(self.current_stock_input)
        
        inventory_group.setLayout(inventory_layout)
        layout.addWidget(inventory_group)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.save_item)
        button_layout.addWidget(save_btn)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def load_item_data(self):
        """Load item data for editing"""
        session = Database.get_session()
        try:
            item = session.query(MenuItem).filter_by(id=self.item_id).first()
            if item:
                self.name_input.setText(item.name)
                self.category_input.setCurrentText(item.category or "")
                self.desc_input.setPlainText(item.description or "")
                self.price_input.setValue(item.price)
                self.cost_price_input.setValue(item.cost_price)
                self.sku_input.setText(item.sku or "")
                self.barcode_input.setText(item.barcode or "")
                self.tax_input.setValue(item.tax_rate)
                self.available_check.setChecked(item.available)
                
                if item.inventory:
                    self.min_stock_input.setValue(item.inventory.min_stock)
                    self.current_stock_input.setValue(item.inventory.current_stock)
        finally:
            session.close()
    
    def generate_barcode(self):
        """Generate random barcode"""
        from utils.helpers import generate_barcode
        self.barcode_input.setText(generate_barcode())
    
    def save_item(self):
        """Save menu item"""
        if not self.name_input.text().strip():
            QMessageBox.warning(self, "Error", "Please enter item name")
            return
        
        if self.price_input.value() <= 0:
            QMessageBox.warning(self, "Error", "Price must be greater than 0")
            return
        
        session = Database.get_session()
        try:
            if self.item_id:
                item = session.query(MenuItem).filter_by(id=self.item_id).first()
            else:
                item = MenuItem()
                session.add(item)
            
            item.name = self.name_input.text().strip()
            item.category = self.category_input.currentText()
            item.description = self.desc_input.toPlainText()
            item.price = self.price_input.value()
            item.cost_price = self.cost_price_input.value()
            item.sku = self.sku_input.text().strip() or None
            item.barcode = self.barcode_input.text().strip() or None
            item.tax_rate = self.tax_input.value()
            item.available = self.available_check.isChecked()
            
            session.commit()
            session.refresh(item)
            
            # Update inventory
            if not item.inventory:
                inventory = Inventory(
                    menu_item_id=item.id,
                    current_stock=int(self.current_stock_input.value()),
                    min_stock=int(self.min_stock_input.value())
                )
                session.add(inventory)
            else:
                item.inventory.current_stock = int(self.current_stock_input.value())
                item.inventory.min_stock = int(self.min_stock_input.value())
            
            session.commit()
            
            # Sync to platforms if available
            if Settings.SWIGGY_API_KEY or Settings.ZOMATO_API_KEY:
                sync_results = self.menu_sync.sync_item_to_all_platforms(item.id, item.available)
                # Optionally show sync results or log them
            
            self.accept()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save item: {str(e)}")
            session.rollback()
        finally:
            session.close()
