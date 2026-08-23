import pandas as pd

from core.analysis_engine import (
    calculate_mean,
    calculate_sum,
    calculate_max,
    calculate_min,
    analyze_dataset
)


# Test dataset

data = {
    "Sales": [100, 200, 300, 400],
    "Profit": [10, 20, 30, 40],
    "Category": [
        "A",
        "B",
        "A",
        "B"
    ]
}

df = pd.DataFrame(data)


print("Mean Sales:")
print(calculate_mean(df, "Sales"))

print("\nTotal Sales:")
print(calculate_sum(df, "Sales"))

print("\nMaximum Profit:")
print(calculate_max(df, "Profit"))

print("\nMinimum Profit:")
print(calculate_min(df, "Profit"))

print("\nDataset Information:")
print(analyze_dataset(df))