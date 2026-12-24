# Mihrimah's module: handles categories, products, stock updates, and initial sample data
import os
import matplotlib.pyplot as plt
import numpy as np
from src.db import run_command, run_query

# Sample product list used to populate the database when running seed.py
# Each tuple follows this order: (category_name, product_name, unit_cost, unit_price, stock_qty, min_stock)
# Some items intentionally start below their min_stock so we can test the low-stock warning feature
PRODUCTS = [
    ("Notebooks & Paper", "A4 Copy Paper (500 sheets)", 95.0, 140.0, 40, 10),
    ("Notebooks & Paper", "Lined Notebook A5", 18.0, 35.0, 85, 10),
    ("Notebooks & Paper", "Spiral Notebook A4", 30.0, 55.0, 60, 10),
    ("Notebooks & Paper", "Sticky Notes", 12.0, 25.0, 7, 10),        # low stock on purpose
    ("Notebooks & Paper", "Graph Paper Pad", 20.0, 38.0, 35, 10),
    ("Pens & Pencils", "Ballpoint Pen Blue", 4.0, 10.0, 110, 10),
    ("Pens & Pencils", "Gel Pen Black", 8.0, 18.0, 8, 10),           # low stock on purpose
    ("Pens & Pencils", "Pencil HB", 2.5, 6.0, 95, 10),
    ("Pens & Pencils", "Highlighter Set", 25.0, 48.0, 30, 10),
    ("Pens & Pencils", "Eraser", 3.0, 8.0, 3, 10),                   # low stock on purpose
    ("Pens & Pencils", "Pencil Sharpener", 5.0, 12.0, 50, 10),
    ("Art Supplies", "Colored Pencils Set (24)", 45.0, 85.0, 25, 10),
    ("Art Supplies", "Watercolor Set", 60.0, 110.0, 6, 10),          # low stock on purpose
    ("Art Supplies", "Sketchbook A4", 40.0, 75.0, 22, 10),
    ("Art Supplies", "Paint Brush Set", 35.0, 65.0, 20, 10),
    ("Art Supplies", "Modeling Clay", 20.0, 40.0, 45, 10),
    ("Office Supplies", "Stapler", 45.0, 85.0, 21, 10),
    ("Office Supplies", "Staples Box", 8.0, 18.0, 70, 10),
    ("Office Supplies", "Scissors", 20.0, 40.0, 33, 10),
    ("Office Supplies", "Glue Stick", 6.0, 14.0, 1, 10),             # low stock on purpose
    ("Office Supplies", "Plastic Folder", 5.0, 12.0, 90, 10),
    ("Office Supplies", "Calculator", 90.0, 160.0, 24, 10),
    ("Bags & Accessories", "Backpack", 350.0, 600.0, 15, 5),
    ("Bags & Accessories", "Pencil Case", 40.0, 80.0, 4, 5),         # low stock on purpose
    ("Bags & Accessories", "Lunch Box", 60.0, 110.0, 18, 5),
    ("Bags & Accessories", "Water Bottle", 50.0, 95.0, 26, 5),
]


def add_category(name):
    # Insert a new category into the categories table and return its newly generated ID
    # Note: (name,) has a trailing comma because Python needs it to recognize a 1-item tuple
    return run_command("INSERT INTO categories (name) VALUES (?)", (name,))


def list_categories():
    # Fetch all categories sorted by ID and return them as a pandas DataFrame
    return run_query("SELECT id, name FROM categories ORDER BY id")


def add_product(name, category_id, unit_cost, unit_price, stock_qty, min_stock):
    # Insert a new product linked to an existing category_id, then return the new product's ID
    q = """
    INSERT INTO products (name, category_id, unit_cost, unit_price, stock_qty, min_stock)
    VALUES (?, ?, ?, ?, ?, ?)
    """
    return run_command(q, (name, category_id, unit_cost, unit_price, stock_qty, min_stock))


def list_products():
    # Fetch all products along with their category names as a pandas DataFrame
    # We JOIN products (p) with categories (c) so we can display the readable category name instead of just category_id
    q = """
    SELECT p.id, p.name, c.name AS category, p.category_id,
           p.unit_cost, p.unit_price, p.stock_qty, p.min_stock
    FROM products p
    JOIN categories c ON c.id = p.category_id
    ORDER BY p.id
    """
    return run_query(q)


def update_stock(product_id, change):
    # Adjust a product's stock level by adding 'change' to the current stock_qty
    # Pass a negative number when items are sold (e.g., -3) and a positive number when restocking (e.g., +20)
    q = "UPDATE products SET stock_qty = stock_qty + ? WHERE id = ?"
    run_command(q, (change, product_id))


def low_stock_products():
       # Load all products into a DataFrame and keep only the ones where stock dropped below min_stock
    products = list_products()
    low = products[products["stock_qty"] < products["min_stock"]]

    # Return only the essential columns needed to see which items need to be reordered
    return low[["id", "name", "category_id", "stock_qty", "min_stock"]]


def seed_categories_and_products():
    # Step 1: Loop through PRODUCTS and insert each unique category name only once
    # We store {category_name: category_id} in a dictionary so we can link products to the right ID below
    category_ids = {}
    for row in PRODUCTS:
        category = row[0]
        if category not in category_ids:
            category_ids[category] = add_category(category)

    # Step 2: Unpack each product tuple and insert it into the products table using its saved category ID
    for category, name, unit_cost, unit_price, stock_qty, min_stock in PRODUCTS:
        add_product(name, category_ids[category], unit_cost, unit_price, stock_qty, min_stock)


def stock_status():
    # Get all products as a DataFrame and calculate their total stock value and status label
    products = list_products()

    # Calculate how much money is currently sitting on the shelf for each product
    products["stock_value"] = products["stock_qty"] * products["unit_cost"]

    # Assign a status word to each product using nested np.where (works like an if-elif-else for the whole column):
    # "out" if stock is 0, "low" if stock is below min_stock, otherwise "ok"
    products["status"] = np.where(products["stock_qty"] == 0, "out",
                         np.where(products["stock_qty"] < products["min_stock"], "low", "ok"))

    # Return only the columns we need for the stock report
    return products[["id", "name", "category", "stock_qty", "min_stock", "stock_value", "status"]]


def low_stock_messages():
    # Build a list of short warning messages (one per low-stock item) to show in the dashboard alert box
    low = low_stock_products()
    messages = []

    # Loop through each row of the low-stock DataFrame (i = row index, p = row data)
    for i, p in low.iterrows():
        messages.append(f"{p['name']}: {p['stock_qty']} left (minimum {p['min_stock']})")

    return messages


def top_sellers(n=10):
    # Find the top 'n' best-selling products (default is 10) based on total units sold, along with their revenue
    # Join sales (s) with products (p) to get the product name and calculate revenue per sale row
    q = """
    SELECT p.name, s.quantity, s.quantity * s.unit_price AS revenue
    FROM sales s
    JOIN products p ON p.id = s.product_id
    """
    sales = run_query(q)

    # Group all sales by product name and add up total quantity sold and total revenue for each product
    totals = sales.groupby("name")[["quantity", "revenue"]].sum()

    # Sort from highest quantity sold to lowest, and keep only the top 'n' rows
    totals = totals.sort_values("quantity", ascending=False).head(n)

    # Turn "name" back from an index into a normal column so the DataFrame is clean and easy to use
    return totals.reset_index()

def chart_stock_levels(path="static/charts/stock_levels.png"):
    # Create a horizontal bar chart showing each product's current stock vs. its minimum stock level
    # Sort by stock_qty ascending so the lowest-stock items appear at the bottom (or top depending on view) cleanly
    status = stock_status().sort_values("stock_qty")

     # Color each bar: indigo (#4F46E5) if stock is "ok", orange (#F59E0B) if it is "low" or "out"
    colors = np.where(status["status"] == "ok", "#4F46E5", "#F59E0B")

    # Set up the figure size (width=8, height=7 inches) so all product names have room to breathe
    fig, ax = plt.subplots(figsize=(8, 7))

    # Draw horizontal bars for current stock quantities
    ax.barh(status["name"], status["stock_qty"], color=colors)

    # Overlay black diamond markers ("D") to show where each product's minimum stock threshold is
    ax.scatter(status["min_stock"], status["name"], marker="D", s=30,
             color="#0F172A"  , edgecolors="white", label="minimum stock")

    # Add chart title, axis labels, start x-axis at 0, and show the legend for the diamond markers
    ax.set_title("Stock level of every product (orange = below minimum)")
    ax.set_xlabel("units in stock")
    ax.set_ylabel("product")
    ax.set_xlim(0, None)
    ax.legend(loc="lower right")

    # Make sure the output folder (static/charts) exists before saving the PNG
    os.makedirs(os.path.dirname(path), exist_ok=True)

    # Save the chart with crisp resolution (dpi=150) and trim extra whitespace (bbox_inches="tight")
    fig.savefig(path, dpi=150, bbox_inches="tight")

    # Close the figure to free up memory (important when generating multiple charts)
    plt.close(fig)
    return fig


def chart_top_sellers(path="static/charts/top_sellers.png"):
    # Create a horizontal bar chart of the top 10 best-selling products
    # Sort ascending so that barh() places the #1 best seller at the very top of the chart
    top = top_sellers(10).sort_values("quantity")

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.barh(top["name"], top["quantity"], color="#4F46E5")

    # Write the exact unit count right next to the end of each bar so the reader doesn't have to guess
    for i, qty in enumerate(top["quantity"]):
        ax.text(qty + 2, i, str(qty), va="center")

    ax.set_title("Top 10 products by units sold (Aug 15 - Dec 12, 2026)")
    ax.set_xlabel("units sold")
    ax.set_ylabel("product")

    # Add 12% extra space on the right side of the x-axis so the number labels don't get cut off
    ax.set_xlim(0, top["quantity"].max() * 1.12)

    # Create the folder if it's missing, save the chart as a PNG, and close the figure to save memory
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return fig 

def update_product(product_id, unit_price, min_stock):
    # Update the selling price and minimum stock threshold for a specific product by its ID
    q = "UPDATE products SET unit_price = ?, min_stock = ? WHERE id = ?"
    run_command(q, (unit_price, min_stock, product_id))


def delete_product(product_id):
    # Check if this product is already linked to any past sales or supplier orders
    # We don't delete products that are in use, so we don't break historical records or foreign keys
    q = """
    SELECT (SELECT COUNT(*) FROM sales WHERE product_id = ?)
         + (SELECT COUNT(*) FROM orders WHERE product_id = ?) AS used
    """
    # Grab the total count from the first row of the DataFrame; if it's more than 0, cancel the deletion
    if run_query(q, (product_id, product_id)).loc[0, "used"] > 0:
        return False

    # Remove any forecast rows for this product first (to avoid foreign key constraint errors)
    run_command("DELETE FROM forecasts WHERE product_id = ?", (product_id,))

    # Now it's safe to delete the product itself from the products table
    run_command("DELETE FROM products WHERE id = ?", (product_id,))
    return True