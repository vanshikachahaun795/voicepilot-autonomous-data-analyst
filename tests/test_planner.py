import pandas as pd

from core.planner import create_analysis_plan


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


question = "What is the total sales?"

plan = create_analysis_plan(
    question,
    df
)

print("Question:")
print(question)

print("\nAnalysis Plan:")
print(plan)