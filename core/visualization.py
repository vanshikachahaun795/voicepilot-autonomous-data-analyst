import plotly.express as px


# =========================================================
# BAR CHART
# =========================================================

def create_bar_chart(
    chart_data,
    x_column,
    y_column,
    title
):
    """
    Create an interactive Plotly bar chart.
    """

    if chart_data is None:

        raise ValueError(
            "No chart data was provided."
        )

    if chart_data.empty:

        raise ValueError(
            "There is no data available to create the chart."
        )

    if x_column not in chart_data.columns:

        raise ValueError(
            f"X-axis column '{x_column}' not found."
        )

    if y_column not in chart_data.columns:

        raise ValueError(
            f"Y-axis column '{y_column}' not found."
        )

    fig = px.bar(
        chart_data,
        x=x_column,
        y=y_column,
        title=title,
        text_auto=".2s"
    )

    fig.update_layout(
        xaxis_title=x_column,
        yaxis_title=y_column,
        template="plotly_white",
        hovermode="x unified"
    )

    fig.update_traces(
        hovertemplate=(
            f"{x_column}: %{{x}}"
            f"<br>{y_column}: %{{y:,.2f}}"
            "<extra></extra>"
        )
    )

    return fig


# =========================================================
# LINE CHART
# =========================================================

def create_line_chart(
    chart_data,
    x_column,
    y_column,
    title
):
    """
    Create an interactive line chart.
    """

    if chart_data is None or chart_data.empty:

        raise ValueError(
            "There is no data available to create the chart."
        )

    if x_column not in chart_data.columns:

        raise ValueError(
            f"X-axis column '{x_column}' not found."
        )

    if y_column not in chart_data.columns:

        raise ValueError(
            f"Y-axis column '{y_column}' not found."
        )

    fig = px.line(
        chart_data,
        x=x_column,
        y=y_column,
        title=title,
        markers=True
    )

    fig.update_layout(
        xaxis_title=x_column,
        yaxis_title=y_column,
        template="plotly_white",
        hovermode="x unified"
    )

    return fig


# =========================================================
# PIE CHART
# =========================================================

def create_pie_chart(
    chart_data,
    label_column,
    value_column,
    title
):
    """
    Create an interactive pie chart.
    """

    if chart_data is None or chart_data.empty:

        raise ValueError(
            "There is no data available to create the chart."
        )

    if label_column not in chart_data.columns:

        raise ValueError(
            f"Label column '{label_column}' not found."
        )

    if value_column not in chart_data.columns:

        raise ValueError(
            f"Value column '{value_column}' not found."
        )

    fig = px.pie(
        chart_data,
        names=label_column,
        values=value_column,
        title=title,
        hole=0.35
    )

    fig.update_layout(
        template="plotly_white"
    )

    return fig


# =========================================================
# SCATTER CHART
# =========================================================

def create_scatter_chart(
    chart_data,
    x_column,
    y_column,
    title
):
    """
    Create an interactive scatter plot.
    """

    if chart_data is None or chart_data.empty:

        raise ValueError(
            "There is no data available to create the chart."
        )

    if x_column not in chart_data.columns:

        raise ValueError(
            f"X-axis column '{x_column}' not found."
        )

    if y_column not in chart_data.columns:

        raise ValueError(
            f"Y-axis column '{y_column}' not found."
        )

    fig = px.scatter(
        chart_data,
        x=x_column,
        y=y_column,
        title=title
    )

    fig.update_layout(
        xaxis_title=x_column,
        yaxis_title=y_column,
        template="plotly_white"
    )

    return fig