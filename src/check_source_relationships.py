
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

load_dotenv()

database_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("SOURCE_DB_USER"),
    password=os.getenv("SOURCE_DB_PASSWORD"),
    host=os.getenv("SOURCE_DB_HOST"),
    port=int(os.getenv("SOURCE_DB_PORT")),
    database=os.getenv("SOURCE_DB_NAME")
)

engine = create_engine(
    database_url,
    connect_args={"sslmode": "require"}
)

relationships = {
    "Addresses to Customers": """
        SELECT COUNT(*)
        FROM shop.addresses a
        LEFT JOIN shop.customers c
            ON a.customer_id = c.customer_id
        WHERE c.customer_id IS NULL
    """,

    "Products to Categories": """
        SELECT COUNT(*)
        FROM shop.products p
        LEFT JOIN shop.categories c
            ON p.category_id = c.category_id
        WHERE c.category_id IS NULL
    """,

    "Orders to Customers": """
        SELECT COUNT(*)
        FROM shop.orders o
        LEFT JOIN shop.customers c
            ON o.customer_id = c.customer_id
        WHERE c.customer_id IS NULL
    """,

    "Orders to Shipping Addresses": """
        SELECT COUNT(*)
        FROM shop.orders o
        LEFT JOIN shop.addresses a
            ON o.shipping_address_id = a.address_id
        WHERE o.shipping_address_id IS NOT NULL
          AND a.address_id IS NULL
    """,

    "Order Items to Orders": """
        SELECT COUNT(*)
        FROM shop.order_items oi
        LEFT JOIN shop.orders o
            ON oi.order_id = o.order_id
        WHERE o.order_id IS NULL
    """,

    "Order Items to Products": """
        SELECT COUNT(*)
        FROM shop.order_items oi
        LEFT JOIN shop.products p
            ON oi.product_id = p.product_id
        WHERE p.product_id IS NULL
    """,

    "Payments to Orders": """
        SELECT COUNT(*)
        FROM shop.payments p
        LEFT JOIN shop.orders o
            ON p.order_id = o.order_id
        WHERE o.order_id IS NULL
    """
}

try:
    with engine.connect() as connection:
        print("SOURCE DATA RELATIONSHIP CHECK\n")

        for name, query in relationships.items():
            unmatched = connection.execute(text(query)).scalar()

            status = "PASS" if unmatched == 0 else "CHECK"

            print(f"{name}: {status}")
            print(f"Unmatched records: {unmatched}\n")

finally:
    engine.dispose()
