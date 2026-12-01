
# ==========================================
# CLOUD-BASED DATA ANALYTICS PLATFORM
# DATA ANALYSIS MODULE
# ==========================================

import pandas as pd


# ------------------------------------------
# 1. VALIDATE REQUIRED COLUMNS
# ------------------------------------------

def validate_sales_columns(
    df,
    date_col,
    quantity_col,
    price_col,
    product_col=None,
    customer_col=None,
    invoice_col=None
):

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a Pandas DataFrame.")

    if df.empty:
        raise ValueError("Dataset is empty.")

    required_columns = [
        date_col,
        quantity_col,
        price_col
    ]

    optional_columns = [
        product_col,
        customer_col,
        invoice_col
    ]

    required_columns += [
        col for col in optional_columns
        if col is not None
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Required columns not found: {missing_columns}"
        )


# ------------------------------------------
# 2. PREPARE SALES DATA
# ------------------------------------------

def prepare_sales_data(
    df,
    date_col,
    quantity_col,
    price_col,
    invoice_col=None,
    exclude_returns=False
):

    validate_sales_columns(
        df,
        date_col,
        quantity_col,
        price_col,
        invoice_col=invoice_col
    )

    # Create a copy to preserve original data

    data = df.copy()

    # Convert date column into datetime

    data[date_col] = pd.to_datetime(
        data[date_col],
        errors="coerce"
    )

    # Convert quantity into numeric values

    data[quantity_col] = pd.to_numeric(
        data[quantity_col],
        errors="coerce"
    )

    # Convert price into numeric values

    data[price_col] = pd.to_numeric(
        data[price_col],
        errors="coerce"
    )

    # Remove records with invalid dates or numeric values

    data = data.dropna(
        subset=[
            date_col,
            quantity_col,
            price_col
        ]
    )

    # Optionally exclude returns and cancelled transactions

    if exclude_returns:

        if invoice_col is not None:

            cancelled = (
                data[invoice_col]
                .astype("string")
                .str.startswith("C", na=False)
            )

            data = data[~cancelled]

        # Remove zero and negative quantities

        data = data[data[quantity_col] > 0]

        # Remove negative prices

        data = data[data[price_col] >= 0]

    # Calculate revenue

    data["Revenue"] = (
        data[quantity_col] * data[price_col]
    )

    return data


# ------------------------------------------
# 3. CALCULATE SALES KPIs
# ------------------------------------------

def calculate_sales_kpis(
    df,
    quantity_col,
    invoice_col=None,
    customer_col=None
):

    if "Revenue" not in df.columns:
        raise ValueError("Revenue column is missing.")

    if quantity_col not in df.columns:
        raise ValueError(
            f"Quantity column not found: {quantity_col}"
        )

    # Total revenue

    total_revenue = df["Revenue"].sum()

    # Total units sold

    total_units = df[quantity_col].sum()

    # Total records

    total_records = len(df)

    # Calculate orders only when an order ID exists

    if invoice_col is not None:

        if invoice_col not in df.columns:
            raise ValueError(
                f"Invoice column not found: {invoice_col}"
            )

        total_orders = df[invoice_col].nunique()

        average_order_value = (
            total_revenue / total_orders
            if total_orders > 0 else None
        )

    else:

        # Do not assume one row represents one order

        total_orders = None

        average_order_value = None

    # Calculate unique customers

    if customer_col is not None:

        if customer_col not in df.columns:
            raise ValueError(
                f"Customer column not found: {customer_col}"
            )

        total_customers = df[customer_col].nunique()

    else:

        total_customers = None

    # Return all calculated KPIs

    return {

        "Total Revenue": round(
            float(total_revenue), 2
        ),

        "Total Units Sold": float(total_units),

        "Total Orders": (
            int(total_orders)
            if total_orders is not None else None
        ),

        "Total Customers": (
            int(total_customers)
            if total_customers is not None else None
        ),

        "Average Order Value": (
            round(float(average_order_value), 2)
            if average_order_value is not None else None
        ),

        "Total Records": int(total_records)

    }


# ------------------------------------------
# 4. FIND TOP-SELLING PRODUCTS
# ------------------------------------------

def get_top_products(
    df,
    product_col,
    quantity_col,
    top_n=10
):

    if product_col not in df.columns:
        raise ValueError(
            f"Product column not found: {product_col}"
        )

    if quantity_col not in df.columns:
        raise ValueError(
            f"Quantity column not found: {quantity_col}"
        )

    if "Revenue" not in df.columns:
        raise ValueError("Revenue column is missing.")

    if top_n < 1:
        raise ValueError("top_n must be at least 1.")

    products = (

        df.dropna(subset=[product_col])

        .groupby(product_col)

        .agg({

            quantity_col: "sum",

            "Revenue": "sum"

        })

        .reset_index()

        # Primary ranking: quantity sold
        # Secondary ranking: revenue generated

        .sort_values(
            by=[quantity_col, "Revenue"],
            ascending=[False, False],
            kind="stable"
        )

        .head(top_n)

    )

    return products


# ------------------------------------------
# 5. CALCULATE MONTHLY SALES TRENDS
# ------------------------------------------

def get_monthly_sales(
    df,
    date_col,
    quantity_col
):

    if date_col not in df.columns:
        raise ValueError(
            f"Date column not found: {date_col}"
        )

    if quantity_col not in df.columns:
        raise ValueError(
            f"Quantity column not found: {quantity_col}"
        )

    if "Revenue" not in df.columns:
        raise ValueError("Revenue column is missing.")

    data = df.copy()

    # Ensure date column is in datetime format

    data[date_col] = pd.to_datetime(
        data[date_col],
        errors="coerce"
    )

    data = data.dropna(subset=[date_col])

    # Extract year and month

    data["Month"] = (
        data[date_col]
        .dt.to_period("M")
        .astype(str)
    )

    # Group data by month

    monthly_sales = (

        data.groupby("Month")

        .agg({

            "Revenue": "sum",

            quantity_col: "sum"

        })

        .reset_index()

        .sort_values("Month")

    )

    return monthly_sales


# ------------------------------------------
# 6. GENERATE CUSTOMER INSIGHTS
# ------------------------------------------

def get_customer_insights(
    df,
    customer_col,
    invoice_col=None
):

    if customer_col not in df.columns:
        raise ValueError(
            f"Customer column not found: {customer_col}"
        )

    if "Revenue" not in df.columns:
        raise ValueError("Revenue column is missing.")

    data = df.dropna(
        subset=[customer_col]
    )

    # Customer-level analysis with order information

    if invoice_col is not None:

        if invoice_col not in data.columns:
            raise ValueError(
                f"Invoice column not found: {invoice_col}"
            )

        customer_data = (

            data.groupby(customer_col)

            .agg({

                "Revenue": "sum",

                invoice_col: "nunique"

            })

            .reset_index()

            .rename(columns={

                "Revenue": "Total Revenue",

                invoice_col: "Total Orders"

            })

        )

    # Customer-level analysis without order information

    else:

        customer_data = (

            data.groupby(customer_col)

            .agg({

                "Revenue": "sum"

            })

            .reset_index()

            .rename(columns={

                "Revenue": "Total Revenue"

            })

        )

    # Rank customers by total revenue

    customer_data = customer_data.sort_values(
        "Total Revenue",
        ascending=False
    )

    return customer_data.reset_index(drop=True)
