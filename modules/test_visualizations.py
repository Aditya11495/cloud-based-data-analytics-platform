
import pandas as pd

from modules.visualizations import (
    create_top_products_chart,
    create_monthly_sales_chart,
    create_customer_revenue_chart
)


# Sample top products

products = pd.DataFrame({
    "Description": [
        "Mouse",
        "Keyboard",
        "Laptop",
        "Mobile"
    ],
    "Quantity": [7, 3, 3, 1],
    "Revenue": [3500, 3000, 150000, 20000]
})


# Sample monthly sales

monthly_sales = pd.DataFrame({
    "Month": ["2026-01", "2026-02"],
    "Revenue": [122500, 54000],
    "Quantity": [8, 6]
})


# Sample customer insights

customers = pd.DataFrame({
    "CustomerID": [101, 103, 102],
    "Total Revenue": [103500, 50000, 23000],
    "Total Orders": [2, 1, 2]
})


# Create charts

product_chart = create_top_products_chart(
    products,
    product_col="Description",
    quantity_col="Quantity"
)

monthly_chart = create_monthly_sales_chart(
    monthly_sales,
    metric_col="Revenue"
)

customer_chart = create_customer_revenue_chart(
    customers,
    customer_col="CustomerID"
)


# Verify chart objects

# Verify chart objects

# Product chart
assert len(product_chart.data) == 1
assert len(product_chart.data[0].y) == 4

# Monthly sales chart
assert len(monthly_chart.data) == 1
assert len(monthly_chart.data[0].x) == 2

# Customer revenue chart
assert len(customer_chart.data) == 1
assert len(customer_chart.data[0].y) == 3

print("Top products chart created successfully!")
print("Monthly sales chart created successfully!")
print("Customer revenue chart created successfully!")

print("\nAll visualization tests passed!")