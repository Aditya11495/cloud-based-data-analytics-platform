
# ==========================================
# CLOUD-BASED DATA ANALYTICS PLATFORM
# VISUALIZATION MODULE
# ==========================================

import pandas as pd
import plotly.express as px


# ------------------------------------------
# 1. Validate Chart Data
# ------------------------------------------

def validate_chart_data(df, required_columns):

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a Pandas DataFrame.")

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Chart data is missing columns: {missing_columns}"
        )


# ------------------------------------------
# 2. Top-Selling Products Chart
# ------------------------------------------

def create_top_products_chart(
    products_df,
    product_col,
    quantity_col
):

    validate_chart_data(
        products_df,
        [product_col, quantity_col]
    )

    chart_data = products_df.sort_values(
        quantity_col,
        ascending=True
    )

    fig = px.bar(
        chart_data,
        x=quantity_col,
        y=product_col,
        orientation="h",
        title="Top-Selling Products",
        text=quantity_col,
        labels={
            product_col: "Product",
            quantity_col: "Units Sold"
        }
    )

    fig.update_traces(
        texttemplate="%{text:,.0f}",
        textposition="outside",
        cliponaxis=False
    )

    fig.update_layout(
        height=450,
        xaxis_title="Units Sold",
        yaxis_title="Product"
    )

    return fig


# ------------------------------------------
# 3. Monthly Sales Trend Chart
# ------------------------------------------

def create_monthly_sales_chart(
    monthly_df,
    metric_col="Revenue"
):

    validate_chart_data(
        monthly_df,
        ["Month", metric_col]
    )

    chart_data = monthly_df.sort_values("Month")

    fig = px.line(
        chart_data,
        x="Month",
        y=metric_col,
        markers=True,
        title=f"Monthly {metric_col} Trend",
        labels={
            "Month": "Month",
            metric_col: metric_col
        }
    )

    fig.update_layout(
        height=450,
        xaxis_title="Month",
        yaxis_title=metric_col
    )

    return fig


# ------------------------------------------
# 4. Customer Revenue Chart
# ------------------------------------------

def create_customer_revenue_chart(
    customer_df,
    customer_col,
    top_n=10
):

    validate_chart_data(
        customer_df,
        [customer_col, "Total Revenue"]
    )

    chart_data = (
        customer_df.nlargest(
            top_n,
            "Total Revenue"
        )
        .copy()
    )

    chart_data[customer_col] = (
        chart_data[customer_col].astype(str)
    )

    chart_data = chart_data.sort_values(
        "Total Revenue",
        ascending=True
    )

    fig = px.bar(
        chart_data,
        x="Total Revenue",
        y=customer_col,
        orientation="h",
        title=f"Top {top_n} Customers by Revenue",
        text="Total Revenue",
        labels={
            customer_col: "Customer ID",
            "Total Revenue": "Revenue"
        }
    )

    fig.update_traces(
        texttemplate="%{text:,.2f}",
        textposition="outside",
        cliponaxis=False
    )

    fig.update_layout(
        height=450,
        xaxis_title="Revenue",
        yaxis_title="Customer"
    )

    return fig
