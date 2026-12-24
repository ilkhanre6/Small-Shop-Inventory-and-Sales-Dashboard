# Mihrimah's tests: automated pytest checks for products, stock logic, and the /stock web page
import pandas as pd

from src.export import export_to_excel

from src.stock import (add_product, delete_product, list_categories, list_products,
                       stock_status, update_stock)


def test_seed_adds_products_and_categories(shop_db):
    # Make sure our test database (shop_db fixture) starts with all 26 sample products and 5 categories
    assert len(list_products()) == 26
    assert len(list_categories()) == 5


def test_stock_status_finds_six_low_products(shop_db):
    # Check that stock_status() correctly flags the 6 intentionally low-stock items and finds 0 out-of-stock items
    status = stock_status()
    assert (status["status"] == "low").sum() == 6
    assert (status["status"] == "out").sum() == 0


def test_update_stock_changes_quantity(shop_db):
    # Product 1 (A4 Copy Paper) starts with 40 units; simulate selling 5 units and verify 35 are left
    update_stock(1, -5)

    # Index the DataFrame by product "id" so we can easily look up product 1 with .loc[1, ...]
    products = list_products().set_index("id")
    assert products.loc[1, "stock_qty"] == 35


def test_product_with_sales_is_not_deleted(shop_db):
    # Product 1 already has sales history, so delete_product() should refuse (return False) and keep all 26 products
    assert delete_product(1) is False
    assert len(list_products()) == 26


def test_new_product_can_be_deleted(shop_db):
    # Add a brand new product that has no sales or orders yet (total count should jump to 27)
    new_id = add_product("Test Ruler", 4, 5.0, 12.0, 30, 10)
    assert len(list_products()) == 27

    # Since it's unused, deleting it should succeed (return True) and bring the count back to 26
    assert delete_product(new_id) is True
    assert len(list_products()) == 26


def test_stock_page_opens(client):
    # Use Flask's test client to visit /stock without starting a real server
    response = client.get("/stock")

    # 200 means the page loaded successfully without errors
    assert response.status_code == 200

    # Check that the "Low stock" alert text shows up in the returned HTML (response.data is in bytes, so we use b"...")
    assert b"Low stock" in response.data


    # Write the report into pytest's temporary folder (tmp_path) so the real exports/ folder is not touched

def test_export_creates_excel_with_four_sheets(shop_db, tmp_path):
    # write the report into the temporary test folder, not exports/
    path = export_to_excel(str(tmp_path / "report.xlsx"))
    with pd.ExcelFile(path) as book:
        assert book.sheet_names == ["Stock", "Low stock", "Monthly sales", "Orders"]
        assert len(pd.read_excel(book, sheet_name="Low stock")) == 6