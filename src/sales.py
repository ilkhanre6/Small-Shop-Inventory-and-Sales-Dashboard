# Selinay - sales functions and the fake sales data we use in our project
import os
import matplotlib.pyplot as plt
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
    # we support D (daily), W (weekly), or M (monthly) totals; daily is our default
    sales = list_sales()
    # sale_date comes back as text from SQLite, so we convert it to datetime first
    sales["sale_date"] = pd.to_datetime(sales["sale_date"])
    # to_period groups each date into its day/week/month; astype(str) keeps labels clean for tables and charts
    sales["period"] = sales["sale_date"].dt.to_period(period).astype(str)
    # add up total units sold and total revenue for each period
    totals = sales.groupby("period")[["quantity", "revenue"]].sum()
    # move period back from the index into a normal column
    return totals.reset_index()


def daily_sales_rate():
    # we calculate how many units of each product we sell per day on average
    # (our forecast and Meryem's order suggestions will use this later)
    sales = list_sales()
    dates = pd.to_datetime(sales["sale_date"])
    # we add 1 so both the first and last sale dates are counted (gives us 120 days with our seed data)
    days = (dates.max() - dates.min()).days + 1
    # group by id and name together so we keep both, then divide total units by day count
    rate = sales.groupby(["product_id", "product"])["quantity"].sum() / days
    # round to 2 decimals and put our fastest-selling items at the top
    rate = rate.round(2).sort_values(ascending=False)
    # turn the Series back into a DataFrame and name the average column per_day
    return rate.reset_index(name="per_day")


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

def chart_sales_trend(path="static/charts/sales_trend.png"):
    # we plot weekly revenue and shade the two busy periods so the spikes are easy to spot
    weekly = sales_totals("W")
    # our data starts on Saturday Aug 15 and ends on Saturday Dec 12,
    # so the first week (2 days) and last week (6 days) aren't full weeks; we leave them out
    weekly = weekly.iloc[1:-1].copy()
    # grab the first 10 chars (YYYY-MM-DD) from each period label to use as the x-axis date
    weekly["week_start"] = pd.to_datetime(weekly["period"].str[:10])
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(weekly["week_start"], weekly["revenue"], marker="o", linewidth=2, color="#4C1D95")
    # mark our back-to-school and exam week ranges in the background
    ax.axvspan(pd.Timestamp("2026-09-01"), pd.Timestamp("2026-09-20"),
               color="#F59E0B", alpha=0.15, label="back to school")
    ax.axvspan(pd.Timestamp("2026-11-10"), pd.Timestamp("2026-11-25"),
               color="#8892A4", alpha=0.2, label="exam weeks")
    ax.set_title("Weekly revenue (full weeks only)")
    ax.set_xlabel("week starting")
    ax.set_ylabel("revenue (TL)")
    # start y-axis at 0 and add a bit of space above our highest week
    ax.set_ylim(0, weekly["revenue"].max() * 1.15)
    ax.grid(alpha=0.3)
    ax.legend(loc="upper right")
    # slightly rotate date labels so they don't bump into each other
    fig.autofmt_xdate()
    # make sure static/charts/ exists, save the PNG, then close the figure
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    # we close the figure and return it, so our Colab notebook shows it only once
    return fig    