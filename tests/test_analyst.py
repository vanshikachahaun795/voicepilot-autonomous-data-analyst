import pandas as pd

from core.analyst import analyze_question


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
    "What is the total sales?",
    "What is the average profit?",
    "What is the highest sales?",
    "What is the lowest profit?"
]


for question in questions:

    print("\n" + "=" * 60)

    response = analyze_question(
        df,
        question
    )

    print("Question:")
    print(response["question"])

    print("\nPlan:")
    print(response["plan"])

    print("\nActual Result:")
    print(response["result"])

    print("\n🤖 AI Answer:")
    print(response["answer"])