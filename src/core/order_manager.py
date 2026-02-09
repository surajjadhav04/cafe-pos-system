"""
Order management and processing logic
"""
from core.database import Database
from core.models import (
    Order, OrderItem, OrderStatus, OrderType, Payment, PaymentMethod,
    PaymentStatus, Customer, MenuItem, ProductVariant, Inventory
)
from datetime import datetime
import uuid

class OrderManager:
    """Manages order creation, updates, and processing"""
    
    @staticmethod
    def generate_order_number():
        """Generate unique order number"""
        return f"ORD-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
    
    @staticmethod
    def create_order(order_type, table_id=None, customer_id=None, created_by=None):
        """Create a new order"""
        session = Database.get_session()
        try:
            order = Order(
                order_number=OrderManager.generate_order_number(),
                order_type=order_type,
                table_id=table_id,
                customer_id=customer_id,
                created_by=created_by,
                status=OrderStatus.PENDING,
                subtotal=0.0,
                tax_amount=0.0,
                discount_amount=0.0,
                total=0.0
            )
            session.add(order)
            session.commit()
            session.refresh(order)
            return order
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    @staticmethod
    def add_item_to_order(order_id, menu_item_id, quantity, variant_id=None, notes=None):
        """Add item to order"""
        session = Database.get_session()
        try:
            order = session.query(Order).filter_by(id=order_id).first()
            if not order:
                raise ValueError("Order not found")
            
            menu_item = session.query(MenuItem).filter_by(id=menu_item_id).first()
            if not menu_item:
                raise ValueError("Menu item not found")
            
            # Check inventory if available
            if menu_item.inventory:
                if menu_item.inventory.current_stock < quantity:
                    raise ValueError(f"Insufficient stock. Available: {menu_item.inventory.current_stock}")
            
            # Calculate price
            unit_price = menu_item.price
            if variant_id:
                variant = session.query(ProductVariant).filter_by(id=variant_id).first()
                if variant:
                    unit_price += variant.price_modifier
            
            total_price = unit_price * quantity
            
            # Create order item
            order_item = OrderItem(
                order_id=order_id,
                menu_item_id=menu_item_id,
                variant_id=variant_id,
                quantity=quantity,
                unit_price=unit_price,
                total_price=total_price,
                notes=notes
            )
            session.add(order_item)
            
            # Update order totals
            OrderManager._recalculate_order_totals(session, order)
            
            session.commit()
            return order_item
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    @staticmethod
    def remove_item_from_order(order_id, order_item_id):
        """Remove item from order"""
        session = Database.get_session()
        try:
            order = session.query(Order).filter_by(id=order_id).first()
            if not order:
                raise ValueError("Order not found")
            
            order_item = session.query(OrderItem).filter_by(id=order_item_id, order_id=order_id).first()
            if not order_item:
                raise ValueError("Order item not found")
            
            session.delete(order_item)
            
            # Update order totals
            OrderManager._recalculate_order_totals(session, order)
            
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    @staticmethod
    def update_item_quantity(order_id, order_item_id, quantity):
        """Update item quantity in order"""
        session = Database.get_session()
        try:
            order = session.query(Order).filter_by(id=order_id).first()
            if not order:
                raise ValueError("Order not found")
            
            order_item = session.query(OrderItem).filter_by(id=order_item_id, order_id=order_id).first()
            if not order_item:
                raise ValueError("Order item not found")
            
            # Check inventory
            if order_item.menu_item.inventory:
                if order_item.menu_item.inventory.current_stock < quantity:
                    raise ValueError(f"Insufficient stock. Available: {order_item.menu_item.inventory.current_stock}")
            
            order_item.quantity = quantity
            order_item.total_price = order_item.unit_price * quantity
            
            # Update order totals
            OrderManager._recalculate_order_totals(session, order)
            
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    @staticmethod
    def _recalculate_order_totals(session, order):
        """Recalculate order subtotal, tax, and total"""
        # Calculate subtotal
        subtotal = sum(item.total_price for item in order.items)
        order.subtotal = subtotal
        
        # Calculate tax (assuming tax is applied to subtotal after discount)
        # Tax calculation will be done after discount is applied
        taxable_amount = subtotal - order.discount_amount
        order.tax_amount = taxable_amount * (order.items[0].menu_item.tax_rate / 100) if order.items else 0.0
        
        # Calculate total
        order.total = taxable_amount + order.tax_amount
        order.updated_at = datetime.utcnow()
    
    @staticmethod
    def apply_discount(order_id, discount_type, discount_value, discount_code=None, description=None):
        """Apply discount to order"""
        session = Database.get_session()
        try:
            order = session.query(Order).filter_by(id=order_id).first()
            if not order:
                raise ValueError("Order not found")
            
            if discount_type == "percentage":
                discount_amount = order.subtotal * (discount_value / 100)
            elif discount_type == "fixed":
                discount_amount = min(discount_value, order.subtotal)
            else:
                raise ValueError("Invalid discount type")
            
            order.discount_amount = discount_amount
            
            # Recalculate totals
            OrderManager._recalculate_order_totals(session, order)
            
            # Add discount record
            from core.models import OrderDiscount
            discount = OrderDiscount(
                order_id=order_id,
                discount_type=discount_type,
                discount_value=discount_value,
                discount_code=discount_code,
                description=description
            )
            session.add(discount)
            
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    @staticmethod
    def process_payment(order_id, payment_method, amount, transaction_id=None, reference_number=None):
        """Process payment for order"""
        session = Database.get_session()
        try:
            order = session.query(Order).filter_by(id=order_id).first()
            if not order:
                raise ValueError("Order not found")
            
            payment = Payment(
                order_id=order_id,
                payment_method=payment_method,
                amount=amount,
                transaction_id=transaction_id,
                reference_number=reference_number,
                status=PaymentStatus.COMPLETED
            )
            session.add(payment)
            
            # Update order status
            if order.order_type == OrderType.DELIVERY:
                order.status = OrderStatus.PREPARING
            else:
                order.status = OrderStatus.COMPLETED
            
            # Update inventory
            for item in order.items:
                if item.menu_item.inventory:
                    item.menu_item.inventory.current_stock -= item.quantity
                    item.menu_item.inventory.last_updated = datetime.utcnow()
            
            session.commit()
            return payment
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    @staticmethod
    def update_order_status(order_id, status):
        """Update order status"""
        session = Database.get_session()
        try:
            order = session.query(Order).filter_by(id=order_id).first()
            if not order:
                raise ValueError("Order not found")
            
            order.status = status
            order.updated_at = datetime.utcnow()
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    @staticmethod
    def get_order(order_id):
        """Get order by ID"""
        session = Database.get_session()
        try:
            return session.query(Order).filter_by(id=order_id).first()
        finally:
            session.close()
    
    @staticmethod
    def get_orders_by_status(status, limit=100):
        """Get orders by status"""
        session = Database.get_session()
        try:
            return session.query(Order).filter_by(status=status).order_by(Order.created_at.desc()).limit(limit).all()
        finally:
            session.close()
