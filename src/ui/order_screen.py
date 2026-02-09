"""
Order taking screen
"""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QComboBox, QSpinBox,
    QLineEdit, QTextEdit, QGroupBox, QMessageBox, QHeaderView
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont
from core.database import Database
from core.models import MenuItem, OrderType, Table, OrderStatus, TableStatus
from core.order_manager import OrderManager
from utils.helpers import format_currency
from datetime import datetime

class OrderScreen(QWidget):
    """Order taking interface"""
    
    order_created = pyqtSignal(int)  # order_id
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_order = None
        self.init_ui()
        self.load_menu_items()
        self.load_tables()
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Header
        header_layout = QHBoxLayout()
        title = QLabel("New Order")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        self.order_number_label = QLabel("Order #: -")
        header_layout.addWidget(self.order_number_label)
        
        layout.addLayout(header_layout)
        
        # Main content area
        content_layout = QHBoxLayout()
        
        # Left side - Menu items
        left_group = QGroupBox("Menu Items")
        left_layout = QVBoxLayout()
        
        # Search
        search_layout = QHBoxLayout()
        search_label = QLabel("Search:")
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search menu items...")
        self.search_input.textChanged.connect(self.filter_menu_items)
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_input)
        left_layout.addLayout(search_layout)
        
        # Category filter
        category_layout = QHBoxLayout()
        category_label = QLabel("Category:")
        self.category_filter = QComboBox()
        self.category_filter.addItem("All Categories")
        self.category_filter.currentTextChanged.connect(self.filter_menu_items)
        category_layout.addWidget(category_label)
        category_layout.addWidget(self.category_filter)
        left_layout.addLayout(category_layout)
        
        # Menu items table
        self.menu_table = QTableWidget()
        self.menu_table.setColumnCount(4)
        self.menu_table.setHorizontalHeaderLabels(["Name", "Category", "Price", "Action"])
        self.menu_table.horizontalHeader().setStretchLastSection(True)
        self.menu_table.setSelectionBehavior(QTableWidget.SelectRows)
        left_layout.addWidget(self.menu_table)
        
        left_group.setLayout(left_layout)
        content_layout.addWidget(left_group, 2)
        
        # Right side - Order items
        right_group = QGroupBox("Order Details")
        right_layout = QVBoxLayout()
        
        # Order type and table
        order_info_layout = QHBoxLayout()
        order_type_label = QLabel("Order Type:")
        self.order_type_combo = QComboBox()
        self.order_type_combo.addItems(["Dine In", "Takeaway", "Delivery"])
        order_info_layout.addWidget(order_type_label)
        order_info_layout.addWidget(self.order_type_combo)
        
        table_label = QLabel("Table:")
        self.table_combo = QComboBox()
        self.table_combo.addItem("Select Table")
        order_info_layout.addWidget(table_label)
        order_info_layout.addWidget(self.table_combo)
        
        right_layout.addLayout(order_info_layout)
        
        # Order items table
        self.order_items_table = QTableWidget()
        self.order_items_table.setColumnCount(5)
        self.order_items_table.setHorizontalHeaderLabels(["Item", "Qty", "Price", "Total", "Action"])
        self.order_items_table.horizontalHeader().setStretchLastSection(True)
        right_layout.addWidget(self.order_items_table)
        
        # Totals
        totals_group = QGroupBox("Totals")
        totals_layout = QVBoxLayout()
        
        self.subtotal_label = QLabel("Subtotal: ₹0.00")
        totals_layout.addWidget(self.subtotal_label)
        
        self.tax_label = QLabel("Tax: ₹0.00")
        totals_layout.addWidget(self.tax_label)
        
        self.discount_label = QLabel("Discount: ₹0.00")
        totals_layout.addWidget(self.discount_label)
        
        total_font = QFont()
        total_font.setPointSize(12)
        total_font.setBold(True)
        self.total_label = QLabel("Total: ₹0.00")
        self.total_label.setFont(total_font)
        totals_layout.addWidget(self.total_label)
        
        totals_group.setLayout(totals_layout)
        right_layout.addWidget(totals_group)
        
        # Notes
        notes_label = QLabel("Order Notes:")
        right_layout.addWidget(notes_label)
        self.notes_input = QTextEdit()
        self.notes_input.setMaximumHeight(80)
        right_layout.addWidget(self.notes_input)
        
        # Action buttons
        button_layout = QHBoxLayout()
        
        self.create_order_btn = QPushButton("Create Order")
        self.create_order_btn.clicked.connect(self.create_order)
        button_layout.addWidget(self.create_order_btn)
        
        self.clear_btn = QPushButton("Clear")
        self.clear_btn.clicked.connect(self.clear_order)
        button_layout.addWidget(self.clear_btn)
        
        right_layout.addLayout(button_layout)
        
        right_group.setLayout(right_layout)
        content_layout.addWidget(right_group, 1)
        
        layout.addLayout(content_layout)
        
        self.setLayout(layout)
    
    def load_menu_items(self):
        """Load menu items from database"""
        session = Database.get_session()
        try:
            items = session.query(MenuItem).filter_by(available=True).all()
            
            self.menu_table.setRowCount(len(items))
            categories = set()
            
            for row, item in enumerate(items):
                self.menu_table.setItem(row, 0, QTableWidgetItem(item.name))
                self.menu_table.setItem(row, 1, QTableWidgetItem(item.category or ""))
                self.menu_table.setItem(row, 2, QTableWidgetItem(format_currency(item.price)))
                
                add_btn = QPushButton("Add")
                add_btn.clicked.connect(lambda checked, item_id=item.id: self.add_item_to_order(item_id))
                self.menu_table.setCellWidget(row, 3, add_btn)
                
                if item.category:
                    categories.add(item.category)
            
            # Update category filter
            self.category_filter.addItems(sorted(categories))
            
        finally:
            session.close()
    
    def load_tables(self):
        """Load tables from database"""
        session = Database.get_session()
        try:
            tables = session.query(Table).filter_by(status=TableStatus.AVAILABLE).all()
            self.table_combo.clear()
            self.table_combo.addItem("Select Table")
            for table in tables:
                self.table_combo.addItem(f"Table {table.number} ({table.capacity} seats)", table.id)
        finally:
            session.close()
    
    def filter_menu_items(self):
        """Filter menu items by search and category"""
        search_text = self.search_input.text().lower()
        category = self.category_filter.currentText()
        
        session = Database.get_session()
        try:
            query = session.query(MenuItem).filter_by(available=True)
            
            if category != "All Categories":
                query = query.filter_by(category=category)
            
            items = query.all()
            
            # Filter by search text
            if search_text:
                items = [item for item in items if search_text in item.name.lower() or 
                        (item.description and search_text in item.description.lower())]
            
            self.menu_table.setRowCount(len(items))
            
            for row, item in enumerate(items):
                self.menu_table.setItem(row, 0, QTableWidgetItem(item.name))
                self.menu_table.setItem(row, 1, QTableWidgetItem(item.category or ""))
                self.menu_table.setItem(row, 2, QTableWidgetItem(format_currency(item.price)))
                
                add_btn = QPushButton("Add")
                add_btn.clicked.connect(lambda checked, item_id=item.id: self.add_item_to_order(item_id))
                self.menu_table.setCellWidget(row, 3, add_btn)
                
        finally:
            session.close()
    
    def add_item_to_order(self, menu_item_id):
        """Add item to current order"""
        if not self.current_order:
            # Create new order
            order_type_map = {
                "Dine In": OrderType.DINE_IN,
                "Takeaway": OrderType.TAKEAWAY,
                "Delivery": OrderType.DELIVERY
            }
            order_type = order_type_map.get(self.order_type_combo.currentText(), OrderType.DINE_IN)
            
            table_id = None
            if self.table_combo.currentIndex() > 0:
                table_id = self.table_combo.currentData()
            
            try:
                self.current_order = OrderManager.create_order(
                    order_type=order_type,
                    table_id=table_id
                )
                self.order_number_label.setText(f"Order #: {self.current_order.order_number}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to create order: {str(e)}")
                return
        
        # Add item to order
        try:
            OrderManager.add_item_to_order(
                self.current_order.id,
                menu_item_id,
                quantity=1
            )
            self.refresh_order_items()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))
    
    def refresh_order_items(self):
        """Refresh order items display"""
        if not self.current_order:
            self.order_items_table.setRowCount(0)
            return
        
        session = Database.get_session()
        try:
            order = OrderManager.get_order(self.current_order.id)
            items = order.items
            
            self.order_items_table.setRowCount(len(items))
            
            for row, item in enumerate(items):
                self.order_items_table.setItem(row, 0, QTableWidgetItem(item.menu_item.name))
                
                qty_spin = QSpinBox()
                qty_spin.setMinimum(1)
                qty_spin.setMaximum(100)
                qty_spin.setValue(item.quantity)
                qty_spin.valueChanged.connect(lambda val, item_id=item.id: self.update_item_quantity(item_id, val))
                self.order_items_table.setCellWidget(row, 1, qty_spin)
                
                self.order_items_table.setItem(row, 2, QTableWidgetItem(format_currency(item.unit_price)))
                self.order_items_table.setItem(row, 3, QTableWidgetItem(format_currency(item.total_price)))
                
                remove_btn = QPushButton("Remove")
                remove_btn.clicked.connect(lambda checked, item_id=item.id: self.remove_item(item_id))
                self.order_items_table.setCellWidget(row, 4, remove_btn)
            
            # Update totals
            self.subtotal_label.setText(f"Subtotal: {format_currency(order.subtotal)}")
            self.tax_label.setText(f"Tax: {format_currency(order.tax_amount)}")
            self.discount_label.setText(f"Discount: {format_currency(order.discount_amount)}")
            self.total_label.setText(f"Total: {format_currency(order.total)}")
            
        finally:
            session.close()
    
    def update_item_quantity(self, item_id, quantity):
        """Update item quantity"""
        try:
            OrderManager.update_item_quantity(self.current_order.id, item_id, quantity)
            self.refresh_order_items()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))
    
    def remove_item(self, item_id):
        """Remove item from order"""
        try:
            OrderManager.remove_item_from_order(self.current_order.id, item_id)
            self.refresh_order_items()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))
    
    def create_order(self):
        """Create order and proceed to billing"""
        if not self.current_order:
            QMessageBox.warning(self, "Warning", "Please add items to the order first")
            return
        
        if len(self.current_order.items) == 0:
            QMessageBox.warning(self, "Warning", "Order must have at least one item")
            return
        
        # Update order notes
        session = Database.get_session()
        try:
            order = session.query(Order).filter_by(id=self.current_order.id).first()
            if order:
                order.notes = self.notes_input.toPlainText()
                session.commit()
        finally:
            session.close()
        
        # Emit signal to proceed to billing
        self.order_created.emit(self.current_order.id)
    
    def clear_order(self):
        """Clear current order"""
        self.current_order = None
        self.order_number_label.setText("Order #: -")
        self.order_items_table.setRowCount(0)
        self.notes_input.clear()
        self.subtotal_label.setText("Subtotal: ₹0.00")
        self.tax_label.setText("Tax: ₹0.00")
        self.discount_label.setText("Discount: ₹0.00")
        self.total_label.setText("Total: ₹0.00")
