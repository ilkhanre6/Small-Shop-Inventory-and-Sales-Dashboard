# our supplier and order pages (Meryem)
import time

import pandas as pd
from flask import Blueprint, flash, redirect, render_template, request

from src.orders import (STATUSES, chart_order_status, create_suggested_orders, list_orders,
                        list_suppliers, orders_by_supplier, suggest_orders, update_order_status)

order_pages = Blueprint("order_pages", __name__)


@order_pages.route("/suppliers")
def suppliers():
    return render_template("suppliers.html",
                           suppliers=list_suppliers().to_dict("records"),
                           summary=orders_by_supplier().to_dict("records"))


@order_pages.route("/orders")
def orders():
    chart_order_status()
    # orders that haven't arrived yet don't have a received_date, so we show an empty cell instead of nan
    orders = list_orders().fillna("")
    return render_template("orders.html",
                           orders=orders.to_dict("records"),
                           suggestions=suggest_orders().to_dict("records"),
                           statuses=STATUSES,
                           stamp=int(time.time()))


@order_pages.route("/orders/<int:order_id>/status", methods=["POST"])
def change_status(order_id):
    status = request.form["status"]
    update_order_status(order_id, status)
    flash(f"Order {order_id} is now {status}.")
    return redirect("/orders")


@order_pages.route("/orders/suggested", methods=["POST"])
def create_suggested():
    today = pd.Timestamp.today().strftime("%Y-%m-%d")
    count = create_suggested_orders(today)
    flash(f"{count} new orders were created from the suggestions.")
    return redirect("/orders")