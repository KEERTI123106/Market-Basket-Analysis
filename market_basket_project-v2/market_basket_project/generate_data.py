from pathlib import Path
import numpy as np
import pandas as pd


def generate_market_basket_data(seed: int = 42) -> None:
    rng = np.random.default_rng(seed)

    # Resolve output directory relative to the script's folder
    project_root = Path(__file__).resolve().parent
    raw_dir = project_root / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    # ---------------------------------------------------------
    # 1. Generate Customers (300 base + 1 duplicate = 301 rows)
    # ---------------------------------------------------------
    num_customers = 300
    customer_ids = [f"C{i:04d}" for i in range(1, num_customers + 1)]
    cities = ["Mumbai", "Delhi", "Bengaluru", "Hyderabad", "Pune", "Chennai"]
    loyalty_tiers = ["Regular", "Silver", "Gold"]

    customers = pd.DataFrame({
        "customer_id": customer_ids,
        "age": rng.integers(18, 70, size=num_customers),
        "city": rng.choice(cities, size=num_customers, p=[0.25, 0.20, 0.20, 0.15, 0.10, 0.10]),
        "loyalty_tier": rng.choice(loyalty_tiers, size=num_customers, p=[0.55, 0.30, 0.15]),
    })

    # Inject data-quality issues into customers
    customers.loc[5, "city"] = np.nan                  # Missing value
    customers.loc[12, "city"] = np.nan                 # Missing value
    customers.loc[20, "age"] = -5                      # Invalid negative age
    customers.loc[45, "age"] = 150                     # Invalid outlier age
    customers.loc[30, "loyalty_tier"] = "gold"         # Inconsistent casing
    customers.loc[60, "loyalty_tier"] = " silver "     # Whitespace + lowercase
    customers = pd.concat([customers, customers.iloc[[0]]], ignore_index=True)  # 1 duplicate row

    # ---------------------------------------------------------
    # 2. Generate Products (30 base + 1 duplicate = 31 rows)
    # ---------------------------------------------------------
    catalog = [
        ("P001", "Whole Milk 1L", "Dairy", 65.0),
        ("P002", "Brown Bread", "Bakery", 45.0),
        ("P003", "Salted Butter 100g", "Dairy", 58.0),
        ("P004", "Farm Eggs (6 pcs)", "Dairy", 54.0),
        ("P005", "Assam Tea 250g", "Beverages", 140.0),
        ("P006", "Marie Biscuits", "Snacks", 30.0),
        ("P007", "Instant Coffee 100g", "Beverages", 220.0),
        ("P008", "Sugar 1kg", "Staples", 48.0),
        ("P009", "Basmati Rice 5kg", "Staples", 450.0),
        ("P010", "Toor Dal 1kg", "Staples", 165.0),
        ("P011", "Sunflower Oil 1L", "Staples", 135.0),
        ("P012", "Turmeric Powder 200g", "Spices", 60.0),
        ("P013", "Red Chilli Powder 200g", "Spices", 75.0),
        ("P014", "Potato Chips", "Snacks", 20.0),
        ("P015", "Cola Drink 750ml", "Beverages", 40.0),
        ("P016", "Paneer 200g", "Dairy", 90.0),
        ("P017", "Curd 400g", "Dairy", 35.0),
        ("P018", "Atta Whole Wheat 5kg", "Staples", 240.0),
        ("P019", "Tomato Ketchup 500g", "Condiments", 110.0),
        ("P020", "Instant Noodles", "Snacks", 15.0),
        ("P021", "Bath Soap (Pack of 3)", "Personal Care", 120.0),
        ("P022", "Toothpaste 150g", "Personal Care", 95.0),
        ("P023", "Shampoo 180ml", "Personal Care", 160.0),
        ("P024", "Detergent Powder 1kg", "Household", 130.0),
        ("P025", "Dishwash Liquid 500ml", "Household", 105.0),
        ("P026", "Bananas (1 Dozen)", "Produce", 60.0),
        ("P027", "Apples 1kg", "Produce", 180.0),
        ("P028", "Onions 1kg", "Produce", 40.0),
        ("P029", "Tomatoes 1kg", "Produce", 35.0),
        ("P030", "Dark Chocolate Bar", "Snacks", 110.0),
    ]

    products = pd.DataFrame(
        catalog, columns=["product_id", "product_name", "category", "unit_price_inr"]
    )

    # Inject data-quality issues into products
    products.loc[3, "category"] = np.nan               # Missing category
    products.loc[8, "unit_price_inr"] = -110.0         # Invalid negative price
    products.loc[15, "unit_price_inr"] = 0.0           # Invalid zero price
    products.loc[4, "category"] = "beverages"          # Inconsistent casing
    products = pd.concat([products, products.iloc[[0]]], ignore_index=True)  # 1 duplicate row

    # ---------------------------------------------------------
    # 3. Generate Transactions (1,000 base + 1 duplicate = 1,001 rows)
    #    Embeds product_ids and quantities directly (3-table design)
    # ---------------------------------------------------------
    num_transactions = 1000
    valid_product_ids = [item[0] for item in catalog]
    price_lookup = {item[0]: item[3] for item in catalog}

    # Intentional co-occurrence bundles for Market Basket Analysis (Apriori)
    bundles = [
        ["P001", "P002", "P003"],          # Milk + Bread + Butter
        ["P005", "P006", "P008"],          # Tea + Biscuits + Sugar
        ["P009", "P010", "P011"],          # Rice + Dal + Oil
        ["P014", "P015", "P030"],          # Chips + Cola + Chocolate
        ["P019", "P020"],                  # Ketchup + Noodles
        ["P021", "P022", "P023"],          # Soap + Toothpaste + Shampoo
        ["P028", "P029", "P016"],          # Onions + Tomatoes + Paneer
    ]

    start_date = np.datetime64("2025-01-01")
    random_days = rng.integers(0, 365, size=num_transactions)
    dates = [(start_date + np.timedelta64(int(d), "D")).astype(str) for d in random_days]
    payment_methods = ["UPI", "Card", "Cash"]

    tx_rows = []
    for i in range(1, num_transactions + 1):
        tx_id = f"T{i:05d}"
        cust_id = rng.choice(customer_ids)
        tx_date = dates[i - 1]
        pay_method = rng.choice(payment_methods, p=[0.50, 0.30, 0.20])

        # Build basket with intentional association rules + random items
        basket = set()
        if rng.random() < 0.65:
            chosen_bundle = bundles[rng.integers(0, len(bundles))]
            k = rng.integers(2, len(chosen_bundle) + 1)
            basket.update(rng.choice(chosen_bundle, size=k, replace=False))

        extra_count = int(rng.integers(1, 4))
        basket.update(rng.choice(valid_product_ids, size=extra_count, replace=False))
        basket_list = sorted(basket)

        quantities = [int(rng.integers(1, 4)) for _ in basket_list]
        total_amount = round(
            sum(price_lookup[pid] * qty for pid, qty in zip(basket_list, quantities)), 2
        )

        tx_rows.append({
            "transaction_id": tx_id,
            "customer_id": cust_id,
            "transaction_date": tx_date,
            "payment_method": pay_method,
            "product_ids": "|".join(basket_list),
            "quantities": "|".join(map(str, quantities)),
            "total_amount_inr": total_amount,
        })

    transactions = pd.DataFrame(tx_rows)

    # Inject data-quality issues into transactions
    transactions.loc[10, "customer_id"] = np.nan          # Missing customer FK
    transactions.loc[25, "customer_id"] = "C9999"         # Invalid customer FK
    transactions.loc[40, "transaction_date"] = "2026-13-45"  # Invalid date
    transactions.loc[55, "payment_method"] = "upi"        # Inconsistent casing
    transactions.loc[70, "payment_method"] = " CASH "     # Whitespace + casing
    transactions.loc[85, "product_ids"] = "p001|P002"     # Lowercase product ID key
    transactions.loc[100, "product_ids"] = "P005|P999"    # Non-existent product ID
    transactions.loc[115, "quantities"] = "2|-1"          # Invalid negative quantity
    transactions.loc[130, "total_amount_inr"] = -250.0    # Invalid negative total
    transactions = pd.concat([transactions, transactions.iloc[[0]]], ignore_index=True)  # 1 duplicate row

    # ---------------------------------------------------------
    # 4. Save the 3 CSV files to data/raw/
    # ---------------------------------------------------------
    customers.to_csv(raw_dir / "customers.csv", index=False)
    products.to_csv(raw_dir / "products.csv", index=False)
    transactions.to_csv(raw_dir / "transactions.csv", index=False)

    print(f"Generated 3 tables in: {raw_dir}")
    print(f" - customers.csv:    {len(customers)} rows")
    print(f" - products.csv:     {len(products)} rows")
    print(f" - transactions.csv: {len(transactions)} rows")


if __name__ == "__main__":
    generate_market_basket_data(seed=42)
