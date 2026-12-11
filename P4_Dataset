1. Dataset design
The dataset will represent a supermarket with 300 customers, 30 products and 1,000 transactions.

It will contain four relational tables.
Database structure

CUSTOMERS
Primary key: customer_id
Customer information
    |
    v
TRANSACTIONS
PK: transaction_id
FK: customer_id
Purchase information


PRODUCTS
Primary key: product_id
Product information
    |
    V
TRANSACTION_ITEMS
PK: transaction_item_id
FK: transaction_id, product_id
Products purchased in each transaction


The transaction_items table connects transactions and products. This is particularly important because one transaction can contain multiple products, and one product can appear in multiple transactions.


2. Tables, columns, data types and row counts
The following are the generated raw table sizes, including intentionally injected duplicate records.
Table 1: customers.csv
301 rows (300 original records + 1 duplicate)
Column	              Data type	           Description
customer_id	           String	          Unique customer identifier
age	                   Integer	          Customer age
city	               String	          Customer city
loyalty_tier	       String	          Regular, Silver or Gold


Table 2: products.csv
31 rows (30 original records + 1 duplicate)
Column	              Data type	            Description
product_id	            String	          Product identifier
product_name	        String	          Product name
category	            String	          Product category
unit_price_inr	        Numeric        	  Product price in INR

Table 3: transactions.csv
1,001 rows (1,000 original records + 1 duplicate)
Column	              Data type	            Description
transaction_id	       String	          Unique transaction identifier
customer_id	           String	          Customer reference
transaction_date	   String	          Purchase date
payment_method	       String	          Cash, UPI or Card


3. Data-quality problems to inject
A good data analytics project should not start with perfectly clean data. You should intentionally include a few controlled errors so you can demonstrate data cleaning.

I have attached an image regarding this in my README.md file

4. Python script – Synthetic dataset generator
The script uses:
- pandas for creating and exporting tables.
- numpy for generating reproducible random data.
- pathlib for automatically creating the output directory.
- Random seed 42 for reproducibility.

5. How to run the Python script
Step 1. Download and extract the ZIP file.

Step 2. Open the extracted folder in VS Code.

Step 3. Open the terminal and install the required libraries.
pip install pandas numpy


Step 4. Run the script:
python generate_data.py


Step 5. Your folder structure will look like this:
market_basket_project/
│
├── generate_data.py
│
└── data/
    └── raw/
        ├── customers.csv
        ├── products.csv
        ├── transactions.csv

The data/raw directory is created automatically if it does not already exist.
6. How to verify successful generation
After running the script, you should see:
File	Expected raw rows
customers.csv	301
products.csv	31
transactions.csv	1,001
transaction_items.csv	3,613

You can verify the files in Python:
import pandas as pdcustomers = pd.read_csv("data/raw/customers.csv")products = pd.read_csv("data/raw/products.csv")transactions = pd.read_csv("data/raw/transactions.csv")items = pd.read_csv("data/raw/transaction_items.csv")print("Customers:", len(customers))print("Products:", len(products))print("Transactions:", len(transactions))print("Transaction Items:", len(items))



7. Important project recommendations
1. Keep raw and processed datasets separate.
2. Document every data-quality issue and how you resolved it.
3. Maintain primary and foreign key relationships while cleaning.
4. Do not remove all negative values blindly; distinguish invalid sales from legitimate returns if you introduce return records later.
5. Use the transaction ID as the basket identifier when applying Apriori.