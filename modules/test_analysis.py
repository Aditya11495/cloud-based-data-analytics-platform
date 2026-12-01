
import pandas as pd

from modules.data_analysis import (
    prepare_sales_data,
    calculate_sales_kpis,
    get_top_products,
    get_monthly_sales,
    get_customer_insights
)


# Sample e-commerce dataset

data = {

    "InvoiceNo": [
        "1001", "1001", "1002",
        "1003", "1004", "1004"
    ],

    "Description": [
        "Laptop", "Mouse", "Mobile",
        "Laptop", "Keyboard", "Mouse"
    ],

    "Quantity": [
        2, 5, 1, 1, 3, 2
    ],

    "InvoiceDate": [
        "2026-01-05",
        "2026-01-05",
        "2026-01-15",
        "2026-02-10",
        "2026-02-15",
        "2026-02-15"
    ],

    "UnitPrice": [
        50000, 500, 20000,
        50000, 1000, 500
    ],

    "CustomerID": [
        101, 101, 102, 103, 102, 101
    ]

}

df = pd.DataFrame(data)


# Prepare sales data

analysis_df = prepare_sales_data(
    df,
    date_col="InvoiceDate",
    quantity_col="Quantity",
    price_col="UnitPrice",
    invoice_col="InvoiceNo"
)


# Calculate KPIs

kpis = calculate_sales_kpis(
    analysis_df,
    quantity_col="Quantity",
    invoice_col="InvoiceNo",
    customer_col="CustomerID"
)

print("\n========== SALES KPIs ==========")

for key, value in kpis.items():
    print(f"{key}: {value}")


# Top-selling products

print("\n========== TOP PRODUCTS ==========")

top_products = get_top_products(
    analysis_df,
    product_col="Description",
    quantity_col="Quantity"
)

print(top_products)


# Monthly sales

print("\n========== MONTHLY SALES ==========")

monthly_sales = get_monthly_sales(
    analysis_df,
    date_col="InvoiceDate",
    quantity_col="Quantity"
)

print(monthly_sales)


# Customer insights

print("\n========== CUSTOMER INSIGHTS ==========")

customer_insights = get_customer_insights(
    analysis_df,
    customer_col="CustomerID",
    invoice_col="InvoiceNo"
)

print(customer_insights)
