import pandas as pd
import streamlit as st
import plotly.express as px


def show_dashboard(df):

    st.divider()
    st.header("📊 Interactive Data Dashboard")

    st.write(
        """
        Automatically explore your dataset using interactive
        charts and statistical visualizations.
        """
    )

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = df.select_dtypes(
        exclude="number"
    ).columns.tolist()


    # =====================================================
    # BASIC KPI CARDS
    # =====================================================

    st.subheader("📌 Dataset KPIs")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Records",
        f"{len(df):,}"
    )

    col2.metric(
        "Numeric Columns",
        len(numeric_columns)
    )

    col3.metric(
        "Categorical Columns",
        len(categorical_columns)
    )


    # =====================================================
    # CATEGORY ANALYSIS
    # =====================================================

    if categorical_columns:

        st.subheader("📊 Category Distribution")

        category_column = st.selectbox(
            "Select categorical column",
            categorical_columns,
            key="category_dashboard"
        )

        category_counts = (
            df[category_column]
            .fillna("Missing")
            .astype(str)
            .value_counts()
            .reset_index()
        )

        category_counts.columns = [
            category_column,
            "Count"
        ]

        fig = px.bar(
            category_counts,
            x=category_column,
            y="Count",
            title=f"Distribution of {category_column}"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )


    # =====================================================
    # NUMERIC DISTRIBUTION
    # =====================================================

    if numeric_columns:

        st.subheader("📈 Numeric Distribution")

        numeric_column = st.selectbox(
            "Select numeric column",
            numeric_columns,
            key="numeric_dashboard"
        )

        fig = px.histogram(
            df,
            x=numeric_column,
            title=f"Distribution of {numeric_column}",
            marginal="box"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )


    # =====================================================
    # CATEGORY VS NUMERIC
    # =====================================================

    if categorical_columns and numeric_columns:

        st.subheader("💰 Category vs Numeric Analysis")

        col1, col2 = st.columns(2)

        with col1:

            group_column = st.selectbox(
                "Group by",
                categorical_columns,
                key="group_dashboard"
            )

        with col2:

            value_column = st.selectbox(
                "Analyze",
                numeric_columns,
                key="value_dashboard"
            )

        grouped_data = (
            df.groupby(
                group_column,
                dropna=False
            )[value_column]
            .mean()
            .reset_index()
        )

        grouped_data[group_column] = (
            grouped_data[group_column]
            .fillna("Missing")
            .astype(str)
        )

        fig = px.bar(
            grouped_data,
            x=group_column,
            y=value_column,
            title=(
                f"Average {value_column} "
                f"by {group_column}"
            )
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )


    # =====================================================
    # SCATTER PLOT
    # =====================================================

    if len(numeric_columns) >= 2:

        st.subheader("🔬 Relationship Analysis")

        col1, col2 = st.columns(2)

        with col1:

            x_column = st.selectbox(
                "X Axis",
                numeric_columns,
                index=0,
                key="scatter_x"
            )

        with col2:

            default_y = (
                1
                if len(numeric_columns) > 1
                else 0
            )

            y_column = st.selectbox(
                "Y Axis",
                numeric_columns,
                index=default_y,
                key="scatter_y"
            )

        fig = px.scatter(
            df,
            x=x_column,
            y=y_column,
            title=(
                f"{x_column} vs {y_column}"
            ),
            hover_data=df.columns.tolist()
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )


    # =====================================================
    # CORRELATION MATRIX
    # =====================================================

    if len(numeric_columns) >= 2:

        st.subheader("🔥 Correlation Matrix")

        numeric_df = df[
            numeric_columns
        ].copy()

        correlation = numeric_df.corr(
            numeric_only=True
        )

        fig = px.imshow(
            correlation,
            text_auto=".2f",
            aspect="auto",
            title="Numeric Feature Correlation"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )


    # =====================================================
    # DATA SUMMARY
    # =====================================================

    st.subheader("📋 Statistical Summary")

    try:

        summary = (
            df.describe(
                include="all"
            )
            .transpose()
            .reset_index()
            .rename(
                columns={
                    "index": "Column"
                }
            )
        )

        st.dataframe(
            summary,
            width="stretch"
        )

    except Exception as e:

        st.warning(
            f"Could not generate summary: {e}"
        )