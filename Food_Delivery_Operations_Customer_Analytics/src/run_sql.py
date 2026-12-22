"""Runs sql/schema.sql + sql/analytics_queries.sql against an in-memory SQLite copy
of the CSVs, so the SQL layer can be checked without a PostgreSQL server.

Run from the project folder:  python src/run_sql.py
The same .sql files run unchanged on PostgreSQL (see sql/load_postgres.sql).
"""
import sqlite3

import pandas as pd

from common import DATA, ROOT


def split_statements(sql: str):
    statements, buf = [], []
    for line in sql.splitlines():
        if line.strip().startswith("--") and not buf:
            continue
        buf.append(line)
        if line.rstrip().endswith(";"):
            statements.append("\n".join(buf).strip())
            buf = []
    return statements


def main():
    con = sqlite3.connect(":memory:")
    con.executescript((ROOT / "sql/schema.sql").read_text(encoding="utf-8"))
    for table in ["customers", "restaurants", "orders"]:
        pd.read_csv(DATA / f"{table}.csv").to_sql(table, con, if_exists="append", index=False)

    queries = split_statements((ROOT / "sql/analytics_queries.sql").read_text(encoding="utf-8"))
    raw = (ROOT / "sql/analytics_queries.sql").read_text(encoding="utf-8").split("\n\n")
    titles = [block.strip().splitlines()[0].lstrip("- ").strip() for block in raw if block.strip()]
    for title, query in zip(titles, queries):
        print(f"\n=== {title}")
        print(pd.read_sql_query(query, con).head(10).to_string(index=False))
    print(f"\nRan {len(queries)} queries successfully.")


if __name__ == "__main__":
    main()
