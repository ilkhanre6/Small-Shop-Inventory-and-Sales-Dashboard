# This script resets the database and fills data/shop.db with sample data for testing
# Run it from the main project folder using: python seed.py
import os

from src.db import DB_PATH, init_db


def reset_db():
    # If an old database file already exists, delete it so we always start fresh
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    # Create a brand new database and set up all the empty tables from schema.sql
    init_db()


def main():
    # Step 1: Wipe the old database and rebuild the tables
    reset_db()

    # Step 2: Fill each part of the database with sample data
    # Mihrimah: add sample categories and products
    from src.stock import seed_categories_and_products
    seed_categories_and_products()

    # Selinay: add sample sales history 
    from src.sales import seed_sales
    seed_sales()  # adds 120 days of fake sales for our project without touching stock

    # Meryem: add sample suppliers and orders
    from src.orders import seed_suppliers_and_orders
    seed_suppliers_and_orders()
        

    print("Database ready.")


# Only run main() when we execute this file directly (not when imported by another file)
if __name__ == "__main__":
    main()