"""
Reports and analytics screen
"""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QComboBox, QGroupBox,
    QHeaderView, QTabWidget
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from core.database import Database
from core.models import Order, OrderItem, MenuItem
from utils.helpers import format_currency, get_date_range
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

class ReportsScreen(QWidget):
    """Reports and analytics interface"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        self.load_sales_report()
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Header
        header_layout = QHBoxLayout()
        title = QLabel("Reports & Analytics")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Period selector
        period_label = QLabel("Period:")
        self.period_combo = QComboBox()
        self.period_combo.addItems(["Today", "This Week", "This Month", "This Year"])
        self.period_combo.currentTextChanged.connect(self.on_period_changed)
        header_layout.addWidget(period_label)
        header_layout.addWidget(self.period_combo)
        
        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.refresh_reports)
        header_layout.addWidget(refresh_btn)
        
        layout.addLayout(header_layout)
        
        # Tabs for different reports
        self.tabs = QTabWidget()
        
        # Sales Report Tab
        sales_tab = QWidget()
        sales_layout = QVBoxLayout()
        
        # Summary cards
        summary_layout = QHBoxLayout()
        
        self.total_sales_label = QLabel("Total Sales: ₹0.00")
        self.total_sales_label.setStyleSheet("font-size: 14px; font-weight: bold; padding: 10px; background: #e3f2fd;")
        summary_layout.addWidget(self.total_sales_label)
        
        self.total_orders_label = QLabel("Total Orders: 0")
        self.total_orders_label.setStyleSheet("font-size: 14px; font-weight: bold; padding: 10px; background: #f3e5f5;")
        summary_layout.addWidget(self.total_orders_label)
        
        self.avg_order_label = QLabel("Avg Order: ₹0.00")
        self.avg_order_label.setStyleSheet("font-size: 14px; font-weight: bold; padding: 10px; background: #e8f5e9;")
        summary_layout.addWidget(self.avg_order_label)
        
        sales_layout.addLayout(summary_layout)
        
        # Sales chart
        self.sales_chart = SalesChart()
        sales_layout.addWidget(self.sales_chart)
        
        # Sales table
        self.sales_table = QTableWidget()
        self.sales_table.setColumnCount(4)
        self.sales_table.setHorizontalHeaderLabels(["Date", "Orders", "Revenue", "Avg Order"])
        self.sales_table.horizontalHeader().setStretchLastSection(True)
        sales_layout.addWidget(self.sales_table)
        
        sales_tab.setLayout(sales_layout)
        self.tabs.addTab(sales_tab, "Sales Report")
        
        # Popular Items Tab
        popular_tab = QWidget()
        popular_layout = QVBoxLayout()
        
        # Popular items chart
        self.popular_chart = PopularItemsChart()
        popular_layout.addWidget(self.popular_chart)
        
        # Popular items table
        self.popular_table = QTableWidget()
        self.popular_table.setColumnCount(4)
        self.popular_table.setHorizontalHeaderLabels(["Item", "Quantity Sold", "Revenue", "Percentage"])
        self.popular_table.horizontalHeader().setStretchLastSection(True)
        popular_layout.addWidget(self.popular_table)
        
        popular_tab.setLayout(popular_layout)
        self.tabs.addTab(popular_tab, "Popular Items")
        
        # Revenue Trends Tab
        trends_tab = QWidget()
        trends_layout = QVBoxLayout()
        
        self.trends_chart = RevenueTrendsChart()
        trends_layout.addWidget(self.trends_chart)
        
        trends_tab.setLayout(trends_layout)
        self.tabs.addTab(trends_tab, "Revenue Trends")
        
        layout.addWidget(self.tabs)
        
        self.setLayout(layout)
    
    def on_period_changed(self):
        """Handle period change"""
        self.refresh_reports()
    
    def refresh_reports(self):
        """Refresh all reports"""
        self.load_sales_report()
        self.load_popular_items()
        self.load_revenue_trends()
    
    def load_sales_report(self):
        """Load sales report"""
        period = self.period_combo.currentText().lower().replace(" ", "_")
        start_date, end_date = get_date_range(period)
        
        session = Database.get_session()
        try:
            orders = session.query(Order).filter(
                Order.created_at >= start_date,
                Order.created_at <= end_date,
                Order.status != 'cancelled'
            ).all()
            
            # Calculate totals
            total_sales = sum(order.total for order in orders)
            total_orders = len(orders)
            avg_order = total_sales / total_orders if total_orders > 0 else 0
            
            self.total_sales_label.setText(f"Total Sales: {format_currency(total_sales)}")
            self.total_orders_label.setText(f"Total Orders: {total_orders}")
            self.avg_order_label.setText(f"Avg Order: {format_currency(avg_order)}")
            
            # Group by date
            daily_sales = {}
            for order in orders:
                date_key = order.created_at.date()
                if date_key not in daily_sales:
                    daily_sales[date_key] = {'count': 0, 'revenue': 0.0}
                daily_sales[date_key]['count'] += 1
                daily_sales[date_key]['revenue'] += order.total
            
            # Update table
            self.sales_table.setRowCount(len(daily_sales))
            row = 0
            for date_key in sorted(daily_sales.keys()):
                data = daily_sales[date_key]
                avg = data['revenue'] / data['count'] if data['count'] > 0 else 0
                
                self.sales_table.setItem(row, 0, QTableWidgetItem(str(date_key)))
                self.sales_table.setItem(row, 1, QTableWidgetItem(str(data['count'])))
                self.sales_table.setItem(row, 2, QTableWidgetItem(format_currency(data['revenue'])))
                self.sales_table.setItem(row, 3, QTableWidgetItem(format_currency(avg)))
                row += 1
            
            # Update chart
            self.sales_chart.update_data(daily_sales)
            
        finally:
            session.close()
    
    def load_popular_items(self):
        """Load popular items report"""
        period = self.period_combo.currentText().lower().replace(" ", "_")
        start_date, end_date = get_date_range(period)
        
        session = Database.get_session()
        try:
            order_items = session.query(OrderItem).join(Order).filter(
                Order.created_at >= start_date,
                Order.created_at <= end_date,
                Order.status != 'cancelled'
            ).all()
            
            # Group by menu item
            item_sales = {}
            total_quantity = 0
            
            for order_item in order_items:
                item_name = order_item.menu_item.name
                if item_name not in item_sales:
                    item_sales[item_name] = {'quantity': 0, 'revenue': 0.0}
                item_sales[item_name]['quantity'] += order_item.quantity
                item_sales[item_name]['revenue'] += order_item.total_price
                total_quantity += order_item.quantity
            
            # Sort by quantity
            sorted_items = sorted(item_sales.items(), key=lambda x: x[1]['quantity'], reverse=True)
            
            # Update table
            self.popular_table.setRowCount(len(sorted_items))
            for row, (item_name, data) in enumerate(sorted_items[:20]):  # Top 20
                percentage = (data['quantity'] / total_quantity * 100) if total_quantity > 0 else 0
                
                self.popular_table.setItem(row, 0, QTableWidgetItem(item_name))
                self.popular_table.setItem(row, 1, QTableWidgetItem(str(data['quantity'])))
                self.popular_table.setItem(row, 2, QTableWidgetItem(format_currency(data['revenue'])))
                self.popular_table.setItem(row, 3, QTableWidgetItem(f"{percentage:.1f}%"))
            
            # Update chart
            self.popular_chart.update_data(sorted_items[:10])  # Top 10
            
        finally:
            session.close()
    
    def load_revenue_trends(self):
        """Load revenue trends"""
        period = self.period_combo.currentText().lower().replace(" ", "_")
        start_date, end_date = get_date_range(period)
        
        session = Database.get_session()
        try:
            orders = session.query(Order).filter(
                Order.created_at >= start_date,
                Order.created_at <= end_date,
                Order.status != 'cancelled'
            ).all()
            
            # Group by date
            daily_revenue = {}
            for order in orders:
                date_key = order.created_at.date()
                if date_key not in daily_revenue:
                    daily_revenue[date_key] = 0.0
                daily_revenue[date_key] += order.total
            
            # Update chart
            self.trends_chart.update_data(daily_revenue)
            
        finally:
            session.close()


class SalesChart(QWidget):
    """Sales chart widget"""
    
    def __init__(self):
        super().__init__()
        self.figure = Figure(figsize=(10, 4))
        self.canvas = FigureCanvas(self.figure)
        layout = QVBoxLayout()
        layout.addWidget(self.canvas)
        self.setLayout(layout)
    
    def update_data(self, daily_sales):
        """Update chart with new data"""
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        
        dates = sorted(daily_sales.keys())
        revenues = [daily_sales[date]['revenue'] for date in dates]
        
        ax.bar(range(len(dates)), revenues)
        ax.set_xticks(range(len(dates)))
        ax.set_xticklabels([str(d) for d in dates], rotation=45)
        ax.set_ylabel('Revenue (₹)')
        ax.set_title('Daily Sales Revenue')
        
        self.canvas.draw()


class PopularItemsChart(QWidget):
    """Popular items chart widget"""
    
    def __init__(self):
        super().__init__()
        self.figure = Figure(figsize=(10, 4))
        self.canvas = FigureCanvas(self.figure)
        layout = QVBoxLayout()
        layout.addWidget(self.canvas)
        self.setLayout(layout)
    
    def update_data(self, sorted_items):
        """Update chart with new data"""
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        
        if not sorted_items:
            return
        
        items = [item[0][:20] for item in sorted_items]  # Truncate long names
        quantities = [item[1]['quantity'] for item in sorted_items]
        
        ax.barh(items, quantities)
        ax.set_xlabel('Quantity Sold')
        ax.set_title('Top 10 Popular Items')
        
        self.canvas.draw()


class RevenueTrendsChart(QWidget):
    """Revenue trends chart widget"""
    
    def __init__(self):
        super().__init__()
        self.figure = Figure(figsize=(10, 4))
        self.canvas = FigureCanvas(self.figure)
        layout = QVBoxLayout()
        layout.addWidget(self.canvas)
        self.setLayout(layout)
    
    def update_data(self, daily_revenue):
        """Update chart with new data"""
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        
        dates = sorted(daily_revenue.keys())
        revenues = [daily_revenue[date] for date in dates]
        
        ax.plot(range(len(dates)), revenues, marker='o')
        ax.set_xticks(range(len(dates)))
        ax.set_xticklabels([str(d) for d in dates], rotation=45)
        ax.set_ylabel('Revenue (₹)')
        ax.set_title('Revenue Trends')
        ax.grid(True)
        
        self.canvas.draw()
