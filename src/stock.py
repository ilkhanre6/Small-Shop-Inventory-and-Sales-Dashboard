"""Product and stock operations (Mihrimah)."""
from src.db import get_connection


def add_category(name):
    pass


def add_product(name, category_id, unit_cost, unit_price, stock_qty, min_stock):
    pass


def list_products():
    pass


def update_stock(product_id, change):
    """Change stock_qty by change: negative for a sale, positive when an order is received."""
    pass


def low_stock_products():
    pass