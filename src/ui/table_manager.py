"""
Table management screen
"""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QDialog, QLineEdit,
    QSpinBox, QComboBox, QMessageBox, QHeaderView
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from core.database import Database
from core.models import Table, TableStatus

class TableManager(QWidget):
    """Table management interface"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        self.load_tables()
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Header
        header_layout = QHBoxLayout()
        title = QLabel("Table Management")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        add_btn = QPushButton("Add Table")
        add_btn.clicked.connect(self.add_table)
        header_layout.addWidget(add_btn)
        
        layout.addLayout(header_layout)
        
        # Tables table
        self.tables_table = QTableWidget()
        self.tables_table.setColumnCount(5)
        self.tables_table.setHorizontalHeaderLabels([
            "Table #", "Capacity", "Status", "Location", "Actions"
        ])
        self.tables_table.horizontalHeader().setStretchLastSection(True)
        self.tables_table.setSelectionBehavior(QTableWidget.SelectRows)
        layout.addWidget(self.tables_table)
        
        self.setLayout(layout)
    
    def load_tables(self):
        """Load tables from database"""
        session = Database.get_session()
        try:
            tables = session.query(Table).all()
            
            self.tables_table.setRowCount(len(tables))
            
            for row, table in enumerate(tables):
                self.tables_table.setItem(row, 0, QTableWidgetItem(table.number))
                self.tables_table.setItem(row, 1, QTableWidgetItem(str(table.capacity)))
                self.tables_table.setItem(row, 2, QTableWidgetItem(table.status.value))
                self.tables_table.setItem(row, 3, QTableWidgetItem(table.location or ""))
                
                # Action buttons
                button_layout = QHBoxLayout()
                button_widget = QWidget()
                
                edit_btn = QPushButton("Edit")
                edit_btn.clicked.connect(lambda checked, table_id=table.id: self.edit_table(table_id))
                button_layout.addWidget(edit_btn)
                
                delete_btn = QPushButton("Delete")
                delete_btn.clicked.connect(lambda checked, table_id=table.id: self.delete_table(table_id))
                button_layout.addWidget(delete_btn)
                
                button_widget.setLayout(button_layout)
                self.tables_table.setCellWidget(row, 4, button_widget)
                
        finally:
            session.close()
    
    def add_table(self):
        """Open dialog to add new table"""
        dialog = TableDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            self.load_tables()
    
    def edit_table(self, table_id):
        """Open dialog to edit table"""
        dialog = TableDialog(self, table_id)
        if dialog.exec_() == QDialog.Accepted:
            self.load_tables()
    
    def delete_table(self, table_id):
        """Delete table"""
        reply = QMessageBox.question(
            self, "Confirm Delete",
            "Are you sure you want to delete this table?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            session = Database.get_session()
            try:
                table = session.query(Table).filter_by(id=table_id).first()
                if table:
                    session.delete(table)
                    session.commit()
                    self.load_tables()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete table: {str(e)}")
                session.rollback()
            finally:
                session.close()


class TableDialog(QDialog):
    """Dialog for adding/editing tables"""
    
    def __init__(self, parent=None, table_id=None):
        super().__init__(parent)
        self.table_id = table_id
        self.init_ui()
        if table_id:
            self.load_table_data()
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle("Add Table" if not self.table_id else "Edit Table")
        self.setFixedSize(400, 250)
        
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Table number
        number_label = QLabel("Table Number:")
        self.number_input = QLineEdit()
        layout.addWidget(number_label)
        layout.addWidget(self.number_input)
        
        # Capacity
        capacity_label = QLabel("Capacity:")
        self.capacity_input = QSpinBox()
        self.capacity_input.setMinimum(1)
        self.capacity_input.setMaximum(50)
        self.capacity_input.setValue(4)
        layout.addWidget(capacity_label)
        layout.addWidget(self.capacity_input)
        
        # Location
        location_label = QLabel("Location:")
        self.location_input = QComboBox()
        self.location_input.setEditable(True)
        self.location_input.addItems(["Indoor", "Outdoor", "VIP", "Terrace"])
        layout.addWidget(location_label)
        layout.addWidget(self.location_input)
        
        # Status
        status_label = QLabel("Status:")
        self.status_combo = QComboBox()
        self.status_combo.addItems([s.value for s in TableStatus])
        layout.addWidget(status_label)
        layout.addWidget(self.status_combo)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.save_table)
        button_layout.addWidget(save_btn)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def load_table_data(self):
        """Load table data for editing"""
        session = Database.get_session()
        try:
            table = session.query(Table).filter_by(id=self.table_id).first()
            if table:
                self.number_input.setText(table.number)
                self.capacity_input.setValue(table.capacity)
                self.location_input.setCurrentText(table.location or "")
                index = self.status_combo.findText(table.status.value)
                if index >= 0:
                    self.status_combo.setCurrentIndex(index)
        finally:
            session.close()
    
    def save_table(self):
        """Save table"""
        if not self.number_input.text().strip():
            QMessageBox.warning(self, "Error", "Please enter table number")
            return
        
        session = Database.get_session()
        try:
            if self.table_id:
                table = session.query(Table).filter_by(id=self.table_id).first()
            else:
                # Check if table number already exists
                existing = session.query(Table).filter_by(number=self.number_input.text().strip()).first()
                if existing:
                    QMessageBox.warning(self, "Error", "Table number already exists")
                    return
                table = Table()
                session.add(table)
            
            table.number = self.number_input.text().strip()
            table.capacity = self.capacity_input.value()
            table.location = self.location_input.currentText()
            table.status = TableStatus(self.status_combo.currentText())
            
            session.commit()
            self.accept()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save table: {str(e)}")
            session.rollback()
        finally:
            session.close()
