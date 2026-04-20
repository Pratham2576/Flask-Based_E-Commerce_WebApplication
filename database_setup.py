import sqlite3
from datetime import datetime


class DatabaseManager:

    def __init__(self, db_name='ecommerce.db'):
        self.db_name = db_name
        self.connection = None

    def connect(self):
        self.connection = sqlite3.connect(self.db_name)
        self.connection.row_factory = sqlite3.Row
        return self.connection

    def close(self):
        if self.connection:
            self.connection.close()

    def initialize_database(self):
        conn = self.connect()
        cursor = conn.cursor()

        try:
            # Customers Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS Customers (
                    customer_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    phone TEXT NOT NULL,
                    city TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Products Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS Products (
                    product_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    price REAL NOT NULL,
                    stock INTEGER NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Orders Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS Orders (
                    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer_id TEXT NOT NULL,
                    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    status TEXT DEFAULT 'NEW',
                    total_amount REAL NOT NULL,
                    FOREIGN KEY (customer_id) REFERENCES Customers(customer_id)
                )
            ''')

            # Order Items Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS Order_items (
                    order_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_id INTEGER NOT NULL,
                    product_id TEXT NOT NULL,
                    quantity INTEGER NOT NULL,
                    price REAL NOT NULL,
                    FOREIGN KEY (order_id) REFERENCES Orders(order_id),
                    FOREIGN KEY (product_id) REFERENCES Products(product_id)
                )
            ''')

            conn.commit()
            print("✓ Database initialized successfully!")

        except Exception as e:
            print(f"✗ Database initialization error: {e}")
            conn.rollback()
        finally:
            self.close()


# Initialize database
if __name__ == "__main__":
    db = DatabaseManager()
    db.initialize_database()