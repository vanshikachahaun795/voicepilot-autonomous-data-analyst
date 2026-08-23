import pandas as pd


def calculate_mean(df, column):
    return df[column].mean()


def calculate_sum(df, column):
    return df[column].sum()


def calculate_max(df, column):
    return df[column].max()


def calculate_min(df, column):
    return df[column].min()


def calculate_count(df):
    return len(df)


def get_unique_values(df, column):
    return df[column].nunique()


def analyze_dataset(df):
    """
    Return basic information about the dataset.
    """

    numerical_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = df.select_dtypes(
        include=["object", "category"]
    ).columns.tolist()

    return {
        "rows": len(df),
        "columns": len(df.columns),
        "column_names": df.columns.tolist(),
        "numerical_columns": numerical_columns,
        "categorical_columns": categorical_columns,
        "missing_values": int(
            df.isnull().sum().sum()
        ),
        "duplicate_rows": int(
            df.duplicated().sum()
        )
    }