"""
Utility helper functions
"""
from datetime import datetime, timedelta
import re

def format_currency(amount):
    """Format amount as currency"""
    return f"₹{amount:,.2f}"

def format_date(date):
    """Format date as string"""
    if isinstance(date, datetime):
        return date.strftime("%Y-%m-%d %H:%M:%S")
    return str(date)

def format_date_only(date):
    """Format date only (no time)"""
    if isinstance(date, datetime):
        return date.strftime("%Y-%m-%d")
    return str(date)

def validate_phone(phone):
    """Validate phone number"""
    if not phone:
        return False
    # Remove spaces and special characters
    phone = re.sub(r'[^\d]', '', phone)
    # Check if it's 10 digits
    return len(phone) == 10

def validate_email(email):
    """Validate email address"""
    if not email:
        return False
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def get_date_range(period):
    """Get date range for period (today, week, month, year)"""
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    
    if period == "today":
        return today, datetime.now()
    elif period == "week":
        return today - timedelta(days=7), datetime.now()
    elif period == "month":
        return today - timedelta(days=30), datetime.now()
    elif period == "year":
        return today - timedelta(days=365), datetime.now()
    else:
        return today, datetime.now()

def calculate_tax(amount, tax_rate):
    """Calculate tax amount"""
    return amount * (tax_rate / 100)

def calculate_discount(amount, discount_type, discount_value):
    """Calculate discount amount"""
    if discount_type == "percentage":
        return amount * (discount_value / 100)
    elif discount_type == "fixed":
        return min(discount_value, amount)
    return 0.0

def generate_barcode():
    """Generate unique barcode"""
    import uuid
    return str(uuid.uuid4().int)[:13]

def parse_pdf_text(pdf_path):
    """Parse text from PDF file"""
    try:
        import pdfplumber
        text = ""
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
        return text
    except Exception as e:
        print(f"Error parsing PDF: {e}")
        return ""

def extract_amount_from_text(text):
    """Extract amount from text (for expense PDF parsing)"""
    # Look for currency patterns
    patterns = [
        r'₹\s*(\d+[.,]\d{2})',
        r'Rs\.?\s*(\d+[.,]\d{2})',
        r'(\d+[.,]\d{2})\s*rupees?',
        r'Total[:\s]+₹?\s*(\d+[.,]\d{2})',
        r'Amount[:\s]+₹?\s*(\d+[.,]\d{2})',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            amount_str = match.group(1).replace(',', '')
            try:
                return float(amount_str)
            except:
                continue
    
    return None

def extract_date_from_text(text):
    """Extract date from text"""
    date_patterns = [
        r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
        r'(\d{4}[/-]\d{1,2}[/-]\d{1,2})',
    ]
    
    for pattern in date_patterns:
        match = re.search(pattern, text)
        if match:
            date_str = match.group(1)
            try:
                # Try different date formats
                for fmt in ['%d/%m/%Y', '%d-%m-%Y', '%Y-%m-%d', '%d/%m/%y', '%d-%m-%y']:
                    try:
                        return datetime.strptime(date_str, fmt)
                    except:
                        continue
            except:
                continue
    
    return None
