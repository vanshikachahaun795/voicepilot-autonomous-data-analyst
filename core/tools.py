import pandas as pd
import numpy as np


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def validate_column(df, column):
    """Check whether a column exists."""

    if column not in df.columns:
        raise ValueError(
            f"Column '{column}' not found in dataset."
        )


def validate_numeric_column(df, column):
    """Check whether a column exists and is numerical."""

    validate_column(df, column)

    if not pd.api.types.is_numeric_dtype(df[column]):
        raise ValueError(
            f"Column '{column}' must be numerical."
        )


def clean_number(value):
    """Convert pandas/numpy numeric values safely."""

    if pd.isna(value):
        return 0.0

    return float(value)


# =========================================================
# DATASET SUMMARY
# =========================================================

def dataset_summary(df):
    """
    Return basic information about the dataset.
    """

    if df is None:
        raise ValueError(
            "Dataset is None."
        )

    return {
        "rows": int(df.shape[0]),

        "columns": int(df.shape[1]),

        "columns_list": [
            str(column)
            for column in df.columns
        ],

        "missing_values": int(
            df.isnull()
            .sum()
            .sum()
        ),

        "duplicate_rows": int(
            df.duplicated()
            .sum()
        ),

        "numerical_columns": [
            str(column)
            for column in df.select_dtypes(
                include="number"
            ).columns
        ],

        "categorical_columns": [
            str(column)
            for column in df.select_dtypes(
                include=[
                    "object",
                    "category"
                ]
            ).columns
        ]
    }


# =========================================================
# NUMERICAL SUMMARY
# =========================================================

def numerical_summary(df, column):
    """
    Calculate statistics for a numerical column.
    """

    validate_numeric_column(
        df,
        column
    )

    series = (
        pd.to_numeric(
            df[column],
            errors="coerce"
        )
        .dropna()
    )

    if series.empty:

        raise ValueError(
            f"Column '{column}' contains no valid numerical values."
        )

    return {
        "column": column,

        "count": int(
            series.count()
        ),

        "mean": clean_number(
            series.mean()
        ),

        "sum": clean_number(
            series.sum()
        ),

        "min": clean_number(
            series.min()
        ),

        "max": clean_number(
            series.max()
        ),

        "median": clean_number(
            series.median()
        ),

        "std": clean_number(
            series.std()
        ) if len(series) > 1 else 0.0
    }


# =========================================================
# GROUP ANALYSIS
# =========================================================

def group_analysis(
    df,
    group_column,
    value_column
):
    """
    Group data by a categorical column
    and calculate total numerical value.
    """

    validate_column(
        df,
        group_column
    )

    validate_numeric_column(
        df,
        value_column
    )

    temp = df[
        [group_column, value_column]
    ].copy()

    # Remove rows where grouping column is missing

    temp = temp.dropna(
        subset=[group_column]
    )

    if temp.empty:

        return {}

    result = (
        temp.groupby(
            group_column,
            dropna=False
        )[value_column]
        .sum()
        .sort_values(
            ascending=False
        )
    )

    return {
        str(key): clean_number(value)
        for key, value in result.items()
    }


# =========================================================
# TOP / BOTTOM N
# =========================================================

def top_bottom_analysis(
    df,
    group_column,
    value_column,
    n=5,
    mode="top"
):
    """
    Find top or bottom N groups.
    """

    validate_column(
        df,
        group_column
    )

    validate_numeric_column(
        df,
        value_column
    )

    # Make sure n is valid

    try:

        n = int(n)

    except Exception:

        n = 5

    if n <= 0:

        n = 5

    # Only allow top/bottom

    mode = str(
        mode
    ).lower()

    if mode not in [
        "top",
        "bottom"
    ]:

        mode = "top"

    temp = df[
        [group_column, value_column]
    ].copy()

    temp = temp.dropna(
        subset=[group_column]
    )

    if temp.empty:

        return {}

    grouped = (
        temp.groupby(
            group_column
        )[value_column]
        .sum()
    )

    if mode == "top":

        grouped = grouped.sort_values(
            ascending=False
        )

    else:

        grouped = grouped.sort_values(
            ascending=True
        )

    grouped = grouped.head(
        n
    )

    return {
        str(key): clean_number(value)
        for key, value in grouped.items()
    }


# =========================================================
# TREND ANALYSIS
# =========================================================

def trend_analysis(
    df,
    date_column,
    value_column
):
    """
    Analyze a numerical value over time.

    Default granularity:
    Monthly
    """

    validate_column(
        df,
        date_column
    )

    validate_numeric_column(
        df,
        value_column
    )

    temp = df[
        [date_column, value_column]
    ].copy()

    # Convert date

    temp[date_column] = pd.to_datetime(
        temp[date_column],
        errors="coerce"
    )

    # Convert numeric values

    temp[value_column] = pd.to_numeric(
        temp[value_column],
        errors="coerce"
    )

    # Remove invalid rows

    temp = temp.dropna(
        subset=[
            date_column,
            value_column
        ]
    )

    if temp.empty:

        raise ValueError(
            f"No valid date/value pairs found for "
            f"'{date_column}' and '{value_column}'."
        )

    # Monthly aggregation

    result = (
        temp.groupby(
            temp[date_column].dt.to_period("M")
        )[value_column]
        .sum()
        .sort_index()
    )

    result.index = result.index.astype(
        str
    )

    return {
        str(key): clean_number(value)
        for key, value in result.items()
    }


# =========================================================
# CORRELATION
# =========================================================

def correlation_analysis(
    df,
    column1,
    column2
):
    """
    Calculate Pearson correlation between
    two numerical columns.
    """

    validate_numeric_column(
        df,
        column1
    )

    validate_numeric_column(
        df,
        column2
    )

    temp = df[
        [column1, column2]
    ].copy()

    temp[column1] = pd.to_numeric(
        temp[column1],
        errors="coerce"
    )

    temp[column2] = pd.to_numeric(
        temp[column2],
        errors="coerce"
    )

    temp = temp.dropna()

    if len(temp) < 2:

        raise ValueError(
            "Not enough valid data to calculate correlation."
        )

    correlation = temp[
        column1
    ].corr(
        temp[column2]
    )

    if pd.isna(correlation):

        correlation = 0.0

    return {
        "column1": column1,

        "column2": column2,

        "correlation": clean_number(
            correlation
        ),

        "sample_size": int(
            len(temp)
        )
    }


# =========================================================
# CHART DATA
# =========================================================

def create_chart_data(
    df,
    group_column,
    value_column
):
    """
    Create aggregated data for visualization.
    """

    validate_column(
        df,
        group_column
    )

    validate_numeric_column(
        df,
        value_column
    )

    temp = df[
        [group_column, value_column]
    ].copy()

    temp = temp.dropna(
        subset=[group_column]
    )

    if temp.empty:

        return pd.DataFrame(
            columns=[
                group_column,
                value_column
            ]
        )

    chart_data = (
        temp.groupby(
            group_column
        )[value_column]
        .sum()
        .reset_index()
        .sort_values(
            value_column,
            ascending=False
        )
    )

    return chart_data


# =========================================================
# DATA QUALITY DETAILS
# =========================================================

def missing_value_analysis(df):
    """
    Detailed missing-value analysis.
    """

    result = []

    for column in df.columns:

        missing = int(
            df[column].isnull().sum()
        )

        percentage = (
            missing / len(df) * 100
            if len(df) > 0
            else 0
        )

        result.append({
            "column": str(column),

            "missing_values": missing,

            "missing_percentage": round(
                percentage,
                2
            )
        })

    return result


# =========================================================
# COLUMN SUMMARY
# =========================================================

def column_summary(df):
    """
    Return useful information about every column.
    """

    result = []

    for column in df.columns:

        series = df[column]

        result.append({

            "column": str(column),

            "data_type": str(
                series.dtype
            ),

            "missing_values": int(
                series.isnull().sum()
            ),

            "unique_values": int(
                series.nunique(
                    dropna=True
                )
            ),

            "is_numeric": bool(
                pd.api.types.is_numeric_dtype(
                    series
                )
            )
        })

    return result