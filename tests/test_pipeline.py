import sqlite3
from pathlib import Path
import numpy as np
import pandas as pd


def run_pipeline_tests() -> None:
    project_root = Path(__file__).resolve().parents[1]
    clean_dir = project_root / "data" / "clean"
    db_path = project_root / "data" / "market_basket.db"
    reports_dir = project_root / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    customers = pd.read_csv(clean_dir / "customers.csv")
    products = pd.read_csv(clean_dir / "products.csv")
    transactions = pd.read_csv(clean_dir / "transactions.csv")

    results = []

    def record_test(test_name: str, passed: bool, details: str) -> None:
        status = "PASS" if passed else "FAIL"
        print(f"[{status}] {test_name} -> {details}")
        results.append({"test_case": test_name, "status": status, "details": details})

    # Test 1: No duplicate primary keys
    dup_cust = customers["customer_id"].duplicated().sum()
    dup_prod = products["product_id"].duplicated().sum()
    dup_tx = transactions["transaction_id"].duplicated().sum()
    record_test(
        "No duplicate primary keys",
        (dup_cust == 0) and (dup_prod == 0) and (dup_tx == 0),
        f"Duplicates found: customers={dup_cust}, products={dup_prod}, transactions={dup_tx}",
    )

    # Test 2: No missing required fields
    nulls = (
        customers.isna().sum().sum()
        + products.isna().sum().sum()
        + transactions.isna().sum().sum()
    )
    record_test(
        "No missing required fields",
        nulls == 0,
        f"Total NaN cells across all 3 cleaned tables = {nulls}",
    )

    # Test 3: Valid value ranges (age 18-100, price > 0, total_amount > 0)
    valid_age = customers["age"].between(18, 100).all()
    valid_price = (products["unit_price_inr"] > 0).all()
    valid_total = (transactions["total_amount_inr"] > 0).all()
    record_test(
        "Valid value ranges (age, price, total)",
        bool(valid_age and valid_price and valid_total),
        f"age_ok={valid_age}, price_ok={valid_price}, total_ok={valid_total}",
    )

    # Test 4: Python total revenue equals SQLite database total revenue
    py_total = round(float(transactions["total_amount_inr"].sum()), 2)
    conn = sqlite3.connect(db_path)
    sql_total = round(float(pd.read_sql_query("SELECT SUM(line_total_inr) AS s FROM fact_basket_items", conn)["s"].iloc[0]), 2)
    record_test(
        "Python total revenue equals SQL total revenue",
        np.isclose(py_total, sql_total, atol=0.01),
        f"Python={py_total}, SQL={sql_total}",
    )

    # Test 5: Referential integrity (every fact row matches a dimension row)
    orphan_cust = pd.read_sql_query(
        "SELECT COUNT(*) AS c FROM fact_basket_items f LEFT JOIN dim_customers c ON f.customer_id = c.customer_id WHERE c.customer_id IS NULL",
        conn,
    )["c"].iloc[0]
    orphan_prod = pd.read_sql_query(
        "SELECT COUNT(*) AS c FROM fact_basket_items f LEFT JOIN dim_products p ON f.product_id = p.product_id WHERE p.product_id IS NULL",
        conn,
    )["c"].iloc[0]
    conn.close()

    record_test(
        "Referential integrity (fact matches dimensions)",
        (orphan_cust == 0) and (orphan_prod == 0),
        f"Orphan customers={orphan_cust}, orphan products={orphan_prod}",
    )

    out_path = reports_dir / "test_results.csv"
    pd.DataFrame(results).to_csv(out_path, index=False)
    print(f"\nSaved test report to: {out_path}")


if __name__ == "__main__":
    run_pipeline_tests()