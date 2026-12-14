-- Tables

CREATE TABLE IF NOT EXISTS categories (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS products (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL,
    category_id INTEGER NOT NULL REFERENCES categories(id),
    unit_cost   REAL NOT NULL,             -- purchase price from the supplier
    unit_price  REAL NOT NULL,             -- selling price
    stock_qty   INTEGER NOT NULL DEFAULT 0,
    min_stock   INTEGER NOT NULL DEFAULT 5
);

CREATE TABLE IF NOT EXISTS sales (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL REFERENCES products(id),
    quantity   INTEGER NOT NULL CHECK (quantity > 0),
    unit_price REAL NOT NULL,
    sale_date  TEXT NOT NULL              -- 'YYYY-MM-DD'
);

CREATE TABLE IF NOT EXISTS forecasts (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id    INTEGER NOT NULL REFERENCES products(id),
    forecast_date TEXT NOT NULL,
    predicted_qty REAL NOT NULL,
    method        TEXT NOT NULL,          -- 'moving_average' or 'linear_regression'
    created_at    TEXT NOT NULL DEFAULT (datetime('now'))
);