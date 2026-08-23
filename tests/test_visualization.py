import pandas as pd

from core.tools import create_chart_data
from core.visualization import create_bar_chart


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


# Create chart data

chart_data = create_chart_data(
    df,
    "Category",
    "Sales"
)


print("Chart Data:")
print(chart_data)


# Create chart

fig = create_bar_chart(
    chart_data,
    "Category",
    "Sales",
    "Sales by Category"
)


print("\nChart created successfully!")

print(
    "Figure type:",
    type(fig)
)