
import pandas as pd

from modules.data_cleaning import (
    validate_dataframe,
    generate_quality_report,
    clean_dataset
)


# Sample dataset containing quality issues

data = {
    "Customer": ["A", "B", "C", "C", "   ", None],
    "Product": ["Laptop", "Mobile", "Tablet", "Tablet", "", None],
    "Quantity": [2, 1, None, None, None, None],
    "Revenue": [1000, 500, 300, 300, None, None]
}

df = pd.DataFrame(data)

print("\nORIGINAL DATASET")
print(df)

# Generate quality report

print("\nDATA QUALITY REPORT")

quality_report = generate_quality_report(df)

print(quality_report)

# Clean dataset

cleaned_df, summary = clean_dataset(df)

print("\nCLEANED DATASET")

print(cleaned_df)

print("\nCLEANING SUMMARY")

for key, value in summary.items():
    print(f"{key}: {value}")
