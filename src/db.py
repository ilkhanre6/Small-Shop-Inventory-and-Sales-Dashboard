import os
import sqlite3

import pandas as pd

# File paths for our SQLite database and the SQL file that creates our tables
DB_PATH = "data/shop.db"
SCHEMA_PATH = "schema.sql"


def get_connection():
    # Create the "data" folder if it doesn't exist yet so we don't get an error
    os.makedirs("data", exist_ok=True)

    # Connect to the database (SQLite automatically creates the .db file if it's missing)
    con = sqlite3.connect(DB_PATH)

    # SQLite ignores foreign key rules by default, so we have to turn them on every time
    con.execute("PRAGMA foreign_keys = ON")
    return con


def init_db():
    # Read schema.sql and run all the CREATE TABLE statements inside it
    con = get_connection()
    with open(SCHEMA_PATH, encoding="utf-8") as f:
        # We use executescript() here because schema.sql has multiple SQL commands
        con.executescript(f.read())
    con.close()


def run_query(q, params=()):
    # Use this for SELECT queries; it returns the result directly as a pandas DataFrame
    # Passing params separately (using ? placeholders) keeps queries safe from SQL injection
    con = get_connection()
    df = pd.read_sql_query(q, con, params=params)
    con.close()
    return df


def run_command(q, params=()):
    # Use this for INSERT, UPDATE, or DELETE queries that change the database
    con = get_connection()
    cur = con.execute(q, params)

    # Save our changes to the file (without commit, nothing gets saved)
    con.commit()

    # Get the auto-generated ID of the row we just added (handy after an INSERT)
    new_id = cur.lastrowid
    con.close()
    return new_id