"""Load fake data into the database. Run: python seed.py"""
from src.db import DB_PATH, init_db


def reset_db():
    if DB_PATH.exists():
        DB_PATH.unlink()
    init_db()


def main():
    reset_db()
    # Mihrimah: seed_categories_and_products()
    # Selinay: seed_sales()
    # Meryem: seed_suppliers_and_orders()
    print("Database ready.")


if __name__ == "__main__":
    main()