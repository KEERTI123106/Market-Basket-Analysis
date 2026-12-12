from pathlib import Path
import numpy as np
import pandas as pd


def main() -> None:
    rng = np.random.default_rng(42)
    project_root = Path(__file__).resolve().parents[1]
    raw_dir = project_root / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    # 1. Customers (300 unique + 1 duplicate + dirty values)
    cities = ["Mumbai", "Delhi", "Bengaluru", "Hyderabad", "Pune", "Chennai"]
    tiers = ["Regular", "Silver", "Gold", " regular ", "GOLD", "silver"]
    customers = pd.DataFrame({
        "customer_id": [f"C{i:04d}" for i in range(1, 301)],
        "age": rng.integers(19, 68, size=300),
        "city": rng.choice(cities, size=300),
        "loyalty_tier": rng.choice(tiers, size=300),
    })
    customers.loc[5, "city"] = np.nan
    customers.loc[12, "city"] = np.nan
    customers.loc[20, "age"] = -5
    customers.loc[25, "age"] = 150
    customers = pd.concat([customers, customers.iloc[[0]]], ignore_index=True)

    # 2. Products (30 unique + 1 duplicate + dirty values)
    catalog = [
        ("P001", "Whole Milk 1L", "Dairy", 62.0),
        ("P002", "Brown Bread", "Bakery", 45.0),
        ("P003", "Assam Tea 250g", "Beverages", 140.0),
        ("P004", "Marie Biscuits", "Snacks", 35.0),
        ("P005", "Basmati Rice 5kg", "Staples", 520.0),
        ("P006", "Toor Dal 1kg", "Staples", 165.0),
        ("P007", "Sunflower Oil 1L", "Staples", 135.0),
        ("P008", "Paneer 200g", "Dairy", 90.0),
        ("P009", "Curd 400g", "Dairy", 40.0),
        ("P010", "Butter 100g", "Dairy", 56.0),
        ("P011", "Eggs Pack of 6", "Dairy", 54.0),
        ("P012", "Filter Coffee 200g", "Beverages", 185.0),
        ("P013", "Orange Juice 1L", "Beverages", 110.0),
        ("P014", "Potato Chips", "Snacks", 30.0),
        ("P015", "Roasted Almonds 200g", "Snacks", 240.0),
        ("P016", "Atta Wheat Flour 5kg", "Staples", 245.0),
        ("P017", "Sugar 1kg", "Staples", 48.0),
        ("P018", "Iodized Salt 1kg", "Staples", 28.0),
        ("P019", "Tomato Ketchup 500g", "Condiments", 95.0),
        ("P020", "Mixed Fruit Jam 500g", "Condiments", 130.0),
        ("P021", "Instant Noodles 4-Pack", "Snacks", 60.0),
        ("P022", "Oats 1kg", "Breakfast", 175.0),
        ("P023", "Corn Flakes 475g", "Breakfast", 160.0),
        ("P024", "Honey 250g", "Breakfast", 125.0),
        ("P025", "Dishwash Gel 750ml", "Household", 155.0),
        ("P026", "Laundry Detergent 1kg", "Household", 210.0),
        ("P027", "Bath Soap 3-Pack", "Personal Care", 115.0),
        ("P028", "Toothpaste 150g", "Personal Care", 85.0),
        ("P029", "Shampoo 340ml", "Personal Care", 230.0),
        ("P030", "Green Tea 25 Bags", "Beverages", 150.0),
    ]
    products = pd.DataFrame(catalog, columns=["product_id", "product_name", "category", "unit_price_inr"])
    products.loc[3, "category"] = " snacks "
    products.loc[7, "unit_price_inr"] = -90.0
    products.loc[14, "unit_price_inr"] = 0.0
    products = pd.concat([products, products.iloc[[0]]], ignore_index=True)

    # 3. Transactions (1,000 unique + 1 duplicate + embedded product bundles)
    bundles = [
        ["P001", "P002"],
        ["P003", "P004"],
        ["P005", "P006", "P007"],
        ["P001", "P010", "P011"],
        ["P022", "P024"],
        ["P025", "P026"],
        ["P012", "P004"],
    ]
    price_lookup = dict(zip([c[0] for c in catalog], [c[3] for c in catalog]))
    all_pids = [c[0] for c in catalog]
    dates = pd.date_range("2026-01-01", "2026-06-30", freq="D").strftime("%Y-%m-%d").tolist()
    payments = ["UPI", "Card", "Cash", " upi ", "CARD"]

    rows = []
    for i in range(1, 1001):
        tx_id = f"T{i:05d}"
        cust_id = f"C{rng.integers(1, 301):04d}"
        tx_date = rng.choice(dates)
        pay = rng.choice(payments)

        if rng.random() < 0.62:
            chosen = list(bundles[rng.integers(0, len(bundles))])
            if rng.random() < 0.35:
                extra = rng.choice(all_pids)
                if extra not in chosen:
                    chosen.append(extra)
        else:
            chosen = [rng.choice(all_pids)]

        qtys = [int(rng.integers(1, 4)) for _ in chosen]
        total = round(sum(price_lookup[p] * q for p, q in zip(chosen, qtys)), 2)
        rows.append({
            "transaction_id": tx_id,
            "customer_id": cust_id,
            "transaction_date": tx_date,
            "payment_method": pay,
            "product_ids": "|".join(chosen),
            "quantities": "|".join(map(str, qtys)),
            "total_amount_inr": total,
        })

    transactions = pd.DataFrame(rows)
    transactions.loc[10, "customer_id"] = np.nan
    transactions.loc[15, "customer_id"] = "C9999"
    transactions.loc[22, "transaction_date"] = "2026-13-45"
    transactions.loc[30, "product_ids"] = "p001|P002|P999"
    transactions.loc[30, "quantities"] = "-1|2|1"
    transactions = pd.concat([transactions, transactions.iloc[[0]]], ignore_index=True)

    customers.to_csv(raw_dir / "customers.csv", index=False)
    products.to_csv(raw_dir / "products.csv", index=False)
    transactions.to_csv(raw_dir / "transactions.csv", index=False)
    print(f"Generated raw CSVs in {raw_dir}")


if __name__ == "__main__":
    main()