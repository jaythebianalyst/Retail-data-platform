
# Data Quality Report

## 1. Introduction

This report documents the data profiling and quality checks performed on the seven source tables in the Supabase PostgreSQL `shop` schema.

The purpose of these checks is to assess data uniqueness, examine relationships between tables, identify potential data-quality issues, and understand the reliability of the source data before building the data warehouse.

## 2. Source Database Overview

The source database contains seven tables:

- addresses
- categories
- customers
- order_items
- orders
- payments
- products

## 3. Uniqueness Checks

All seven source tables were checked for duplicate values in their respective ID columns.

| Table | Total Rows | Unique IDs | Duplicates |
|---|---:|---:|---:|
| addresses | 465 | 465 | 0 |
| categories | 8 | 8 | 0 |
| customers | 310 | 310 | 0 |
| order_items | 3,651 | 3,651 | 0 |
| orders | 1,500 | 1,500 | 0 |
| payments | 1,583 | 1,583 | 0 |
| products | 48 | 48 | 0 |

**Result:** No duplicate IDs were identified in the tested ID columns.

## 4. Relationship and Referential Integrity Checks

Relationships between the source tables were examined using SQL `LEFT JOIN` queries to identify records with missing references.

### 4.1 Orders -> Customers

- Total orders: 1,500
- Matched customers: 1,500
- Unmatched customers: 0

**Result:** All orders reference existing customers.

### 4.2 Orders -> Order Items

- Total orders: 1,500
- Orders with items: 1,485
- Orders without items: 15

**Result:** Fifteen orders have no corresponding order-item records.

#### Investigation of Orders Without Items

Further investigation revealed:

- All 15 orders have a total amount of 0.00.
- None has an associated payment record.
- Thirteen have a completed status, including one recorded as `Completed` with a capital C.
- Two have a shipped status.

These records have been flagged for further investigation. Their underlying cause has not yet been established.

No source records were modified or deleted.

### 4.3 Order Items -> Products

- Total order items: 3,651
- Matched products: 3,651
- Unmatched products: 0

**Result:** All order items reference existing products.

### 4.4 Products -> Categories

- Total products: 48
- Matched categories: 48
- Unmatched categories: 0

**Result:** All products reference existing categories.

### 4.5 Addresses -> Customers

- Total addresses: 465
- Matched customers: 465
- Unmatched customers: 0

**Result:** All addresses reference existing customers.

### 4.6 Orders -> Addresses

- Total orders: 1,500
- Orders with shipping addresses: 1,500
- Orders without shipping addresses: 0
- Matched addresses: 1,500
- Unmatched addresses: 0

**Result:** All orders reference existing shipping addresses.

### 4.7 Payments -> Orders

- Total payments: 1,583
- Matched orders: 1,583
- Unmatched orders: 0

**Result:** All payment records reference existing orders.

### 4.8 Payments -> Payment Dates

- Total payment records: 1,583
- Payments with missing `paid_at`: 302
- Payments with a populated `paid_at`: 1,281

**Result:** 302 payment records have no payment timestamp. These records cannot be assigned a matching date key in the date dimension and therefore retain NULL `date_key` values.

This is a source-data limitation, and no dates were artificially assigned.

## 5. Database Constraint Inspection

The `information_schema.table_constraints` inspection returned zero declared table constraints in the `shop` schema.

Candidate primary-key columns were independently checked for uniqueness, and all seven tested ID columns had zero duplicates.

Relationships between tables were also independently validated through data profiling queries.

**Note:** The absence of declared table constraints means the database does not expose formal table constraints through the inspection performed. The successful data checks do not replace formally declared primary and foreign key constraints.

## 6. Summary of Findings

| Quality Check | Finding | Status |
|---|---|---|
| ID uniqueness | No duplicate IDs in seven tables | Passed |
| Orders -> Customers | 1,500 matched | Passed |
| Orders -> Order Items | 15 orders without items | Exception |
| Order Items -> Products | 3,651 matched | Passed |
| Products -> Categories | 48 matched | Passed |
| Addresses -> Customers | 465 matched | Passed |
| Orders -> Addresses | 1,500 matched | Passed |
| Payments -> Orders | 1,583 matched | Passed |
| Payment dates | 302 missing payment timestamps | Exception |
| Constraint inspection | Zero declared table constraints found | Observation |

## 7. Warehouse Data Quality Validation

After building the staging and analytical models, the dbt test suite was executed.

| Validation | Result |
|---|---:|
| Total dbt tests | 45 |
| Passed | 45 |
| Warnings | 0 |
| Failed | 0 |

The tests covered uniqueness, not-null constraints, relationships and accepted values across the staging models, analytical models and payment-method mapping seed.

**Result:** All 45 dbt tests passed successfully.

## 8. Conclusion

The source data profiling exercise identified no duplicate values in the tested ID columns and no unmatched references in six of the seven tested relationships.

Two data-quality exceptions were documented:

1. Fifteen orders have no corresponding order items, no associated payment records, and a total amount of 0.00.
2. Three hundred and two payment records have missing `paid_at` timestamps.

The source database also returned zero declared table constraints through the inspection performed.

Despite these observations, all 45 dbt data quality tests passed successfully, demonstrating that the implemented staging and analytical models satisfy their defined validation rules.

These findings provide an understanding of the source data quality and guide subsequent extraction, staging, transformation, and data validation activities.

No source data was modified or deleted during this profiling exercise.
