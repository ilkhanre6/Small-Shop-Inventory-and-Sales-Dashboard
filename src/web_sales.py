# Selinay - our sales and forecast Flask pages
import time
import pandas as pd
from flask import Blueprint, flash, redirect, render_template, request
from src.sales import add_sale, chart_forecast, forecast, forecast_errors, list_sales
from src.stock import list_products

# we group all our sales and forecast routes under a Blueprint so app.py stays clean
sales_pages = Blueprint("sales_pages", __name__)


@sales_pages.route("/sales")
def sales():
    # convert DataFrames to lists of dicts so our Jinja template can loop over them
    # show the latest 50 sales and prefill today's date in the form
    return render_template("sales.html",
                           products=list_products().to_dict("records"),
                           sales=list_sales().head(50).to_dict("records"),
                           today=pd.Timestamp.today().strftime("%Y-%m-%d"))


@sales_pages.route("/sales/add", methods=["POST"])
def add():
    product_id = int(request.form["product_id"])
    quantity = int(request.form["quantity"])
    # look up the chosen product row by id so we can check stock and grab its price
    product = list_products().set_index("id").loc[product_id]
    # we don't allow selling more units than we currently have on the shelf
    if quantity > product["stock_qty"]:
        flash(f"Only {product['stock_qty']} x {product['name']} left, so the sale was not saved.")
    else:
        add_sale(product_id, quantity, float(product["unit_price"]),
                 request.form["sale_date"])
        flash(f"Sold {quantity} x {product['name']}.")
    # redirect back to /sales so refreshing the page doesn't submit the form twice
    return redirect("/sales")


@sales_pages.route("/forecast")
def forecast_page():
    # read product_id from the query string (e.g. /forecast?product_id=8); default to 8 (Pencil HB)
    product_id = int(request.args.get("product_id", 8))
    chart_forecast(product_id)
    # stamp adds a timestamp query param to the chart URL so the browser loads the fresh PNG
    return render_template("forecast.html",
                           products=list_products().to_dict("records"),
                           product_id=product_id,
                           days=forecast(product_id).to_dict("records"),
                           errors=forecast_errors(product_id),
                           stamp=int(time.time()))