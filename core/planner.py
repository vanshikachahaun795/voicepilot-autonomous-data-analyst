import json

from core.llm import ask_gemini


def create_analysis_plan(question, df):

    columns = df.columns.tolist()

    numerical_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = df.select_dtypes(
        include=["object", "category"]
    ).columns.tolist()

    prompt = f"""
You are a data analysis planner.

The user wants to analyze a dataset.

Dataset columns:
{columns}

Numerical columns:
{numerical_columns}

Categorical columns:
{categorical_columns}

User question:
{question}

Create a simple analysis plan.

Allowed operations:

- mean
- sum
- max
- min
- count
- unique_count

Return ONLY valid JSON.

Format:

{{
    "operation": "sum",
    "column": "Sales"
}}

Do not add explanations.
"""

    response = ask_gemini(prompt)

    # Remove possible markdown formatting
    response = response.replace(
        "```json", ""
    ).replace(
        "```", ""
    ).strip()

    plan = json.loads(response)

    return plan