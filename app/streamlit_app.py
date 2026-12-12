from collections import Counter
from itertools import combinations
from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Market Basket Analysis Dashboard", layout="wide")

project_root = Path(__file__).resolve().parents[1]
clean_dir = project_root / "data" / "clean"

@st.cache_data
def load_data():
    customers = pd.read_csv(clean_dir / "customers.csv")
    products = pd.read_csv(clean_dir / "products.csv")
    transactions = pd.read_csv(clean_dir / "transactions.csv")
    df = transactions.merge(customers[["customer_id", "city", "loyalty_tier"]], on="customer_id", how="left")
    df["city"] = df["city"].fillna("Unknown")
    df["loyalty_tier"] = df["loyalty_tier"].fillna("Regular")
    df["month"] = pd.to_datetime(df["transaction_date"]).dt.to_period("M").astype(str)
    return df, products

df, products = load_data()
price_map = dict(zip(products["product_id"], products["unit_price_inr"]))
cat_map = dict(zip(products["product_id"], products["category"]))
name_map = dict(zip(products["product_id"], products["product_name"]))

st.title("🛒 Market Basket Analysis & Retail KPI Dashboard")

# Sidebar Filters
st.sidebar.header("Filter Transactions")
cities = sorted(df["city"].unique())
selected_cities = st.sidebar.multiselect("City / Region", cities, default=cities)

tiers = sorted(df["loyalty_tier"].unique())
selected_tiers = st.sidebar.multiselect("Loyalty Tier", tiers, default=tiers)

pay_methods = sorted(df["payment_method"].unique())
selected_payments = st.sidebar.multiselect("Payment Method", pay_methods, default=pay_methods)

filtered_df = df[
    df["city"].isin(selected_cities)
    & df["loyalty_tier"].isin(selected_tiers)
    & df["payment_method"].isin(selected_payments)
].copy()

if filtered_df.empty:
    st.warning("No transactions match the selected filters. Please select at least one option per filter.")
    st.stop()

# Compute dynamic metrics
filtered_df["basket_size"] = filtered_df["product_ids"].apply(lambda x: len(str(x).split("|")))
total_rev = filtered_df["total_amount_inr"].sum()
total_tx = len(filtered_df)
aov = total_rev / total_tx
avg_items = filtered_df["basket_size"].mean()

# 4 KPI Tiles
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Revenue (INR)", f"₹{total_rev:,.2f}")
col2.metric("Total Transactions", f"{total_tx:,}")
col3.metric("Average Order Value", f"₹{aov:,.2f}")
col4.metric("Avg Basket Size", f"{avg_items:.2f} items")

st.divider()

# Chart 1 & Chart 2
c1, c2 = st.columns(2)
with c1:
    st.subheader("1. Monthly Revenue Trend (INR)")
    monthly = filtered_df.groupby("month")["total_amount_inr"].sum().sort_index()
    st.line_chart(monthly)

with c2:
    st.subheader("2. Revenue by Region (City)")
    by_city = filtered_df.groupby("city")["total_amount_inr"].sum().sort_values(ascending=False)
    st.bar_chart(by_city)

# Explode items for Category Chart & Top Pairs
cat_totals = Counter()
pair_counts = Counter()

for _, row in filtered_df.iterrows():
    pids = str(row["product_ids"]).split("|")
    qtys = [int(q) for q in str(row["quantities"]).split("|")]
    for pid, qty in zip(pids, qtys):
        cat_totals[cat_map.get(pid, "Uncategorized")] += price_map.get(pid, 0.0) * qty
    for pair in combinations(sorted(set(pids)), 2):
        pair_counts[pair] += 1

c3, c4 = st.columns(2)
with c3:
    st.subheader("3. Revenue by Product Category")
    cat_series = pd.Series(cat_totals).sort_values(ascending=False)
    st.bar_chart(cat_series)

with c4:
    st.subheader("Top 10 Co-Occurring Product Bundles")
    pairs_df = pd.DataFrame([
        {"Product A": name_map.get(a, a), "Product B": name_map.get(b, b), "Baskets": cnt}
        for (a, b), cnt in pair_counts.most_common(10)
    ])
    st.dataframe(pairs_df, use_container_width=True, hide_index=True)

st.caption("Data Source: Cleaned synthetic retail dataset (data/clean/transactions.csv, customers.csv, products.csv).")