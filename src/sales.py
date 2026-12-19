# Selinay - sales functions and the fake sales data we use in our project
import numpy as np
import pandas as pd
from src.db import get_connection, run_command, run_query
from src.stock import list_products, update_stock


def add_sale(product_id, quantity, unit_price, sale_date):
    # we use ? placeholders instead of putting values straight into the SQL string
    q = "INSERT INTO sales (product_id, quantity, unit_price, sale_date) VALUES (?, ?, ?, ?)"
    sale_id = run_command(q, (product_id, quantity, unit_price, sale_date))
    # since this is a sale, we send -quantity so update_stock lowers the stock
    update_stock(product_id, -quantity)
    return sale_id


def list_sales():
    # we join with products so we get the product name too, not just its id
    # we also calculate revenue here and sort so our newest sales show up first
    q = """
    SELECT s.id, s.sale_date, p.name AS product, s.product_id,
           s.quantity, s.unit_price, s.quantity * s.unit_price AS revenue
    FROM sales s
    JOIN products p ON p.id = s.product_id
    ORDER BY s.sale_date DESC, s.id DESC
    """
    return run_query(q)


def sales_totals(period="D"):
    # we'll fill this in later to group sales by D (daily), W (weekly), or M (monthly)
    pass


def forecast(product_id, days=14):
    # we'll add our forecasting code here later (14 days ahead by default)
    pass


def seed_sales():
    # we generate 120 days of fake sales starting Aug 15, 2026
    # we picked a fixed seed (307) so everyone on our team gets the exact same data
    rng = np.random.default_rng(307)
    products = list_products()
    days = pd.date_range("2026-08-15", periods=120, freq="D")
    rows = []

    for day in days:
        # on busier days we bump up the chance of a sale
        # separate ifs let the boosts stack (for example, a weekend in September)
        busy = 1.0
        if day.dayofweek >= 5:  # 5 = Saturday, 6 = Sunday
            busy = busy * 1.2
        if day.month == 9 and day.day <= 20:  # back to school
            busy = busy * 2.0
        if day.month == 11 and 10 <= day.day <= 25:  # exam weeks
            busy = busy * 1.5

        for i, p in products.iterrows():
            # in our shop data, cheaper items (< 50) sell more often and in bigger batches
            if p["unit_price"] < 50:
                chance = 0.30
                qty = int(rng.integers(1, 6))  # gives us 1 to 5
            else:
                chance = 0.08
                qty = 1

            # rng.random() picks a float in [0, 1); if it's below chance * busy we record a sale
            if rng.random() < chance * busy:
                rows.append({
                    # we convert numpy/pandas types to plain Python types and format date as YYYY-MM-DD
                    "product_id": int(p["id"]),
                    "quantity": qty,
                    "unit_price": float(p["unit_price"]),
                    "sale_date": day.strftime("%Y-%m-%d"),
                })

    # we write all rows at once instead of calling add_sale(), because our products table
    # already holds today's stock and we don't want past sales to subtract from it
    sales = pd.DataFrame(rows)
    con = get_connection()
    # append keeps our table, and index=False stops pandas from saving row numbers
    sales.to_sql("sales", con, if_exists="append", index=False)
    con.close()