import sqlite3
from uuid import uuid4
from datetime import datetime
from validations import Validations, ValidationError


class Customer:
    """Manages customer operations"""

    def __init__(self, db_path='ecommerce.db'):
        self.db_path = db_path

    def add_customer(self, name, email, phone, city):
        """Add new customer"""
        try:
            # Validations
            Validations.validate_name(name)
            Validations.validate_email(email)
            Validations.validate_phone(phone)
            Validations.validate_city(city)
            Validations.check_email_unique(self.db_path, email)

            # Insert customer
            customer_id = str(uuid4())
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO Customers (customer_id, name, email, phone, city)
                VALUES (?, ?, ?, ?, ?)
            ''', (customer_id, name, email, phone, city))

            conn.commit()
            conn.close()

            return {
                'status': 'success',
                'customer_id': customer_id,
                'message': f'Customer {name} added successfully'
            }

        except ValidationError as e:
            return {'status': 'error', 'message': str(e)}
        except sqlite3.IntegrityError as e:
            return {'status': 'error', 'message': f'Database error: Email already exists'}
        except Exception as e:
            return {'status': 'error', 'message': f'Unexpected error: {str(e)}'}

    def get_customer(self, customer_id):
        """Retrieve customer by ID"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            cursor.execute('SELECT * FROM Customers WHERE customer_id = ?', (customer_id,))
            result = cursor.fetchone()
            conn.close()

            if result:
                return {
                    'status': 'success',
                    'data': dict(result)
                }
            else:
                return {'status': 'error', 'message': 'Customer not found'}

        except Exception as e:
            return {'status': 'error', 'message': f'Error: {str(e)}'}

    def get_all_customers(self):
        """Retrieve all customers"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            cursor.execute('SELECT * FROM Customers ORDER BY created_at DESC')
            results = cursor.fetchall()
            conn.close()

            customers = [dict(row) for row in results]
            return {
                'status': 'success',
                'count': len(customers),
                'data': customers
            }

        except Exception as e:
            return {'status': 'error', 'message': f'Error: {str(e)}'}

    def update_customer(self, customer_id, name=None, phone=None, city=None):
        """Update customer information"""
        try:
            # Get existing customer
            existing = self.get_customer(customer_id)
            if existing['status'] != 'success':
                return existing

            # Validate new data
            if name:
                Validations.validate_name(name)
            if phone:
                Validations.validate_phone(phone)
            if city:
                Validations.validate_city(city)

            # Build update query
            updates = []
            params = []

            if name:
                updates.append('name = ?')
                params.append(name)
            if phone:
                updates.append('phone = ?')
                params.append(phone)
            if city:
                updates.append('city = ?')
                params.append(city)

            if not updates:
                return {'status': 'error', 'message': 'No fields to update'}

            params.append(customer_id)
            query = f"UPDATE Customers SET {', '.join(updates)} WHERE customer_id = ?"

            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            conn.close()

            return {'status': 'success', 'message': 'Customer updated successfully'}

        except ValidationError as e:
            return {'status': 'error', 'message': str(e)}
        except Exception as e:
            return {'status': 'error', 'message': f'Error: {str(e)}'}

    def delete_customer(self, customer_id):
        """Delete customer (if no active orders)"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Check for active orders
            cursor.execute('''
                SELECT COUNT(*) FROM Orders 
                WHERE customer_id = ? AND status != 'COMPLETED'
            ''', (customer_id,))

            if cursor.fetchone()[0] > 0:
                conn.close()
                return {'status': 'error', 'message': 'Cannot delete customer with active orders'}

            cursor.execute('DELETE FROM Customers WHERE customer_id = ?', (customer_id,))
            conn.commit()
            conn.close()

            return {'status': 'success', 'message': 'Customer deleted successfully'}

        except Exception as e:
            return {'status': 'error', 'message': f'Error: {str(e)}'}
