"""
Main window for the POS system
"""
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QMenuBar,
    QStatusBar, QToolBar, QAction, QStackedWidget, QLabel, QPushButton
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QIcon, QFont
from ui.order_screen import OrderScreen
from ui.menu_manager import MenuManager
from ui.billing_screen import BillingScreen
from ui.table_manager import TableManager
from ui.reports_screen import ReportsScreen
from ui.expense_manager import ExpenseManager
from ui.inventory_manager import InventoryManager
from ui.customer_manager import CustomerManager
from ui.user_manager import UserManager
from config.settings import Settings

class MainWindow(QMainWindow):
    """Main application window"""
    
    # Signals
    order_created = pyqtSignal(int)  # order_id
    order_updated = pyqtSignal(int)  # order_id
    
    def __init__(self, current_user=None):
        super().__init__()
        self.current_user = current_user
        self.init_ui()
    
    def init_ui(self):
        """Initialize UI components"""
        self.setWindowTitle(f"{Settings.APP_NAME} - v{Settings.APP_VERSION}")
        self.setGeometry(100, 100, 1400, 900)
        
        # Create central widget and stacked widget for screens
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.stacked_widget = QStackedWidget()
        layout.addWidget(self.stacked_widget)
        
        # Create menu bar
        self.create_menu_bar()
        
        # Create toolbar
        self.create_toolbar()
        
        # Create status bar
        self.create_status_bar()
        
        # Create screens
        self.create_screens()
        
        # Show default screen (Order Screen)
        self.show_screen('order')
    
    def create_menu_bar(self):
        """Create menu bar"""
        menubar = self.menuBar()
        
        # File Menu
        file_menu = menubar.addMenu('File')
        
        logout_action = QAction('Logout', self)
        logout_action.setShortcut('Ctrl+L')
        logout_action.triggered.connect(self.logout)
        file_menu.addAction(logout_action)
        
        exit_action = QAction('Exit', self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Orders Menu
        orders_menu = menubar.addMenu('Orders')
        
        new_order_action = QAction('New Order', self)
        new_order_action.setShortcut('Ctrl+N')
        new_order_action.triggered.connect(lambda: self.show_screen('order'))
        orders_menu.addAction(new_order_action)
        
        view_orders_action = QAction('View Orders', self)
        view_orders_action.triggered.connect(lambda: self.show_screen('billing'))
        orders_menu.addAction(view_orders_action)
        
        # Menu Menu
        menu_menu = menubar.addMenu('Menu')
        
        manage_menu_action = QAction('Manage Menu', self)
        manage_menu_action.triggered.connect(lambda: self.show_screen('menu'))
        menu_menu.addAction(manage_menu_action)
        
        # Inventory Menu
        inventory_menu = menubar.addMenu('Inventory')
        
        manage_inventory_action = QAction('Manage Inventory', self)
        manage_inventory_action.triggered.connect(lambda: self.show_screen('inventory'))
        inventory_menu.addAction(manage_inventory_action)
        
        # Reports Menu
        reports_menu = menubar.addMenu('Reports')
        
        sales_reports_action = QAction('Sales Reports', self)
        sales_reports_action.triggered.connect(lambda: self.show_screen('reports'))
        reports_menu.addAction(sales_reports_action)
        
        expense_reports_action = QAction('Expense Reports', self)
        expense_reports_action.triggered.connect(lambda: self.show_screen('expense'))
        reports_menu.addAction(expense_reports_action)
        
        # Settings Menu
        settings_menu = menubar.addMenu('Settings')
        
        tables_action = QAction('Manage Tables', self)
        tables_action.triggered.connect(lambda: self.show_screen('tables'))
        settings_menu.addAction(tables_action)
        
        customers_action = QAction('Manage Customers', self)
        customers_action.triggered.connect(lambda: self.show_screen('customers'))
        settings_menu.addAction(customers_action)
        
        if self.current_user and self.current_user.role.value in ['admin', 'manager']:
            users_action = QAction('Manage Users', self)
            users_action.triggered.connect(lambda: self.show_screen('users'))
            settings_menu.addAction(users_action)
    
    def create_toolbar(self):
        """Create toolbar with quick actions"""
        toolbar = QToolBar("Main Toolbar")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)
        
        # Quick action buttons
        new_order_btn = QPushButton("New Order")
        new_order_btn.clicked.connect(lambda: self.show_screen('order'))
        toolbar.addWidget(new_order_btn)
        
        toolbar.addSeparator()
        
        menu_btn = QPushButton("Menu")
        menu_btn.clicked.connect(lambda: self.show_screen('menu'))
        toolbar.addWidget(menu_btn)
        
        inventory_btn = QPushButton("Inventory")
        inventory_btn.clicked.connect(lambda: self.show_screen('inventory'))
        toolbar.addWidget(inventory_btn)
        
        reports_btn = QPushButton("Reports")
        reports_btn.clicked.connect(lambda: self.show_screen('reports'))
        toolbar.addWidget(reports_btn)
        
        expense_btn = QPushButton("Expenses")
        expense_btn.clicked.connect(lambda: self.show_screen('expense'))
        toolbar.addWidget(expense_btn)
    
    def create_status_bar(self):
        """Create status bar"""
        self.statusBar().showMessage("Ready")
        
        # Add user info
        if self.current_user:
            user_label = QLabel(f"User: {self.current_user.full_name} ({self.current_user.role.value})")
            self.statusBar().addPermanentWidget(user_label)
    
    def create_screens(self):
        """Create all screen widgets"""
        # Order Screen
        self.order_screen = OrderScreen(self)
        self.order_screen.order_created.connect(self.on_order_created)
        self.stacked_widget.addWidget(self.order_screen)
        
        # Menu Manager
        self.menu_manager = MenuManager(self)
        self.stacked_widget.addWidget(self.menu_manager)
        
        # Billing Screen
        self.billing_screen = BillingScreen(self)
        self.stacked_widget.addWidget(self.billing_screen)
        
        # Table Manager
        self.table_manager = TableManager(self)
        self.stacked_widget.addWidget(self.table_manager)
        
        # Reports Screen
        self.reports_screen = ReportsScreen(self)
        self.stacked_widget.addWidget(self.reports_screen)
        
        # Expense Manager
        self.expense_manager = ExpenseManager(self)
        self.stacked_widget.addWidget(self.expense_manager)
        
        # Inventory Manager
        self.inventory_manager = InventoryManager(self)
        self.stacked_widget.addWidget(self.inventory_manager)
        
        # Customer Manager
        self.customer_manager = CustomerManager(self)
        self.stacked_widget.addWidget(self.customer_manager)
        
        # User Manager (if admin/manager)
        if self.current_user and self.current_user.role.value in ['admin', 'manager']:
            self.user_manager = UserManager(self)
            self.stacked_widget.addWidget(self.user_manager)
    
    def show_screen(self, screen_name):
        """Show specified screen"""
        screen_map = {
            'order': 0,
            'menu': 1,
            'billing': 2,
            'tables': 3,
            'reports': 4,
            'expense': 5,
            'inventory': 6,
            'customers': 7,
            'users': 8
        }
        
        index = screen_map.get(screen_name, 0)
        self.stacked_widget.setCurrentIndex(index)
        
        # Update status bar
        screen_names = {
            'order': 'Order Management',
            'menu': 'Menu Management',
            'billing': 'Billing & Payments',
            'tables': 'Table Management',
            'reports': 'Reports & Analytics',
            'expense': 'Expense Management',
            'inventory': 'Inventory Management',
            'customers': 'Customer Management',
            'users': 'User Management'
        }
        self.statusBar().showMessage(f"{screen_names.get(screen_name, 'Ready')}")
    
    def on_order_created(self, order_id):
        """Handle order created signal"""
        self.order_created.emit(order_id)
        self.show_screen('billing')
    
    def logout(self):
        """Handle logout"""
        from ui.login_dialog import LoginDialog
        self.close()
        login_dialog = LoginDialog()
        if login_dialog.exec_() == LoginDialog.Accepted:
            # Restart application with new user
            from main import MainApp
            app = MainApp()
            app.run()
