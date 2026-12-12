# Market Basket Analysis & Retail Cross-Sell Pipeline — Final Report

## 1. Abstract
This project implements an end-to-end retail data analytics pipeline for Market Basket Analysis using Python, pandas, SQLite, and Streamlit. Starting from a 3-table raw dataset containing intentional data-quality anomalies, the pipeline cleans records, models a 4-table star schema, runs analytical SQL queries, generates visual insights, and verifies pipeline accuracy via automated tests.

## 2. Problem
Retailers lose basket-size growth when customers purchase single staple items without discovering complementary products. Without structured basket-affinity tracking and clean transactional data, merchandising teams cannot design data-backed bundle promotions or checkout cross-sell recommendations.

## 3. Data and Cleaning
Raw data (`data/raw/`) comprises `customers.csv` (301 rows), `products.csv` (31 rows), and `transactions.csv` (1,001 rows). Cleaning rules in `src/02_clean_data.py` produced `data/clean/` (300 customers, 30 products, 1,000 transactions):

| issue | rule_applied | rows_affected |
| --- | --- | --- |
| Duplicate customer rows | Drop exact duplicate rows (keep first) | 1 |
| Missing customer city | Impute NaN city with 'Unknown' | 2 |
| Invalid customer age (<18 or >100) | Replace outliers with median age (43) | 2 |
| Inconsistent loyalty_tier casing/whitespace | Strip whitespace and apply Title Case | 165 |
| Duplicate product rows | Drop exact duplicate rows (keep first) | 1 |
| Missing product category | Impute NaN category with 'Uncategorized' | 0 |
| Inconsistent product category casing | Strip whitespace and apply Title Case | 1 |
| Invalid unit_price_inr (<= 0) | Replace with median valid price (120.0) | 2 |
| Duplicate transaction rows | Drop exact duplicate rows (keep first) | 1 |
| Missing or orphan customer_id FK | Reassign invalid/missing customer_id to 'GUEST' | 2 |
| Invalid calendar transaction_date | Coerce dates and fill invalid with mode (2026-02-04) | 1 |
| Inconsistent payment_method casing/whitespace | Strip whitespace and standardize to UPI/Card/Cash | 398 |
| Lowercase product_id inside basket | Uppercase all product_ids in pipe-delimited string | 1 |
| Non-existent product_id in basket | Filter out unknown product IDs not in products table | 1 |
| Negative item quantity in basket | Convert negative quantities to positive absolute values | 1 |
| Negative or mismatched total_amount_inr | Recalculate total_amount_inr from cleaned items and prices | 34 |

## 4. Design
The cleaned operational tables were modeled into a **Star Schema** (`sql/schema.sql`, `docs/er_diagram.png`) consisting of fact table `fact_basket_items` (line-item grain) linked via foreign keys to `dim_customers`, `dim_products`, and `dim_date`.

## 5. Implementation
* **Data Generation (`src/01_generate_data.py`):** Deterministic synthetic generator (`seed=42`) with embedded product bundles.
* **Data Cleaning (`src/02_clean_data.py`):** Deduplicates records, imputes missing/invalid fields, standardizes text, and logs fixes.
* **SQL Warehouse (`src/03_load_sql.py`):** Builds `data/market_basket.db` and exports 7 SQL queries to `reports/sql_results/`.
* **Analytics & App (`src/04_analysis_charts.py`, `app/streamlit_app.py`):** Generates `reports/kpis.json`, 4 PNG charts, and an interactive Streamlit dashboard.

## 6. Results
| Metric / KPI | Value |
| :--- | :--- |
| Total Revenue (INR) | Rs. 547,752.00 |
| Total Cleaned Transactions | 1,000 |
| Average Order Value (INR) | Rs. 547.75 |
| Average Basket Size (Items) | 2.06 |
| Single-Item Basket Rate (%) | 35.1% |
| Top Co-Occurring Product Pair | P003 + P004 (103 baskets) |

## 7. Insights and Recommendations
1. **Bundle High-Affinity Staples:** Promote **P003 + P004** (103 joint transactions) and other top co-occurring pairs with a 5% combo discount to raise average basket size above 2.06 items.
2. **Reduce Single-Item Leakage:** Target the **35.1%** single-item checkout rate with automated "Frequently Bought Together" prompts before payment.
3. **Prioritize High-Revenue Regions & Categories:** Allocate deeper safety stock to top-performing Staples and Dairy SKUs in leading metro cities.

## 8. Testing
Automated verification (`tests/test_pipeline.py`) confirmed data integrity across CSVs and SQLite:

| test_case | status | details |
| --- | --- | --- |
| No duplicate primary keys | PASS | Duplicates found: customers=0, products=0, transactions=0 |
| No missing required fields | PASS | Total NaN cells across all 3 cleaned tables = 0 |
| Valid value ranges (age, price, total) | PASS | age_ok=True, price_ok=True, total_ok=True |
| Python total revenue equals SQL total revenue | PASS | Python=547752.0, SQL=547752.0 |
| Referential integrity (fact matches dimensions) | PASS | Orphan customers=0, orphan products=0 |

## 9. Limitations
* Synthetic dataset (`seed=42`) covers 30 SKUs over a 6-month window without multi-year seasonality or promotional price elasticity.
* Pipe-delimited strings in `transactions.csv` require explosion into line items prior to SQL item-level aggregation.

## 10. Conclusion
The pipeline successfully converts raw multi-table retail data with injected quality defects into a verified SQLite star schema, reproducible KPI reports, and an interactive Streamlit dashboard.

## 11. References
1. Python Software Foundation — `pandas`, `sqlite3`, and `matplotlib` documentation.
2. Streamlit Inc. — Streamlit Documentation (https://docs.streamlit.io).
3. Agrawal, R., & Srikant, R. (1994). *Fast Algorithms for Mining Association Rules*.
