"""
Customer management screen
"""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QDialog, QLineEdit,
    QTextEdit, QSpinBox, QMessageBox, QHeaderView
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from core.database import Database
from core.models import Customer
from utils.helpers import format_currency, validate_phone, validate_email

class CustomerManager(QWidget):
    """Customer management interface"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        self.load_customers()
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Header
        header_layout = QHBoxLayout()
        title = QLabel("Customer Management")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        add_btn = QPushButton("Add Customer")
        add_btn.clicked.connect(self.add_customer)
        header_layout.addWidget(add_btn)
        
        layout.addLayout(header_layout)
        
        # Customers table
        self.customers_table = QTableWidget()
        self.customers_table.setColumnCount(6)
        self.customers_table.setHorizontalHeaderLabels([
            "Name", "Phone", "Email", "Loyalty Points", "Total Spent", "Actions"
        ])
        self.customers_table.horizontalHeader().setStretchLastSection(True)
        self.customers_table.setSelectionBehavior(QTableWidget.SelectRows)
        layout.addWidget(self.customers_table)
        
        self.setLayout(layout)
    
    def load_customers(self):
        """Load customers from database"""
        session = Database.get_session()
        try:
            customers = session.query(Customer).all()
            
            self.customers_table.setRowCount(len(customers))
            
            for row, customer in enumerate(customers):
                self.customers_table.setItem(row, 0, QTableWidgetItem(customer.name))
                self.customers_table.setItem(row, 1, QTableWidgetItem(customer.phone or ""))
                self.customers_table.setItem(row, 2, QTableWidgetItem(customer.email or ""))
                self.customers_table.setItem(row, 3, QTableWidgetItem(str(customer.loyalty_points)))
                self.customers_table.setItem(row, 4, QTableWidgetItem(format_currency(customer.total_spent)))
                
                # Action buttons
                button_layout = QHBoxLayout()
                button_widget = QWidget()
                
                edit_btn = QPushButton("Edit")
                edit_btn.clicked.connect(lambda checked, cust_id=customer.id: self.edit_customer(cust_id))
                button_layout.addWidget(edit_btn)
                
                view_history_btn = QPushButton("History")
                view_history_btn.clicked.connect(lambda checked, cust_id=customer.id: self.view_history(cust_id))
                button_layout.addWidget(view_history_btn)
                
                button_widget.setLayout(button_layout)
                self.customers_table.setCellWidget(row, 5, button_widget)
                
        finally:
            session.close()
    
    def add_customer(self):
        """Open dialog to add new customer"""
        dialog = CustomerDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            self.load_customers()
    
    def edit_customer(self, customer_id):
        """Open dialog to edit customer"""
        dialog = CustomerDialog(self, customer_id)
        if dialog.exec_() == QDialog.Accepted:
            self.load_customers()
    
    def view_history(self, customer_id):
        """View customer order history"""
        dialog = CustomerHistoryDialog(self, customer_id)
        dialog.exec_()


class CustomerDialog(QDialog):
    """Dialog for adding/editing customers"""
    
    def __init__(self, parent=None, customer_id=None):
        super().__init__(parent)
        self.customer_id = customer_id
        self.init_ui()
        if customer_id:
            self.load_customer_data()
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle("Add Customer" if not self.customer_id else "Edit Customer")
        self.setFixedSize(500, 400)
        
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Name
        name_label = QLabel("Name:")
        self.name_input = QLineEdit()
        layout.addWidget(name_label)
        layout.addWidget(self.name_input)
        
        # Phone
        phone_label = QLabel("Phone:")
        self.phone_input = QLineEdit()
        layout.addWidget(phone_label)
        layout.addWidget(self.phone_input)
        
        # Email
        email_label = QLabel("Email:")
        self.email_input = QLineEdit()
        layout.addWidget(email_label)
        layout.addWidget(self.email_input)
        
        # Address
        address_label = QLabel("Address:")
        self.address_input = QTextEdit()
        self.address_input.setMaximumHeight(80)
        layout.addWidget(address_label)
        layout.addWidget(self.address_input)
        
        # Loyalty Points (read-only if editing)
        points_label = QLabel("Loyalty Points:")
        self.points_input = QSpinBox()
        self.points_input.setMinimum(0)
        self.points_input.setMaximum(999999)
        if self.customer_id:
            self.points_input.setReadOnly(True)
        layout.addWidget(points_label)
        layout.addWidget(self.points_input)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.save_customer)
        button_layout.addWidget(save_btn)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def load_customer_data(self):
        """Load customer data for editing"""
        session = Database.get_session()
        try:
            customer = session.query(Customer).filter_by(id=self.customer_id).first()
            if customer:
                self.name_input.setText(customer.name)
                self.phone_input.setText(customer.phone or "")
                self.email_input.setText(customer.email or "")
                self.address_input.setPlainText(customer.address or "")
                self.points_input.setValue(customer.loyalty_points)
        finally:
            session.close()
    
    def save_customer(self):
        """Save customer"""
        if not self.name_input.text().strip():
            QMessageBox.warning(self, "Error", "Please enter customer name")
            return
        
        phone = self.phone_input.text().strip()
        if phone and not validate_phone(phone):
            QMessageBox.warning(self, "Error", "Invalid phone number")
            return
        
        email = self.email_input.text().strip()
        if email and not validate_email(email):
            QMessageBox.warning(self, "Error", "Invalid email address")
            return
        
        session = Database.get_session()
        try:
            if self.customer_id:
                customer = session.query(Customer).filter_by(id=self.customer_id).first()
            else:
                # Check if phone already exists
                if phone:
                    existing = session.query(Customer).filter_by(phone=phone).first()
                    if existing:
                        QMessageBox.warning(self, "Error", "Customer with this phone number already exists")
                        return
                customer = Customer()
                session.add(customer)
            
            customer.name = self.name_input.text().strip()
            customer.phone = phone or None
            customer.email = email or None
            customer.address = self.address_input.toPlainText() or None
            
            session.commit()
            self.accept()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save customer: {str(e)}")
            session.rollback()
        finally:
            session.close()


class CustomerHistoryDialog(QDialog):
    """Dialog for viewing customer order history"""
    
    def __init__(self, parent=None, customer_id=None):
        super().__init__(parent)
        self.customer_id = customer_id
        self.init_ui()
        self.load_history()
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle("Customer Order History")
        self.setFixedSize(800, 600)
        
        layout = QVBoxLayout()
        
        # Customer info
        session = Database.get_session()
        try:
            customer = session.query(Customer).filter_by(id=self.customer_id).first()
            if customer:
                info_label = QLabel(
                    f"Customer: {customer.name}\n"
                    f"Total Orders: {len(customer.orders)}\n"
                    f"Total Spent: {format_currency(customer.total_spent)}\n"
                    f"Loyalty Points: {customer.loyalty_points}"
                )
                layout.addWidget(info_label)
        finally:
            session.close()
        
        # Orders table
        self.orders_table = QTableWidget()
        self.orders_table.setColumnCount(5)
        self.orders_table.setHorizontalHeaderLabels([
            "Order #", "Date", "Type", "Status", "Total"
        ])
        self.orders_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.orders_table)
        
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)
        
        self.setLayout(layout)
    
    def load_history(self):
        """Load customer order history"""
        session = Database.get_session()
        try:
            customer = session.query(Customer).filter_by(id=self.customer_id).first()
            if customer:
                orders = customer.orders
                
                self.orders_table.setRowCount(len(orders))
                
                for row, order in enumerate(orders):
                    self.orders_table.setItem(row, 0, QTableWidgetItem(order.order_number))
                    self.orders_table.setItem(row, 1, QTableWidgetItem(
                        order.created_at.strftime("%Y-%m-%d %H:%M")
                    ))
                    self.orders_table.setItem(row, 2, QTableWidgetItem(order.order_type.value))
                    self.orders_table.setItem(row, 3, QTableWidgetItem(order.status.value))
                    self.orders_table.setItem(row, 4, QTableWidgetItem(format_currency(order.total)))
        finally:
            session.close()
