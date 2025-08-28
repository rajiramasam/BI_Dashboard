import pandas as pd
import random
from datetime import datetime, timedelta, timezone
from snowflake_utils import get_conn

def create_tables():
    conn = get_conn()
    cs = conn.cursor()
    cs.execute("""
        CREATE TABLE IF NOT EXISTS dim_product (
            product_id STRING,
            product_title STRING,
            vendor STRING
        )
    """)
    cs.execute("""
        CREATE TABLE IF NOT EXISTS dim_customer (
            customer_id STRING,
            first_name STRING,
            last_name STRING
        )
    """)
    cs.execute("""
        CREATE TABLE IF NOT EXISTS fact_order (
            order_id STRING,
            order_created_at TIMESTAMP,
            customer_id STRING,
            product_id STRING,
            quantity INT,
            total_line_amount FLOAT
        )
    """)
    conn.commit()

def generate_synthetic_data():
    # Customers
    customers = pd.DataFrame([
        (f"C{i}", f"First{i}", f"Last{i}") for i in range(1, 11)
    ], columns=["customer_id","first_name","last_name"])

    # Products
    products = pd.DataFrame([
        (f"P{i}", f"Product{i}", f"Vendor{i}") for i in range(1, 6)
    ], columns=["product_id","product_title","vendor"])

    # Orders
    orders = []
    start_date = datetime.now(timezone.utc) - timedelta(days=30)

    for i in range(1, 51):
        orders.append([
            f"O{i}",
            start_date + timedelta(days=random.randint(0,30)),
            f"C{random.randint(1,10)}",
            f"P{random.randint(1,5)}",
            random.randint(1,5),
            round(random.uniform(10,500),2)
        ])
    orders = pd.DataFrame(orders, columns=[
        "order_id","order_created_at","customer_id","product_id","quantity","total_line_amount"
    ])
    return customers, products, orders

def insert_data(df, table_name):
    conn = get_conn()
    cs = conn.cursor()

    if table_name == "fact_order":
        for _, row in df.iterrows():
            ts = row['order_created_at'].strftime("%Y-%m-%d %H:%M:%S")
            cs.execute("""
                INSERT INTO fact_order (order_id, order_created_at, customer_id, product_id, quantity, total_line_amount)
                VALUES (%s,%s,%s,%s,%s,%s)
            """, (row['order_id'], ts, row['customer_id'], row['product_id'], row['quantity'], row['total_line_amount']))
    else:
        # dim_customer or dim_product
        for _, row in df.iterrows():
            placeholders = ','.join(['%s']*len(row))
            sql = f"INSERT INTO {table_name} VALUES ({placeholders})"
            cs.execute(sql, tuple(row))
    conn.commit()


if __name__ == "__main__":
    print("Creating tables...")
    create_tables()
    customers, products, orders = generate_synthetic_data()
    print("Inserting customers...")
    insert_data(customers, "dim_customer")
    print("Inserting products...")
    insert_data(products, "dim_product")
    print("Inserting orders...")
    insert_data(orders, "fact_order")
    print("ETL completed successfully!")
