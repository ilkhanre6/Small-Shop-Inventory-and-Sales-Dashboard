# our supplier and order functions (Meryem)
import os
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.db import run_command, run_query
from src.sales import daily_sales_rate
from src.stock import list_categories, list_products, update_stock

STATUSES = ["pending", "shipped", "received", "cancelled"]

# info we keep for our suppliers: category, supplier name, email, lead time in days
SUPPLIERS = [
    ("Notebooks & Paper", "Anatolia Paper Co.", "orders@anatoliapaper.example", 3),
    ("Pens & Pencils", "Aegean Pens", "sales@aegeanpens.example", 2),
    ("Art Supplies", "Color Art Supply", "info@colorartsupply.example", 5),
    ("Office Supplies", "Office Center", "orders@officecenter.example", 4),
    ("Bags & Accessories", "Bag World", "wholesale@bagworld.example", 7),
]

# sample orders we add for testing: product name, quantity, status, order date
SAMPLE_ORDERS = [
    ("A4 Copy Paper (500 sheets)", 30, "received", "2026-09-01"),
    ("Ballpoint Pen Blue", 50, "received", "2026-09-10"),
    ("Colored Pencils Set (24)", 20, "received", "2026-09-19"),
    ("Lined Notebook A5", 40, "received", "2026-09-28"),
    ("Stapler", 10, "received", "2026-10-07"),
    ("Backpack", 12, "received", "2026-10-16"),
    ("Watercolor Set", 15, "pending", "2026-10-25"),
    ("Glue Stick", 40, "pending", "2026-11-03"),
    ("Eraser", 50, "shipped", "2026-11-12"),
    ("Lunch Box", 10, "cancelled", "2026-11-21"),
]


def add_supplier(name, email, category_id, lead_time_days):
    q = "INSERT INTO suppliers (name, email, category_id, lead_time_days) VALUES (?, ?, ?, ?)"
    return run_command(q, (name, email, category_id, lead_time_days))


def list_suppliers():
    q = """
    SELECT s.id, s.name, s.email, c.name AS category, s.category_id, s.lead_time_days
    FROM suppliers s
    LEFT JOIN categories c ON c.id = s.category_id
    ORDER BY s.id
    """
    return run_query(q)


def create_order(product_id, supplier_id, quantity, order_date):
    # our schema sets status to 'pending' by default when we create an order
    q = "INSERT INTO orders (product_id, supplier_id, quantity, order_date) VALUES (?, ?, ?, ?)"
    return run_command(q, (product_id, supplier_id, quantity, order_date))


def list_orders():
    q = """
    SELECT o.id, o.order_date, p.name AS product, s.name AS supplier,
           o.quantity, o.status, o.received_date
    FROM orders o
    JOIN products p ON p.id = o.product_id
    JOIN suppliers s ON s.id = o.supplier_id
    ORDER BY o.order_date DESC, o.id DESC
    """
    return run_query(q)


def update_order_status(order_id, status):
    if status not in STATUSES:
        raise ValueError("unknown status: " + status)

    order = run_query("SELECT product_id, quantity, status FROM orders WHERE id = ?", (order_id,))
    if len(order) == 0:
        raise ValueError("no order with this id")
    old_status = order.loc[0, "status"]
    product_id = int(order.loc[0, "product_id"])
    quantity = int(order.loc[0, "quantity"])

    if status == "received" and old_status != "received":
        # when an order arrives, we save today's date and add it to our stock
        today = pd.Timestamp.today().strftime("%Y-%m-%d")
        run_command("UPDATE orders SET status = ?, received_date = ? WHERE id = ?",
                    (status, today, order_id))
        update_stock(product_id, quantity)
    else:
        run_command("UPDATE orders SET status = ? WHERE id = ?", (status, order_id))


def suggest_orders(days_to_cover=30):
    # we find which of our products to order and how many before they run out
    q = """
    SELECT p.id, p.name, p.stock_qty, p.min_stock,
           s.id AS supplier_id, s.name AS supplier, s.lead_time_days
    FROM products p
    JOIN suppliers s ON s.category_id = p.category_id
    """
    products = run_query(q)
    rate = daily_sales_rate().set_index("product_id")["per_day"]
    products["per_day"] = products["id"].map(rate).fillna(0)

    # stock we need to keep selling until our new order arrives, plus our minimum
    products["reorder_point"] = (products["min_stock"]
                                 + products["per_day"] * products["lead_time_days"]).round()

    # we skip products that already have an order on the way to us
    on_the_way = run_query("SELECT product_id FROM orders WHERE status = 'pending' OR status = 'shipped'")
    waiting = products["id"].isin(on_the_way["product_id"])

    need = products[(products["stock_qty"] <= products["reorder_point"]) & ~waiting].copy()
    # we order enough for days_to_cover days of sales plus our minimum, minus what we still have
    need["suggested_qty"] = np.ceil(need["per_day"] * days_to_cover
                                    + need["min_stock"] - need["stock_qty"]).astype(int)
    columns = ["id", "name", "supplier_id", "supplier", "stock_qty", "reorder_point", "per_day", "suggested_qty"]
    return need[columns].sort_values("suggested_qty", ascending=False).reset_index(drop=True)


def create_suggested_orders(order_date):
    # we turn each of our suggestions into a pending order
    need = suggest_orders()
    for i, row in need.iterrows():
        create_order(int(row["id"]), int(row["supplier_id"]), int(row["suggested_qty"]), order_date)
    return len(need)


def seed_suppliers_and_orders():
    # we add one supplier for each of our categories
    categories = list_categories()
    for category, name, email, lead_time in SUPPLIERS:
        category_id = categories[categories["name"] == category]["id"].iloc[0]
        add_supplier(name, email, int(category_id), lead_time)

    products = list_products()
    suppliers = list_suppliers()

    for product_name, quantity, status, order_date in SAMPLE_ORDERS:
        product = products[products["name"] == product_name].iloc[0]
        supplier = suppliers[suppliers["category_id"] == product["category_id"]].iloc[0]

        # for orders we already received, we calculate and save the arrival date
        received_date = None
        if status == "received":
            arrived = pd.Timestamp(order_date) + pd.Timedelta(days=int(supplier["lead_time_days"]))
            received_date = arrived.strftime("%Y-%m-%d")

        # we use a direct INSERT instead of create_order so we don't change our stock
        q = """
        INSERT INTO orders (product_id, supplier_id, quantity, status, order_date, received_date)
        VALUES (?, ?, ?, ?, ?, ?)
        """
        run_command(q, (int(product["id"]), int(supplier["id"]), quantity, status,
                        order_date, received_date))


def revenue_by_category():
    # we calculate how much revenue each of our categories brought in and its share of our total
    q = """
    SELECT c.name AS category, s.quantity * s.unit_price AS revenue
    FROM sales s
    JOIN products p ON p.id = s.product_id
    JOIN categories c ON c.id = p.category_id
    """
    sales = run_query(q)
    summary = sales.groupby("category")["revenue"].sum().sort_values(ascending=False)
    summary = summary.reset_index()
    summary["share"] = (summary["revenue"] / summary["revenue"].sum() * 100).round(1)
    return summary


def orders_by_supplier():
    # we check how many orders and total units we have per supplier, and how many are still open
    orders = list_orders()
    summary = orders.groupby("supplier")["quantity"].agg(["count", "sum"])
    summary.columns = ["orders", "total_qty"]
    still_open = orders[(orders["status"] == "pending") | (orders["status"] == "shipped")]
    summary["open_orders"] = still_open.groupby("supplier")["id"].count()
    summary["open_orders"] = summary["open_orders"].fillna(0).astype(int)
    return summary.reset_index()


def chart_revenue_by_category(path="static/charts/revenue_by_category.png"):
    # we plot each of our categories' revenue, biggest first, with its share on top of each bar
    summary = revenue_by_category()

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.bar(summary["category"], summary["revenue"], color="#4F46E5")
    for i, row in summary.iterrows():
        ax.text(i, row["revenue"] + 200, f"{row['share']}%", ha="center")

    ax.set_title("Revenue by category (Aug 15 - Dec 12, 2026)")
    ax.set_xlabel("category")
    ax.set_ylabel("revenue (TL)")
    ax.set_ylim(0, summary["revenue"].max() * 1.15)

    os.makedirs(os.path.dirname(path), exist_ok=True)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return fig


def chart_order_status(path="static/charts/order_status.png"):
    # we count how many of our orders are in each status, ordered by how an order moves
    orders = list_orders()
    counts = orders["status"].value_counts()
    counts = counts.reindex(STATUSES, fill_value=0)

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(counts.index, counts.values, color="#4F46E5")
    for i, n in enumerate(counts.values):
        ax.text(i, n + 0.1, str(n), ha="center")

    ax.set_title("Supplier orders by status")
    ax.set_xlabel("status")
    ax.set_ylabel("number of orders")
    ax.set_ylim(0, counts.max() + 1)

    os.makedirs(os.path.dirname(path), exist_ok=True)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return fig