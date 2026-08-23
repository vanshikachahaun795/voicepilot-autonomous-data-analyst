import json
import re

from core.llm import ask_gemini

from core.tools import (
    dataset_summary,
    numerical_summary,
    group_analysis,
    top_bottom_analysis,
    trend_analysis,
    correlation_analysis,
    create_chart_data
)

from core.visualization import create_bar_chart


# =========================================================
# JSON CLEANER
# =========================================================

def clean_json_response(response):

    if not response:
        raise ValueError("Empty response from AI.")

    response = str(response).strip()

    response = response.replace("```json", "")
    response = response.replace("```", "")
    response = response.strip()

    match = re.search(
        r"\{.*\}",
        response,
        re.DOTALL
    )

    if match:
        response = match.group(0)

    return response


# =========================================================
# COLUMN HELPERS
# =========================================================

def normalize(text):
    return re.sub(
        r"[^a-z0-9]",
        "",
        str(text).lower()
    )


def find_column(question, columns):

    question_lower = question.lower()

    # -----------------------------------------------------
    # 1. Exact column name
    # -----------------------------------------------------

    for column in columns:

        if str(column).lower() in question_lower:

            return column

    # -----------------------------------------------------
    # 2. Normalized exact match
    # -----------------------------------------------------

    normalized_question = normalize(question)

    for column in columns:

        normalized_column = normalize(column)

        if normalized_column and normalized_column in normalized_question:

            return column

    # -----------------------------------------------------
    # 3. Aliases
    # -----------------------------------------------------

    aliases = {

        "sales": [
            "sales",
            "sale",
            "revenue",
            "income",
            "turnover"
        ],

        "profit": [
            "profit",
            "profits",
            "earning",
            "earnings"
        ],

        "quantity": [
            "quantity",
            "qty",
            "units"
        ],

        "discount": [
            "discount",
            "discounts"
        ],

        "category": [
            "category",
            "categories"
        ],

        "region": [
            "region",
            "regions",
            "area"
        ],

        "segment": [
            "segment",
            "segments"
        ],

        "product": [
            "product",
            "products",
            "item",
            "items"
        ],

        "customer": [
            "customer",
            "customers",
            "client",
            "clients"
        ],

        "city": [
            "city",
            "cities"
        ],

        "state": [
            "state",
            "states"
        ],

        "country": [
            "country",
            "countries"
        ]
    }

    for column in columns:

        column_lower = str(column).lower()

        for key, words in aliases.items():

            if key in column_lower:

                for word in words:

                    if word in question_lower:

                        return column

    return None


# =========================================================
# FIND DATE COLUMN
# =========================================================

def find_date_column(df):

    # First look at actual datetime columns

    datetime_columns = (
        df.select_dtypes(
            include=["datetime", "datetimetz"]
        )
        .columns
        .tolist()
    )

    if datetime_columns:

        return datetime_columns[0]

    # Then look for date-like column names

    date_keywords = [
        "date",
        "time",
        "month",
        "year",
        "day"
    ]

    for column in df.columns:

        column_lower = str(column).lower()

        if any(
            word in column_lower
            for word in date_keywords
        ):

            return column

    return None


# =========================================================
# LOCAL TOOL SELECTION
# =========================================================

def local_choose_tool(question, df):

    q = question.lower()

    columns = df.columns.tolist()

    numerical_columns = (
        df.select_dtypes(
            include="number"
        )
        .columns
        .tolist()
    )

    categorical_columns = (
        df.select_dtypes(
            include=["object", "category"]
        )
        .columns
        .tolist()
    )

    # =====================================================
    # DATASET SUMMARY
    # =====================================================

    if any(
        word in q
        for word in [
            "overview",
            "dataset overview",
            "dataset information",
            "how many rows",
            "how many columns",
            "number of rows",
            "number of columns",
            "missing values",
            "missing data",
            "duplicates",
            "duplicate rows"
        ]
    ):

        return {
            "tool": "dataset_summary"
        }


    # =====================================================
    # CORRELATION
    # =====================================================

    if any(
        word in q
        for word in [
            "correlation",
            "correlate",
            "relationship between",
            "related to"
        ]
    ):

        if len(numerical_columns) >= 2:

            column1 = find_column(
                q,
                numerical_columns
            )

            column2 = None

            if column1:

                remaining = [
                    col
                    for col in numerical_columns
                    if col != column1
                ]

                column2 = find_column(
                    q,
                    remaining
                )

            if column1 is None:

                column1 = numerical_columns[0]

            if column2 is None:

                column2 = next(
                    (
                        col
                        for col in numerical_columns
                        if col != column1
                    ),
                    numerical_columns[1]
                )

            return {
                "tool": "correlation_analysis",
                "column1": column1,
                "column2": column2
            }


    # =====================================================
    # TREND / TIME ANALYSIS
    # =====================================================

    if any(
        word in q
        for word in [
            "trend",
            "over time",
            "monthly",
            "month",
            "yearly",
            "year",
            "daily",
            "weekly",
            "by date"
        ]
    ):

        date_column = find_date_column(df)

        value_column = find_column(
            q,
            numerical_columns
        )

        if (
            date_column is not None
            and numerical_columns
        ):

            if value_column is None:

                value_column = numerical_columns[0]

            return {
                "tool": "trend_analysis",
                "date_column": date_column,
                "value_column": value_column
            }


    # =====================================================
    # TOP ANALYSIS
    # =====================================================

    if any(
        word in q
        for word in [
            "top",
            "highest",
            "best",
            "maximum",
            "max",
            "most"
        ]
    ):

        if (
            categorical_columns
            and numerical_columns
        ):

            group_column = find_column(
                q,
                categorical_columns
            )

            value_column = find_column(
                q,
                numerical_columns
            )

            if group_column is None:

                group_column = categorical_columns[0]

            if value_column is None:

                value_column = numerical_columns[0]

            match = re.search(
                r"top\s+(\d+)",
                q
            )

            n = (
                int(match.group(1))
                if match
                else 5
            )

            return {
                "tool": "top_bottom_analysis",
                "group_column": group_column,
                "value_column": value_column,
                "n": n,
                "mode": "top"
            }


    # =====================================================
    # BOTTOM ANALYSIS
    # =====================================================

    if any(
        word in q
        for word in [
            "bottom",
            "lowest",
            "worst",
            "minimum",
            "min",
            "least"
        ]
    ):

        if (
            categorical_columns
            and numerical_columns
        ):

            group_column = find_column(
                q,
                categorical_columns
            )

            value_column = find_column(
                q,
                numerical_columns
            )

            if group_column is None:

                group_column = categorical_columns[0]

            if value_column is None:

                value_column = numerical_columns[0]

            match = re.search(
                r"bottom\s+(\d+)",
                q
            )

            n = (
                int(match.group(1))
                if match
                else 5
            )

            return {
                "tool": "top_bottom_analysis",
                "group_column": group_column,
                "value_column": value_column,
                "n": n,
                "mode": "bottom"
            }


    # =====================================================
    # CHART / VISUALIZATION
    # =====================================================

    if any(
        word in q
        for word in [
            "chart",
            "graph",
            "plot",
            "visualize",
            "visualization",
            "show graph",
            "show chart"
        ]
    ):

        if (
            categorical_columns
            and numerical_columns
        ):

            group_column = find_column(
                q,
                categorical_columns
            )

            value_column = find_column(
                q,
                numerical_columns
            )

            if group_column is None:

                group_column = categorical_columns[0]

            if value_column is None:

                value_column = numerical_columns[0]

            return {
                "tool": "create_chart",
                "group_column": group_column,
                "value_column": value_column,
                "title": (
                    f"{value_column} by "
                    f"{group_column}"
                )
            }


    # =====================================================
    # GROUP ANALYSIS
    # =====================================================

    if any(
        word in q
        for word in [
            " by ",
            " per ",
            "group",
            "category",
            "region",
            "segment",
            "state",
            "city",
            "country"
        ]
    ):

        if (
            categorical_columns
            and numerical_columns
        ):

            group_column = find_column(
                q,
                categorical_columns
            )

            value_column = find_column(
                q,
                numerical_columns
            )

            if group_column is None:

                group_column = categorical_columns[0]

            if value_column is None:

                value_column = numerical_columns[0]

            return {
                "tool": "group_analysis",
                "group_column": group_column,
                "value_column": value_column
            }


    # =====================================================
    # SIMPLE NUMERICAL QUESTION
    # =====================================================

    if numerical_columns:

        column = find_column(
            q,
            numerical_columns
        )

        if column is None:

            column = numerical_columns[0]

        return {
            "tool": "numerical_summary",
            "column": column
        }


    # =====================================================
    # NOTHING FOUND
    # =====================================================

    raise ValueError(
        "I could not determine how to analyze this question."
    )


# =========================================================
# GEMINI TOOL SELECTION
# =========================================================

def choose_tool(question, df):

    # -----------------------------------------------------
    # ALWAYS TRY LOCAL FIRST
    # -----------------------------------------------------

    try:

        local_plan = local_choose_tool(
            question,
            df
        )

        if local_plan:

            local_plan["source"] = "Local"

            return local_plan

    except Exception:

        pass


    # -----------------------------------------------------
    # GEMINI FALLBACK
    # -----------------------------------------------------

    columns = df.columns.tolist()

    numerical_columns = (
        df.select_dtypes(
            include="number"
        )
        .columns
        .tolist()
    )

    categorical_columns = (
        df.select_dtypes(
            include=["object", "category"]
        )
        .columns
        .tolist()
    )


    prompt = f"""
You are VoicePilot, an autonomous data analyst.

Dataset columns:
{columns}

Numerical columns:
{numerical_columns}

Categorical columns:
{categorical_columns}

User question:
{question}

Choose exactly ONE tool.

Available tools:

dataset_summary
numerical_summary
group_analysis
top_bottom_analysis
trend_analysis
correlation_analysis
create_chart

Rules:

1. Use numerical_summary for total, average, mean,
   median, minimum or maximum of ONE numerical column.

2. Use group_analysis when the user asks for a
   numerical value grouped by a categorical column.

3. Use top_bottom_analysis when the user asks for
   highest, lowest, top, bottom, best or worst groups.

4. Use trend_analysis for time-based questions.

5. Use correlation_analysis for relationships between
   numerical columns.

6. Use create_chart when the user explicitly asks for
   a chart, graph or visualization.

7. Use dataset_summary for dataset information.

Return ONLY JSON.

Examples:

{{"tool":"numerical_summary","column":"Sales"}}

{{"tool":"group_analysis",
"group_column":"Category",
"value_column":"Sales"}}

{{"tool":"top_bottom_analysis",
"group_column":"Category",
"value_column":"Profit",
"n":5,
"mode":"top"}}

{{"tool":"trend_analysis",
"date_column":"Order Date",
"value_column":"Sales"}}

{{"tool":"correlation_analysis",
"column1":"Sales",
"column2":"Profit"}}

{{"tool":"create_chart",
"group_column":"Category",
"value_column":"Sales",
"title":"Sales by Category"}}

{{"tool":"dataset_summary"}}
"""


    try:

        response = ask_gemini(
            prompt
        )

        response = clean_json_response(
            response
        )

        plan = json.loads(
            response
        )

        if "tool" not in plan:

            raise ValueError(
                "AI did not select a tool."
            )

        plan["source"] = "Gemini"

        return plan


    except Exception as e:

        error_message = str(e)

        # -------------------------------------------------
        # API QUOTA FALLBACK
        # -------------------------------------------------

        if (
            "429" in error_message
            or "RESOURCE_EXHAUSTED"
            in error_message
            or "quota"
            in error_message.lower()
        ):

            plan = local_choose_tool(
                question,
                df
            )

            plan["source"] = "Local Fallback"

            return plan

        raise


# =========================================================
# VALIDATE TOOL PLAN
# =========================================================

def validate_tool_plan(
    tool_plan,
    df
):

    tool = tool_plan.get(
        "tool"
    )

    valid_tools = [
        "dataset_summary",
        "numerical_summary",
        "group_analysis",
        "top_bottom_analysis",
        "trend_analysis",
        "correlation_analysis",
        "create_chart"
    ]

    if tool not in valid_tools:

        raise ValueError(
            f"Invalid tool selected: {tool}"
        )


    columns = df.columns.tolist()


    if tool == "numerical_summary":

        column = tool_plan.get(
            "column"
        )

        if column not in columns:

            raise ValueError(
                f"Invalid numerical column: {column}"
            )


    elif tool == "group_analysis":

        group_column = tool_plan.get(
            "group_column"
        )

        value_column = tool_plan.get(
            "value_column"
        )

        if group_column not in columns:

            raise ValueError(
                f"Invalid group column: {group_column}"
            )

        if value_column not in columns:

            raise ValueError(
                f"Invalid value column: {value_column}"
            )


    elif tool == "top_bottom_analysis":

        group_column = tool_plan.get(
            "group_column"
        )

        value_column = tool_plan.get(
            "value_column"
        )

        if group_column not in columns:

            raise ValueError(
                f"Invalid group column: {group_column}"
            )

        if value_column not in columns:

            raise ValueError(
                f"Invalid value column: {value_column}"
            )


    elif tool == "trend_analysis":

        date_column = tool_plan.get(
            "date_column"
        )

        value_column = tool_plan.get(
            "value_column"
        )

        if date_column not in columns:

            raise ValueError(
                f"Invalid date column: {date_column}"
            )

        if value_column not in columns:

            raise ValueError(
                f"Invalid value column: {value_column}"
            )


    elif tool == "correlation_analysis":

        column1 = tool_plan.get(
            "column1"
        )

        column2 = tool_plan.get(
            "column2"
        )

        if column1 not in columns:

            raise ValueError(
                f"Invalid column: {column1}"
            )

        if column2 not in columns:

            raise ValueError(
                f"Invalid column: {column2}"
            )


# =========================================================
# EXECUTE TOOL
# =========================================================

def execute_tool(
    df,
    tool_plan
):

    validate_tool_plan(
        tool_plan,
        df
    )

    tool = tool_plan.get(
        "tool"
    )


    # -----------------------------------------------------
    # DATASET SUMMARY
    # -----------------------------------------------------

    if tool == "dataset_summary":

        return dataset_summary(
            df
        )


    # -----------------------------------------------------
    # NUMERICAL SUMMARY
    # -----------------------------------------------------

    elif tool == "numerical_summary":

        return numerical_summary(
            df,
            tool_plan["column"]
        )


    # -----------------------------------------------------
    # GROUP ANALYSIS
    # -----------------------------------------------------

    elif tool == "group_analysis":

        return group_analysis(
            df,
            tool_plan["group_column"],
            tool_plan["value_column"]
        )


    # -----------------------------------------------------
    # TOP / BOTTOM
    # -----------------------------------------------------

    elif tool == "top_bottom_analysis":

        return top_bottom_analysis(
            df,
            tool_plan["group_column"],
            tool_plan["value_column"],
            tool_plan.get(
                "n",
                5
            ),
            tool_plan.get(
                "mode",
                "top"
            )
        )


    # -----------------------------------------------------
    # TREND
    # -----------------------------------------------------

    elif tool == "trend_analysis":

        return trend_analysis(
            df,
            tool_plan["date_column"],
            tool_plan["value_column"]
        )


    # -----------------------------------------------------
    # CORRELATION
    # -----------------------------------------------------

    elif tool == "correlation_analysis":

        return correlation_analysis(
            df,
            tool_plan["column1"],
            tool_plan["column2"]
        )


    # -----------------------------------------------------
    # CHART
    # -----------------------------------------------------

    elif tool == "create_chart":

        chart_data = create_chart_data(
            df,
            tool_plan["group_column"],
            tool_plan["value_column"]
        )

        return create_bar_chart(
            chart_data,
            tool_plan["group_column"],
            tool_plan["value_column"],
            tool_plan.get(
                "title",
                "Data Analysis Chart"
            )
        )


    raise ValueError(
        f"Unknown tool: {tool}"
    )


# =========================================================
# LOCAL INSIGHT GENERATOR
# =========================================================

def local_insight(
    question,
    tool_plan,
    result
):

    tool = tool_plan.get(
        "tool"
    )


    # -----------------------------------------------------
    # DATASET SUMMARY
    # -----------------------------------------------------

    if tool == "dataset_summary":

        return (
            f"The dataset contains "
            f"{result['rows']:,} rows and "
            f"{result['columns']:,} columns. "
            f"There are "
            f"{result['missing_values']:,} missing values "
            f"and "
            f"{result['duplicate_rows']:,} duplicate rows."
        )


    # -----------------------------------------------------
    # NUMERICAL SUMMARY
    # -----------------------------------------------------

    if tool == "numerical_summary":

        column = result["column"]

        return (
            f"The average {column} is "
            f"{result['mean']:,.2f}. "
            f"The total is "
            f"{result['sum']:,.2f}. "
            f"The minimum is "
            f"{result['min']:,.2f} and the maximum is "
            f"{result['max']:,.2f}. "
            f"The median is "
            f"{result['median']:,.2f}."
        )


    # -----------------------------------------------------
    # GROUP ANALYSIS
    # -----------------------------------------------------

    if tool == "group_analysis":

        if not result:

            return (
                "No grouped results were found."
            )

        highest = max(
            result,
            key=result.get
        )

        lowest = min(
            result,
            key=result.get
        )

        total = sum(
            result.values()
        )

        return (
            f"{highest} has the highest total "
            f"with {result[highest]:,.2f}. "
            f"{lowest} has the lowest total "
            f"with {result[lowest]:,.2f}. "
            f"The combined total is "
            f"{total:,.2f}."
        )


    # -----------------------------------------------------
    # TOP / BOTTOM
    # -----------------------------------------------------

    if tool == "top_bottom_analysis":

        if not result:

            return (
                "No results were found."
            )

        first = next(
            iter(result)
        )

        mode = tool_plan.get(
            "mode",
            "top"
        )

        if mode == "top":

            return (
                f"The highest-ranked result is "
                f"{first} with "
                f"{result[first]:,.2f}."
            )

        return (
            f"The lowest-ranked result is "
            f"{first} with "
            f"{result[first]:,.2f}."
        )


    # -----------------------------------------------------
    # CORRELATION
    # -----------------------------------------------------

    if tool == "correlation_analysis":

        correlation = result[
            "correlation"
        ]

        if correlation >= 0.7:

            strength = "strong positive"

        elif correlation >= 0.3:

            strength = "moderate positive"

        elif correlation <= -0.7:

            strength = "strong negative"

        elif correlation <= -0.3:

            strength = "moderate negative"

        else:

            strength = "weak"

        return (
            f"The correlation between "
            f"{result['column1']} and "
            f"{result['column2']} is "
            f"{correlation:.2f}, indicating a "
            f"{strength} relationship."
        )


    # -----------------------------------------------------
    # TREND
    # -----------------------------------------------------

    if tool == "trend_analysis":

        if not result:

            return (
                "No time-based results were found."
            )

        values = list(
            result.values()
        )

        if len(values) >= 2:

            first_value = values[0]
            last_value = values[-1]

            change = (
                last_value
                - first_value
            )

            if change > 0:

                direction = "increased"

            elif change < 0:

                direction = "decreased"

            else:

                direction = "remained stable"

            return (
                f"The analyzed value "
                f"{direction} from "
                f"{first_value:,.2f} to "
                f"{last_value:,.2f}."
            )

        return (
            "The trend analysis was completed."
        )


    # -----------------------------------------------------
    # CHART
    # -----------------------------------------------------

    if tool == "create_chart":

        return (
            "The requested visualization "
            "was created successfully."
        )


    return (
        "The analysis was completed successfully."
    )


# =========================================================
# MAIN AGENT
# =========================================================

def run_agent(
    df,
    question
):

    if df is None:

        raise ValueError(
            "No dataset was provided."
        )


    if df.empty:

        raise ValueError(
            "The uploaded dataset is empty."
        )


    if not question or not str(question).strip():

        raise ValueError(
            "Please provide a question."
        )


    question = str(
        question
    ).strip()


    # =====================================================
    # STEP 1: CHOOSE TOOL
    # =====================================================

    tool_plan = choose_tool(
        question,
        df
    )


    # =====================================================
    # STEP 2: EXECUTE TOOL
    # =====================================================

    result = execute_tool(
        df,
        tool_plan
    )


    # =====================================================
    # STEP 3: GENERATE INSIGHT
    # =====================================================

    insight = local_insight(
        question,
        tool_plan,
        result
    )


    # =====================================================
    # FINAL RESPONSE
    # =====================================================

    return {
        "tool_plan": tool_plan,
        "result": result,
        "insight": insight
    }