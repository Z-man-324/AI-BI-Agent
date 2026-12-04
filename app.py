
import streamlit as st
import plotly.express as px

from analytics_tools import (
    get_filter_options,
    get_sales_summary,
    get_top_countries,
    get_monthly_sales,
)
from graph_agent import ask_graph_agent
from report_generator import generate_business_report

# ============================================================
# AI-Powered Business Intelligence Agent
# Day 8: Dashboard + AI Assistant + AI Reports
# ============================================================

st.set_page_config(
    page_title="AI Business Intelligence Agent",
    page_icon="📊",
    layout="wide",
)

# ------------------------------------------------------------
# Data loading
# ------------------------------------------------------------

@st.cache_data
def load_filter_options():
    return get_filter_options()


@st.cache_data
def load_dashboard_data(start_date, end_date, countries):
    selected = list(countries)

    summary = get_sales_summary(
        start_date=start_date,
        end_date=end_date,
        countries=selected,
    )
    country_data = get_top_countries(
        limit=10,
        start_date=start_date,
        end_date=end_date,
        countries=selected,
    )
    monthly = get_monthly_sales(
        start_date=start_date,
        end_date=end_date,
        countries=selected,
    )

    return summary, country_data, monthly


options = load_filter_options()
all_countries = options["countries"]
min_date = options["min_date"]
max_date = options["max_date"]

# ------------------------------------------------------------
# Session state
# ------------------------------------------------------------

if "date_filter" not in st.session_state:
    st.session_state.date_filter = (min_date, max_date)

if "country_filter" not in st.session_state:
    st.session_state.country_filter = all_countries.copy()

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "generated_report" not in st.session_state:
    st.session_state.generated_report = None


def reset_filters():
    st.session_state.date_filter = (min_date, max_date)
    st.session_state.country_filter = all_countries.copy()


def clear_chat():
    st.session_state.chat_history = []


# ------------------------------------------------------------
# Header and navigation
# ------------------------------------------------------------

st.title("AI-Powered Business Intelligence")

st.caption(
    "Retail Sales Analytics & AI Agent | "
    "Python · DuckDB · Gemini · LangGraph · Streamlit"
)

dashboard_tab, agent_tab, report_tab = st.tabs([
    "📊 Sales Dashboard",
    "🤖 AI Analytics Assistant",
    "📄 AI Reports",
])

# ============================================================
# TAB 1: SALES DASHBOARD
# ============================================================

with dashboard_tab:

    st.subheader("Dashboard Filters")

    filter_col1, filter_col2, filter_col3 = st.columns(
        [2, 3, 1]
    )

    with filter_col1:
        selected_dates = st.date_input(
            "Date Range",
            min_value=min_date,
            max_value=max_date,
            key="date_filter",
        )

    with filter_col2:
        selected_countries = st.multiselect(
            "Countries",
            options=all_countries,
            key="country_filter",
        )

    with filter_col3:
        st.write("")
        st.write("")
        st.button(
            "Reset Filters",
            on_click=reset_filters,
            use_container_width=True,
        )

    if not isinstance(selected_dates, (tuple, list)):
        selected_dates = (selected_dates,)

    if len(selected_dates) != 2:
        st.warning("Please select both start and end dates.")

    elif not selected_countries:
        st.warning("Please select at least one country.")

    else:
        start_date, end_date = selected_dates

        summary, countries, monthly = load_dashboard_data(
            start_date,
            end_date,
            tuple(sorted(selected_countries)),
        )

        st.caption(
            f"Selected period: {start_date} to {end_date} "
            f"| Countries: {len(selected_countries)} selected"
        )

        st.divider()
        st.subheader("Sales Performance Overview")

        kpi = summary.iloc[0]

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Gross Sales",
                f"£{kpi['gross_sales']:,.2f}",
            )

        with col2:
            st.metric(
                "Returns",
                f"£{kpi['returns']:,.2f}",
            )

        with col3:
            st.metric(
                "Net Sales",
                f"£{kpi['net_sales']:,.2f}",
            )

        col4, col5 = st.columns(2)

        with col4:
            st.metric(
                "Sales Orders",
                f"{int(kpi['sales_orders']):,}",
            )

        with col5:
            st.metric(
                "Unique Customers",
                f"{int(kpi['unique_customers']):,}",
            )

        st.divider()

        left, right = st.columns(2)

        with left:
            st.subheader("Monthly Net Sales")

            if monthly.empty:
                st.info("No monthly data available.")
            else:
                if len(monthly) == 1:
                    fig_monthly = px.bar(
                        monthly,
                        x="sales_month",
                        y="net_sales",
                    )
                else:
                    fig_monthly = px.line(
                        monthly,
                        x="sales_month",
                        y="net_sales",
                        markers=True,
                    )

                fig_monthly.update_layout(
                    height=420,
                    xaxis_title="Month",
                    yaxis_title="Net Sales (£)",
                    margin=dict(
                        l=10, r=10, t=20, b=10
                    ),
                )

                st.plotly_chart(
                    fig_monthly,
                    use_container_width=True,
                )

                st.caption(
                    "Growth comparisons involving partial "
                    "months should be interpreted cautiously."
                )

        with right:
            st.subheader("Top 10 Countries by Net Sales")

            if countries.empty:
                st.info("No country data available.")
            else:
                fig_countries = px.bar(
                    countries.sort_values("net_sales"),
                    x="net_sales",
                    y="country",
                    orientation="h",
                )

                fig_countries.update_layout(
                    height=420,
                    xaxis_title="Net Sales (£)",
                    yaxis_title="Country",
                    margin=dict(
                        l=10, r=10, t=20, b=10
                    ),
                )

                st.plotly_chart(
                    fig_countries,
                    use_container_width=True,
                )

        st.divider()
        st.subheader("Monthly Performance Details")

        st.dataframe(
            monthly,
            use_container_width=True,
            hide_index=True,
        )

        st.download_button(
            "Download Monthly Sales CSV",
            data=monthly.to_csv(index=False).encode("utf-8"),
            file_name="monthly_sales_filtered.csv",
            mime="text/csv",
        )

        with st.expander("Metric Definitions & Data Notes"):
            st.markdown("""
            **Gross Sales:** Positive SALE transaction amounts.

            **Returns:** Negative RETURN transaction amounts.

            **Net Sales:** Gross Sales + Returns.

            **Sales Orders:** Distinct SALE invoice numbers.

            **Unique Customers:** Distinct non-null customer
            IDs associated with SALE transactions.

            **Data Quality:** Bad debt adjustments are excluded.
            Duplicate records and missing customer IDs remain.

            **Date Filtering:** Start and end dates are inclusive.
            """)

# ============================================================
# TAB 2: AI ANALYTICS ASSISTANT
# ============================================================

with agent_tab:

    st.subheader("AI Analytics Assistant")

    st.write(
        "Ask business questions in natural language. "
        "The LangGraph agent uses Gemini to select "
        "analytics tools and query DuckDB."
    )

    st.caption(
        "AI queries currently use the full dataset unless "
        "a country is explicitly specified. Dashboard "
        "filters are not automatically applied."
    )

    st.info(
        "Example: Compare the net sales of Germany "
        "and France. Which country performed better?"
    )

    if st.button("Clear Chat History"):
        clear_chat()
        st.rerun()

    st.divider()

    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

            if message.get("logs"):
                with st.expander("Tool Execution Details"):
                    st.json(message["logs"])

    user_question = st.chat_input(
        "Ask a question about retail sales..."
    )

    if user_question:

        st.session_state.chat_history.append({
            "role": "user",
            "content": user_question,
        })

        with st.chat_message("user"):
            st.markdown(user_question)

        with st.chat_message("assistant"):
            with st.spinner("Analyzing your question..."):
                try:
                    result = ask_graph_agent(user_question)

                    answer = result.get(
                        "answer", "No answer returned."
                    )
                    logs = result.get("logs", [])

                    st.markdown(answer)

                    if logs:
                        with st.expander(
                            "Tool Execution Details"
                        ):
                            st.json(logs)

                except Exception as e:
                    answer = (
                        "The AI Agent could not complete "
                        "this request. Please try again."
                    )
                    logs = []

                    st.error(answer)
                    st.caption(
                        f"Error type: {type(e).__name__}"
                    )

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": answer,
            "logs": logs,
        })

# ============================================================
# TAB 3: AI BUSINESS REPORTS
# ============================================================

with report_tab:

    st.subheader("AI Business Report Generator")

    st.write(
        "Generate a management report comparing "
        "two countries using verified sales data "
        "and AI-generated business insights."
    )

    st.caption(
        "Reports cover the full available dataset. "
        "Dashboard date filters are not applied."
    )

    report_col1, report_col2 = st.columns(2)

    default_a = (
        all_countries.index("Germany")
        if "Germany" in all_countries else 0
    )

    default_b = (
        all_countries.index("France")
        if "France" in all_countries else 0
    )

    with report_col1:
        country_a = st.selectbox(
            "Country A",
            options=all_countries,
            index=default_a,
        )

    with report_col2:
        country_b = st.selectbox(
            "Country B",
            options=all_countries,
            index=default_b,
        )

    if country_a == country_b:
        st.warning(
            "Please select two different countries."
        )

    generate_clicked = st.button(
        "Generate Management Report",
        type="primary",
        disabled=(country_a == country_b),
        use_container_width=True,
    )

    if generate_clicked:

        with st.spinner(
            "Querying DuckDB and generating AI report..."
        ):
            try:
                report_result = generate_business_report(
                    country_a=country_a,
                    country_b=country_b,
                )

                st.session_state.generated_report = (
                    report_result
                )

                st.success(
                    "Management report generated successfully!"
                )

            except Exception as e:
                st.session_state.generated_report = None

                st.error(
                    "Report generation failed. "
                    "Please check the API connection "
                    "and try again."
                )

                st.caption(
                    f"Error type: {type(e).__name__}"
                )

    report_result = st.session_state.generated_report

    if report_result is not None:

        st.divider()

        st.subheader("Report Summary")

        metric1, metric2 = st.columns(2)

        with metric1:
            st.metric(
                "Higher Net Sales",
                report_result["leader"],
            )

        with metric2:
            st.metric(
                "Net Sales Difference (A minus B)",
                f"£{report_result['net_sales_difference']:,.2f}",
            )

        st.divider()

        st.subheader("Report Preview")

        st.markdown(report_result["report"])

        st.divider()

        st.download_button(
            label="Download Markdown Report",
            data=report_result["report"].encode("utf-8"),
            file_name=(
                f"report_{report_result['country_a'].lower().replace(' ', '_')}"
                f"_vs_{report_result['country_b'].lower().replace(' ', '_')}.md"
            ),
            mime="text/markdown",
            use_container_width=True,
        )

        if report_result.get("tool_logs"):
            with st.expander("Agent Tool Execution Details"):
                st.json(report_result["tool_logs"])

        st.caption(
            "AI-generated insights should be reviewed "
            "before making business decisions."
        )

st.divider()

st.caption(
    "AI-Powered Business Intelligence Agent | "
    "UCI Online Retail Dataset"
)
