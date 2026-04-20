
from flask import Flask, request, jsonify
import json
from datetime import datetime
from database_setup import DatabaseManager
from customer import Customer
from product import Product
from order import Order
from validations import ValidationError

app = Flask(__name__)

# Initialize database
db_manager = DatabaseManager()
db_manager.initialize_database()

# Initialize managers
customer_mgr = Customer()
product_mgr = Product()
order_mgr = Order()


# ==================== CUSTOMER ENDPOINTS ====================

@app.route('/api/customers', methods=['POST'])
def add_customer():
    """Add new customer"""
    try:
        data = request.json
        name = data.get('name')
        email = data.get('email')
        phone = data.get('phone')
        city = data.get('city')

        result = customer_mgr.add_customer(name, email, phone, city)
        status_code = 201 if result['status'] == 'success' else 400
        return jsonify(result), status_code

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/customers/<customer_id>', methods=['GET'])
def get_customer(customer_id):
    """Get customer by ID"""
    result = customer_mgr.get_customer(customer_id)
    status_code = 200 if result['status'] == 'success' else 404
    return jsonify(result), status_code


@app.route('/api/customers', methods=['GET'])
def get_all_customers():
    """Get all customers"""
    result = customer_mgr.get_all_customers()
    return jsonify(result), 200


@app.route('/api/customers/<customer_id>', methods=['PUT'])
def update_customer(customer_id):
    """Update customer"""
    try:
        data = request.json
        name = data.get('name')
        phone = data.get('phone')
        city = data.get('city')

        result = customer_mgr.update_customer(customer_id, name, phone, city)
        status_code = 200 if result['status'] == 'success' else 400
        return jsonify(result), status_code

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/customers/<customer_id>', methods=['DELETE'])
def delete_customer(customer_id):
    """Delete customer"""
    result = customer_mgr.delete_customer(customer_id)
    status_code = 200 if result['status'] == 'success' else 400
    return jsonify(result), status_code


# ==================== PRODUCT ENDPOINTS ====================

@app.route('/api/products', methods=['POST'])
def add_product():
    """Add new product"""
    try:
        data = request.json
        name = data.get('name')
        category = data.get('category')
        price = data.get('price')
        stock = data.get('stock')

        result = product_mgr.add_product(name, category, price, stock)
        status_code = 201 if result['status'] == 'success' else 400
        return jsonify(result), status_code

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/products/<product_id>', methods=['GET'])
def get_product(product_id):
    """Get product by ID"""
    result = product_mgr.get_product(product_id)
    status_code = 200 if result['status'] == 'success' else 404
    return jsonify(result), status_code


@app.route('/api/products', methods=['GET'])
def get_all_products():
    """Get all products"""
    result = product_mgr.get_all_products()
    return jsonify(result), 200


@app.route('/api/products/category/<category>', methods=['GET'])
def get_products_by_category(category):
    """Get products by category"""
    result = product_mgr.get_products_by_category(category)
    status_code = 200 if result['status'] == 'success' else 400
    return jsonify(result), status_code


@app.route('/api/products/<product_id>', methods=['PUT'])
def update_product(product_id):
    """Update product"""
    try:
        data = request.json
        name = data.get('name')
        price = data.get('price')
        stock = data.get('stock')

        result = product_mgr.update_product(product_id, name, price, stock)
        status_code = 200 if result['status'] == 'success' else 400
        return jsonify(result), status_code

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/products/<product_id>', methods=['DELETE'])
def delete_product(product_id):
    """Delete product"""
    result = product_mgr.delete_product(product_id)
    status_code = 200 if result['status'] == 'success' else 400
    return jsonify(result), status_code


# ==================== ORDER ENDPOINTS ====================

@app.route('/api/orders', methods=['POST'])
def create_order():
    """Create new order"""
    try:
        data = request.json
        customer_id = data.get('customer_id')
        items = data.get('items', [])

        result = order_mgr.create_order(customer_id, items)
        status_code = 201 if result['status'] == 'success' else 400
        return jsonify(result), status_code

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/orders/<int:order_id>', methods=['GET'])
def get_order(order_id):
    """Get order by ID"""
    result = order_mgr.get_order(order_id)
    status_code = 200 if result['status'] == 'success' else 404
    return jsonify(result), status_code


@app.route('/api/orders', methods=['GET'])
def get_all_orders():
    """Get all orders"""
    result = order_mgr.get_all_orders()
    return jsonify(result), 200


@app.route('/api/orders/customer/<customer_id>', methods=['GET'])
def get_customer_orders(customer_id):
    """Get orders for a customer"""
    result = order_mgr.get_customer_orders(customer_id)
    return jsonify(result), 200


@app.route('/api/orders/<int:order_id>/status', methods=['PUT'])
def update_order_status(order_id):
    """Update order status"""
    try:
        data = request.json
        new_status = data.get('status')

        result = order_mgr.update_order_status(order_id, new_status)
        status_code = 200 if result['status'] == 'success' else 400
        return jsonify(result), status_code

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/orders/<int:order_id>/cancel', methods=['POST'])
def cancel_order(order_id):
    """Cancel order"""
    result = order_mgr.cancel_order(order_id)
    status_code = 200 if result['status'] == 'success' else 400
    return jsonify(result), status_code


@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Get order statistics"""
    result = order_mgr.get_order_statistics()
    return jsonify(result), 200


# ==================== HEALTH CHECK ====================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'message': 'E-Commerce API is running'}), 200


# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'status': 'error', 'message': 'Endpoint not found'}), 404


@app.errorhandler(500)
def server_error(error):
    return jsonify({'status': 'error', 'message': 'Internal server error'}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)