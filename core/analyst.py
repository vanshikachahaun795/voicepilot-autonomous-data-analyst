from core.planner import create_analysis_plan

from core.analysis_engine import (
    calculate_mean,
    calculate_sum,
    calculate_max,
    calculate_min,
    calculate_count,
    get_unique_values
)

from core.llm import ask_gemini


def execute_plan(df, plan):

    operation = plan.get("operation")
    column = plan.get("column")

    if operation == "mean":
        return calculate_mean(df, column)

    elif operation == "sum":
        return calculate_sum(df, column)

    elif operation == "max":
        return calculate_max(df, column)

    elif operation == "min":
        return calculate_min(df, column)

    elif operation == "count":
        return calculate_count(df)

    elif operation == "unique_count":
        return get_unique_values(df, column)

    else:
        raise ValueError(
            f"Unsupported operation: {operation}"
        )


def generate_final_answer(question, plan, result):

    prompt = f"""
You are a professional data analyst.

User question:
{question}

Analysis performed:
{plan}

Actual result:
{result}

Explain the result clearly in simple language.

Rules:
- Do not invent any information.
- Use only the provided result.
- Keep the answer concise.
- Mention the relevant column when useful.
"""

    return ask_gemini(prompt)


def analyze_question(df, question):

    # 1. Create analysis plan
    plan = create_analysis_plan(
        question,
        df
    )

    # 2. Execute analysis
    result = execute_plan(
        df,
        plan
    )

    # 3. Generate natural-language answer
    answer = generate_final_answer(
        question,
        plan,
        result
    )

    return {
        "question": question,
        "plan": plan,
        "result": result,
        "answer": answer
    }