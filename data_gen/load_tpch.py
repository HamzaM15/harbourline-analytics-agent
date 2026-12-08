# load_tpch.py
# Builds the "ERP system" source data for Harbourline Supply Co.
# Generates TPC-H data, shifts dates forward 28 years,
# and stores the tables in the raw_erp schema.

import duckdb
from pathlib import Path

# Settings. Capital letters signal "these are fixed values, not changed while running."
DB_PATH = Path("warehouse/harbourline.duckdb")
SCALE_FACTOR = 0.1          # 0.1 = small dataset (~600k line items). Fast while learning.
YEARS_TO_SHIFT = 28         # 28-year calendar cycle keeps weekdays and leap days aligned.

# The 8 TPC-H tables, smallest to largest.
TABLES = ["region", "nation", "customer", "supplier",
          "part", "partsupp", "orders", "lineitem"]

# Which tables have date columns that need shifting.
DATE_COLUMNS = {
    "orders": ["o_orderdate"],
    "lineitem": ["l_shipdate", "l_commitdate", "l_receiptdate"],
}

# Open the database file (DuckDB creates it if it doesn't exist).
con = duckdb.connect(str(DB_PATH))

# Load DuckDB's built-in TPC-H generator.
con.sql("INSTALL tpch; LOAD tpch;")

# Start clean so the script gives the same result every time it runs.
con.sql("DROP SCHEMA IF EXISTS raw_erp CASCADE;")
con.sql("CREATE SCHEMA raw_erp;")
for table in TABLES:
    con.sql(f"DROP TABLE IF EXISTS main.{table};")

# Generate the data. dbgen puts the 8 tables in the default 'main' schema.
con.sql(f"CALL dbgen(sf = {SCALE_FACTOR});")

# Copy each table into raw_erp, shifting dates where needed,
# then delete the original from main.
for table in TABLES:
    date_cols = DATE_COLUMNS.get(table, [])

    if date_cols:
        shifts = ", ".join(
            f"CAST({col} + INTERVAL {YEARS_TO_SHIFT} YEAR AS DATE) AS {col}"
            for col in date_cols
        )
        select_sql = f"SELECT * REPLACE ({shifts}) FROM main.{table}"
    else:
        select_sql = f"SELECT * FROM main.{table}"

    con.sql(f"CREATE TABLE raw_erp.{table} AS {select_sql};")
    con.sql(f"DROP TABLE main.{table};")

    row_count = con.sql(f"SELECT COUNT(*) FROM raw_erp.{table}").fetchall()[0][0]
    print(f"raw_erp.{table}: {row_count:,} rows")

con.close()
print("Done.")