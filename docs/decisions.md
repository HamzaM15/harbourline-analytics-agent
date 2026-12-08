# Design decisions

## 1. DuckDB as the warehouse (Dec 2026)

**Options considered:** DuckDB, Postgres, Snowflake
**Chose:** DuckDB
**Why:** Snowflake runs in the cloud and costs money after the trial. Postgres needs a server running the background and is designed for apps saving lots of small records (like user sign ins), not analytical queries. Duckdb is free, the whole database is a single file on my laptop and runs inside pythonm and it's build for analytical queries. 
**Trade-off:** DuckDB has no user roles or masking unlike snowflake, so anyone with the file sees everything. In phase 5, I'll enforce access rules in dbt and the MCP server instead of in the database. 

## 2. Shifted TPC-H dates forward 28 years (Dec 2026)

**Problem:** TPC-H runs from 1992 to 1998, so the agent wouldn't be able to answer questions like what was the revenue last quarter? 
**Options considered:** fixed 28 yr shift; a shift which is recalculated every run so data always ends today no shift. 
**Chose:** fixed 28 year shift
**Why:**Calendar repeats every 28 years, so weekdays and leap days stay aligned. A fixed shift means eveyr rebuild produces  data, which the eval suite depends on. 
**Trade-off:** orders now run from jan 1st 2020 to august 2nd 2026, and some receipt dates are december 27th, 2026, which fall after today so they look like orders that haven't been fulfilled yet. the data will also slowly age over time. 



