# SE307-16 Shop Dashboard (Main Flask application)
# Start the web server from the project folder using: python app.py
import time

import matplotlib
# Switch matplotlib to the "Agg" backend so it saves charts directly as PNG files
# without trying to open a GUI window (which would crash inside a Flask web server)
matplotlib.use("Agg")

from flask import Flask, render_template

from src.db import init_db, run_query
from src.orders import chart_order_status, chart_revenue_by_category
from src.sales import chart_sales_trend
from src.stock import chart_stock_levels, chart_top_sellers, low_stock_messages

# Create the Flask web application instance
app = Flask(__name__)

# Flask requires a secret key to securely sign session data (needed for flash() notification messages)
# Using a simple hardcoded key is fine for our local class project
app.secret_key = "se307-16-dev"

# --- Team routes  ---
# Mihrimah: product and stock management pages
from src.web_stock import stock_pages
app.register_blueprint(stock_pages)

# Selinay: sales history and forecasting pages
from src.web_sales import sales_pages  # brings in our /sales and /forecast routes
app.register_blueprint(sales_pages)  # plugs our blueprint into the main Flask app

# Meryem: supplier and purchase order pages
from src.web_orders import order_pages
app.register_blueprint(order_pages)


@app.route("/")
def dashboard():
    # Fetch the 4 summary KPI numbers shown on the top cards of the dashboard
    # We run one SQL query with 4 subqueries and grab the first (and only) row as a Python dictionary
    numbers = run_query("""
        SELECT (SELECT COUNT(*) FROM products) AS products,
               (SELECT COUNT(*) FROM products WHERE stock_qty < min_stock) AS low_stock,
               (SELECT ROUND(SUM(quantity * unit_price)) FROM sales) AS revenue,
               (SELECT COUNT(*) FROM orders WHERE status = 'pending' OR status = 'shipped') AS open_orders
    """).to_dict("records")[0]

    # Regenerate all 5 dashboard charts every time the page loads so they always reflect the latest database state
    for draw in [chart_stock_levels, chart_top_sellers, chart_sales_trend,
                 chart_revenue_by_category, chart_order_status]:
        draw()

    # Render dashboard.html with the summary numbers, low-stock warning messages, and a timestamp
    # Passing 'stamp' (current Unix time) lets HTML add ?v={{ stamp }} to image URLs so the browser doesn't show old cached charts
    return render_template("dashboard.html", numbers=numbers,
                           alerts=low_stock_messages(), stamp=int(time.time()))


if __name__ == "__main__":
    # Make sure the database and all tables exist before starting the server
    init_db()

    # Run the Flask app in debug mode (auto-reloads on code changes)
    # We use port 5001 instead of the default 5000 because macOS reserves port 5000 for AirPlay Receiver
    app.run(debug=True, port=5001)