1. Introduction

1.1 Purpose
The purpose of this project is to analyse supermarket transaction data to identify frequently purchased product combinations and understand customer purchasing patterns. The project will use data analytics techniques to discover associations between products and generate useful business insights.

1.2 Project Scope
The system will analyse historical supermarket transaction data, identify frequently purchased products, discover product associations and present the findings through interactive dashboards. The analysis will help understand purchasing behaviour and provide insights that can support product bundling, placement and cross-selling decisions.

1.3 Intended Users
- Supermarket Managers: To understand popular products and purchasing combinations.
- Data Analysts: To analyse transaction data and identify product associations.
- Business Owners: To use analytical findings for business planning and decision-making.
- Students/Researchers: To understand and demonstrate Market Basket Analysis techniques.


2. Overall Description

2.1 Product Perspective
The project is a data analytics solution that uses supermarket transaction records as input and produces analytical results, association rules and interactive visualizations as output.

2.2 Assumptions
- The dataset contains 1,000 supermarket transactions.
- Each transaction has a unique Transaction ID.
- Multiple products can belong to the same transaction.
- Product names, prices and categories are available in the dataset.
- The dataset is assumed to represent realistic purchasing patterns for academic analysis.

2.3 Constraints
- The project will use a self-created synthetic dataset.
- Analysis will be limited to the available transaction records.
- Python, Excel and Power BI will be the primary tools.
- The project will not include real-time transaction processing.
- The accuracy of the findings will depend on the quality and structure of the dataset.


3. Functional Requirements

Functional requirements describe what the system must perform.
ID	Requirement	Priority
FR1	The system shall import supermarket transaction data from Excel or CSV files.	High
FR2	The system shall identify and handle missing values, duplicate records and inconsistent data.	High
FR3	The system shall calculate the frequency of individual products purchased by customers.	High
FR4	The system shall identify frequently purchased product combinations.	High
FR5	The system shall generate association rules using Support, Confidence and Lift.	High
FR6	The system shall analyse customer purchasing patterns based on transaction history.	Medium
FR7	The system shall generate visualizations of product frequencies and purchasing combinations.	High
FR8	The system shall display analytical results through an interactive Power BI dashboard.	High
FR9	The system shall provide insights and recommendations based on the identified product associations.	Medium
FR10	The system shall allow users to view and filter analytical results by product category and other available transaction attributes.	Medium


4. Non-Functional Requirements
Non-functional requirements describe the quality, performance and usability of the system.
ID	Requirement	Measurement
NFR1	Performance: The system should process the 1,000-transaction dataset efficiently.	Data loading and analysis should complete within 30 seconds on the target computer.
NFR2	Accuracy: The system should produce correct product frequencies and association metrics.	Results should match manually verified calculations on selected sample transactions.
NFR3	Usability: The dashboard should be simple and easy to understand.	Users should be able to locate key metrics and apply filters without technical assistance.
NFR4	Reliability: The system should produce consistent results for the same input dataset and analysis settings.	Repeated runs with identical inputs should generate identical analytical results.
NFR5	Maintainability: The Python code should be organized and easy to modify.	Code should use meaningful variable names, functions and comments where necessary.
NFR6	Compatibility: The project should work with the selected analytical tools.	Dataset files should be accessible through Excel, Python and Power BI.
NFR7	Data Integrity: The system should preserve the original transaction information during analysis.	No unintended changes to Transaction IDs, Customer IDs or product records.


5. Data Requirements
The system requires a structured supermarket transaction dataset containing the following fields:
Field Name	Description	Example
Transaction_ID	Unique transaction identifier.	T00001
Customer_ID	Unique customer identifier.	C0012
Transaction_Date	Date of purchase.	2026-01-05
Transaction_Time	Time of purchase.	18:30
Product_ID	Unique product identifier.	P001
Product	Name of purchased product.	Milk
Category	Product category.	Dairy
Quantity	Number of units purchased.	2
Unit_Price_INR	Price per unit.	30
Line_Total_INR	Total price for the product line.	60


Data Processing Requirements:
- Transaction IDs must uniquely identify individual transactions.
- Each transaction may contain multiple products.
- Missing and duplicate records must be checked.
- Product names and categories must be consistent.
- Data must be converted into a suitable transaction format for association rule mining.


6. Acceptance Criteria
The project will be considered successfully completed when the following conditions are satisfied:
ID	Acceptance Criteria	Verification
AC1	The system successfully imports the 1,000-transaction dataset.	Verify the transaction count after loading.
AC2	Data cleaning and preprocessing are completed successfully.	Check missing values, duplicates and data consistency.
AC3	Individual product frequencies are calculated correctly.	Compare selected results with manual calculations.
AC4	Frequently purchased product combinations are identified.	Verify generated frequent itemsets.
AC5	Association rules are generated with Support, Confidence and Lift values.	Verify metric calculations and rule outputs.
AC6	Customer purchasing patterns are analysed.	Review customer-level summaries and transaction patterns.
AC7	An interactive Power BI dashboard is created.	Test visualizations and available filters.
AC8	Final business insights and recommendations are documented.	Review the final project report and presentation.


7. Expected Final Deliverables

1. Cleaned supermarket transaction dataset in Excel/CSV format.
2. Python notebook containing data preprocessing, EDA and Market Basket Analysis.
3. Frequent itemsets and association rules.
4. Power BI interactive dashboard.
5. Final project documentation and presentation.