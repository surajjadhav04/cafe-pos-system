"""
User management screen (Admin/Manager only)
"""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QDialog, QLineEdit,
    QComboBox, QCheckBox, QMessageBox, QHeaderView
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from core.database import Database
from core.models import User, UserRole
import hashlib

class UserManager(QWidget):
    """User management interface"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        self.load_users()
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Header
        header_layout = QHBoxLayout()
        title = QLabel("User Management")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        add_btn = QPushButton("Add User")
        add_btn.clicked.connect(self.add_user)
        header_layout.addWidget(add_btn)
        
        layout.addLayout(header_layout)
        
        # Users table
        self.users_table = QTableWidget()
        self.users_table.setColumnCount(6)
        self.users_table.setHorizontalHeaderLabels([
            "Username", "Full Name", "Email", "Role", "Active", "Actions"
        ])
        self.users_table.horizontalHeader().setStretchLastSection(True)
        self.users_table.setSelectionBehavior(QTableWidget.SelectRows)
        layout.addWidget(self.users_table)
        
        self.setLayout(layout)
    
    def load_users(self):
        """Load users from database"""
        session = Database.get_session()
        try:
            users = session.query(User).all()
            
            self.users_table.setRowCount(len(users))
            
            for row, user in enumerate(users):
                self.users_table.setItem(row, 0, QTableWidgetItem(user.username))
                self.users_table.setItem(row, 1, QTableWidgetItem(user.full_name))
                self.users_table.setItem(row, 2, QTableWidgetItem(user.email or ""))
                self.users_table.setItem(row, 3, QTableWidgetItem(user.role.value))
                
                active_item = QTableWidgetItem("Yes" if user.active else "No")
                active_item.setTextAlignment(Qt.AlignCenter)
                self.users_table.setItem(row, 4, active_item)
                
                # Action buttons
                button_layout = QHBoxLayout()
                button_widget = QWidget()
                
                edit_btn = QPushButton("Edit")
                edit_btn.clicked.connect(lambda checked, user_id=user.id: self.edit_user(user_id))
                button_layout.addWidget(edit_btn)
                
                delete_btn = QPushButton("Delete")
                delete_btn.clicked.connect(lambda checked, user_id=user.id: self.delete_user(user_id))
                button_layout.addWidget(delete_btn)
                
                button_widget.setLayout(button_layout)
                self.users_table.setCellWidget(row, 5, button_widget)
                
        finally:
            session.close()
    
    def add_user(self):
        """Open dialog to add new user"""
        dialog = UserDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            self.load_users()
    
    def edit_user(self, user_id):
        """Open dialog to edit user"""
        dialog = UserDialog(self, user_id)
        if dialog.exec_() == QDialog.Accepted:
            self.load_users()
    
    def delete_user(self, user_id):
        """Delete user"""
        session = Database.get_session()
        try:
            user = session.query(User).filter_by(id=user_id).first()
            if user and user.role == UserRole.ADMIN:
                QMessageBox.warning(self, "Error", "Cannot delete admin user")
                return
            
            reply = QMessageBox.question(
                self, "Confirm Delete",
                "Are you sure you want to delete this user?",
                QMessageBox.Yes | QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                session.delete(user)
                session.commit()
                self.load_users()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to delete user: {str(e)}")
            session.rollback()
        finally:
            session.close()


class UserDialog(QDialog):
    """Dialog for adding/editing users"""
    
    def __init__(self, parent=None, user_id=None):
        super().__init__(parent)
        self.user_id = user_id
        self.init_ui()
        if user_id:
            self.load_user_data()
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle("Add User" if not self.user_id else "Edit User")
        self.setFixedSize(400, 400)
        
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Username
        username_label = QLabel("Username:")
        self.username_input = QLineEdit()
        if self.user_id:
            self.username_input.setReadOnly(True)
        layout.addWidget(username_label)
        layout.addWidget(self.username_input)
        
        # Full Name
        name_label = QLabel("Full Name:")
        self.name_input = QLineEdit()
        layout.addWidget(name_label)
        layout.addWidget(self.name_input)
        
        # Email
        email_label = QLabel("Email:")
        self.email_input = QLineEdit()
        layout.addWidget(email_label)
        layout.addWidget(self.email_input)
        
        # Phone
        phone_label = QLabel("Phone:")
        self.phone_input = QLineEdit()
        layout.addWidget(phone_label)
        layout.addWidget(self.phone_input)
        
        # Password
        password_label = QLabel("Password:" + ("" if not self.user_id else " (leave blank to keep current)"))
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(password_label)
        layout.addWidget(self.password_input)
        
        # Role
        role_label = QLabel("Role:")
        self.role_combo = QComboBox()
        self.role_combo.addItems([r.value for r in UserRole])
        layout.addWidget(role_label)
        layout.addWidget(self.role_combo)
        
        # Active
        self.active_check = QCheckBox("Active")
        self.active_check.setChecked(True)
        layout.addWidget(self.active_check)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.save_user)
        button_layout.addWidget(save_btn)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def load_user_data(self):
        """Load user data for editing"""
        session = Database.get_session()
        try:
            user = session.query(User).filter_by(id=self.user_id).first()
            if user:
                self.username_input.setText(user.username)
                self.name_input.setText(user.full_name)
                self.email_input.setText(user.email or "")
                self.phone_input.setText(user.phone or "")
                index = self.role_combo.findText(user.role.value)
                if index >= 0:
                    self.role_combo.setCurrentIndex(index)
                self.active_check.setChecked(user.active)
        finally:
            session.close()
    
    def save_user(self):
        """Save user"""
        if not self.username_input.text().strip():
            QMessageBox.warning(self, "Error", "Please enter username")
            return
        
        if not self.name_input.text().strip():
            QMessageBox.warning(self, "Error", "Please enter full name")
            return
        
        if not self.user_id and not self.password_input.text():
            QMessageBox.warning(self, "Error", "Please enter password")
            return
        
        session = Database.get_session()
        try:
            if self.user_id:
                user = session.query(User).filter_by(id=self.user_id).first()
            else:
                # Check if username already exists
                existing = session.query(User).filter_by(username=self.username_input.text().strip()).first()
                if existing:
                    QMessageBox.warning(self, "Error", "Username already exists")
                    return
                user = User()
                session.add(user)
            
            user.username = self.username_input.text().strip()
            user.full_name = self.name_input.text().strip()
            user.email = self.email_input.text().strip() or None
            user.phone = self.phone_input.text().strip() or None
            user.role = UserRole(self.role_combo.currentText())
            user.active = self.active_check.isChecked()
            
            # Update password if provided
            if self.password_input.text():
                password_hash = hashlib.sha256(self.password_input.text().encode()).hexdigest()
                user.password_hash = password_hash
            
            session.commit()
            self.accept()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save user: {str(e)}")
            session.rollback()
        finally:
            session.close()
