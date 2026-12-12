# Market Basket Analysis & Retail Cross-Sell Optimization

<img width="702" height="723" alt="Dashboard Preview" src="https://github.com/user-attachments/assets/e2c85eee-57e4-4d6a-943c-c83e4c4b0c98" />

## Problem Statement
Retailers lose basket-size growth when customers purchase single staple items without discovering complementary products. This project builds an end-to-end data engineering, SQL star-schema, and market basket analytics pipeline to uncover high-affinity product bundles and reduce single-item basket leakage.

## Key Results
* **Cleaned Dataset Scale:** 300 unique customers, 30 unique products, and 1,000 valid retail transactions (after deduplicating and cleaning raw anomalies).
* **Total Revenue:** Rs. 547,752.00 across 1,000 transactions.
* **Average Order Value (AOV):** Rs. 547.75 | **Average Basket Size:** 2.06 items/basket.
* **Single-Item Basket Leakage Rate:** 35.1% of transactions contained only 1 item.
* **Top Co-Occurring Product Bundle:** P003 + P004 (103 joint baskets).

## Folder Structure

    HCL-Project-2500320100624/
    ├── app/
    │   └── streamlit_app.py                  # Interactive Streamlit dashboard
    ├── data/
    │   ├── raw/                              # Synthetic raw CSVs with injected anomalies
    │   ├── clean/                            # Cleaned CSVs + data_quality_log.csv
    │   └── market_basket.db                  # SQLite star-schema database
    ├── docs/
    │   ├── Data_Dictionary.xlsx              # Column definitions & validation rules
    │   ├── er_diagram.png                    # Star schema ER diagram
    │   └── 03_Report.md                      # Final analytical report
    ├── notebooks/
    │   └── Analysis.ipynb                    # Exploratory & association mining notebook
    ├── reports/
    │   ├── charts/                           # 4 PNG visual charts
    │   ├── sql_results/                      # CSV exports of 7 SQL queries
    │   ├── kpis.json                         # Computed KPI summary
    │   └── test_results.csv                  # Automated PASS/FAIL test log
    ├── sql/
    │   ├── schema.sql                        # Star schema DDL
    │   └── queries.sql                       # 7 analytical SQL queries
    ├── src/
    │   ├── 01_generate_data.py               # Synthetic data generator (seed=42)
    │   ├── 02_clean_data.py                  # Data cleaning & audit logger
    │   ├── 03_load_sql.py                    # SQLite loader & query runner
    │   └── 04_analysis_charts.py             # KPI calculator & chart generator
    ├── tests/
    │   └── test_pipeline.py                  # End-to-end automated data tests
    └── README.md

## How to Run in 5 Steps
1. **Install Dependencies:** `pip install pandas numpy matplotlib streamlit jupyter`
2. **Generate Raw Data:** `python src/01_generate_data.py`
3. **Clean Data & Log Fixes:** `python src/02_clean_data.py`
4. **Build SQLite DB & Export Queries:** `python src/03_load_sql.py`
5. **Generate KPIs, Charts, Run Tests & Launch Dashboard:**

       python src/04_analysis_charts.py
       python tests/test_pipeline.py
       streamlit run app/streamlit_app.py

## Data Source & Assumptions
* **Data Source:** Deterministic synthetic retail dataset generated via `src/01_generate_data.py` (`seed=42`) across 3 tables (`customers.csv`, `products.csv`, `transactions.csv`).
* **Assumptions:**
  1. Each row in `transactions.csv` represents a distinct checkout basket (`transaction_id`).
  2. Transactions with missing or orphan `customer_id` foreign keys are retained under `'GUEST'` rather than dropped.
  3. Single-item baskets represent missed cross-sell opportunities at checkout.

## AI Usage & Repository Link
* **AI Usage:** AI assistance was used to scaffold the synthetic data generator, pandas cleaning rules, SQLite star schema, automated tests, and Streamlit UI; all scripts were locally executed and verified via `tests/test_pipeline.py`.
* **GitHub Repository:** https://github.com/KEERTI123106/Market-Basket-Analysis
