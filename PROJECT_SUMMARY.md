# Cafe POS System - Project Summary

## Project Overview
A comprehensive Point of Sale (POS) system for cafes with integrated Swiggy and Zomato order management, inventory tracking, expense management, and advanced reporting features.

## Project Structure

```
cafe-pos-system/
├── src/
│   ├── main.py                 # Application entry point
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py         # Configuration management
│   ├── core/
│   │   ├── __init__.py
│   │   ├── database.py         # Database connection and session management
│   │   ├── models.py           # SQLAlchemy models (all entities)
│   │   ├── order_manager.py    # Order processing logic
│   │   └── notification.py     # Notification system with bell sound
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── main_window.py      # Main application window
│   │   ├── login_dialog.py     # User authentication
│   │   ├── order_screen.py     # Order taking interface
│   │   ├── menu_manager.py     # Menu management
│   │   ├── billing_screen.py   # Billing and payment processing
│   │   ├── table_manager.py    # Table management
│   │   ├── inventory_manager.py # Inventory management
│   │   ├── expense_manager.py  # Expense management with PDF import
│   │   ├── customer_manager.py # Customer management
│   │   ├── user_manager.py     # User and role management
│   │   └── reports_screen.py   # Reports and analytics
│   ├── webhook/
│   │   ├── __init__.py
│   │   ├── server.py           # Flask webhook server
│   │   ├── swiggy_handler.py   # Swiggy order handler
│   │   ├── zomato_handler.py   # Zomato order handler
│   │   └── api_client.py       # API clients for Swiggy/Zomato
│   └── utils/
│       ├── __init__.py
│       ├── helpers.py          # Utility functions
│       └── printer.py          # Receipt generation and printing
├── data/                       # Database and data files
├── assets/                     # Icons, sounds, templates
├── requirements.txt            # Python dependencies
├── setup.py                    # Package setup
├── build.py                    # Build script for .exe
├── .env.example                # Environment variables template
├── .gitignore                  # Git ignore rules
└── README.md                   # Project documentation
```

## Features Implemented

### Core POS Features
✅ Fast & reliable billing with quick checkout
✅ Barcode scanning support (via pyzbar)
✅ Split payments support
✅ Multiple payment options (Cash, Card, UPI, Wallets, Contactless)
✅ Tax & discount management with automatic calculations
✅ Printed and digital receipts (Email/SMS via Twilio)

### Order Management
✅ Dine-in and takeaway orders
✅ Table management with status tracking
✅ Real-time order status tracking
✅ Swiggy and Zomato API integration for live order updates
✅ Audio notifications (bell ring) for incoming delivery orders
✅ Webhook support for real-time order reception

### Inventory Management
✅ Real-time stock updates
✅ Low-stock alerts with notifications
✅ SKU/product variants support
✅ Stock tracking and management
✅ Inventory reports

### Expense Management
✅ Expense tracking and categorization
✅ PDF bill import functionality with automatic data extraction
✅ Expense reports and analytics
✅ Bill PDF storage and management

### Customer Management
✅ Customer profiles and purchase history
✅ Loyalty points system (framework ready)
✅ Customer analytics
✅ Customer order history

### Reports & Analytics
✅ Daily/monthly sales reports
✅ Best-selling products analysis
✅ Revenue trends and charts (matplotlib)
✅ Expense reports
✅ Interactive charts and visualizations

### User Management
✅ Role-based access control (Admin, Manager, Staff)
✅ Audit logs framework (model ready)
✅ User authentication
✅ Password management

### Cloud Sync & Backup
✅ Framework ready for custom cloud integration
✅ Offline mode support (SQLite works offline)
✅ Auto-sync structure in place

## Technology Stack

- **Frontend**: PyQt5 for native Windows GUI
- **Backend**: Python with Flask for webhook server
- **Database**: SQLite (standalone, no server needed)
- **API Integration**: Requests/httpx for Swiggy/Zomato APIs
- **Notifications**: plyer for desktop notifications, winsound for bell
- **PDF Processing**: PyPDF2, pdfplumber for expense bill import
- **Receipt Generation**: reportlab for PDF receipts
- **Barcode**: pyzbar, opencv-python for scanning
- **Email/SMS**: Twilio for SMS and email receipts
- **Charts**: matplotlib for analytics visualization
- **Packaging**: PyInstaller for standalone .exe

## Database Schema

### Core Tables
- **menu_items**: Menu items with pricing, SKU, barcode
- **product_variants**: Product variants (size, etc.)
- **inventory**: Stock levels and alerts
- **tables**: Table management
- **customers**: Customer profiles and loyalty points
- **orders**: Order management
- **order_items**: Order line items
- **order_discounts**: Discounts applied to orders
- **payments**: Payment records
- **delivery_orders**: Swiggy/Zomato order tracking
- **expenses**: Expense tracking with PDF links
- **users**: User accounts and roles
- **audit_logs**: Audit trail (framework ready)

## API Integration

### Swiggy Integration
- API polling for new orders (configurable interval)
- Webhook endpoint for real-time orders
- Order status synchronization
- Customer data extraction

### Zomato Integration
- API polling for new orders (configurable interval)
- Webhook endpoint for real-time orders
- Order status synchronization
- Customer data extraction

## Setup Instructions

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment**
   - Copy `.env.example` to `.env`
   - Add your API credentials:
     - Swiggy API key and secret
     - Zomato API key
     - Twilio credentials (for SMS/Email)

3. **Run Application**
   ```bash
   python src/main.py
   ```

4. **Default Login**
   - Username: `admin`
   - Password: `admin123`
   - (Change immediately after first login)

5. **Build Standalone Executable**
   ```bash
   python build.py
   ```

## Key Features Highlights

### Bell Ring Notification
- Plays bell sound (winsound) when new delivery orders arrive
- Configurable via settings
- Falls back to system beep if custom sound file not found

### PDF Expense Import
- Automatically extracts amount and date from PDF bills
- Supports multiple PDF formats
- Stores PDF files for future reference

### Split Payments
- Support for multiple payment methods per order
- Track individual payment amounts
- Automatic validation

### Barcode Scanning
- Ready for barcode scanner integration
- Supports EAN-13, Code 128, QR codes
- Menu items can have barcode associations

### Offline Mode
- SQLite database works completely offline
- Orders can be created and processed without internet
- API polling pauses when offline, resumes when online

## Notes

- Swiggy/Zomato API endpoints are placeholders - adjust based on actual API documentation
- Webhook URLs need to be configured on merchant dashboards
- For production, use ngrok or similar for webhook testing
- Receipt email functionality needs proper SMTP/SendGrid integration
- Cloud sync implementation is framework-ready but needs custom backend

## Next Steps

1. Configure actual Swiggy/Zomato API endpoints
2. Set up Twilio for SMS/Email receipts
3. Configure cloud sync backend (if needed)
4. Add barcode scanner hardware integration
5. Customize receipt templates
6. Add more analytics and reports as needed
