import sqlite3
from datetime import datetime
from validations import Validations, ValidationError


class Order:
    """Manages order operations"""

    def __init__(self, db_path='ecommerce.db'):
        self.db_path = db_path

    def create_order(self, customer_id, items):
        """
        Create new order
        items: list of {'product_id': id, 'quantity': qty}
        """
        try:
            if not items or len(items) == 0:
                raise ValidationError("Order must contain at least one item")

            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Verify customer exists
            cursor.execute('SELECT customer_id FROM Customers WHERE customer_id = ?', (customer_id,))
            if not cursor.fetchone():
                conn.close()
                return {'status': 'error', 'message': 'Customer not found'}

            # Validate and check stock for all items
            total_amount = 0
            item_data = []

            for item in items:
                product_id = item.get('product_id')
                quantity = item.get('quantity')

                # Validations
                Validations.validate_quantity(quantity)
                Validations.check_stock_availability(self.db_path, product_id, quantity)

                # Get product price
                cursor.execute('SELECT price, stock FROM Products WHERE product_id = ?', (product_id,))
                product = cursor.fetchone()

                if not product:
                    conn.close()
                    return {'status': 'error', 'message': f'Product {product_id} not found'}

                price = product[0]
                item_total = price * quantity
                total_amount += item_total
                item_data.append({
                    'product_id': product_id,
                    'quantity': int(quantity),
                    'price': price
                })

            # Create order
            cursor.execute('''
                INSERT INTO Orders (customer_id, status, total_amount)
                VALUES (?, ?, ?)
            ''', (customer_id, 'NEW', total_amount))

            order_id = cursor.lastrowid

            # Add order items and update stock
            for item in item_data:
                cursor.execute('''
                    INSERT INTO Order_items (order_id, product_id, quantity, price)
                    VALUES (?, ?, ?, ?)
                ''', (order_id, item['product_id'], item['quantity'], item['price']))

                # Reduce stock
                cursor.execute('''
                    UPDATE Products SET stock = stock - ? WHERE product_id = ?
                ''', (item['quantity'], item['product_id']))

            conn.commit()
            conn.close()

            return {
                'status': 'success',
                'order_id': order_id,
                'total_amount': total_amount,
                'message': f'Order created successfully'
            }

        except ValidationError as e:
            return {'status': 'error', 'message': str(e)}
        except Exception as e:
            return {'status': 'error', 'message': f'Error: {str(e)}'}

    def get_order(self, order_id):
        """Retrieve order with items"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            # Get order
            cursor.execute('SELECT * FROM Orders WHERE order_id = ?', (order_id,))
            order = cursor.fetchone()

            if not order:
                conn.close()
                return {'status': 'error', 'message': 'Order not found'}

            # Get order items
            cursor.execute('''
                SELECT oi.*, p.name, p.category 
                FROM Order_items oi
                JOIN Products p ON oi.product_id = p.product_id
                WHERE oi.order_id = ?
            ''', (order_id,))

            items = [dict(row) for row in cursor.fetchall()]
            conn.close()

            order_dict = dict(order)
            order_dict['items'] = items

            return {
                'status': 'success',
                'data': order_dict
            }

        except Exception as e:
            return {'status': 'error', 'message': f'Error: {str(e)}'}

    def get_all_orders(self):
        """Retrieve all orders"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            cursor.execute('''
                SELECT o.*, c.name as customer_name 
                FROM Orders o
                JOIN Customers c ON o.customer_id = c.customer_id
                ORDER BY o.order_date DESC
            ''')

            orders = [dict(row) for row in cursor.fetchall()]
            conn.close()

            return {
                'status': 'success',
                'count': len(orders),
                'data': orders
            }

        except Exception as e:
            return {'status': 'error', 'message': f'Error: {str(e)}'}

    def get_customer_orders(self, customer_id):
        """Get all orders for a customer"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            cursor.execute('''
                SELECT * FROM Orders WHERE customer_id = ? ORDER BY order_date DESC
            ''', (customer_id,))

            orders = [dict(row) for row in cursor.fetchall()]
            conn.close()

            return {
                'status': 'success',
                'count': len(orders),
                'data': orders
            }

        except Exception as e:
            return {'status': 'error', 'message': f'Error: {str(e)}'}

    def update_order_status(self, order_id, new_status):
        """Update order status"""
        try:
            Validations.validate_order_status(new_status)

            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Get current status
            cursor.execute('SELECT status FROM Orders WHERE order_id = ?', (order_id,))
            result = cursor.fetchone()

            if not result:
                conn.close()
                return {'status': 'error', 'message': 'Order not found'}

            current_status = result[0]

            # Validate transition
            Validations.check_status_transition(current_status, new_status)

            # Update status
            cursor.execute('''
                UPDATE Orders SET status = ? WHERE order_id = ?
            ''', (new_status, order_id))

            conn.commit()
            conn.close()

            return {
                'status': 'success',
                'message': f'Order status updated from {current_status} to {new_status}'
            }

        except ValidationError as e:
            return {'status': 'error', 'message': str(e)}
        except Exception as e:
            return {'status': 'error', 'message': f'Error: {str(e)}'}

    def cancel_order(self, order_id):
        """Cancel an order and restore stock"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Get order and its items
            cursor.execute('SELECT status FROM Orders WHERE order_id = ?', (order_id,))
            order = cursor.fetchone()

            if not order:
                conn.close()
                return {'status': 'error', 'message': 'Order not found'}

            current_status = order[0]

            # Check if order can be cancelled
            Validations.check_status_transition(current_status, 'CANCELLED')

            # Get order items
            cursor.execute('SELECT product_id, quantity FROM Order_items WHERE order_id = ?', (order_id,))
            items = cursor.fetchall()

            # Restore stock
            for item in items:
                cursor.execute('''
                    UPDATE Products SET stock = stock + ? WHERE product_id = ?
                ''', (item[1], item[0]))

            # Update order status
            cursor.execute('UPDATE Orders SET status = ? WHERE order_id = ?', ('CANCELLED', order_id))

            conn.commit()
            conn.close()

            return {
                'status': 'success',
                'message': 'Order cancelled and stock restored'
            }

        except ValidationError as e:
            return {'status': 'error', 'message': str(e)}
        except Exception as e:
            return {'status': 'error', 'message': f'Error: {str(e)}'}

    def get_order_statistics(self):
        """Get order statistics"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Total revenue
            cursor.execute('SELECT SUM(total_amount) FROM Orders WHERE status = "COMPLETED"')
            total_revenue = cursor.fetchone()[0] or 0

            # Order count by status
            cursor.execute('SELECT status, COUNT(*) FROM Orders GROUP BY status')
            status_counts = dict(cursor.fetchall())

            # Average order value
            cursor.execute('SELECT AVG(total_amount) FROM Orders WHERE status = "COMPLETED"')
            avg_order = cursor.fetchone()[0] or 0

            conn.close()

            return {
                'status': 'success',
                'data': {
                    'total_revenue': total_revenue,
                    'status_counts': status_counts,
                    'average_order_value': round(avg_order, 2),
                    'total_orders': sum(status_counts.values())
                }
            }

        except Exception as e:
            return {'status': 'error', 'message': f'Error: {str(e)}'}