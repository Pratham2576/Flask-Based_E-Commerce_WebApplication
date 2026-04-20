import sqlite3
from uuid import uuid4
from validations import Validations, ValidationError


class Product:
    """Manages product operations"""

    def __init__(self, db_path='ecommerce.db'):
        self.db_path = db_path

    def add_product(self, name, category, price, stock):
        """Add new product"""
        try:
            # Validations
            Validations.validate_name(name, min_length=1)
            Validations.validate_category(category)
            Validations.validate_price(price)
            Validations.validate_stock(stock)

            # Insert product
            product_id = str(uuid4())
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO Products (product_id, name, category, price, stock)
                VALUES (?, ?, ?, ?, ?)
            ''', (product_id, name, category, float(price), int(stock)))

            conn.commit()
            conn.close()

            return {
                'status': 'success',
                'product_id': product_id,
                'message': f'Product {name} added successfully'
            }

        except ValidationError as e:
            return {'status': 'error', 'message': str(e)}
        except Exception as e:
            return {'status': 'error', 'message': f'Error: {str(e)}'}

    def get_product(self, product_id):
        """Retrieve product by ID"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            cursor.execute('SELECT * FROM Products WHERE product_id = ?', (product_id,))
            result = cursor.fetchone()
            conn.close()

            if result:
                return {
                    'status': 'success',
                    'data': dict(result)
                }
            else:
                return {'status': 'error', 'message': 'Product not found'}

        except Exception as e:
            return {'status': 'error', 'message': f'Error: {str(e)}'}

    def get_all_products(self):
        """Retrieve all products"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            cursor.execute('SELECT * FROM Products ORDER BY category, name')
            results = cursor.fetchall()
            conn.close()

            products = [dict(row) for row in results]
            return {
                'status': 'success',
                'count': len(products),
                'data': products
            }

        except Exception as e:
            return {'status': 'error', 'message': f'Error: {str(e)}'}

    def get_products_by_category(self, category):
        """Get products by category"""
        try:
            Validations.validate_category(category)

            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            cursor.execute('SELECT * FROM Products WHERE category = ?', (category,))
            results = cursor.fetchall()
            conn.close()

            products = [dict(row) for row in results]
            return {
                'status': 'success',
                'count': len(products),
                'data': products
            }

        except ValidationError as e:
            return {'status': 'error', 'message': str(e)}
        except Exception as e:
            return {'status': 'error', 'message': f'Error: {str(e)}'}

    def update_product(self, product_id, name=None, price=None, stock=None):
        """Update product information"""
        try:
            # Get existing product
            existing = self.get_product(product_id)
            if existing['status'] != 'success':
                return existing

            # Validate new data
            if name:
                Validations.validate_name(name, min_length=1)
            if price is not None:
                Validations.validate_price(price)
            if stock is not None:
                Validations.validate_stock(stock)

            # Build update query
            updates = []
            params = []

            if name:
                updates.append('name = ?')
                params.append(name)
            if price is not None:
                updates.append('price = ?')
                params.append(float(price))
            if stock is not None:
                updates.append('stock = ?')
                params.append(int(stock))

            if not updates:
                return {'status': 'error', 'message': 'No fields to update'}

            params.append(product_id)
            query = f"UPDATE Products SET {', '.join(updates)} WHERE product_id = ?"

            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            conn.close()

            return {'status': 'success', 'message': 'Product updated successfully'}

        except ValidationError as e:
            return {'status': 'error', 'message': str(e)}
        except Exception as e:
            return {'status': 'error', 'message': f'Error: {str(e)}'}

    def delete_product(self, product_id):
        """Delete product"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('DELETE FROM Products WHERE product_id = ?', (product_id,))
            conn.commit()
            conn.close()

            return {'status': 'success', 'message': 'Product deleted successfully'}

        except Exception as e:
            return {'status': 'error', 'message': f'Error: {str(e)}'}