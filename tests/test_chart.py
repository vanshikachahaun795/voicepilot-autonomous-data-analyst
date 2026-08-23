import pandas as pd

from core.tools import create_chart_data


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


result = create_chart_data(
    df,
    "Category",
    "Sales"
)

print("Chart Data:")
print(result)