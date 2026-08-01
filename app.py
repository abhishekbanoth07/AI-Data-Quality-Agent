import json

import pandas as pd
import streamlit as st

from ask_data import ask_dataset
from cleaner import clean_dataset
from profiler import profile_dataset, detect_outliers
from quality import calculate_quality_score
from llm_agent import generate_ai_insights
from dashboard import show_dashboard


# ==========================================================
# PAGE CONFIG
# ==========================================================

st.set_page_config(
    page_title="AI Data Quality Agent",
    page_icon="🤖",
    layout="wide"
)


# ==========================================================
# HEADER
# ==========================================================

st.title("🤖 AI Data Insight & Data Quality Agent")

st.markdown(
    """
    Upload a CSV dataset and automatically detect
    **missing values, duplicates and outliers**.

    The AI Agent then generates **business insights,
    cleaning recommendations and dashboard KPIs**.
    """
)

st.divider()


# ==========================================================
# FILE UPLOAD
# ==========================================================

uploaded_file = st.file_uploader(
    "📁 Upload CSV Dataset",
    type=["csv"]
)


# ==========================================================
# MAIN APPLICATION
# ==========================================================

if uploaded_file is not None:

    try:
        # --------------------------------------------------
        # READ CSV
        # --------------------------------------------------

        df = pd.read_csv(uploaded_file)

        if df.empty:
            st.error("The uploaded CSV contains no records.")
            st.stop()


        # --------------------------------------------------
        # PROFILE DATA
        # --------------------------------------------------

        profile = profile_dataset(df)

        outliers = detect_outliers(df)

        quality_score, penalties = calculate_quality_score(
            df,
            profile,
            outliers
        )


        # ==================================================
        # DATASET OVERVIEW
        # ==================================================

        st.subheader("📊 Dataset Overview")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Rows",
            f"{profile['rows']:,}"
        )

        col2.metric(
            "Columns",
            profile["columns"]
        )

        col3.metric(
            "Duplicate Rows",
            profile["duplicates"]
        )

        col4.metric(
            "Quality Score",
            f"{quality_score}/100"
        )


        # --------------------------------------------------
        # QUALITY STATUS
        # --------------------------------------------------

        if quality_score >= 90:

            st.success(
                "🟢 Excellent Data Quality"
            )

        elif quality_score >= 75:

            st.info(
                "🔵 Good Data Quality"
            )

        elif quality_score >= 50:

            st.warning(
                "🟠 Moderate Data Quality"
            )

        else:

            st.error(
                "🔴 Poor Data Quality"
            )


        # ==================================================
        # DATASET PREVIEW
        # ==================================================

        st.subheader("🔎 Dataset Preview")

        st.dataframe(
            df.head(20),
            width="stretch"
        )


        # ==================================================
        # COLUMN QUALITY REPORT
        # ==================================================

        st.subheader("🧹 Column Quality Report")

        column_df = pd.DataFrame(
            profile["column_info"]
        )

        st.dataframe(
            column_df,
            width="stretch"
        )


        # ==================================================
        # MISSING VALUE ANALYSIS
        # ==================================================

        st.subheader("❓ Missing Value Analysis")

        missing_data = column_df[
            column_df["missing"] > 0
        ][
            ["column", "missing"]
        ]

        if not missing_data.empty:

            st.bar_chart(
                missing_data.set_index(
                    "column"
                )
            )

        else:

            st.success(
                "✅ No missing values detected."
            )


        # ==================================================
        # OUTLIER DETECTION
        # ==================================================

        st.subheader("⚠️ Outlier Detection")

        outlier_rows = []

        for column, info in outliers.items():

            outlier_rows.append(
                {
                    "Column": column,
                    "Outliers": info["count"],
                    "Percentage (%)": info["percentage"]
                }
            )

        if outlier_rows:

            outlier_df = pd.DataFrame(
                outlier_rows
            )

            st.dataframe(
                outlier_df,
                width="stretch"
            )

        else:

            st.info(
                "No numeric columns available for outlier analysis."
            )


        # ==================================================
        # QUALITY SCORE EXPLANATION
        # ==================================================

        with st.expander(
            "🧮 How is the Data Quality Score calculated?"
        ):

            st.write(
                """
                The quality score is generated using
                deterministic Python rules.

                The LLM does **NOT** calculate this score.

                The score considers:

                - Missing values
                - Duplicate records
                - Statistical outliers
                """
            )

            st.json(penalties)


        # ==================================================
        # AI DATA ANALYST
        # ==================================================

        st.divider()

        st.header("🧠 AI Data Analyst")

        st.write(
            """
            The statistical engine first establishes the
            dataset facts.

            The LLM then converts those facts into
            actionable recommendations.
            """
        )


        # --------------------------------------------------
        # INITIALIZE SESSION STATE
        # --------------------------------------------------

        if "ai_report" not in st.session_state:
            st.session_state.ai_report = None

        if "ai_dataset_name" not in st.session_state:
            st.session_state.ai_dataset_name = None


        # --------------------------------------------------
        # GENERATE AI INSIGHTS
        # --------------------------------------------------

        if st.button(
            "✨ Generate AI Insights",
            type="primary"
        ):

            llm_input = {
                "dataset_name": uploaded_file.name,
                "quality_score": quality_score,
                "profile": profile,
                "outliers": outliers,
                "penalties": penalties
            }

            try:

                with st.spinner(
                    "AI Agent is analyzing the dataset..."
                ):

                    ai_report = generate_ai_insights(
                        llm_input
                    )

                st.session_state.ai_report = ai_report
                st.session_state.ai_dataset_name = (
                    uploaded_file.name
                )

                st.success(
                    "AI analysis completed!"
                )

            except Exception as e:

                st.error(
                    f"AI analysis failed: {e}"
                )


        # --------------------------------------------------
        # DISPLAY AI REPORT
        # --------------------------------------------------

        ai_report = None

        if (
            st.session_state.ai_report is not None
            and
            st.session_state.ai_dataset_name
            == uploaded_file.name
        ):

            ai_report = st.session_state.ai_report


        if ai_report is not None:

            # ----------------------------------------------
            # EXECUTIVE SUMMARY
            # ----------------------------------------------

            st.subheader(
                "📋 Executive Summary"
            )

            st.write(
                ai_report.get(
                    "summary",
                    "No summary generated."
                )
            )


            # ----------------------------------------------
            # BUSINESS INSIGHTS
            # ----------------------------------------------

            st.subheader(
                "💡 Business Insights"
            )

            insights = ai_report.get(
                "business_insights",
                []
            )

            if insights:

                for number, insight in enumerate(
                    insights,
                    start=1
                ):

                    with st.container(
                        border=True
                    ):

                        st.markdown(
                            f"### {number}. "
                            f"{insight.get('title', 'Insight')}"
                        )

                        st.write(
                            insight.get(
                                "finding",
                                ""
                            )
                        )

                        st.caption(
                            "Business Impact: "
                            + insight.get(
                                "business_impact",
                                ""
                            )
                        )

            else:

                st.info(
                    "No business insights generated."
                )


            # ----------------------------------------------
            # CLEANING RECOMMENDATIONS
            # ----------------------------------------------

            st.subheader(
                "🧹 Cleaning Recommendations"
            )

            recommendations = ai_report.get(
                "cleaning_recommendations",
                []
            )

            if recommendations:

                for recommendation in recommendations:

                    with st.container(
                        border=True
                    ):

                        st.write(
                            "**Issue:** "
                            + recommendation.get(
                                "issue",
                                ""
                            )
                        )

                        st.write(
                            "**Recommended Action:** "
                            + recommendation.get(
                                "recommended_action",
                                ""
                            )
                        )

            else:

                st.success(
                    "No major cleaning recommendations required."
                )


            # ----------------------------------------------
            # KPIs
            # ----------------------------------------------

            st.subheader(
                "📈 Suggested Dashboard KPIs"
            )

            kpis = ai_report.get(
                "suggested_kpis",
                []
            )

            if kpis:

                for kpi in kpis:

                    st.markdown(
                        f"**📌 {kpi.get('name', 'KPI')}**"
                    )

                    st.write(
                        kpi.get(
                            "reason",
                            ""
                        )
                    )

            else:

                st.info(
                    "No KPI suggestions generated."
                )


            # ----------------------------------------------
            # DOWNLOAD JSON REPORT
            # ----------------------------------------------

            final_report = {
                "dataset": uploaded_file.name,
                "quality_score": quality_score,
                "profile": profile,
                "outliers": outliers,
                "quality_penalties": penalties,
                "ai_analysis": ai_report
            }

            json_report = json.dumps(
                final_report,
                indent=2
            )

            st.divider()

            st.download_button(
                "⬇️ Download Complete JSON Report",
                data=json_report,
                file_name="ai_data_quality_report.json",
                mime="application/json"
            )


        # ==================================================
        # AUTOMATIC DATA CLEANING
        # ==================================================

        st.divider()

        st.header(
            "🛠️ Automatic Data Cleaning"
        )

        st.write(
            """
            Generate a cleaned version of the dataset using
            deterministic data-quality rules.
            """
        )


        # --------------------------------------------------
        # CLEAN DATASET
        # --------------------------------------------------

        cleaned_df, cleaning_actions = clean_dataset(
            df
        )


        # --------------------------------------------------
        # RE-PROFILE CLEANED DATASET
        # --------------------------------------------------

        cleaned_profile = profile_dataset(
            cleaned_df
        )

        cleaned_outliers = detect_outliers(
            cleaned_df
        )

        cleaned_quality_score, cleaned_penalties = (
            calculate_quality_score(
                cleaned_df,
                cleaned_profile,
                cleaned_outliers
            )
        )


        # --------------------------------------------------
        # BEFORE VS AFTER
        # --------------------------------------------------

        st.subheader(
            "📊 Before vs After Cleaning"
        )

        before_col, after_col = st.columns(2)

        before_col.metric(
            "Before Cleaning",
            f"{quality_score}/100"
        )

        score_difference = round(
            cleaned_quality_score - quality_score,
            2
        )

        after_col.metric(
            "After Cleaning",
            f"{cleaned_quality_score}/100",
            delta=f"{score_difference} points"
        )


        # --------------------------------------------------
        # CLEANING ACTIONS
        # --------------------------------------------------

        with st.expander(
            "View Cleaning Actions"
        ):

            if cleaning_actions:

                for action in cleaning_actions:

                    st.write(
                        "✅",
                        action
                    )

            else:

                st.write(
                    "No cleaning actions were required."
                )


        # --------------------------------------------------
        # CLEANED DATA PREVIEW
        # --------------------------------------------------

        with st.expander(
            "🔎 Preview Cleaned Dataset"
        ):

            st.dataframe(
                cleaned_df.head(20),
                width="stretch"
            )


        # --------------------------------------------------
        # DOWNLOAD CLEANED CSV
        # --------------------------------------------------

        cleaned_csv = (
            cleaned_df
            .to_csv(index=False)
            .encode("utf-8")
        )

        st.download_button(
            "⬇️ Download Cleaned CSV",
            data=cleaned_csv,
            file_name="cleaned_dataset.csv",
            mime="text/csv"
        )
        # ==================================================
        # INTERACTIVE DASHBOARD
        # ==================================================

        show_dashboard(df)


        # ==================================================
        # ASK YOUR DATA
        # ==================================================

        st.divider()

        st.header(
            "💬 Ask Your Data"
        )

        st.write(
            """
            Ask questions about the uploaded dataset
            using AI.

            Example questions:

            - Which product has the highest sales?
            - Which city generates the most revenue?
            - What is the average customer age?
            - Which product has the highest rating?
            - What patterns exist in this dataset?
            """
        )


        question = st.text_input(
            "What would you like to know?",
            placeholder=(
                "Example: Which product has the highest sales?"
            )
        )


        if st.button(
            "🤖 Ask AI"
        ):

            if question.strip():

                try:

                    with st.spinner(
                        "Analyzing your dataset..."
                    ):

                        answer = ask_dataset(
                            df,
                            question
                        )

                    st.success(
                        "Analysis complete"
                    )

                    st.markdown(
                        "### 💡 Answer"
                    )

                    st.write(
                        answer
                    )

                except Exception as e:

                    st.error(
                        f"Could not answer question: {e}"
                    )

            else:

                st.warning(
                    "Please enter a question."
                )


    # ======================================================
    # CSV PROCESSING ERROR
    # ======================================================

    except Exception as e:

        st.error(
            f"Could not process CSV: {e}"
        )


# ==========================================================
# NO FILE UPLOADED
# ==========================================================

else:

    st.info(
        "👆 Upload a CSV file to start the analysis."
    )