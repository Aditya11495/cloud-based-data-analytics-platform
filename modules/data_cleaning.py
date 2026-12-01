
# ==========================================
# CLOUD-BASED DATA ANALYTICS PLATFORM
# DATA CLEANING MODULE
# ==========================================

import pandas as pd


# ------------------------------------------
# 1. Validate Dataset
# ------------------------------------------

def validate_dataframe(df):

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a Pandas DataFrame.")

    if df.shape[1] == 0:
        raise ValueError("Dataset does not contain any columns.")

    return True


# ------------------------------------------
# 2. Generate Data Quality Report
# ------------------------------------------

def generate_quality_report(df):

    validate_dataframe(df)

    missing_values = df.isnull().sum()

    quality_report = pd.DataFrame({

        "Column": df.columns.astype(str),

        "Data Type": df.dtypes.astype(str).values,

        "Missing Values": missing_values.values,

        "Missing Percentage": (
            df.isnull().mean().values * 100
        ).round(2),

        "Unique Values": df.nunique(dropna=True).values

    })

    return quality_report


# ------------------------------------------
# 3. Clean Dataset
# ------------------------------------------

def clean_dataset(
    df,
    remove_duplicates=True,
    remove_empty_rows=True,
    remove_empty_columns=False
):

    validate_dataframe(df)

    # Create a copy to preserve original dataset
    cleaned_df = df.copy()

    initial_rows = len(cleaned_df)
    initial_columns = len(cleaned_df.columns)

    initial_missing = int(cleaned_df.isnull().sum().sum())

    # Step 1: Convert whitespace-only cells into missing values

    text_columns = cleaned_df.select_dtypes(
        include=["object", "string"]
    ).columns

    for column in text_columns:

        cleaned_df[column] = cleaned_df[column].replace(
            r"^\s*$",
            pd.NA,
            regex=True
        )

    final_missing = int(cleaned_df.isnull().sum().sum())

    blank_cells_converted = final_missing - initial_missing

    # Step 2: Remove completely empty rows

    empty_rows_removed = 0

    if remove_empty_rows:

        empty_rows_removed = int(
            cleaned_df.isnull().all(axis=1).sum()
        )

        cleaned_df = cleaned_df.dropna(how="all")

    # Step 3: Remove completely empty columns (optional)

    empty_columns_removed = 0

    if remove_empty_columns and len(cleaned_df) > 0:

        empty_columns = cleaned_df.columns[
            cleaned_df.isnull().all(axis=0)
        ]

        empty_columns_removed = len(empty_columns)

        cleaned_df = cleaned_df.drop(columns=empty_columns)

    # Step 4: Remove duplicate records

    duplicates_removed = 0

    if remove_duplicates:

        duplicates_removed = int(cleaned_df.duplicated().sum())

        cleaned_df = cleaned_df.drop_duplicates()

    # Step 5: Generate cleaning summary

    cleaning_summary = {

        "Original Rows": initial_rows,

        "Original Columns": initial_columns,

        "Blank Cells Converted": blank_cells_converted,

        "Empty Rows Removed": empty_rows_removed,

        "Empty Columns Removed": empty_columns_removed,

        "Duplicate Rows Removed": duplicates_removed,

        "Cleaned Rows": len(cleaned_df),

        "Cleaned Columns": len(cleaned_df.columns),

        "Remaining Missing Values": int(
            cleaned_df.isnull().sum().sum()
        )

    }

    return cleaned_df, cleaning_summary
