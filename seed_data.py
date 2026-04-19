import sqlite3
from database import get_db_connection, initialize_database

def seed_demo_data():
    # Ensure tables exist
    if not initialize_database():
        print("Failed to initialize database.")
        return

    conn = get_db_connection()
    if not conn:
        return
        
    try:
        cursor = conn.cursor()
        
        # 1. Add Demo Users
        users = [
            ('staff', 'staff123', 'User'),
            ('manager', 'mgr123', 'Admin')
        ]
        # In SQLite, use INSERT OR IGNORE for the same effect as MySQL INSERT IGNORE
        cursor.executemany("INSERT OR IGNORE INTO users (username, password, role) VALUES (?, ?, ?)", users)
        
        # 2. Add Demo Products
        products = [
            ('Wireless Mouse', 'Electronics', 450.00, 25, '8901234567'),
            ('Gaming Keyboard', 'Electronics', 1200.00, 15, '8907654321'),
            ('Cotton T-Shirt (M)', 'Apparel', 599.00, 50, '5678901234'),
            ('Leather Wallet', 'Accessories', 850.00, 10, '3412567890'),
            ('Smart Watch', 'Electronics', 2999.00, 8, '1029384756'),
            ('Denim Jeans', 'Apparel', 1499.00, 20, '9876543210'),
            ('Coffee Mug', 'Home Decor', 250.00, 100, '1122334455'),
            ('Bluetooth Speaker', 'Electronics', 1800.00, 12, '6677889900')
        ]
        cursor.executemany("INSERT OR IGNORE INTO products (name, category, price, stock, barcode) VALUES (?, ?, ?, ?, ?)", products)

        # 3. Add Demo Customers
        customers = [
            ('John Doe', '9876543210', 'john@example.com'),
            ('Alice Smith', '8765432109', 'alice@gmail.com'),
            ('Bob Martin', '7654321098', 'bob_m@outlook.com')
        ]
        cursor.executemany("INSERT OR IGNORE INTO customers (name, phone, email) VALUES (?, ?, ?)", customers)

        # 4. Add Some Sample Bills for Report Analytics
        # Bill 1 - Yesterday
        cursor.execute("INSERT INTO bills (customer_id, total_amount, discount, final_amount, date) VALUES (?, ?, ?, ?, ?)", 
                       (1, 1049.00, 10, 944.10, '2026-04-01 14:30:00'))
        bill1_id = cursor.lastrowid
        cursor.execute("INSERT INTO bill_items (bill_id, product_id, quantity, price) VALUES (?, ?, ?, ?)", (bill1_id, 1, 1, 450.00))
        cursor.execute("INSERT INTO bill_items (bill_id, product_id, quantity, price) VALUES (?, ?, ?, ?)", (bill1_id, 3, 1, 599.00))

        # Bill 2 - Today
        cursor.execute("INSERT INTO bills (customer_id, total_amount, discount, final_amount) VALUES (?, ?, ?, ?)", 
                       (2, 2999.00, 0, 2999.00))
        bill2_id = cursor.lastrowid
        cursor.execute("INSERT INTO bill_items (bill_id, product_id, quantity, price) VALUES (?, ?, ?, ?)", (bill2_id, 5, 1, 2999.00))

        conn.commit()
        print("✅ Demo data seeded successfully!")
        print("Try logging in with:")
        print(" - admin / admin123")
        print(" - staff / staff123")
        
    except Exception as e:
        print(f"Error seeding data: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    seed_demo_data()

