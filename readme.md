# Sales and Inventory Data Pipeline (ETL & SQL)

##  Project Overview
This project is a complete Data Pipeline (ETL) analyzing retail and warehouse sales. Raw data from a CSV file was cleaned, processed using Python (Pandas). The processed dataset was then loaded into an SQLite database to perform SQL analytics using Window Functions and Common Table Expressions (CTEs).

##  ETL & Feature Engineering (Python)
Before querying the database, the data underwent several transformations:
* **Standardization:** Column names were lowercased and stripped of spaces. Null values were handled appropriately (e.g., assigning "Corrections" to missing suppliers).
* **Safe Warehouse Margin Calculation:** Calculated the ratio of warehouse sales to total sales. Conditional logic was implemented to prevent critical division-by-zero errors.
* **Seasonality Flag:** Developed an advanced aggregation logic using multi-level `.groupby()` to tag a product as "seasonal" (True/False) if over 70% of its total annual sales occurred in a single, specific season.

## Business Insights (SQL Results)
Based on the SQL queries, the following key business insights were extracted:

1. **B2B vs B2C Structure:** The analysis revealed that the `KEGS` category has an average warehouse margin of 1.0 (100%). This confirms the business nature of this product type – it is sold exclusively through the wholesale/B2B channel (to pubs/restaurants) with zero retail sales.
2. **Warehouse Volume Leaders:** The TOP 3 products breakdown by item type proves the absolute dominance of `BEER` in wholesale volume. The top beer products generate around 90k-110k in sales, whereas the top wines or liquors only reach 3k-4k.
3. **Month-over-Month (MoM) Dynamics:** The `LAG()` window function query exposed a massive post-holiday drop in sales of **-24.6% in January 2018** compared to December 2017, highlighting the company's strong dependency on the holiday season.
4. **Year-over-Year (YoY) Data Anomaly:** The query comparing 2018 vs 2017 supplier revenue showed "drops" of 70-90% for hundreds of partners. However, cross-referencing the database timeline proved that the dataset only contains data for January and February of 2018. While mathematically correct, the direct YoY comparison requires this crucial context to avoid business misinterpretation.
5. **Market Dominance:** Month-by-month supplier rankings identified two main giants sustaining the revenue: `CROWN IMPORTS` and `MILLER BREWING COMPANY`, who consistently swapped the #1 spot throughout late 2017 and early 2018.
