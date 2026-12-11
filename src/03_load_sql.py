import sqlite3
from pathlib import Path
import pandas as pd


def load_and_run_sql() -> None:
    project_root = Path(__file__).resolve().parents[1]
    clean_dir = project_root / "data" / "clean"
    sql_dir = project_root / "sql"
    db_path = project_root / "data" / "market_basket.db"
    results_dir = project_root / "reports" / "sql_results"
    results_dir.mkdir(parents=True, exist_ok=True)

    # Remove old DB if re-running from scratch
    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(db_path)

    # 1. Execute schema.sql
    schema_sql = (sql_dir / "schema.sql").read_text(encoding="utf-8")
    conn.executescript(schema_sql)

    # 2. Load cleaned dimensions
    customers = pd.read_csv(clean_dir / "customers.csv")
    # Ensure 'GUEST' exists in dim_customers if assigned during cleaning
    if "GUEST" not in set(customers["customer_id"]):
        guest_row = pd.DataFrame([{
            "customer_id": "GUEST",
            "age": 30,
            "city": "Unknown",
            "loyalty_tier": "Regular",
        }])
        customers = pd.concat([customers, guest_row], ignore_index=True)
    customers.to_sql("dim_customers", conn, if_exists="append", index=False)

    products = pd.read_csv(clean_dir / "products.csv")
    products.to_sql("dim_products", conn, if_exists="append", index=False)

    transactions = pd.read_csv(clean_dir / "transactions.csv")

    # Build dim_date from unique transaction dates
    unique_dates = pd.to_datetime(transactions["transaction_date"].unique())
    dim_date = pd.DataFrame({
        "date_key": unique_dates.strftime("%Y-%m-%d"),
        "year": unique_dates.year,
        "quarter": unique_dates.quarter,
        "month": unique_dates.month,
        "month_name": unique_dates.strftime("%B"),
        "day_of_week": unique_dates.strftime("%A"),
        "is_weekend": (unique_dates.dayofweek >= 5).astype(int),
    })
    dim_date.to_sql("dim_date", conn, if_exists="append", index=False)

    # Explode pipe-delimited baskets into fact_basket_items
    price_map = dict(zip(products["product_id"], products["unit_price_inr"]))
    fact_rows = []
    for _, row in transactions.iterrows():
        pids = str(row["product_ids"]).split("|")
        qtys = [int(q) for q in str(row["quantities"]).split("|")]
        for pid, qty in zip(pids, qtys):
            fact_rows.append({
                "transaction_id": row["transaction_id"],
                "customer_id": row["customer_id"],
                "product_id": pid,
                "transaction_date": row["transaction_date"],
                "payment_method": row["payment_method"],
                "quantity": qty,
                "line_total_inr": round(price_map[pid] * qty, 2),
            })

    fact_df = pd.DataFrame(fact_rows)
    fact_df.to_sql("fact_basket_items", conn, if_exists="append", index=False)

    # 3. Execute every query in sql/queries.sql and save as CSV
    raw_queries = (sql_dir / "queries.sql").read_text(encoding="utf-8")
    queries = [q.strip() for q in raw_queries.split(";") if q.strip()]

    for idx, query in enumerate(queries, start=1):
        df_res = pd.read_sql_query(query, conn)
        out_csv = results_dir / f"query_{idx:02d}_result.csv"
        df_res.to_csv(out_csv, index=False)
        print(f"Saved {out_csv.name} ({len(df_res)} rows)")

    conn.close()
    print("Database & SQL query exports complete:", db_path)

if __name__ == "__main__":
    load_and_run_sql()