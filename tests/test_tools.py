import pandas as pd

from core.tools import (
    dataset_summary,
    numerical_summary,
    group_analysis
)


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


print("=" * 50)

print("DATASET SUMMARY")

print(
    dataset_summary(df)
)


print("\n" + "=" * 50)

print("NUMERICAL SUMMARY")

print(
    numerical_summary(
        df,
        "Sales"
    )
)


print("\n" + "=" * 50)

print("GROUP ANALYSIS")

print(
    group_analysis(
        df,
        "Category",
        "Sales"
    )
)