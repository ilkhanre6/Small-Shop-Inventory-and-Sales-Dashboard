"""Supplier and order operations (Meryem)."""
from src.db import get_connection
from src.stock import update_stock


def add_supplier(name, category_id, lead_time_days):
    pass


def create_order(product_id, supplier_id, quantity):
    pass


def update_order_status(order_id, status):
    """When status becomes 'teslim_alindi', calls update_stock(product_id, +quantity)."""
    pass


def suggest_orders():
    """Generates restocking order suggestions from low stock and forecasts."""
    pass