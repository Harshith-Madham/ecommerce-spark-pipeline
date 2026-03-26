\# E-Commerce Analytics Pipeline



An end-to-end data analytics pipeline built with Apache Spark (PySpark) that processes 500K+ real e-commerce transactions to generate business insights, customer segmentation, and an interactive dashboard.



\## Project Overview



This project demonstrates a production-style data pipeline that:



\- Ingests raw transactional data from a UK-based online retailer (2009-2010)

\- Cleans and validates 525K+ records with structured quality checks

\- Engineers features including RFM scores, customer segments, and time-based metrics

\- Generates business analytics — revenue trends, country performance, top products

\- Produces an interactive dashboard with KPIs, charts, and tables



\## Tech Stack



\- Apache Spark (PySpark) — distributed data processing

\- Python 3 — scripting and orchestration

\- Pandas — data interchange and export

\- Chart.js — interactive dashboard visualizations

\- Git — version control



\## Project Structure



ecommerce-spark-pipeline/

├── src/

│   ├── jobs/

│   │   ├── explore\_data.py        # Step 2: Data exploration

│   │   ├── clean\_data.py          # Step 3: Data cleaning pipeline

│   │   ├── feature\_engineering.py # Step 4: RFM \& business metrics

│   │   └── build\_dashboard.py     # Step 5: Dashboard generation

│   └── utils/

├── data/

│   ├── raw/                       # Original dataset

│   └── processed/                 # Cleaned dataset

├── output/                        # Analytics outputs \& dashboard

├── tests/

├── notebooks/

├── requirements.txt

└── README.md

```



\## Key Results



| Metric | Value |

|--------|-------|

| Total Revenue | £8,831,875 |

| Unique Customers | 4,313 |

| Total Orders | 19,213 |

| Avg Customer Value | £2,048.21 |

| Countries Served | 38 |

| Data Quality (rows cleaned) | 22.4% removal rate |



\## Pipeline Steps



\### 1. Data Exploration

Loaded raw CSV into Spark DataFrame, inspected schema, identified nulls, and profiled data distribution across 8 columns and 525K rows.



\### 2. Data Cleaning

Built a structured cleaning pipeline that:

\- Removed 107K rows with null Customer IDs

\- Filtered 9.8K cancelled orders (Invoice starting with 'C')

\- Removed invalid quantities and prices

\- Added computed TotalAmount column

\- Cast data types for downstream processing



\### 3. Feature Engineering

\- RFM Analysis: Computed Recency, Frequency, and Monetary scores per customer

\- Customer Segmentation: Classified customers into Champion, Loyal, Recent, Potential, and At Risk segments

\- Revenue Analytics: Country-level and monthly revenue aggregations

\- Product Analytics: Top products by revenue and customer reach



\### 4. Interactive Dashboard

Generated a self-contained HTML dashboard with:

\- 4 KPI cards (Revenue, Customers, Orders, Avg Value)

\- Monthly revenue trend (line chart)

\- Top 10 countries by revenue (horizontal bar)

\- Customer segment distribution (doughnut chart)

\- Top 10 products by revenue (horizontal bar)

\- Summary tables with detailed breakdowns



\## How to Run



\### Prerequisites

\- Python 3.10+

\- Java 17 (required for PySpark)





\### Run the Pipeline



python src/jobs/explore\_data.py

python src/jobs/clean\_data.py

python src/jobs/feature\_engineering.py

python src/jobs/build\_dashboard.py





Then open `output/dashboard.html` in browser.



\## Dataset



Online Retail II from the UCI Machine Learning Repository — real transactions from a UK-based online retailer containing 525K+ records across 8 fields including invoices, products, quantities, prices, customer IDs, and countries.



Source: \[UCI ML Repository](https://archive.ics.uci.edu/dataset/502/online+retail+ii)



\## Author

Harshith Madham

