"""
Billing and payment screen
"""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QComboBox, QDoubleSpinBox,
    QLineEdit, QGroupBox, QMessageBox, QHeaderView, QDialog,
    QRadioButton, QButtonGroup, QCheckBox
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont
from core.database import Database
from core.models import Order, PaymentMethod, PaymentStatus
from core.order_manager import OrderManager
from utils.helpers import format_currency
from utils.printer import ReceiptPrinter
from datetime import datetime

class BillingScreen(QWidget):
    """Billing and payment interface"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_order_id = None
        self.init_ui()
        self.load_orders()
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Header
        header_layout = QHBoxLayout()
        title = QLabel("Billing & Payments")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.load_orders)
        header_layout.addWidget(refresh_btn)
        
        layout.addLayout(header_layout)
        
        # Main content
        content_layout = QHBoxLayout()
        
        # Left - Orders list
        orders_group = QGroupBox("Orders")
        orders_layout = QVBoxLayout()
        
        self.orders_table = QTableWidget()
        self.orders_table.setColumnCount(5)
        self.orders_table.setHorizontalHeaderLabels([
            "Order #", "Type", "Status", "Total", "Action"
        ])
        self.orders_table.horizontalHeader().setStretchLastSection(True)
        self.orders_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.orders_table.itemSelectionChanged.connect(self.on_order_selected)
        orders_layout.addWidget(self.orders_table)
        
        orders_group.setLayout(orders_layout)
        content_layout.addWidget(orders_group, 1)
        
        # Right - Order details and payment
        details_group = QGroupBox("Order Details & Payment")
        details_layout = QVBoxLayout()
        
        # Order info
        self.order_info_label = QLabel("Select an order to view details")
        details_layout.addWidget(self.order_info_label)
        
        # Order items
        self.order_items_table = QTableWidget()
        self.order_items_table.setColumnCount(4)
        self.order_items_table.setHorizontalHeaderLabels(["Item", "Qty", "Price", "Total"])
        self.order_items_table.horizontalHeader().setStretchLastSection(True)
        details_layout.addWidget(self.order_items_table)
        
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
        details_layout.addWidget(totals_group)
        
        # Discount section
        discount_group = QGroupBox("Apply Discount")
        discount_layout = QVBoxLayout()
        
        discount_type_layout = QHBoxLayout()
        self.discount_type_group = QButtonGroup()
        self.percentage_radio = QRadioButton("Percentage")
        self.fixed_radio = QRadioButton("Fixed Amount")
        self.discount_type_group.addButton(self.percentage_radio, 0)
        self.discount_type_group.addButton(self.fixed_radio, 1)
        self.percentage_radio.setChecked(True)
        discount_type_layout.addWidget(self.percentage_radio)
        discount_type_layout.addWidget(self.fixed_radio)
        discount_layout.addLayout(discount_type_layout)
        
        discount_value_layout = QHBoxLayout()
        discount_value_layout.addWidget(QLabel("Value:"))
        self.discount_value_input = QDoubleSpinBox()
        self.discount_value_input.setMaximum(99999.99)
        discount_value_layout.addWidget(self.discount_value_input)
        
        apply_discount_btn = QPushButton("Apply Discount")
        apply_discount_btn.clicked.connect(self.apply_discount)
        discount_value_layout.addWidget(apply_discount_btn)
        discount_layout.addLayout(discount_value_layout)
        
        discount_group.setLayout(discount_layout)
        details_layout.addWidget(discount_group)
        
        # Payment section
        payment_group = QGroupBox("Payment")
        payment_layout = QVBoxLayout()
        
        payment_method_layout = QHBoxLayout()
        payment_method_layout.addWidget(QLabel("Method:"))
        self.payment_method_combo = QComboBox()
        self.payment_method_combo.addItems([
            "Cash", "Card", "UPI", "Wallet", "Contactless"
        ])
        payment_method_layout.addWidget(self.payment_method_combo)
        payment_layout.addLayout(payment_method_layout)
        
        # Split payment
        self.split_payment_check = QCheckBox("Split Payment")
        self.split_payment_check.toggled.connect(self.toggle_split_payment)
        payment_layout.addWidget(self.split_payment_check)
        
        self.split_payment_widget = QWidget()
        split_layout = QVBoxLayout()
        self.split_payments_table = QTableWidget()
        self.split_payments_table.setColumnCount(3)
        self.split_payments_table.setHorizontalHeaderLabels(["Method", "Amount", "Action"])
        split_layout.addWidget(self.split_payments_table)
        
        add_split_btn = QPushButton("Add Payment")
        add_split_btn.clicked.connect(self.add_split_payment)
        split_layout.addWidget(add_split_btn)
        self.split_payment_widget.setLayout(split_layout)
        self.split_payment_widget.setVisible(False)
        payment_layout.addWidget(self.split_payment_widget)
        
        # Amount
        amount_layout = QHBoxLayout()
        amount_layout.addWidget(QLabel("Amount:"))
        self.amount_input = QDoubleSpinBox()
        self.amount_input.setMaximum(99999.99)
        self.amount_input.setPrefix("₹ ")
        amount_layout.addWidget(self.amount_input)
        payment_layout.addLayout(amount_layout)
        
        # Transaction ID
        transaction_layout = QHBoxLayout()
        transaction_layout.addWidget(QLabel("Transaction ID:"))
        self.transaction_id_input = QLineEdit()
        transaction_layout.addWidget(self.transaction_id_input)
        payment_layout.addLayout(transaction_layout)
        
        # Payment buttons
        button_layout = QHBoxLayout()
        
        process_payment_btn = QPushButton("Process Payment")
        process_payment_btn.clicked.connect(self.process_payment)
        button_layout.addWidget(process_payment_btn)
        
        print_receipt_btn = QPushButton("Print Receipt")
        print_receipt_btn.clicked.connect(self.print_receipt)
        button_layout.addWidget(print_receipt_btn)
        
        email_receipt_btn = QPushButton("Email Receipt")
        email_receipt_btn.clicked.connect(self.email_receipt)
        button_layout.addWidget(email_receipt_btn)
        
        payment_layout.addLayout(button_layout)
        
        payment_group.setLayout(payment_layout)
        details_layout.addWidget(payment_group)
        
        details_group.setLayout(details_layout)
        content_layout.addWidget(details_group, 1)
        
        layout.addLayout(content_layout)
        
        self.setLayout(layout)
    
    def load_orders(self):
        """Load orders from database"""
        session = Database.get_session()
        try:
            orders = session.query(Order).order_by(Order.created_at.desc()).limit(100).all()
            
            self.orders_table.setRowCount(len(orders))
            
            for row, order in enumerate(orders):
                self.orders_table.setItem(row, 0, QTableWidgetItem(order.order_number))
                self.orders_table.setItem(row, 1, QTableWidgetItem(order.order_type.value))
                self.orders_table.setItem(row, 2, QTableWidgetItem(order.status.value))
                self.orders_table.setItem(row, 3, QTableWidgetItem(format_currency(order.total)))
                
                view_btn = QPushButton("View")
                view_btn.clicked.connect(lambda checked, order_id=order.id: self.view_order(order_id))
                self.orders_table.setCellWidget(row, 4, view_btn)
                
        finally:
            session.close()
    
    def on_order_selected(self):
        """Handle order selection"""
        selected = self.orders_table.selectedItems()
        if selected:
            row = selected[0].row()
            order_number = self.orders_table.item(row, 0).text()
            session = Database.get_session()
            try:
                order = session.query(Order).filter_by(order_number=order_number).first()
                if order:
                    self.view_order(order.id)
            finally:
                session.close()
    
    def view_order(self, order_id):
        """View order details"""
        self.current_order_id = order_id
        order = OrderManager.get_order(order_id)
        
        if not order:
            return
        
        # Update order info
        info_text = f"Order #: {order.order_number}\n"
        info_text += f"Type: {order.order_type.value}\n"
        info_text += f"Status: {order.status.value}\n"
        info_text += f"Date: {order.created_at.strftime('%Y-%m-%d %H:%M')}"
        self.order_info_label.setText(info_text)
        
        # Update order items
        self.order_items_table.setRowCount(len(order.items))
        for row, item in enumerate(order.items):
            self.order_items_table.setItem(row, 0, QTableWidgetItem(item.menu_item.name))
            self.order_items_table.setItem(row, 1, QTableWidgetItem(str(item.quantity)))
            self.order_items_table.setItem(row, 2, QTableWidgetItem(format_currency(item.unit_price)))
            self.order_items_table.setItem(row, 3, QTableWidgetItem(format_currency(item.total_price)))
        
        # Update totals
        self.subtotal_label.setText(f"Subtotal: {format_currency(order.subtotal)}")
        self.tax_label.setText(f"Tax: {format_currency(order.tax_amount)}")
        self.discount_label.setText(f"Discount: {format_currency(order.discount_amount)}")
        self.total_label.setText(f"Total: {format_currency(order.total)}")
        
        # Set amount input to total
        self.amount_input.setValue(order.total)
    
    def apply_discount(self):
        """Apply discount to order"""
        if not self.current_order_id:
            QMessageBox.warning(self, "Warning", "Please select an order first")
            return
        
        discount_type = "percentage" if self.percentage_radio.isChecked() else "fixed"
        discount_value = self.discount_value_input.value()
        
        if discount_value <= 0:
            QMessageBox.warning(self, "Warning", "Discount value must be greater than 0")
            return
        
        try:
            OrderManager.apply_discount(
                self.current_order_id,
                discount_type,
                discount_value
            )
            self.view_order(self.current_order_id)
            QMessageBox.information(self, "Success", "Discount applied successfully")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
    
    def toggle_split_payment(self, checked):
        """Toggle split payment widget"""
        self.split_payment_widget.setVisible(checked)
        if checked:
            self.split_payments_table.setRowCount(0)
    
    def add_split_payment(self):
        """Add split payment"""
        if not self.current_order_id:
            QMessageBox.warning(self, "Warning", "Please select an order first")
            return
        
        dialog = SplitPaymentDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            row = self.split_payments_table.rowCount()
            self.split_payments_table.insertRow(row)
            self.split_payments_table.setItem(row, 0, QTableWidgetItem(dialog.method))
            self.split_payments_table.setItem(row, 1, QTableWidgetItem(format_currency(dialog.amount)))
            
            remove_btn = QPushButton("Remove")
            remove_btn.clicked.connect(lambda: self.split_payments_table.removeRow(row))
            self.split_payments_table.setCellWidget(row, 2, remove_btn)
    
    def process_payment(self):
        """Process payment for order"""
        if not self.current_order_id:
            QMessageBox.warning(self, "Warning", "Please select an order first")
            return
        
        order = OrderManager.get_order(self.current_order_id)
        
        if self.split_payment_check.isChecked():
            # Process split payments
            total_paid = 0.0
            for row in range(self.split_payments_table.rowCount()):
                method = self.split_payments_table.item(row, 0).text()
                amount_str = self.split_payments_table.item(row, 1).text().replace("₹", "").replace(",", "").strip()
                amount = float(amount_str)
                total_paid += amount
                
                payment_method_map = {
                    "Cash": PaymentMethod.CASH,
                    "Card": PaymentMethod.CARD,
                    "UPI": PaymentMethod.UPI,
                    "Wallet": PaymentMethod.WALLET,
                    "Contactless": PaymentMethod.CONTACTLESS
                }
                
                try:
                    OrderManager.process_payment(
                        self.current_order_id,
                        payment_method_map.get(method, PaymentMethod.CASH),
                        amount
                    )
                except Exception as e:
                    QMessageBox.critical(self, "Error", f"Failed to process payment: {str(e)}")
                    return
            
            if abs(total_paid - order.total) > 0.01:
                QMessageBox.warning(self, "Warning", f"Total payments ({format_currency(total_paid)}) doesn't match order total ({format_currency(order.total)})")
        else:
            # Single payment
            payment_method_map = {
                "Cash": PaymentMethod.CASH,
                "Card": PaymentMethod.CARD,
                "UPI": PaymentMethod.UPI,
                "Wallet": PaymentMethod.WALLET,
                "Contactless": PaymentMethod.CONTACTLESS
            }
            
            method = payment_method_map.get(self.payment_method_combo.currentText(), PaymentMethod.CASH)
            amount = self.amount_input.value()
            transaction_id = self.transaction_id_input.text().strip() or None
            
            try:
                OrderManager.process_payment(
                    self.current_order_id,
                    method,
                    amount,
                    transaction_id=transaction_id
                )
                QMessageBox.information(self, "Success", "Payment processed successfully")
                self.load_orders()
                self.current_order_id = None
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))
    
    def print_receipt(self):
        """Print receipt"""
        if not self.current_order_id:
            QMessageBox.warning(self, "Warning", "Please select an order first")
            return
        
        try:
            printer = ReceiptPrinter()
            printer.print_receipt(self.current_order_id)
            QMessageBox.information(self, "Success", "Receipt sent to printer")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to print receipt: {str(e)}")
    
    def email_receipt(self):
        """Email receipt"""
        if not self.current_order_id:
            QMessageBox.warning(self, "Warning", "Please select an order first")
            return
        
        order = OrderManager.get_order(self.current_order_id)
        if not order.customer or not order.customer.email:
            QMessageBox.warning(self, "Warning", "Customer email not available")
            return
        
        try:
            from utils.printer import ReceiptPrinter
            printer = ReceiptPrinter()
            printer.email_receipt(self.current_order_id, order.customer.email)
            QMessageBox.information(self, "Success", "Receipt sent to email")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to send email: {str(e)}")


class SplitPaymentDialog(QDialog):
    """Dialog for split payment"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.method = None
        self.amount = 0.0
        self.init_ui()
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle("Add Split Payment")
        self.setFixedSize(300, 150)
        
        layout = QVBoxLayout()
        
        method_label = QLabel("Payment Method:")
        self.method_combo = QComboBox()
        self.method_combo.addItems(["Cash", "Card", "UPI", "Wallet", "Contactless"])
        layout.addWidget(method_label)
        layout.addWidget(self.method_combo)
        
        amount_label = QLabel("Amount:")
        self.amount_input = QDoubleSpinBox()
        self.amount_input.setMaximum(99999.99)
        self.amount_input.setPrefix("₹ ")
        layout.addWidget(amount_label)
        layout.addWidget(self.amount_input)
        
        button_layout = QHBoxLayout()
        
        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(self.accept_dialog)
        button_layout.addWidget(ok_btn)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    def accept_dialog(self):
        """Accept dialog"""
        if self.amount_input.value() <= 0:
            QMessageBox.warning(self, "Error", "Amount must be greater than 0")
            return
        
        self.method = self.method_combo.currentText()
        self.amount = self.amount_input.value()
        self.accept()
