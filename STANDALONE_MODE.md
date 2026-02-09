# Standalone Mode - Quick Start Guide

## Overview

The Cafe POS System now works as a **fully standalone application** by default. All web components (webhook server, API integrations) are optional and disabled by default.

## Quick Start (No Configuration Required)

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the application:**
   ```bash
   python src/main.py
   ```

3. **Login with default credentials:**
   - Username: `admin`
   - Password: `admin123`
   - **Important**: Change password after first login!

That's it! The application is ready to use.

## What Works in Standalone Mode

✅ **All Core POS Features:**
- Order taking (dine-in, takeaway)
- Menu management
- Billing and payment processing
- Table management
- Inventory management
- Expense tracking
- Customer management
- Reports and analytics
- Receipt printing (to default printer)
- User management

✅ **Fully Offline:**
- No internet connection required
- SQLite database works locally
- All features available without web services

## What's Disabled by Default

❌ **Webhook Server** - Disabled (set `WEBHOOK_ENABLED=true` to enable)
❌ **Swiggy API Integration** - Disabled (configure API keys to enable)
❌ **Zomato API Integration** - Disabled (configure API keys to enable)
❌ **SMS/Email Receipts** - Disabled (configure Twilio to enable)

## Enabling Web Features Later

When you're ready to enable web sync and API integrations:

### 1. Enable Webhook Server

Edit `.env` file:
```env
WEBHOOK_ENABLED=true
WEBHOOK_PORT=5000
```

### 2. Enable Swiggy/Zomato Integration

Edit `.env` file:
```env
SWIGGY_API_KEY=your_swiggy_api_key
SWIGGY_API_SECRET=your_swiggy_api_secret
ZOMATO_API_KEY=your_zomato_api_key
```

### 3. Restart Application

The application will automatically:
- Start webhook server on configured port
- Begin polling Swiggy/Zomato APIs for orders
- Sync menu availability to platforms

## Default Settings

- **Webhook Server**: Disabled (`WEBHOOK_ENABLED=false`)
- **API Polling**: Only starts if API keys are configured
- **Database**: SQLite (local, no server needed)
- **Offline Mode**: Fully supported

## Troubleshooting

### Application won't start
- Check Python version (3.8+ required)
- Verify all dependencies installed: `pip install -r requirements.txt`
- Check for port conflicts (if webhook enabled)

### Webhook server fails to start
- Check if port 5000 is already in use
- Verify `WEBHOOK_ENABLED=true` in `.env`
- Application will continue without webhook server

### API integrations not working
- Verify API keys are correct in `.env`
- Check internet connection
- Application works fine without APIs - they're optional

## Notes

- The application is designed to work **completely standalone**
- All web features are **optional enhancements**
- You can enable/disable features anytime via `.env` configuration
- No external services required for basic POS operations
