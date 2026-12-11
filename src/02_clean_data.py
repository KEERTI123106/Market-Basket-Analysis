from pathlib import Path
import numpy as np
import pandas as pd


def clean_market_basket_data() -> None:
    project_root = Path(__file__).resolve().parents[1]
    raw_dir = project_root / "data" / "raw"
    clean_dir = project_root / "data" / "clean"
    clean_dir.mkdir(parents=True, exist_ok=True)

    log_entries = []

    def log_fix(issue: str, rule_applied: str, rows_affected: int) -> None:
        log_entries.append({
            "issue": issue,
            "rule_applied": rule_applied,
            "rows_affected": int(rows_affected),
        })

    # =========================================================
    # 1. CLEAN CUSTOMERS
    # =========================================================
    customers = pd.read_csv(raw_dir / "customers.csv")

    # Rule 1: Remove exact duplicate customer records keeping the first occurrence.
    dup_cust = customers.duplicated().sum()
    customers = customers.drop_duplicates(keep="first").reset_index(drop=True)
    log_fix("Duplicate customer rows", "Drop exact duplicate rows (keep first)", dup_cust)

    # Rule 2: Impute missing city names with 'Unknown' so customer records are preserved.
    missing_city = customers["city"].isna().sum()
    customers["city"] = customers["city"].fillna("Unknown")
    log_fix("Missing customer city", "Impute NaN city with 'Unknown'", missing_city)

    # Rule 3: Replace out-of-range ages (< 18 or > 100) with the median valid customer age.
    invalid_age_mask = (customers["age"] < 18) | (customers["age"] > 100)
    median_age = int(customers.loc[~invalid_age_mask, "age"].median())
    customers.loc[invalid_age_mask, "age"] = median_age
    log_fix("Invalid customer age (<18 or >100)", f"Replace outliers with median age ({median_age})", invalid_age_mask.sum())

    # Rule 4: Trim whitespace and convert loyalty_tier to Title Case.
    cleaned_tier = customers["loyalty_tier"].astype(str).str.strip().str.title()
    inconsistent_tier = (customers["loyalty_tier"] != cleaned_tier).sum()
    customers["loyalty_tier"] = cleaned_tier
    log_fix("Inconsistent loyalty_tier casing/whitespace", "Strip whitespace and apply Title Case", inconsistent_tier)

    # =========================================================
    # 2. CLEAN PRODUCTS
    # =========================================================
    products = pd.read_csv(raw_dir / "products.csv")

    # Rule 5: Remove exact duplicate product records keeping the first occurrence.
    dup_prod = products.duplicated().sum()
    products = products.drop_duplicates(keep="first").reset_index(drop=True)
    log_fix("Duplicate product rows", "Drop exact duplicate rows (keep first)", dup_prod)

    # Rule 6: Standardize category whitespace/casing and impute missing categories with 'Uncategorized'.
    missing_cat = products["category"].isna().sum()
    products["category"] = products["category"].fillna("Uncategorized")
    log_fix("Missing product category", "Impute NaN category with 'Uncategorized'", missing_cat)

    cleaned_cat = products["category"].astype(str).str.strip().str.title()
    inconsistent_cat = (products["category"] != cleaned_cat).sum()
    products["category"] = cleaned_cat
    log_fix("Inconsistent product category casing", "Strip whitespace and apply Title Case", inconsistent_cat)

    # Rule 7: Replace non-positive unit prices (<= 0) with the median valid unit price.
    invalid_price_mask = products["unit_price_inr"] <= 0
    median_price = round(float(products.loc[~invalid_price_mask, "unit_price_inr"].median()), 2)
    products.loc[invalid_price_mask, "unit_price_inr"] = median_price
    log_fix("Invalid unit_price_inr (<= 0)", f"Replace with median valid price ({median_price})", invalid_price_mask.sum())

    # =========================================================
    # 3. CLEAN TRANSACTIONS
    # =========================================================
    transactions = pd.read_csv(raw_dir / "transactions.csv")

    # Rule 8: Remove exact duplicate transaction records keeping the first occurrence.
    dup_tx = transactions.duplicated().sum()
    transactions = transactions.drop_duplicates(keep="first").reset_index(drop=True)
    log_fix("Duplicate transaction rows", "Drop exact duplicate rows (keep first)", dup_tx)

    # Rule 9: Flag missing or orphan customer_id foreign keys as 'GUEST' to retain valid baskets.
    valid_cust_ids = set(customers["customer_id"])
    invalid_fk_mask = transactions["customer_id"].isna() | (~transactions["customer_id"].isin(valid_cust_ids))
    transactions.loc[invalid_fk_mask, "customer_id"] = "GUEST"
    log_fix("Missing or orphan customer_id FK", "Reassign invalid/missing customer_id to 'GUEST'", invalid_fk_mask.sum())

    # Rule 10: Parse transaction_date and impute unparseable dates with the mode valid date.
    parsed_dates = pd.to_datetime(transactions["transaction_date"], errors="coerce")
    invalid_date_mask = parsed_dates.isna()
    mode_date = parsed_dates.dropna().mode()[0].strftime("%Y-%m-%d")
    parsed_dates = parsed_dates.fillna(pd.Timestamp(mode_date))
    transactions["transaction_date"] = parsed_dates.dt.strftime("%Y-%m-%d")
    log_fix("Invalid calendar transaction_date", f"Coerce dates and fill invalid with mode ({mode_date})", invalid_date_mask.sum())

    # Rule 11: Normalize payment_method whitespace and casing ('upi' -> 'UPI', ' CASH ' -> 'Cash').
    raw_pay = transactions["payment_method"].astype(str)
    norm_pay = raw_pay.str.strip().str.upper().replace({"CARD": "Card", "CASH": "Cash", "UPI": "UPI"})
    inconsistent_pay = (raw_pay != norm_pay).sum()
    transactions["payment_method"] = norm_pay
    log_fix("Inconsistent payment_method casing/whitespace", "Strip whitespace and standardize to UPI/Card/Cash", inconsistent_pay)

    # Rule 12: Uppercase product_ids, filter out non-existent product IDs, and convert negative quantities to absolute positive values.
    valid_prod_ids = set(products["product_id"])
    price_map = dict(zip(products["product_id"], products["unit_price_inr"]))

    lowercase_pid_rows = 0
    invalid_pid_rows = 0
    neg_qty_rows = 0
    recalc_total_rows = 0

    cleaned_pids_col = []
    cleaned_qtys_col = []
    cleaned_totals_col = []

    for _, row in transactions.iterrows():
        raw_pids = str(row["product_ids"]).split("|")
        raw_qtys = [int(q) for q in str(row["quantities"]).split("|")]

        if any(p != p.strip().upper() for p in raw_pids):
            lowercase_pid_rows += 1
        if any(q <= 0 for q in raw_qtys):
            neg_qty_rows += 1

        upper_pids = [p.strip().upper() for p in raw_pids]
        if any(p not in valid_prod_ids for p in upper_pids):
            invalid_pid_rows += 1

        # Keep only valid product IDs and enforce positive quantities
        valid_pairs = [(p, abs(q) if q != 0 else 1) for p, q in zip(upper_pids, raw_qtys) if p in valid_prod_ids]
        final_pids = [p for p, _ in valid_pairs]
        final_qtys = [q for _, q in valid_pairs]

        recomputed_total = round(sum(price_map[p] * q for p, q in valid_pairs), 2)
        if row["total_amount_inr"] <= 0 or not np.isclose(row["total_amount_inr"], recomputed_total):
            recalc_total_rows += 1

        cleaned_pids_col.append("|".join(final_pids))
        cleaned_qtys_col.append("|".join(map(str, final_qtys)))
        cleaned_totals_col.append(recomputed_total)

    transactions["product_ids"] = cleaned_pids_col
    transactions["quantities"] = cleaned_qtys_col
    transactions["total_amount_inr"] = cleaned_totals_col

    log_fix("Lowercase product_id inside basket", "Uppercase all product_ids in pipe-delimited string", lowercase_pid_rows)
    log_fix("Non-existent product_id in basket", "Filter out unknown product IDs not in products table", invalid_pid_rows)
    log_fix("Negative item quantity in basket", "Convert negative quantities to positive absolute values", neg_qty_rows)
    log_fix("Negative or mismatched total_amount_inr", "Recalculate total_amount_inr from cleaned items and prices", recalc_total_rows)

    # Save cleaned tables and audit log
    customers.to_csv(clean_dir / "customers.csv", index=False)
    products.to_csv(clean_dir / "products.csv", index=False)
    transactions.to_csv(clean_dir / "transactions.csv", index=False)
    pd.DataFrame(log_entries).to_csv(clean_dir / "data_quality_log.csv", index=False)

    print("Data cleaning complete. Files saved to:", clean_dir)


if __name__ == "__main__":
    clean_market_basket_data()