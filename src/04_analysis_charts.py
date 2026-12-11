import json
from itertools import combinations
from collections import Counter
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd


def run_analysis_and_charts() -> None:
    project_root = Path(__file__).resolve().parents[1]
    clean_dir = project_root / "data" / "clean"
    reports_dir = project_root / "reports"
    charts_dir = reports_dir / "charts"
    charts_dir.mkdir(parents=True, exist_ok=True)

    customers = pd.read_csv(clean_dir / "customers.csv")
    products = pd.read_csv(clean_dir / "products.csv")
    transactions = pd.read_csv(clean_dir / "transactions.csv")

    # Assumption 1: Each row in cleaned transactions.csv represents one unique shopping basket.
    # Assumption 2: Single-item baskets represent a "problem area" (missed cross-sell opportunities).
    # Assumption 3: Guest/unmatched customer transactions ('GUEST') are grouped under region 'Unknown'.

    # Explode transactions to item level for category & product analysis
    price_map = dict(zip(products["product_id"], products["unit_price_inr"]))
    cat_map = dict(zip(products["product_id"], products["category"]))

    exploded_rows = []
    basket_sizes = []
    pair_counter = Counter()

    for _, row in transactions.iterrows():
        pids = str(row["product_ids"]).split("|")
        qtys = [int(q) for q in str(row["quantities"]).split("|")]
        basket_sizes.append(len(pids))

        for pair in combinations(sorted(set(pids)), 2):
            pair_counter[pair] += 1

        for pid, qty in zip(pids, qtys):
            exploded_rows.append({
                "transaction_id": row["transaction_id"],
                "customer_id": row["customer_id"],
                "transaction_date": row["transaction_date"],
                "product_id": pid,
                "category": cat_map.get(pid, "Uncategorized"),
                "quantity": qty,
                "line_total_inr": round(price_map.get(pid, 0.0) * qty, 2),
            })

    items_df = pd.DataFrame(exploded_rows)
    tx_with_cust = transactions.merge(customers[["customer_id", "city"]], on="customer_id", how="left")
    tx_with_cust["city"] = tx_with_cust["city"].fillna("Unknown")

    # ---------------------------------------------------------
    # 1. Compute Core Business & Market Basket KPIs -> reports/kpis.json
    # ---------------------------------------------------------
    total_revenue = round(float(transactions["total_amount_inr"].sum()), 2)
    total_transactions = int(len(transactions))
    avg_order_value = round(total_revenue / total_transactions, 2)
    avg_basket_size = round(sum(basket_sizes) / len(basket_sizes), 2)
    single_item_baskets = sum(1 for s in basket_sizes if s == 1)
    single_item_pct = round((single_item_baskets / total_transactions) * 100, 2)
    top_pair, top_pair_count = pair_counter.most_common(1)[0]

    kpis = {
        "total_revenue_inr": total_revenue,
        "total_transactions": total_transactions,
        "average_order_value_inr": avg_order_value,
        "average_basket_size_items": avg_basket_size,
        "single_item_basket_rate_pct": single_item_pct,
        "top_product_pair": f"{top_pair[0]} + {top_pair[1]}",
        "top_product_pair_transactions": int(top_pair_count),
    }

    with open(reports_dir / "kpis.json", "w", encoding="utf-8") as f:
        json.dump(kpis, f, indent=4)
    print("Saved KPIs to:", reports_dir / "kpis.json")

    # ---------------------------------------------------------
    # 2. Chart 1: Monthly Revenue Trend
    # ---------------------------------------------------------
    transactions["month"] = pd.to_datetime(transactions["transaction_date"]).dt.to_period("M").astype(str)
    monthly_rev = transactions.groupby("month")["total_amount_inr"].sum().sort_index()

    plt.figure(figsize=(10, 5))
    plt.plot(monthly_rev.index, monthly_rev.values, marker="o", linewidth=2, color="#1f77b4")
    plt.title("Monthly Revenue Trend (INR)")
    plt.xlabel("Month")
    plt.ylabel("Total Revenue (INR)")
    plt.xticks(rotation=45)
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(charts_dir / "01_monthly_revenue_trend.png", dpi=150)
    plt.close()

    # ---------------------------------------------------------
    # 3. Chart 2: Revenue by Region (City)
    # ---------------------------------------------------------
    city_rev = tx_with_cust.groupby("city")["total_amount_inr"].sum().sort_values(ascending=False)

    plt.figure(figsize=(9, 5))
    plt.bar(city_rev.index, city_rev.values, color="#2ca02c")
    plt.title("Total Revenue by Region (City)")
    plt.xlabel("City")
    plt.ylabel("Total Revenue (INR)")
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.savefig(charts_dir / "02_revenue_by_region.png", dpi=150)
    plt.close()

    # ---------------------------------------------------------
    # 4. Chart 3: Revenue by Product Category
    # ---------------------------------------------------------
    cat_rev = items_df.groupby("category")["line_total_inr"].sum().sort_values(ascending=True)

    plt.figure(figsize=(9, 5))
    plt.barh(cat_rev.index, cat_rev.values, color="#ff7f0e")
    plt.title("Total Revenue by Product Category")
    plt.xlabel("Total Revenue (INR)")
    plt.ylabel("Category")
    plt.tight_layout()
    plt.savefig(charts_dir / "03_revenue_by_category.png", dpi=150)
    plt.close()

    # ---------------------------------------------------------
    # 5. Chart 4: Problem Area — Single-Item vs. Multi-Item Baskets
    # ---------------------------------------------------------
    transactions["basket_type"] = [
        "Single-Item (Missed Cross-Sell)" if s == 1 else "Multi-Item Bundle (2+ Items)"
        for s in basket_sizes
    ]
    problem_counts = transactions["basket_type"].value_counts()

    plt.figure(figsize=(8, 5))
    plt.bar(problem_counts.index, problem_counts.values, color=["#d62728", "#4c72b0"])
    plt.title("Problem Area Analysis: Single-Item vs. Multi-Item Baskets")
    plt.xlabel("Basket Type")
    plt.ylabel("Number of Transactions")
    plt.tight_layout()
    plt.savefig(charts_dir / "04_problem_area_single_item_baskets.png", dpi=150)
    plt.close()

    print("Saved 4 PNG charts to:", charts_dir)


if __name__ == "__main__":
    run_analysis_and_charts()