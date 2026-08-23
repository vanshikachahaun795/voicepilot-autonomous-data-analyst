import pandas as pd

from core.agent import run_agent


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


questions = [
    "How many rows are in the dataset?",
    "What is the average sales?",
    "Show me sales by category"
]


for question in questions:

    print("\n" + "=" * 60)

    print("QUESTION:")
    print(question)

    response = run_agent(
        df,
        question
    )

    print("\nTOOL SELECTED:")
    print(response["tool_plan"])

    print("\nRESULT:")
    print(response["result"])