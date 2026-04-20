import re
import sqlite3


class ValidationError(Exception):
    """Custom exception for validation errors"""
    pass


class Validations:
    """Handles all input validations"""

    VALID_CATEGORIES = ['Electronics', 'Clothing', 'Books', 'Home', 'Sports', 'Food']
    VALID_ORDER_STATUS = ['NEW', 'COMPLETED', 'CANCELLED']

    @staticmethod
    def validate_email(email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            raise ValidationError("Invalid email format")
        return True

    @staticmethod
    def validate_phone(phone):
        """Validate phone number (10 digits)"""
        if not isinstance(phone, str) or not phone.isdigit() or len(phone) != 10:
            raise ValidationError("Phone must be exactly 10 digits")
        return True

    @staticmethod
    def validate_name(name, min_length=3):
        """Validate customer/product name"""
        if not isinstance(name, str) or len(name.strip()) < min_length:
            raise ValidationError(f"Name must have at least {min_length} characters")
        return True

    @staticmethod
    def validate_price(price):
        """Validate price > 0"""
        try:
            price_float = float(price)
            if price_float <= 0:
                raise ValidationError("Price must be greater than 0")
            return True
        except (ValueError, TypeError):
            raise ValidationError("Price must be a valid number")

    @staticmethod
    def validate_quantity(quantity):
        """Validate quantity > 0"""
        try:
            qty = int(quantity)
            if qty <= 0:
                raise ValidationError("Quantity must be greater than 0")
            return True
        except (ValueError, TypeError):
            raise ValidationError("Quantity must be a valid integer")

    @staticmethod
    def validate_stock(stock):
        """Validate stock >= 0"""
        try:
            stk = int(stock)
            if stk < 0:
                raise ValidationError("Stock cannot be negative")
            return True
        except (ValueError, TypeError):
            raise ValidationError("Stock must be a valid integer")

    @staticmethod
    def validate_category(category):
        """Validate category is in predefined list"""
        if category not in Validations.VALID_CATEGORIES:
            raise ValidationError(f"Category must be one of: {', '.join(Validations.VALID_CATEGORIES)}")
        return True

    @staticmethod
    def validate_order_status(status):
        """Validate order status"""
        if status not in Validations.VALID_ORDER_STATUS:
            raise ValidationError(f"Status must be one of: {', '.join(Validations.VALID_ORDER_STATUS)}")
        return True

    @staticmethod
    def validate_city(city):
        """Validate city is not empty"""
        if not isinstance(city, str) or len(city.strip()) == 0:
            raise ValidationError("City cannot be empty")
        return True

    @staticmethod
    def check_stock_availability(db_path, product_id, required_quantity):
        """Check if sufficient stock is available"""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('SELECT stock FROM Products WHERE product_id = ?', (product_id,))
        result = cursor.fetchone()
        conn.close()

        if not result:
            raise ValidationError(f"Product {product_id} not found")

        available_stock = result[0]
        if available_stock < required_quantity:
            raise ValidationError(f"Insufficient stock. Available: {available_stock}, Required: {required_quantity}")
        return True

    @staticmethod
    def check_email_unique(db_path, email, exclude_id=None):
        """Check if email is unique in customers table"""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('SELECT customer_id FROM Customers WHERE email = ?', (email,))
        result = cursor.fetchone()
        conn.close()

        if result and (exclude_id is None or result[0] != exclude_id):
            raise ValidationError(f"Email {email} already exists")
        return True

    @staticmethod
    def check_status_transition(current_status, new_status):
        """Validate order status transitions"""
        invalid_transitions = {
            'COMPLETED': ['COMPLETED', 'CANCELLED'],
            'CANCELLED': ['CANCELLED', 'COMPLETED']
        }

        if current_status in invalid_transitions:
            if new_status in invalid_transitions[current_status]:
                raise ValidationError(f"Cannot transition from {current_status} to {new_status}")
        return True