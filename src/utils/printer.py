"""
Receipt printing and email/SMS functionality
"""
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from core.database import Database
from core.models import Order
from core.order_manager import OrderManager
from config.settings import Settings
from utils.helpers import format_currency, format_date
from datetime import datetime
import os
import qrcode
from io import BytesIO
from twilio.rest import Client

class ReceiptPrinter:
    """Handles receipt generation, printing, and sending"""
    
    def __init__(self):
        self.output_dir = os.path.join(os.path.dirname(__file__), '../../data/receipts')
        os.makedirs(self.output_dir, exist_ok=True)
    
    def generate_receipt_pdf(self, order_id):
        """Generate PDF receipt for order"""
        order = OrderManager.get_order(order_id)
        if not order:
            raise ValueError("Order not found")
        
        # Create PDF file
        filename = f"receipt_{order.order_number}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        filepath = os.path.join(self.output_dir, filename)
        
        doc = SimpleDocTemplate(filepath, pagesize=A4)
        story = []
        
        # Styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=30,
            alignment=TA_CENTER
        )
        
        # Title
        title = Paragraph(f"<b>{Settings.COMPANY_NAME}</b>", title_style)
        story.append(title)
        
        # Receipt info
        info_data = [
            ['Receipt Number:', order.order_number],
            ['Date:', format_date(order.created_at)],
            ['Order Type:', order.order_type.value.replace('_', ' ').title()],
        ]
        
        if order.table:
            info_data.append(['Table:', order.table.number])
        
        if order.customer:
            info_data.append(['Customer:', order.customer.name])
        
        info_table = Table(info_data, colWidths=[100*mm, 100*mm])
        info_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(info_table)
        story.append(Spacer(1, 12))
        
        # Order items
        items_data = [['Item', 'Qty', 'Price', 'Total']]
        for item in order.items:
            items_data.append([
                item.menu_item.name,
                str(item.quantity),
                format_currency(item.unit_price),
                format_currency(item.total_price)
            ])
        
        items_table = Table(items_data, colWidths=[80*mm, 30*mm, 40*mm, 40*mm])
        items_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        story.append(items_table)
        story.append(Spacer(1, 12))
        
        # Totals
        totals_data = [
            ['Subtotal:', format_currency(order.subtotal)],
            ['Tax:', format_currency(order.tax_amount)],
            ['Discount:', format_currency(order.discount_amount)],
            ['<b>TOTAL:</b>', f"<b>{format_currency(order.total)}</b>"],
        ]
        
        totals_table = Table(totals_data, colWidths=[100*mm, 100*mm])
        totals_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('FONTSIZE', (0, 3), (-1, 3), 14),
            ('TOPPADDING', (0, 3), (-1, 3), 12),
            ('BOTTOMPADDING', (0, 3), (-1, 3), 12),
        ]))
        story.append(totals_table)
        
        # Payment info
        if order.payments:
            story.append(Spacer(1, 12))
            payment_info = []
            for payment in order.payments:
                payment_info.append([f"Payment ({payment.payment_method.value}):", format_currency(payment.amount)])
            
            payment_table = Table(payment_info, colWidths=[100*mm, 100*mm])
            payment_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
                ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
            ]))
            story.append(payment_table)
        
        # Footer
        story.append(Spacer(1, 20))
        footer = Paragraph("Thank you for your visit!", styles['Normal'])
        story.append(footer)
        
        # Build PDF
        doc.build(story)
        
        return filepath
    
    def print_receipt(self, order_id):
        """Print receipt to default printer"""
        pdf_path = self.generate_receipt_pdf(order_id)
        
        # Try to print using system default printer
        try:
            import subprocess
            if os.name == 'nt':  # Windows
                os.startfile(pdf_path, "print")
            else:  # Linux/Mac
                subprocess.call(['lp', pdf_path])
        except Exception as e:
            print(f"Error printing: {e}")
            raise
    
    def email_receipt(self, order_id, email_address):
        """Email receipt to customer"""
        if not Settings.RECEIPT_EMAIL_ENABLED:
            raise ValueError("Email receipts are not enabled")
        
        pdf_path = self.generate_receipt_pdf(order_id)
        
        # Use Twilio SendGrid or similar for email
        # For now, we'll use a simple implementation
        # In production, integrate with proper email service
        
        try:
            # This is a placeholder - implement actual email sending
            # You can use smtplib or Twilio SendGrid API
            print(f"Email receipt to {email_address}: {pdf_path}")
            # TODO: Implement actual email sending
        except Exception as e:
            raise Exception(f"Failed to send email: {str(e)}")
    
    def sms_receipt(self, order_id, phone_number):
        """Send receipt via SMS"""
        if not Settings.RECEIPT_SMS_ENABLED:
            raise ValueError("SMS receipts are not enabled")
        
        if not Settings.TWILIO_ACCOUNT_SID or not Settings.TWILIO_AUTH_TOKEN:
            raise ValueError("Twilio credentials not configured")
        
        order = OrderManager.get_order(order_id)
        if not order:
            raise ValueError("Order not found")
        
        try:
            client = Client(Settings.TWILIO_ACCOUNT_SID, Settings.TWILIO_AUTH_TOKEN)
            
            message_body = f"Thank you for your order!\n"
            message_body += f"Order #: {order.order_number}\n"
            message_body += f"Total: {format_currency(order.total)}\n"
            message_body += f"Date: {format_date(order.created_at)}"
            
            message = client.messages.create(
                body=message_body,
                from_=Settings.TWILIO_PHONE_NUMBER,
                to=phone_number
            )
            
            return message.sid
        except Exception as e:
            raise Exception(f"Failed to send SMS: {str(e)}")
