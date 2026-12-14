"""Sales and forecast operations (Selinay)."""
from src.db import get_connection
from src.stock import update_stock


def add_sale(product_id, quantity, unit_price, sale_date):
    """Record the sale and call update_stock(product_id, -quantity)."""
    pass


def list_sales():
    pass


def sales_totals(period="D"):
    """Daily (D), weekly (W) or monthly (M) totals."""
    pass


def forecast(product_id, days=14):
    pass