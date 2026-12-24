# Selinay - pytest tests for our sales and forecast code
from src.db import run_query
from src.sales import add_sale, daily_sales, forecast, forecast_errors, list_sales, sales_totals
from src.stock import list_products


def test_seed_adds_sales(shop_db):
    # with our fixed random seed (307), we should get 869 sales rows every time
    assert len(list_sales()) == 869


def test_add_sale_lowers_stock(shop_db):
    # product 1 (A4 Copy Paper) starts at 40 in stock; selling 2 should leave 38
    # and bump our sales count from 869 to 870
    add_sale(1, 2, 140.0, "2026-12-19")
    products = list_products().set_index("id")
    assert products.loc[1, "stock_qty"] == 38
    assert len(list_sales()) == 870


def test_daily_sales_has_every_day(shop_db):
    # our sample covers 120 days, and days with no sales should be 0 instead of missing (NaN)
    daily = daily_sales(8)
    assert len(daily) == 120
    assert daily.isna().sum() == 0


def test_forecast_saves_both_methods(shop_db):
    # forecast(8) returns 14 future days and writes both methods to forecasts (14 x 2 = 28 rows)
    result = forecast(8)
    assert len(result) == 14
    saved = run_query("SELECT method FROM forecasts WHERE product_id = 8")
    assert len(saved) == 28
    # sort the names so list order doesn't break our check
    assert sorted(saved["method"].unique()) == ["linear_regression", "moving_average"]


def test_forecast_errors_for_pencil(shop_db):
    # check that our 14-day backtest MAE values for Pencil HB (id 8) match what we expect
    errors = forecast_errors(8)
    assert errors["moving_average"] == 0.59
    assert errors["linear_regression"] == 1.33


def test_sale_bigger_than_stock_is_not_saved(client):
    # Glue Stick (id 20) only has 1 in stock, so trying to sell 5 should be rejected
    # follow_redirects=True lets us read the flash message after going back to /sales
    response = client.post("/sales/add", data={"product_id": 20, "quantity": 5,
                                               "sale_date": "2026-12-19"},
                           follow_redirects=True)
    # confirm the warning message shows up and no extra row was saved to our sales table
    assert b"so the sale was not saved" in response.data
    assert len(list_sales()) == 869


def test_monthly_totals_add_up(shop_db):
    # five months of sample sales; the totals must match all sales together
    monthly = sales_totals("M")
    assert list(monthly["period"]) == ["2026-08", "2026-09", "2026-10", "2026-11", "2026-12"]
    assert monthly["quantity"].sum() == 2281
    assert monthly["revenue"].sum() == 72164