# shared setup for our tests: every test gets its own small copy of the shop database,
# so our tests never change data/shop.db
import matplotlib
matplotlib.use("Agg")

import pytest

from src import db
from src.orders import seed_suppliers_and_orders
from src.sales import seed_sales
from src.stock import seed_categories_and_products


@pytest.fixture
def shop_db(tmp_path, monkeypatch):
    # point our code to a new database file in a temporary folder
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    db.init_db()
    # the same sample data as python seed.py
    seed_categories_and_products()
    seed_sales()
    seed_suppliers_and_orders()


@pytest.fixture
def client(shop_db):
    # a pretend browser that can open our Flask pages without starting the server
    from app import app
    app.config["TESTING"] = True
    return app.test_client()