"""
Expense management screen with PDF import
"""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QDialog, QLineEdit, QTextEdit,
    QDoubleSpinBox, QComboBox, QDateEdit, QFileDialog, QMessageBox,
    QHeaderView, QGroupBox
)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont
from PyQt5.QtGui import QFont
from core.database import Database
from core.models import Expense, User
from utils.helpers import format_currency, parse_pdf_text, extract_amount_from_text, extract_date_from_text
from datetime import datetime
import os

class ExpenseManager(QWidget):
    """Expense management interface"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_user = getattr(parent, 'current_user', None)
        self.init_ui()
        self.load_expenses()
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Header
        header_layout = QHBoxLayout()
        title = QLabel("Expense Management")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        add_btn = QPushButton("Add Expense")
        add_btn.clicked.connect(self.add_expense)
        header_layout.addWidget(add_btn)
        
        import_pdf_btn = QPushButton("Import PDF Bill")
        import_pdf_btn.clicked.connect(self.import_pdf_bill)
        header_layout.addWidget(import_pdf_btn)
        
        reports_btn = QPushButton("Expense Reports")
        reports_btn.clicked.connect(self.show_expense_reports)
        header_layout.addWidget(reports_btn)
        
        layout.addLayout(header_layout)
        
        # Filters
        filter_layout = QHBoxLayout()
        
        filter_layout.addWidget(QLabel("Category:"))
        self.category_filter = QComboBox()
        self.category_filter.addItem("All Categories")
        self.category_filter.addItems([
            "Rent", "Utilities", "Supplies", "Equipment", "Maintenance",
            "Marketing", "Staff", "Other"
        ])
        self.category_filter.currentTextChanged.connect(self.load_expenses)
        filter_layout.addWidget(self.category_filter)
        
        filter_layout.addStretch()
        
        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.load_expenses)
        filter_layout.addWidget(refresh_btn)
        
        layout.addLayout(filter_layout)
        
        # Expenses table
        self.expenses_table = QTableWidget()
        self.expenses_table.setColumnCount(7)
        self.expenses_table.setHorizontalHeaderLabels([
            "Date", "Category", "Description", "Amount", "Vendor", "Bill #", "Actions"
        ])
        self.expenses_table.horizontalHeader().setStretchLastSection(True)
        self.expenses_table.setSelectionBehavior(QTableWidget.SelectRows)
        layout.addWidget(self.expenses_table)
        
        self.setLayout(layout)
    
    def load_expenses(self):
        """Load expenses from database"""
        session = Database.get_session()
        try:
            query = session.query(Expense)
            
            category = self.category_filter.currentText()
            if category != "All Categories":
                query = query.filter_by(category=category)
            
            expenses = query.order_by(Expense.created_at.desc()).all()
            
            self.expenses_table.setRowCount(len(expenses))
            
            for row, expense in enumerate(expenses):
                self.expenses_table.setItem(row, 0, QTableWidgetItem(
                    expense.bill_date.strftime("%Y-%m-%d") if expense.bill_date else expense.created_at.strftime("%Y-%m-%d")
                ))
                self.expenses_table.setItem(row, 1, QTableWidgetItem(expense.category))
                self.expenses_table.setItem(row, 2, QTableWidgetItem(expense.description or ""))
                self.expenses_table.setItem(row, 3, QTableWidgetItem(format_currency(expense.amount)))
                self.expenses_table.setItem(row, 4, QTableWidgetItem(expense.vendor or ""))
                self.expenses_table.setItem(row, 5, QTableWidgetItem(expense.bill_number or ""))
                
                # Action buttons
                button_layout = QHBoxLayout()
                button_widget = QWidget()
                
                view_btn = QPushButton("View")
                view_btn.clicked.connect(lambda checked, exp_id=expense.id: self.view_expense(exp_id))
                button_layout.addWidget(view_btn)
                
                edit_btn = QPushButton("Edit")
                edit_btn.clicked.connect(lambda checked, exp_id=expense.id: self.edit_expense(exp_id))
                button_layout.addWidget(edit_btn)
                
                delete_btn = QPushButton("Delete")
                delete_btn.clicked.connect(lambda checked, exp_id=expense.id: self.delete_expense(exp_id))
                button_layout.addWidget(delete_btn)
                
                button_widget.setLayout(button_layout)
                self.expenses_table.setCellWidget(row, 6, button_widget)
                
        finally:
            session.close()
    
    def add_expense(self):
        """Open dialog to add new expense"""
        dialog = ExpenseDialog(self, self.current_user)
        if dialog.exec_() == QDialog.Accepted:
            self.load_expenses()
    
    def edit_expense(self, expense_id):
        """Open dialog to edit expense"""
        dialog = ExpenseDialog(self, self.current_user, expense_id)
        if dialog.exec_() == QDialog.Accepted:
            self.load_expenses()
    
    def delete_expense(self, expense_id):
        """Delete expense"""
        reply = QMessageBox.question(
            self, "Confirm Delete",
            "Are you sure you want to delete this expense?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            session = Database.get_session()
            try:
                expense = session.query(Expense).filter_by(id=expense_id).first()
                if expense:
                    # Delete PDF file if exists
                    if expense.bill_pdf_path and os.path.exists(expense.bill_pdf_path):
                        try:
                            os.remove(expense.bill_pdf_path)
                        except:
                            pass
                    session.delete(expense)
                    session.commit()
                    self.load_expenses()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete expense: {str(e)}")
                session.rollback()
            finally:
                session.close()
    
    def view_expense(self, expense_id):
        """View expense details"""
        session = Database.get_session()
        try:
            expense = session.query(Expense).filter_by(id=expense_id).first()
            if expense and expense.bill_pdf_path and os.path.exists(expense.bill_pdf_path):
                import subprocess
                subprocess.Popen([expense.bill_pdf_path], shell=True)
        finally:
            session.close()
    
    def import_pdf_bill(self):
        """Import expense from PDF bill"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select PDF Bill", "", "PDF Files (*.pdf)"
        )
        
        if not file_path:
            return
        
        try:
            # Parse PDF
            text = parse_pdf_text(file_path)
            amount = extract_amount_from_text(text)
            date = extract_date_from_text(text)
            
            # Create expense dialog with pre-filled data
            dialog = ExpenseDialog(self, self.current_user)
            if amount:
                dialog.amount_input.setValue(amount)
            if date:
                dialog.bill_date_input.setDate(QDate(date.year, date.month, date.day))
            dialog.bill_pdf_path = file_path
            
            if dialog.exec_() == QDialog.Accepted:
                self.load_expenses()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to import PDF: {str(e)}")
    
    def show_expense_reports(self):
        """Show expense reports"""
        dialog = ExpenseReportDialog(self)
        dialog.exec_()


class ExpenseDialog(QDialog):
    """Dialog for adding/editing expenses"""
    
    def __init__(self, parent=None, current_user=None, expense_id=None):
        super().__init__(parent)
        self.expense_id = expense_id
        self.current_user = current_user
        self.bill_pdf_path = None
        self.init_ui()
        if expense_id:
            self.load_expense_data()
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle("Add Expense" if not self.expense_id else "Edit Expense")
        self.setFixedSize(500, 500)
        
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Category
        category_label = QLabel("Category:")
        self.category_input = QComboBox()
        self.category_input.setEditable(True)
        self.category_input.addItems([
            "Rent", "Utilities", "Supplies", "Equipment", "Maintenance",
            "Marketing", "Staff", "Other"
        ])
        layout.addWidget(category_label)
        layout.addWidget(self.category_input)
        
        # Description
        desc_label = QLabel("Description:")
        self.desc_input = QTextEdit()
        self.desc_input.setMaximumHeight(80)
        layout.addWidget(desc_label)
        layout.addWidget(self.desc_input)
        
        # Amount
        amount_label = QLabel("Amount:")
        self.amount_input = QDoubleSpinBox()
        self.amount_input.setMaximum(999999.99)
        self.amount_input.setPrefix("₹ ")
        layout.addWidget(amount_label)
        layout.addWidget(self.amount_input)
        
        # Vendor
        vendor_label = QLabel("Vendor:")
        self.vendor_input = QLineEdit()
        layout.addWidget(vendor_label)
        layout.addWidget(self.vendor_input)
        
        # Bill Number
        bill_num_label = QLabel("Bill Number:")
        self.bill_num_input = QLineEdit()
        layout.addWidget(bill_num_label)
        layout.addWidget(self.bill_num_input)
        
        # Bill Date
        bill_date_label = QLabel("Bill Date:")
        self.bill_date_input = QDateEdit()
        self.bill_date_input.setDate(QDate.currentDate())
        self.bill_date_input.setCalendarPopup(True)
        layout.addWidget(bill_date_label)
        layout.addWidget(self.bill_date_input)
        
        # Payment Method
        payment_label = QLabel("Payment Method:")
        self.payment_input = QComboBox()
        self.payment_input.addItems(["Cash", "Card", "UPI", "Bank Transfer", "Cheque"])
        layout.addWidget(payment_label)
        layout.addWidget(self.payment_input)
        
        # PDF Bill
        pdf_layout = QHBoxLayout()
        pdf_label = QLabel("PDF Bill:")
        self.pdf_path_label = QLabel("No file selected")
        select_pdf_btn = QPushButton("Select PDF")
        select_pdf_btn.clicked.connect(self.select_pdf)
        pdf_layout.addWidget(pdf_label)
        pdf_layout.addWidget(self.pdf_path_label)
        pdf_layout.addWidget(select_pdf_btn)
        layout.addLayout(pdf_layout)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.save_expense)
        button_layout.addWidget(save_btn)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def select_pdf(self):
        """Select PDF file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select PDF Bill", "", "PDF Files (*.pdf)"
        )
        
        if file_path:
            self.bill_pdf_path = file_path
            self.pdf_path_label.setText(os.path.basename(file_path))
    
    def load_expense_data(self):
        """Load expense data for editing"""
        session = Database.get_session()
        try:
            expense = session.query(Expense).filter_by(id=self.expense_id).first()
            if expense:
                self.category_input.setCurrentText(expense.category)
                self.desc_input.setPlainText(expense.description or "")
                self.amount_input.setValue(expense.amount)
                self.vendor_input.setText(expense.vendor or "")
                self.bill_num_input.setText(expense.bill_number or "")
                if expense.bill_date:
                    self.bill_date_input.setDate(QDate(
                        expense.bill_date.year,
                        expense.bill_date.month,
                        expense.bill_date.day
                    ))
                if expense.payment_method:
                    index = self.payment_input.findText(expense.payment_method)
                    if index >= 0:
                        self.payment_input.setCurrentIndex(index)
                if expense.bill_pdf_path:
                    self.bill_pdf_path = expense.bill_pdf_path
                    self.pdf_path_label.setText(os.path.basename(expense.bill_pdf_path))
        finally:
            session.close()
    
    def save_expense(self):
        """Save expense"""
        if not self.category_input.currentText().strip():
            QMessageBox.warning(self, "Error", "Please select a category")
            return
        
        if self.amount_input.value() <= 0:
            QMessageBox.warning(self, "Error", "Amount must be greater than 0")
            return
        
        session = Database.get_session()
        try:
            if self.expense_id:
                expense = session.query(Expense).filter_by(id=self.expense_id).first()
            else:
                expense = Expense()
                expense.created_by = self.current_user.id if self.current_user else None
                session.add(expense)
            
            expense.category = self.category_input.currentText().strip()
            expense.description = self.desc_input.toPlainText()
            expense.amount = self.amount_input.value()
            expense.vendor = self.vendor_input.text().strip() or None
            expense.bill_number = self.bill_num_input.text().strip() or None
            expense.bill_date = self.bill_date_input.date().toPyDate()
            expense.payment_method = self.payment_input.currentText()
            
            # Copy PDF file to assets/uploads if provided
            if self.bill_pdf_path:
                from config.settings import Settings
                Settings.ensure_assets_directory()
                uploads_dir = os.path.join(os.path.dirname(__file__), '../../assets/uploads')
                os.makedirs(uploads_dir, exist_ok=True)
                
                filename = f"expense_{expense.id or 'new'}_{os.path.basename(self.bill_pdf_path)}"
                dest_path = os.path.join(uploads_dir, filename)
                
                import shutil
                shutil.copy2(self.bill_pdf_path, dest_path)
                expense.bill_pdf_path = dest_path
            
            session.commit()
            self.accept()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save expense: {str(e)}")
            session.rollback()
        finally:
            session.close()


class ExpenseReportDialog(QDialog):
    """Dialog for expense reports"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        self.generate_report()
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle("Expense Reports")
        self.setFixedSize(800, 600)
        
        layout = QVBoxLayout()
        
        # Filters
        filter_layout = QHBoxLayout()
        
        filter_layout.addWidget(QLabel("Period:"))
        self.period_combo = QComboBox()
        self.period_combo.addItems(["Today", "This Week", "This Month", "This Year", "Custom"])
        self.period_combo.currentTextChanged.connect(self.generate_report)
        filter_layout.addWidget(self.period_combo)
        
        filter_layout.addStretch()
        
        layout.addLayout(filter_layout)
        
        # Report table
        self.report_table = QTableWidget()
        self.report_table.setColumnCount(3)
        self.report_table.setHorizontalHeaderLabels(["Category", "Count", "Total Amount"])
        self.report_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.report_table)
        
        # Summary
        self.summary_label = QLabel()
        layout.addWidget(self.summary_label)
        
        # Close button
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)
        
        self.setLayout(layout)
    
    def generate_report(self):
        """Generate expense report"""
        from utils.helpers import get_date_range
        
        period = self.period_combo.currentText().lower().replace(" ", "_")
        start_date, end_date = get_date_range(period)
        
        session = Database.get_session()
        try:
            expenses = session.query(Expense).filter(
                Expense.created_at >= start_date,
                Expense.created_at <= end_date
            ).all()
            
            # Group by category
            category_totals = {}
            for expense in expenses:
                if expense.category not in category_totals:
                    category_totals[expense.category] = {'count': 0, 'total': 0.0}
                category_totals[expense.category]['count'] += 1
                category_totals[expense.category]['total'] += expense.amount
            
            # Display in table
            self.report_table.setRowCount(len(category_totals))
            row = 0
            grand_total = 0.0
            total_count = 0
            
            for category, data in sorted(category_totals.items()):
                self.report_table.setItem(row, 0, QTableWidgetItem(category))
                self.report_table.setItem(row, 1, QTableWidgetItem(str(data['count'])))
                self.report_table.setItem(row, 2, QTableWidgetItem(format_currency(data['total'])))
                grand_total += data['total']
                total_count += data['count']
                row += 1
            
            # Summary
            self.summary_label.setText(
                f"Total Expenses: {format_currency(grand_total)} | "
                f"Total Records: {total_count} | "
                f"Period: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}"
            )
            
        finally:
            session.close()
