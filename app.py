
# ==========================================
# CLOUD-BASED DATA ANALYTICS PLATFORM
# MAIN APPLICATION
# ==========================================

import io
import re
from pathlib import Path

import streamlit as st
import pandas as pd

from config import (
    APP_NAME,
    APP_DESCRIPTION,
    PAGE_TITLE,
    PAGE_ICON,
    PAGE_LAYOUT,
    SUPPORTED_FILE_TYPES,
    MAX_PREVIEW_ROWS
)

from modules.data_cleaning import (
    clean_dataset,
    generate_quality_report
)

from modules.data_analysis import (
    prepare_sales_data,
    calculate_sales_kpis,
    get_top_products,
    get_monthly_sales,
    get_customer_insights
)

from modules.visualizations import (
    create_top_products_chart,
    create_monthly_sales_chart,
    create_customer_revenue_chart
)

from modules.supabase_client import (
    list_datasets,
    download_dataset
)


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title=PAGE_TITLE,
    page_icon=PAGE_ICON,
    layout=PAGE_LAYOUT
)


# ==========================================
# 2. APPLICATION HEADER
# ==========================================

st.title(f"📊 {APP_NAME}")

st.write(APP_DESCRIPTION)

st.divider()


# ==========================================
# 3. DATASET SOURCE SELECTION
# ==========================================

st.sidebar.header("Dataset Source")

data_source = st.sidebar.radio(
    "Choose your data source:",
    [
        "Upload from Computer",
        "Supabase Cloud Storage"
    ]
)

uploaded_file = None
active_file = None
active_file_name = None

if data_source == "Upload from Computer":

    st.subheader("Upload Your Dataset")

    uploaded_file = st.file_uploader(
        "Choose a CSV or Excel file",
        type=SUPPORTED_FILE_TYPES
    )

    active_file = uploaded_file

    if uploaded_file is not None:
        active_file_name = uploaded_file.name

else:

    st.subheader("Select Dataset from Supabase")

    try:
        cloud_datasets = list_datasets()

        dataset_names = [
            item["name"]
            for item in cloud_datasets
            if item.get("name")
        ]

        if dataset_names:

            selected_dataset = st.selectbox(
                "Choose a stored dataset:",
                dataset_names
            )

            if st.button(
                "Load Cloud Dataset",
                type="primary"
            ):
                with st.spinner("Downloading dataset from Supabase..."):
                    dataset_bytes = download_dataset(selected_dataset)

                    st.session_state["cloud_dataset_bytes"] = dataset_bytes
                    st.session_state["cloud_dataset_name"] = selected_dataset

                st.success(f"{selected_dataset} downloaded successfully!")

            if (
                st.session_state.get("cloud_dataset_name")
                == selected_dataset
                and "cloud_dataset_bytes" in st.session_state
            ):
                active_file = io.BytesIO(
                    st.session_state["cloud_dataset_bytes"]
                )
                active_file_name = selected_dataset

        else:
            st.info("No datasets found in Supabase Storage.")

    except Exception as e:
        st.error(f"Unable to access Supabase Storage: {e}")


# ==========================================
# 4. LOAD DATASET
# ==========================================

def load_dataset(file, file_name=None):

    file.seek(0)

    if file_name is None:
        file_name = file.name

    extension = Path(file_name).suffix.lower()

    if extension == ".csv":

        return pd.read_csv(
            file,
            encoding="utf-8-sig"
        )

    elif extension in [".xlsx", ".xls"]:

        return pd.read_excel(file)

    else:

        raise ValueError("Unsupported file format")


# ==========================================
# 5. COLUMN DETECTION
# ==========================================

def normalize_column_name(column):

    return re.sub(
        r"[^a-z0-9]",
        "",
        str(column).lower()
    )


def find_column_suggestion(columns, candidates):

    normalized_columns = {
        column: normalize_column_name(column)
        for column in columns
    }

    normalized_candidates = [
        normalize_column_name(candidate)
        for candidate in candidates
    ]

    # First try exact matches in priority order

    for candidate in normalized_candidates:

        for column, normalized in normalized_columns.items():

            if normalized == candidate:
                return column

    # Then try partial matches

    for candidate in normalized_candidates:

        for column, normalized in normalized_columns.items():

            if candidate and candidate in normalized:
                return column

    return None


def suggested_index(columns, candidates):

    suggestion = find_column_suggestion(
        columns,
        candidates
    )

    if suggestion is not None:
        return columns.index(suggestion)

    return 0


# ==========================================
# 6. PROCESS UPLOADED DATASET
# ==========================================

if active_file is not None:

    try:

        # ----------------------------------
        # LOAD DATASET
        # ----------------------------------

        with st.spinner("Loading dataset..."):

            df = load_dataset(active_file, active_file_name)

        if len(df.columns) == 0:

            st.error("The uploaded dataset has no columns.")

            st.stop()

        if df.empty:

            st.error("The uploaded dataset contains no records.")

            st.stop()

        st.success("Dataset uploaded successfully!")

        # ----------------------------------
        # DATA CLEANING OPTIONS
        # ----------------------------------

        st.subheader("Data Cleaning")

        with st.expander("Configure cleaning options"):

            col1, col2, col3 = st.columns(3)

            with col1:

                remove_duplicates = st.checkbox(
                    "Remove duplicates",
                    value=True
                )

            with col2:

                remove_empty_rows = st.checkbox(
                    "Remove empty rows",
                    value=True
                )

            with col3:

                remove_empty_columns = st.checkbox(
                    "Remove empty columns",
                    value=False
                )

        # ----------------------------------
        # CLEAN DATASET
        # ----------------------------------

        cleaned_df, cleaning_summary = clean_dataset(
            df,
            remove_duplicates=remove_duplicates,
            remove_empty_rows=remove_empty_rows,
            remove_empty_columns=remove_empty_columns
        )

        if cleaned_df.empty:

            st.warning(
                "No records remain after cleaning. "
                "Please check your cleaning options."
            )

            st.stop()

        # ----------------------------------
        # DATASET OVERVIEW
        # ----------------------------------

        st.subheader("Dataset Overview")

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "Total Rows",
                f"{df.shape[0]:,}"
            )

        with col2:

            st.metric(
                "Total Columns",
                f"{df.shape[1]:,}"
            )

        with col3:

            st.metric(
                "Duplicates Removed",
                f"{cleaning_summary['Duplicate Rows Removed']:,}"
            )

        st.divider()

        # ----------------------------------
        # DASHBOARD TABS
        # ----------------------------------

        tab1, tab2, tab3 = st.tabs(
            [
                "Data Preview",
                "Data Quality",
                "Sales Analytics"
            ]
        )

        # ==================================
        # TAB 1: DATA PREVIEW
        # ==================================

        with tab1:

            st.subheader("Original Dataset")

            st.dataframe(
                df.head(MAX_PREVIEW_ROWS),
                use_container_width=True
            )

            st.divider()

            st.subheader("Cleaned Dataset")

            st.dataframe(
                cleaned_df.head(MAX_PREVIEW_ROWS),
                use_container_width=True
            )

            # Download cleaned dataset

            cleaned_csv = cleaned_df.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                label="Download Cleaned Dataset",
                data=cleaned_csv,
                file_name="cleaned_dataset.csv",
                mime="text/csv"
            )

        # ==================================
        # TAB 2: DATA QUALITY
        # ==================================

        with tab2:

            st.subheader("Data Quality Report")

            quality_report = generate_quality_report(df)

            st.dataframe(
                quality_report,
                use_container_width=True
            )

            st.divider()

            st.subheader("Cleaning Summary")

            summary_df = pd.DataFrame({

                "Metric": list(cleaning_summary.keys()),

                "Value": list(cleaning_summary.values())

            })

            st.dataframe(
                summary_df,
                use_container_width=True,
                hide_index=True
            )

            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "Remaining Missing Values",
                    f"{cleaning_summary['Remaining Missing Values']:,}"
                )

            with col2:

                st.metric(
                    "Cleaned Rows",
                    f"{cleaning_summary['Cleaned Rows']:,}"
                )

        # ==================================
        # TAB 3: SALES ANALYTICS
        # ==================================

        with tab3:

            st.subheader("Sales Analytics")

            st.write(
                "Select the appropriate columns from your dataset "
                "to generate business analytics."
            )

            columns = cleaned_df.columns.tolist()

            # ----------------------------------
            # SMART COLUMN SUGGESTIONS
            # ----------------------------------

            # Date: Prefer transaction dates over listing dates.

            date_candidates = [
                "invoice_date",
                "order_date",
                "transaction_date",
                "purchase_date",
                "sales_date",
                "date",
                "listing_date",
                "created_at"
            ]

            # Quantity column

            quantity_candidates = [
                "quantity",
                "qty",
                "units_sold",
                "units",
                "sold_quantity"
            ]

            # Price: Prefer discounted selling price.

            price_candidates = [
                "final_price",
                "sale_price",
                "selling_price",
                "discounted_price",
                "unit_price",
                "price",
                "amount"
            ]

            # Product name

            product_candidates = [
                "product_name",
                "description",
                "item_name",
                "product",
                "category",
                "product_id"
            ]

            # Customer identifier

            customer_candidates = [
                "customer_id",
                "customerid",
                "customer",
                "client_id"
            ]

            # Order identifier

            invoice_candidates = [
                "invoice_no",
                "invoice_number",
                "invoiceno",
                "order_id",
                "order_number",
                "orderid",
                "transaction_id",
                "transactionid"
            ]

            # ----------------------------------
            # OPTIONAL COLUMN SELECTION
            # ----------------------------------

            optional_columns = [None] + columns

            def optional_index(suggestion):

                if suggestion in columns:

                    return optional_columns.index(suggestion)

                return 0

            # ----------------------------------
            # COLUMN SELECTION FORM
            # ----------------------------------

            with st.form("sales_analysis_form"):

                col1, col2 = st.columns(2)

                with col1:

                    date_col = st.selectbox(
                        "Date Column",
                        columns,
                        index=suggested_index(
                            columns,
                            date_candidates
                        )
                    )

                    quantity_col = st.selectbox(
                        "Quantity Column",
                        columns,
                        index=suggested_index(
                            columns,
                            quantity_candidates
                        )
                    )

                    price_col = st.selectbox(
                        "Price Column",
                        columns,
                        index=suggested_index(
                            columns,
                            price_candidates
                        )
                    )

                with col2:

                    product_suggestion = find_column_suggestion(
                        columns,
                        product_candidates
                    )

                    customer_suggestion = find_column_suggestion(
                        columns,
                        customer_candidates
                    )

                    invoice_suggestion = find_column_suggestion(
                        columns,
                        invoice_candidates
                    )

                    product_col = st.selectbox(
                        "Product Column",
                        optional_columns,
                        index=optional_index(product_suggestion),
                        format_func=lambda x: (
                            "Not selected"
                            if x is None else str(x)
                        )
                    )

                    customer_col = st.selectbox(
                        "Customer Column",
                        optional_columns,
                        index=optional_index(customer_suggestion),
                        format_func=lambda x: (
                            "Not selected"
                            if x is None else str(x)
                        )
                    )

                    invoice_col = st.selectbox(
                        "Order / Invoice Column",
                        optional_columns,
                        index=optional_index(invoice_suggestion),
                        format_func=lambda x: (
                            "Not selected"
                            if x is None else str(x)
                        )
                    )

                exclude_returns = st.checkbox(
                    "Exclude cancelled invoices and non-positive quantities",
                    value=False
                )

                analyze_button = st.form_submit_button(
                    "Generate Sales Analytics",
                    type="primary"
                )

            # ==================================
            # GENERATE ANALYTICS
            # ==================================

            if analyze_button:

                try:

                    # ----------------------------------
                    # VALIDATE COLUMN SELECTION
                    # ----------------------------------

                    if len({
                        date_col,
                        quantity_col,
                        price_col
                    }) != 3:

                        st.error(
                            "Please select different columns "
                            "for Date, Quantity and Price."
                        )

                        st.stop()

                    # ----------------------------------
                    # PREPARE SALES DATA
                    # ----------------------------------

                    with st.spinner("Processing sales data..."):

                        analysis_df = prepare_sales_data(
                            cleaned_df,
                            date_col=date_col,
                            quantity_col=quantity_col,
                            price_col=price_col,
                            invoice_col=invoice_col,
                            exclude_returns=exclude_returns
                        )

                    if analysis_df.empty:

                        st.warning(
                            "No valid records found. "
                            "Please check your selected columns."
                        )

                        st.stop()

                    # ----------------------------------
                    # CALCULATE SALES KPIs
                    # ----------------------------------

                    kpis = calculate_sales_kpis(
                        analysis_df,
                        quantity_col=quantity_col,
                        invoice_col=invoice_col,
                        customer_col=customer_col
                    )

                    st.divider()

                    st.subheader("Business Performance")

                    # Build available KPIs dynamically.

                    metrics = [

                        (
                            "Total Revenue"
                            if invoice_col is not None
                            else "Estimated Revenue",

                            f"{kpis['Total Revenue']:,.2f}"
                        ),

                        (
                            "Units Sold",
                            f"{kpis['Total Units Sold']:,.0f}"
                        ),

                        (
                            "Total Records",
                            f"{kpis['Total Records']:,}"
                        )

                    ]

                    # Display order metrics only when available.

                    if kpis["Total Orders"] is not None:

                        metrics.append((
                            "Total Orders",
                            f"{kpis['Total Orders']:,}"
                        ))

                    if kpis["Average Order Value"] is not None:

                        metrics.append((
                            "Average Order Value",
                            f"{kpis['Average Order Value']:,.2f}"
                        ))

                    # Display customer metrics only when available.

                    if kpis["Total Customers"] is not None:

                        metrics.append((
                            "Total Customers",
                            f"{kpis['Total Customers']:,}"
                        ))

                    # Display metrics in columns.

                    kpi_columns = st.columns(len(metrics))

                    for column, (label, value) in zip(
                        kpi_columns,
                        metrics
                    ):

                        with column:

                            st.metric(label, value)

                    # ----------------------------------
                    # ANALYTICS WARNINGS
                    # ----------------------------------

                    normalized_date = normalize_column_name(
                        date_col
                    )

                    if "listingdate" in normalized_date:

                        st.info(
                            "You selected a product listing date. "
                            "The monthly chart represents revenue "
                            "estimated by product listing month, "
                            "not actual monthly customer purchases."
                        )

                    if invoice_col is None:

                        st.info(
                            "Order count and Average Order Value "
                            "are unavailable because this dataset "
                            "does not contain a selected order identifier."
                        )

                    st.caption(
                        "Revenue is calculated as Quantity × "
                        f"{price_col}. Amounts use the source "
                        "dataset's price units and currency."
                    )

                    st.divider()

                    # ==================================
                    # TOP-SELLING PRODUCTS
                    # ==================================

                    if product_col is not None:

                        st.subheader("Top-Selling Products")

                        products_df = get_top_products(
                            analysis_df,
                            product_col=product_col,
                            quantity_col=quantity_col
                        )

                        if not products_df.empty:

                            product_chart = create_top_products_chart(
                                products_df,
                                product_col=product_col,
                                quantity_col=quantity_col
                            )

                            st.plotly_chart(
                                product_chart,
                                use_container_width=True
                            )

                            st.dataframe(
                                products_df,
                                use_container_width=True,
                                hide_index=True
                            )

                        else:

                            st.info(
                                "No valid product records available."
                            )

                    # ==================================
                    # MONTHLY REVENUE ANALYSIS
                    # ==================================

                    st.subheader(
                        f"Monthly Revenue by {date_col}"
                    )

                    monthly_df = get_monthly_sales(
                        analysis_df,
                        date_col=date_col,
                        quantity_col=quantity_col
                    )

                    if not monthly_df.empty:

                        monthly_chart = create_monthly_sales_chart(
                            monthly_df,
                            metric_col="Revenue"
                        )

                        monthly_chart.update_layout(
                            title=f"Revenue by {date_col}"
                        )

                        st.plotly_chart(
                            monthly_chart,
                            use_container_width=True
                        )

                        st.dataframe(
                            monthly_df,
                            use_container_width=True,
                            hide_index=True
                        )

                    # ==================================
                    # CUSTOMER INSIGHTS
                    # ==================================

                    if customer_col is not None:

                        st.subheader("Customer Insights")

                        customer_df = get_customer_insights(
                            analysis_df,
                            customer_col=customer_col,
                            invoice_col=invoice_col
                        )

                        if not customer_df.empty:

                            customer_chart = (
                                create_customer_revenue_chart(
                                    customer_df,
                                    customer_col=customer_col
                                )
                            )

                            st.plotly_chart(
                                customer_chart,
                                use_container_width=True
                            )

                            st.dataframe(
                                customer_df.head(20),
                                use_container_width=True,
                                hide_index=True
                            )

                        else:

                            st.info(
                                "No valid customer records available."
                            )

                    # ----------------------------------
                    # DOWNLOAD ANALYTICS
                    # ----------------------------------

                    analytics_csv = analysis_df.to_csv(
                        index=False
                    ).encode("utf-8")

                    st.download_button(
                        label="Download Analysed Dataset",
                        data=analytics_csv,
                        file_name="analysed_dataset.csv",
                        mime="text/csv"
                    )

                    st.success(
                        "Sales analytics generated successfully!"
                    )

                except Exception as e:

                    st.error(
                        f"Unable to generate analytics: {e}"
                    )

    except Exception as e:

        st.error(
            f"Unable to process uploaded dataset: {e}"
        )


else:

    st.info(
        "Upload a CSV or Excel dataset to begin your analysis."
    )
