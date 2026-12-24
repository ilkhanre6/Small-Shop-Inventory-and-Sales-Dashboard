# Meryem - tests for suppliers and orders
import pytest

from src.orders import (create_suggested_orders, list_orders, list_suppliers,
                        revenue_by_category, suggest_orders, update_order_status)
from src.stock import list_products


def test_seed_adds_suppliers_and_orders(shop_db):
    assert len(list_suppliers()) == 5
    assert len(list_orders()) == 10


def test_received_order_adds_stock_once(shop_db):
    # order 7 is 15 Watercolor Sets (id 13), and there are 6 in stock
    update_order_status(7, "received")
    update_order_status(7, "received")
    products = list_products().set_index("id")
    assert products.loc[13, "stock_qty"] == 21


def test_unknown_status_is_refused(shop_db):
    with pytest.raises(ValueError):
        update_order_status(7, "lost")


def test_suggest_orders(shop_db):
    need = suggest_orders()
    assert sorted(need["name"]) == ["Gel Pen Black", "Pencil Case", "Sticky Notes"]
    assert need["suggested_qty"].sum() == 89


def test_create_suggested_orders(shop_db):
    assert create_suggested_orders("2026-12-19") == 3
    assert len(list_orders()) == 13
    assert len(suggest_orders()) == 0


def test_order_pages_open(client):
    assert client.get("/suppliers").status_code == 200
    assert client.get("/orders").status_code == 200


def test_revenue_by_category(shop_db):
    # office supplies earns the most, and the shares of all categories add up to 100
    summary = revenue_by_category()
    assert summary.loc[0, "category"] == "Office Supplies"
    assert summary["revenue"].sum() == 72164
    assert round(summary["share"].sum()) == 100