
# Online Retail Data Platform

## About the Project

This project focuses on building a data pipeline for an online retail business.

The idea is to take data stored in a PostgreSQL database, move it into a separate data warehouse, and prepare it for analysis.

I used Python to handle data extraction and loading, including incremental updates, chunk processing, and retry logic to make the pipeline more reliable.

For the transformation stage, I used dbt to organise the data into staging models and analytical tables. I also added data tests to check the quality and consistency of the warehouse data.

The project also includes SQL queries that explore different areas of the business, such as monthly sales, product performance, customer value, payment success rates, and customer purchasing patterns.

The goal was to put together a complete workflow and understand how data moves from a source database into a warehouse where it can be used for reporting and business analysis.

## Project Objectives

The main objectives of this project are to:

- Extract data from the retail PostgreSQL database and load it into a separate data warehouse.
- Build a Python ETL pipeline that supports both initial and incremental data loading.
- Handle large tables through chunk processing and include retry mechanisms for failed operations.
- Use dbt to clean, transform, and organise data into staging and analytical models.
- Create fact and dimension tables for easier business analysis.
- Apply data quality tests to check for missing values, duplicates, and invalid relationships.
- Write SQL queries to answer key business questions about the retail business.

## Tools and Technologies

The following tools were used to build the project:

| Tool | Purpose |
|---|---|
| Python | Data extraction and loading |
| PostgreSQL | Source database and data warehouse |
| Supabase | Hosted PostgreSQL source database |
| Pandas | Reading and processing data in chunks |
| SQLAlchemy | Database connections and data loading |
| dbt Core | Data transformation, testing, and documentation |
| dbt-utils | Additional dbt macros |
| SQL | Data transformation and business analysis |
| Git and GitHub | Version control and project storage |
| VS Code | Development environment |

## Project Architecture

The project follows a simple data flow:

```text
Supabase PostgreSQL (Source Database)
             |
             v
      Python ETL Pipeline
             |
             v
   PostgreSQL Data Warehouse
             |
             v
       Staging Layer
             |
             v
      dbt Transformations
             |
             v
      Analytics Layer
             |
             v
      SQL Business Analysis
```

The pipeline starts by extracting data from the source database hosted on Supabase.

Python handles the extraction and loading process. It supports full and incremental loads, processes large tables in chunks, and includes retry logic for connection failures.

The extracted data is loaded into the staging schema of the warehouse. From there, dbt transforms the data and builds the analytical models used for business analysis.

The final analytics layer contains dimension and fact tables that make it easier to query and understand the retail data.

## Project Structure

```text
Retail-data-platform/
|
+-- docs/
|   +-- data_quality.md
|   +-- dbt_lineage.png
|   +-- dbt_lineage_payments.png
|   +-- warehouse_erd.md
|
+-- retail_analytics/
|   +-- models/
|   |   +-- staging/
|   |   +-- marts/
|   +-- seeds/
|   +-- tests/
|   +-- dbt_project.yml
|   +-- packages.yml
|
+-- sql/
|   +-- analysis_queries.sql
|   +-- warehouse_ddl.sql
|
+-- src/
|   +-- config.py
|   +-- db.py
|   +-- extract.py
|   +-- load.py
|   +-- logger.py
|   +-- main.py
|   +-- retry.py
|   +-- watermark.py
|
+-- logs/
+-- .gitignore
+-- requirements.txt
+-- README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/jaythebianalyst/Retail-data-platform.git
cd Retail-data-platform
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs the Python dependencies, including dbt Core's PostgreSQL adapter.

### 4. Configure Environment Variables

Create a `.env` file in the project root and add the following variables:

```env
# Supabase source database
DB_HOST=
DB_PORT=5432
DB_NAME=
DB_USER=
DB_PASSWORD=

# Local warehouse database
WH_DB_HOST=
WH_DB_PORT=5432
WH_DB_NAME=
WH_DB_USER=
WH_DB_PASSWORD=
```

Replace the empty values with your database connection details.

Keep your database credentials private. Do not commit your `.env` file to GitHub.

### 5. Run the Python ETL Pipeline

From the project root, run:

```bash
python -m src.main
```

This starts the extraction and loading process.

### 6. Run dbt Transformations

Move into the dbt project directory:

```bash
cd retail_analytics
```

Install dbt packages:

```bash
dbt deps
```

This installs the packages specified in `packages.yml`, including dbt-utils.

Run the models:

```bash
dbt run
```

Run the data quality tests:

```bash
dbt test
```

Generate dbt documentation:

```bash
dbt docs generate
```

## SQL Business Analysis

I used SQL to answer five business questions using data from the retail warehouse.

### 1. Monthly Revenue Performance

- Compared monthly revenue across 2026.
- Used the `LAG()` window function to compare each month with the previous month.
- October recorded the highest revenue in the period analysed.
- December's figures cover only part of the month, so the comparison should be treated with caution.

### 2. Top-Selling Products by Category

- Identified the five highest-performing products in each category.
- Compared product sales across the different categories.
- The Smart Watch in Electronics recorded the highest sales value overall.

### 3. Customer Lifetime Value

- Calculated customer lifetime value using recorded net sales.
- Grouped customers into Gold, Silver and Bronze tiers using `NTILE(3)`.
- The highest-value customer recorded ₦622,750 across eight orders.
- Six customers had no qualifying purchases.

### 4. Payment Success Rate

- Compared payment outcomes across different payment methods.
- Calculated success rates using payment attempts.
- Pay on Delivery had the highest success rate at 79.55%.
- Card payments recorded the lowest success rate at 75.26%.

### 5. New vs Returning Customers

- Compared new and returning customers each month.
- Classified customers based on their first qualifying purchase, rather than their registration date.
- October recorded the highest number of active customers and returning customers.
- February recorded the highest number of new customers.

The SQL queries used for this analysis are available in `sql/analysis_queries.sql`.

## Data Quality and Testing

I carried out data quality checks to make sure the data loaded into the warehouse was consistent and suitable for analysis.

### Checks Performed

- **Uniqueness:** Checked for duplicate IDs across the seven source tables.
- **Relationships:** Checked whether records in related tables had matching records.
- **Null values:** Reviewed missing values in important fields, including payment timestamps.
- **dbt tests:** Added tests for uniqueness, not-null values, relationships and accepted values.

### Results

- All seven source tables passed the duplicate ID checks.
- Customer, product, category, address and order relationships were checked.
- 15 orders had no matching order items. These records were left unchanged.
- 302 payment records had no `paid_at` timestamp.
- The dbt test suite completed with 45 passing tests, 0 warnings and 0 errors.

I documented the checks, findings and observations in `docs/data_quality.md`.

No source records were modified or deleted during these checks.

## Project Documentation

The project includes additional documentation to explain the warehouse design and data quality checks.

- **[Warehouse ERD](docs/warehouse_erd.md):** Shows the relationships between the staging models, fact tables and dimension tables.
- **[Data Quality Report](docs/data_quality.md):** Contains the data quality checks, results and issues identified during the project.
- **[Order Items Model Lineage](docs/dbt_lineage.png):** Shows the dbt model dependencies for the order items fact table.
- **[Payments Model Lineage](docs/dbt_lineage_payments.png):** Shows the dbt model dependencies for the payments fact table.

## Project Status and Key Learnings

The main parts of the data platform have been completed, including the Python ETL pipeline, PostgreSQL warehouse, dbt transformations, data quality tests and SQL business analysis.

Working on this project has helped me gain practical experience with:

- Extracting and loading data from PostgreSQL databases using Python.
- Building full and incremental ETL processes.
- Handling data in chunks and managing failed operations with retry logic.
- Designing fact and dimension tables for a retail data warehouse.
- Using dbt to transform data and run automated data quality tests.
- Writing SQL queries to answer business questions.
- Documenting data models, pipeline processes and test results.

This project is part of my journey into data engineering and building practical data solutions.
