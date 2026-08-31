\# E-Commerce Sales \& Customer Analytics — Python



\## Project Overview



This project analyzes an e-commerce dataset using Python and Pandas to transform raw transactional data into validated, analysis-ready datasets, KPIs, visualizations, and business insights.



The workflow focuses on data preparation, relational joins, data-quality validation, KPI calculation, visualization, and business interpretation.



\## Business Objective



The objective is to understand:



\- Overall order volume and revenue

\- Average Order Value (AOV)

\- Monthly sales and order trends

\- Customer distribution by state

\- Order-status distribution

\- Delivery performance against estimated dates

\- Key business insights from the analyzed data



\## Dataset



The analysis uses an e-commerce dataset containing approximately 99K orders and related customer, product, payment, review, seller, and translation data.



\### Raw Data Tables



\- Customers

\- Orders

\- Order Items

\- Payments

\- Reviews

\- Products

\- Sellers

\- Product Category Translation



\## Tools \& Technologies



\- Python

\- Pandas

\- NumPy

\- Matplotlib

\- CSV

\- Data Validation / QA

\- Git / GitHub



\## Project Workflow



\### 1. Data Loading



Raw CSV datasets were loaded into Pandas DataFrames and their row counts and structures were validated.



\### 2. Data Preparation



The raw datasets were cleaned and transformed into analysis-ready datasets.



Key preparation steps included:



\- Data type conversion

\- Timestamp handling

\- Payment aggregation at order level

\- Customer-level joins

\- Product and translation joins

\- Review validation

\- Duplicate and grain checks

\- Chronology checks



\### 3. Data Quality \& Validation



The project includes explicit QA checks to protect analytical accuracy.



Validated areas include:



\- Order grain uniqueness

\- Customer cardinality

\- Product cardinality

\- Translation join preservation

\- Payment aggregation reconciliation

\- Review grain uniqueness

\- Order-item row preservation

\- Double-counting protection

\- KPI reconciliation



All final Batch 3G, Batch 3H, and Batch 3I QA checks passed.



\## Key KPIs



| KPI | Value |

|---|---:|

| Total Orders | 99,441 |

| Total Revenue | 16,008,872.12 |

| Average Order Value | 160.99 |



\### KPI Definitions



\*\*Total Orders\*\*



Count of unique orders in the analysis-ready Order View.



\*\*Total Revenue\*\*



Sum of aggregated payment value at the order level.



\*\*Average Order Value\*\*



Total revenue divided by unique orders.



\## Business Insights



\- The dataset contains \*\*99,441 unique orders\*\* with total revenue of \*\*16,008,872.12\*\*.

\- Average Order Value is \*\*160.99\*\*.

\- \*\*SP\*\* is the highest-order customer state with \*\*41,746 orders\*\*, representing \*\*41.98%\*\* of all orders.

\- \*\*96,478 orders\*\* have a delivered status, representing \*\*97.02%\*\* of all orders.

\- Comparing the first and last available months, order volume changed by \*\*0.00%\*\*.

\- Comparing the first and last available months, revenue changed by \*\*133.77%\*\*.

\- Among orders with both actual and estimated delivery dates, \*\*8.11%\*\* were delivered after the estimated date.

\- Average delivery variance versus the estimated date was \*\*-11.18 days\*\*.



\## Visualizations



The project generates six business-focused visualizations:



1\. Monthly Order Volume

2\. Monthly Revenue

3\. Monthly Average Order Value

4\. Top 10 Customer States

5\. Order Status Distribution

6\. Delivery Performance



Charts are stored in:



`04\_Visualizations/`



\## Project Documentation



The analysis generates the following supporting datasets and documentation:



\- `KPI\_Summary.csv`

\- `Monthly\_KPI\_Analysis.csv`

\- `State\_Order\_Analysis.csv`

\- `Order\_Status\_Analysis.csv`

\- `Delivery\_Performance\_Analysis.csv`

\- `Business\_Insights.txt`



These files are stored in:



`05\_Project\_Documentation/`



\## Data Model / Analysis Views



The project creates analysis-ready views including:



\- Order View

\- Order Item View

\- Customer View

\- Product View

\- Payment Order View

\- Review View



The views were validated for correct grain and join behavior before KPI and visualization generation.



\## Quality Assurance Summary



Final validation confirmed:



\- Payment total reconciliation: \*\*PASS\*\*

\- Order View grain: \*\*PASS\*\*

\- Order-item grain preservation: \*\*PASS\*\*

\- Customer grain uniqueness: \*\*PASS\*\*

\- Product grain uniqueness: \*\*PASS\*\*

\- Review grain uniqueness: \*\*PASS\*\*

\- Double-counting protection: \*\*PASS\*\*

\- KPI validation: \*\*PASS\*\*

\- Chart generation: \*\*PASS\*\*

\- Business insights generation: \*\*PASS\*\*



\## Project Structure



```text

Ecommerce\_Python\_Pandas\_Analytics/

│

├── 01\_Data/

│   ├── Raw/

│   └── Cleaned/

│

├── 02\_SQL/

│

├── 03\_Python/

│   ├── batch\_3g\_prepare\_data.py

│   ├── batch\_3h\_kpis.py

│   └── batch\_3i\_charts\_insights.py

│

├── 04\_Visualizations/

│   ├── monthly\_order\_volume.png

│   ├── monthly\_revenue.png

│   ├── monthly\_average\_order\_value.png

│   ├── top\_10\_customer\_states.png

│   ├── order\_status\_distribution.png

│   └── delivery\_performance.png

│

├── 05\_Project\_Documentation/

│   ├── KPI\_Summary.csv

│   ├── Monthly\_KPI\_Analysis.csv

│   ├── State\_Order\_Analysis.csv

│   ├── Order\_Status\_Analysis.csv

│   ├── Delivery\_Performance\_Analysis.csv

│   └── Business\_Insights.txt

│

└── README.md

