# Cafe POS System

A comprehensive Point of Sale (POS) system for cafes with integrated Swiggy and Zomato order management, inventory tracking, expense management, and advanced reporting features.

## Features

### Core POS Features
- Fast & reliable billing with quick checkout
- Barcode scanning for products
- Split payments support
- Multiple payment options (Cash, Card, UPI, Wallets, Contactless)
- Tax & discount management with automatic calculations
- Printed and digital receipts (Email/SMS via Twilio)

### Order Management
- Dine-in and takeaway orders
- Table management
- Real-time order status tracking
- Swiggy and Zomato API integration for live order updates (optional)
- Audio notifications (bell ring) for incoming delivery orders (when APIs configured)

### Inventory Management
- Real-time stock updates
- Low-stock alerts
- SKU/product variants support
- Stock tracking and management

### Expense Management
- Expense tracking and categorization
- PDF bill import functionality
- Expense reports and analytics

### Customer Management
- Customer profiles and purchase history
- Loyalty points system
- Customer analytics

### Reports & Analytics
- Daily/monthly sales reports
- Best-selling products analysis
- Revenue trends and charts
- Expense reports

### User Management
- Role-based access control (Admin, Manager, Staff)
- Audit logs for all actions
- User authentication

### Cloud Sync & Backup
- Automatic cloud backup (optional, when configured)
- **Full offline mode support** - works without internet
- Auto-sync when connection restored (optional)

## Installation

1. Install Python 3.8 or higher
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python src/main.py
```

## Configuration

The application works **standalone by default** - no configuration required for basic POS functionality.

### Optional Configuration

1. Create a `.env` file in the root directory (optional)
2. For standalone operation, no configuration needed - just run the app!

3. To enable webhook server (when web application is ready):
```
WEBHOOK_ENABLED=true
WEBHOOK_PORT=5000
```

4. To enable Swiggy/Zomato API integration (optional):
```
SWIGGY_API_KEY=your_swiggy_api_key
SWIGGY_API_SECRET=your_swiggy_api_secret
ZOMATO_API_KEY=your_zomato_api_key
```

5. For SMS/Email receipts (optional):
```
TWILIO_ACCOUNT_SID=your_twilio_account_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_PHONE_NUMBER=your_twilio_phone_number
```

**Note**: All API integrations are optional. The POS system works fully offline without any external services.

## Building Standalone Application

To create a standalone Windows .exe file:
```bash
python build.py
```

## License

Proprietary - All rights reserved
