import sqlite3

from src import db


def test_init_db_creates_all_tables(tmp_path, monkeypatch):
    test_db = tmp_path / "test.db"
    monkeypatch.setattr(db, "DB_PATH", test_db)
    db.init_db()

    conn = sqlite3.connect(test_db)
    rows = conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall()
    conn.close()

    names = {row[0] for row in rows}
    assert {"categories", "products", "sales", "forecasts", "suppliers", "orders"} <= names

    
    