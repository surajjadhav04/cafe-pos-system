"""
Database models for the POS system
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Text, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
import enum

Base = declarative_base()

class OrderType(enum.Enum):
    DINE_IN = "dine_in"
    TAKEAWAY = "takeaway"
    DELIVERY = "delivery"

class OrderStatus(enum.Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PREPARING = "preparing"
    READY = "ready"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class PaymentMethod(enum.Enum):
    CASH = "cash"
    CARD = "card"
    UPI = "upi"
    WALLET = "wallet"
    CONTACTLESS = "contactless"

class PaymentStatus(enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"

class UserRole(enum.Enum):
    ADMIN = "admin"
    MANAGER = "manager"
    STAFF = "staff"

class DeliveryPlatform(enum.Enum):
    SWIGGY = "swiggy"
    ZOMATO = "zomato"

class TableStatus(enum.Enum):
    AVAILABLE = "available"
    OCCUPIED = "occupied"
    RESERVED = "reserved"
    CLEANING = "cleaning"

class MenuItem(Base):
    __tablename__ = 'menu_items'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    category = Column(String(100))
    description = Column(Text)
    price = Column(Float, nullable=False)
    cost_price = Column(Float, default=0.0)
    sku = Column(String(100), unique=True)
    barcode = Column(String(100), unique=True)
    available = Column(Boolean, default=True)
    image_path = Column(String(500))
    tax_rate = Column(Float, default=0.0)
    swiggy_item_id = Column(String(100))  # Swiggy platform item ID
    zomato_item_id = Column(String(100))  # Zomato platform item ID
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    variants = relationship("ProductVariant", back_populates="menu_item", cascade="all, delete-orphan")
    order_items = relationship("OrderItem", back_populates="menu_item")
    inventory = relationship("Inventory", back_populates="menu_item", uselist=False)

class ProductVariant(Base):
    __tablename__ = 'product_variants'
    
    id = Column(Integer, primary_key=True)
    menu_item_id = Column(Integer, ForeignKey('menu_items.id'), nullable=False)
    name = Column(String(200), nullable=False)  # e.g., "Small", "Large", "Extra Large"
    price_modifier = Column(Float, default=0.0)  # Additional price for this variant
    sku = Column(String(100))
    available = Column(Boolean, default=True)
    
    menu_item = relationship("MenuItem", back_populates="variants")

class Inventory(Base):
    __tablename__ = 'inventory'
    
    id = Column(Integer, primary_key=True)
    menu_item_id = Column(Integer, ForeignKey('menu_items.id'), unique=True, nullable=False)
    current_stock = Column(Integer, default=0)
    min_stock = Column(Integer, default=0)
    max_stock = Column(Integer, default=1000)
    unit = Column(String(50), default="pcs")
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    menu_item = relationship("MenuItem", back_populates="inventory")

class Table(Base):
    __tablename__ = 'tables'
    
    id = Column(Integer, primary_key=True)
    number = Column(String(50), unique=True, nullable=False)
    capacity = Column(Integer, nullable=False)
    status = Column(SQLEnum(TableStatus), default=TableStatus.AVAILABLE)
    location = Column(String(200))  # e.g., "Indoor", "Outdoor", "VIP"
    created_at = Column(DateTime, default=datetime.utcnow)
    
    orders = relationship("Order", back_populates="table")

class Customer(Base):
    __tablename__ = 'customers'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    phone = Column(String(20), unique=True)
    email = Column(String(200))
    address = Column(Text)
    loyalty_points = Column(Integer, default=0)
    total_spent = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    orders = relationship("Order", back_populates="customer")

class Order(Base):
    __tablename__ = 'orders'
    
    id = Column(Integer, primary_key=True)
    order_number = Column(String(50), unique=True, nullable=False)
    order_type = Column(SQLEnum(OrderType), nullable=False)
    status = Column(SQLEnum(OrderStatus), default=OrderStatus.PENDING)
    table_id = Column(Integer, ForeignKey('tables.id'))
    customer_id = Column(Integer, ForeignKey('customers.id'))
    subtotal = Column(Float, default=0.0)
    tax_amount = Column(Float, default=0.0)
    discount_amount = Column(Float, default=0.0)
    total = Column(Float, nullable=False)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(Integer, ForeignKey('users.id'))
    
    # Relationships
    table = relationship("Table", back_populates="orders")
    customer = relationship("Customer", back_populates="orders")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    payments = relationship("Payment", back_populates="order", cascade="all, delete-orphan")
    delivery_order = relationship("DeliveryOrder", back_populates="order", uselist=False)
    discounts = relationship("OrderDiscount", back_populates="order", cascade="all, delete-orphan")

class OrderItem(Base):
    __tablename__ = 'order_items'
    
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False)
    menu_item_id = Column(Integer, ForeignKey('menu_items.id'), nullable=False)
    variant_id = Column(Integer, ForeignKey('product_variants.id'))
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Float, nullable=False)
    total_price = Column(Float, nullable=False)
    notes = Column(Text)
    
    order = relationship("Order", back_populates="items")
    menu_item = relationship("MenuItem", back_populates="order_items")
    variant = relationship("ProductVariant")

class OrderDiscount(Base):
    __tablename__ = 'order_discounts'
    
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False)
    discount_type = Column(String(50))  # "percentage", "fixed", "coupon"
    discount_value = Column(Float, nullable=False)
    discount_code = Column(String(100))
    description = Column(String(200))
    
    order = relationship("Order", back_populates="discounts")

class Payment(Base):
    __tablename__ = 'payments'
    
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False)
    payment_method = Column(SQLEnum(PaymentMethod), nullable=False)
    amount = Column(Float, nullable=False)
    status = Column(SQLEnum(PaymentStatus), default=PaymentStatus.PENDING)
    transaction_id = Column(String(200))
    reference_number = Column(String(200))
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    order = relationship("Order", back_populates="payments")

class DeliveryOrder(Base):
    __tablename__ = 'delivery_orders'
    
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey('orders.id'), unique=True, nullable=False)
    platform = Column(SQLEnum(DeliveryPlatform), nullable=False)
    external_order_id = Column(String(200), nullable=False)
    customer_name = Column(String(200))
    customer_phone = Column(String(20))
    customer_address = Column(Text)
    delivery_instructions = Column(Text)
    estimated_delivery_time = Column(DateTime)
    last_synced_at = Column(DateTime, default=datetime.utcnow)
    
    order = relationship("Order", back_populates="delivery_order")

class Expense(Base):
    __tablename__ = 'expenses'
    
    id = Column(Integer, primary_key=True)
    category = Column(String(100), nullable=False)
    description = Column(Text)
    amount = Column(Float, nullable=False)
    vendor = Column(String(200))
    bill_number = Column(String(100))
    bill_date = Column(DateTime)
    bill_pdf_path = Column(String(500))
    payment_method = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by = Column(Integer, ForeignKey('users.id'))
    
    user = relationship("User", back_populates="expenses")

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(200), nullable=False)
    email = Column(String(200))
    phone = Column(String(20))
    role = Column(SQLEnum(UserRole), default=UserRole.STAFF)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime)
    
    orders = relationship("Order", foreign_keys="Order.created_by")
    expenses = relationship("Expense", back_populates="user")
    audit_logs = relationship("AuditLog", back_populates="user")

class AuditLog(Base):
    __tablename__ = 'audit_logs'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    action = Column(String(100), nullable=False)  # e.g., "CREATE_ORDER", "UPDATE_MENU", "DELETE_ITEM"
    entity_type = Column(String(100))  # e.g., "Order", "MenuItem", "Expense"
    entity_id = Column(Integer)
    details = Column(Text)
    ip_address = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="audit_logs")
