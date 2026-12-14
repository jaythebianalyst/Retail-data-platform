
# Retail Data Warehouse – Entity Relationship Diagram (ERD)

## 1. Overview

The Online Retail Data Warehouse uses dimensional modelling and a star-schema design to support business intelligence, reporting and analytical queries.

The warehouse is built with PostgreSQL and dbt, with data flowing from the source database through staging models into analytical dimension and fact tables.

The warehouse contains:

- 7 staging models
- 4 dimension tables
- 2 fact tables
- 1 payment-method mapping seed

## 2. Warehouse Architecture

The data flows through three main layers:

1. Source Layer: Original retail data stored in the Supabase PostgreSQL database.
2. Staging Layer: Seven staging models that prepare and standardise source data.
3. Analytics Layer: Dimension and fact tables used for business reporting and analysis.

## 3. Dimension Tables

| Table | Primary Key | Description |
|---|---|---|
| dim_customers | customer_key | Customer information and attributes |
| dim_products | product_key | Product information, including category details |
| dim_date | date_key | Calendar attributes for date-based analysis |
| dim_addresses | address_key | Customer shipping address information |

### Dimension Design

**dim_customers**
- Surrogate key: `customer_key`
- Source identifier: `customer_id`
- Contains customer names, email, phone, signup date and active status.

**dim_products**
- Surrogate key: `product_key`
- Source identifier: `product_id`
- Contains SKU, product name, prices, category name and category description.
- Category information is denormalised into this dimension through a join with the staging categories model.

**dim_date**
- Key: `date_key`, formatted as YYYYMMDD.
- Contains full date, day, month, month name, quarter, year, weekday and weekend indicator.
- Generated from the minimum to maximum order date in the staging orders model.

**dim_addresses**
- Surrogate key: `address_key`
- Source identifier: `address_id`
- Contains customer address details, including city, state, country and postal code.

## 4. Fact Tables

| Table | Primary Key | Grain | Description |
|---|---|---|---|
| fact_order_items | order_item_id | One row per order item | Sales, quantities, discounts, costs and profit |
| fact_payments | payment_id | One row per payment record | Payment amounts, methods and statuses |

### fact_order_items

This fact table records individual product lines within customer orders.

Foreign keys:
- `customer_key` → `dim_customers.customer_key`
- `product_key` → `dim_products.product_key`
- `date_key` → `dim_date.date_key`
- `address_key` → `dim_addresses.address_key`

Other identifiers:
- `order_item_id`: Unique order-item identifier.
- `order_id`: Source order identifier.

Measures:
- `quantity`
- `unit_price`
- `gross_sales`
- `discount_amount`
- `net_sales`
- `total_cost`
- `profit`

Materialization: Incremental using the delete+insert strategy, with `order_item_id` as the unique key.

### fact_payments

This fact table records individual payment transactions.

Foreign keys:
- `customer_key` → `dim_customers.customer_key`
- `date_key` → `dim_date.date_key`

Other identifiers:
- `payment_id`: Unique payment identifier.
- `order_id`: Source order identifier, retained for analysis.

Attributes:
- `payment_method`
- `payment_category`
- `payment_method_description`
- `payment_status`
- `transaction_ref`
- `paid_at`

Measure:
- `amount`

Materialization: Table.

## 5. Entity Relationship Diagram

```mermaid
erDiagram
    DIM_CUSTOMERS ||--o{ FACT_ORDER_ITEMS : "customer_key"
    DIM_PRODUCTS ||--o{ FACT_ORDER_ITEMS : "product_key"
    DIM_DATE ||--o{ FACT_ORDER_ITEMS : "date_key"
    DIM_ADDRESSES ||--o{ FACT_ORDER_ITEMS : "address_key"

    DIM_CUSTOMERS ||--o{ FACT_PAYMENTS : "customer_key"
    DIM_DATE ||--o{ FACT_PAYMENTS : "date_key"

    DIM_CUSTOMERS {
        string customer_key PK
        int customer_id
        string first_name
        string last_name
        string email
        string phone
        date signup_date
        boolean is_active
    }

    DIM_PRODUCTS {
        string product_key PK
        int product_id
        string sku
        string product_name
        int category_id
        string category_name
        decimal unit_price
        decimal cost_price
        boolean is_active
    }

    DIM_DATE {
        int date_key PK
        date full_date
        int day
        int month
        string month_name
        int quarter
        int year
        string day_name
        int day_of_week
        boolean is_weekend
    }

    DIM_ADDRESSES {
        string address_key PK
        int address_id
        int customer_id
        string address_type
        string city
        string state
        string country
        string postal_code
    }

    FACT_ORDER_ITEMS {
        int order_item_id PK
        int order_id
        string customer_key FK
        string product_key FK
        int date_key FK
        string address_key FK
        int quantity
        decimal unit_price
        decimal discount_pct
        decimal gross_sales
        decimal discount_amount
        decimal net_sales
        decimal total_cost
        decimal profit
    }

    FACT_PAYMENTS {
        int payment_id PK
        int order_id
        string customer_key FK
        int date_key FK
        string payment_method
        string payment_category
        string payment_status
        decimal amount
    }
```

## 6. Important Design Decisions

### Surrogate Keys

Warehouse-specific surrogate keys are generated using the `dbt_utils.generate_surrogate_key` macro for customer, product and address dimensions.

The date dimension uses a date-based integer key in YYYYMMDD format.

### Product Category Denormalisation

Category attributes are included directly in `dim_products` instead of creating a separate category dimension. This simplifies product and category reporting.

### Separate Fact Tables

Order items and payments are stored in separate fact tables because they have different levels of detail.

Joining payment records directly to order-item records can multiply rows and inflate sales totals. Keeping the facts separate avoids this issue.

### Payment Dates

Some payment records have missing `paid_at` values. Their date keys remain NULL rather than assigning an inaccurate date.

### Date Dimension Coverage

The date dimension is generated using the order-date range. Payment records whose dates fall outside that range may not find a matching date key.

### Incremental Loading

The order-item fact table uses incremental processing to avoid rebuilding the entire table on every run.

## 7. Data Modelling Summary

| Component | Implementation |
|---|---|
| Database | PostgreSQL |
| Transformation tool | dbt |
| Modelling approach | Dimensional modelling |
| Schema design | Star schema |
| Staging models | 7 |
| Dimension tables | 4 |
| Fact tables | 2 |
| Mapping seeds | 1 |
| Order-item grain | One row per order item |
| Payment grain | One row per payment record |
04