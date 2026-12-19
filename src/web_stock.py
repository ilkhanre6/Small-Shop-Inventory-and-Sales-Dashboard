# Mihrimah's module: Flask routes (web pages and actions) for managing products, stock, and Excel exports
import os
import time

from flask import Blueprint, flash, redirect, render_template, request, send_file

from src.export import export_to_excel
from src.stock import (add_product, chart_stock_levels, delete_product, list_categories,
                       list_products, low_stock_messages, stock_status, update_product)

# Create a Flask Blueprint so we can organize all stock/product routes in their own file
# and register them cleanly in app.py
stock_pages = Blueprint("stock_pages", __name__)


@stock_pages.route("/products")
def products():
    # Show the main products management page
    # Convert the pandas DataFrames to lists of dictionaries so Jinja2 templates can loop over them easily
    return render_template("products.html",
                           products=list_products().to_dict("records"),
                           categories=list_categories().to_dict("records"))


@stock_pages.route("/products/add", methods=["POST"])
def add():
    # Handle the "Add Product" form submission
    # Form values always arrive as strings, so we convert numbers to int or float before saving to SQLite
    form = request.form
    add_product(form["name"], int(form["category_id"]), float(form["unit_cost"]),
                float(form["unit_price"]), int(form["stock_qty"]), int(form["min_stock"]))

    # Show a confirmation banner on the next page and redirect back to /products
    flash(f"{form['name']} was added.")
    return redirect("/products")


@stock_pages.route("/products/<int:product_id>/edit", methods=["POST"])
def edit(product_id):
    # Update an existing product's selling price and minimum stock threshold using its ID from the URL
    update_product(product_id, float(request.form["unit_price"]), int(request.form["min_stock"]))
    flash("Product updated.")
    return redirect("/products")


@stock_pages.route("/products/<int:product_id>/delete", methods=["POST"])
def delete(product_id):
    # Try to delete the product; delete_product() returns False if it's already used in sales or orders
    if delete_product(product_id):
        flash("Product deleted.")
    else:
        flash("This product has sales or orders, so it cannot be deleted.")
    return redirect("/products")


@stock_pages.route("/stock")
def stock():
    # Regenerate the stock level bar chart so the page always shows the latest numbers
    chart_stock_levels()

    # Pass the stock status table, low-stock warning messages, and a cache-busting timestamp to stock.html
    return render_template("stock.html",
                           products=stock_status().to_dict("records"),
                           alerts=low_stock_messages(),
                           stamp=int(time.time()))


@stock_pages.route("/stock/excel")
def excel():
    # Generate a fresh Excel report from the current database and send it to the user as a file download
    # os.path.abspath() ensures Flask finds the exact file path regardless of the working directory
    path = export_to_excel()
    return send_file(os.path.abspath(path), as_attachment=True)