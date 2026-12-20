from pathlib import Path
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "reports" / "tables"

st.set_page_config(
    page_title="AI Asset Management",
    page_icon="📊",
    layout="wide"
)

@st.cache_data
def load(name):
    return pd.read_csv(TABLES / name)

@st.cache_data
def load_source(name):
    paths = list((ROOT / "data").rglob(name))
    if len(paths) != 1:
        raise ValueError(f"Expected one source: {name}")
    return pd.read_csv(paths[0])

summary = load("financial_scenarios.csv")
flows = load("financial_cash_flows.csv")
sensitivity = load("financial_sensitivity.csv")
break_even = load("financial_break_even.csv").iloc[0]
assumptions = load("financial_assumptions.csv")

clients = load_source("clients.csv")
monthly = load_source("client_monthly.csv")
interactions = load_source("interactions.csv")

aum = clients.initial_aum_rub.sum()
n_clients = len(clients)
n_interactions = len(interactions)

base = summary.loc[
    summary.scenario == "Base"
].iloc[0]

st.sidebar.title("AI Asset Management")
st.sidebar.caption("Decision Intelligence Platform")

page = st.sidebar.radio(
    "Navigation",
    [
        "Executive Overview",
        "Analytical Results",
        "Financial Impact",
        "Investment Simulator"
    ]
)

st.sidebar.divider()
st.sidebar.info(
    "Synthetic data | Academic portfolio extension"
)

st.title(page)

st.caption(
    "AI adoption · Client retention · "
    "Asset management · Financial feasibility"
)

st.info(
    "All business data are synthetic. "
    "Financial outcomes are scenario estimates, "
    "not realized company results."
)

def money(value):
    return f"{value / 1e6:,.2f} M RUB"

def show_npv_chart():
    fig = px.bar(
        summary,
        x="scenario",
        y="npv_rub",
        color="positive_npv",
        color_discrete_map={
            True: "#16877C",
            False: "#D97757"
        },
        labels={
            "npv_rub": "NPV, RUB",
            "scenario": "Scenario"
        }
    )
    fig.update_layout(showlegend=False)
    st.plotly_chart(fig, width="stretch")

if page == "Executive Overview":

    a, b, c, d = st.columns(4)

    a.metric("Clients", f"{n_clients:,}")
    b.metric("Initial AUM", f"{aum / 1e9:.2f} B RUB")
    c.metric(
        "Annual fee revenue",
        money(monthly.fee_revenue_rub.sum())
    )
    d.metric("Annual interactions", f"{n_interactions:,}")

    st.subheader("Investment feasibility")

    a, b, c = st.columns(3)
    a.metric("Base NPV", money(base.npv_rub))
    b.metric("Base ROI", f"{base.roi_pct:.2f}%")
    c.metric(
        "Break-even labor savings",
        f"{break_even.break_even_active_minutes:.1f} min"
    )

    show_npv_chart()

    if base.npv_rub < 0:
        st.warning(
            "The base scenario does not create positive NPV. "
            "Validate assumptions through a controlled pilot "
            "before full-scale implementation."
        )
    else:
        st.success(
            "The base scenario has positive modeled NPV. "
            "Validate assumptions before implementation."
        )

    st.subheader("Management priorities")

    st.markdown("""
    - Measure active employee time, not only response latency.
    - Validate recommendation suitability and human oversight.
    - Measure incremental client retention in a controlled trial.
    - Recalculate NPV using observed pilot outcomes.
    """)

elif page == "Analytical Results":

    st.subheader("Business and statistical evidence")

    st.warning(
        "Synthetic experiments demonstrate analytical methods "
        "but cannot establish real-world AI effectiveness."
    )

    files = sorted(
        p.name for p in TABLES.glob("*.csv")
        if not p.name.startswith("financial_")
    )

    if files:
        selected = st.selectbox("Analytical report", files)
        df = load(selected)

        a, b = st.columns(2)
        a.metric("Observations", len(df))
        b.metric("Variables", len(df.columns))

        st.dataframe(
            df,
            width="stretch",
            hide_index=True
        )

        numeric = df.select_dtypes(
            include="number"
        ).columns.tolist()

        if numeric:
            metric = st.selectbox(
                "Metric to visualize", numeric
            )

            category = st.selectbox(
                "Horizontal axis", df.columns.tolist()
            )

            chart = px.bar(
                df,
                x=category,
                y=metric
            )

            st.plotly_chart(chart, width="stretch")

        st.download_button(
            "Download analytical report",
            df.to_csv(index=False),
            file_name=selected,
            mime="text/csv"
        )
    else:
        st.warning("No analytical reports found.")

elif page == "Financial Impact":

    st.subheader("Scenario comparison")
    show_npv_chart()

    st.dataframe(
        summary,
        width="stretch",
        hide_index=True
    )

    selected = st.selectbox(
        "Financial scenario",
        summary.scenario.tolist(),
        index=1
    )

    selected_flows = flows.loc[
        flows.scenario == selected
    ]

    initial_cost = summary.loc[
        summary.scenario == selected,
        "implementation_cost_rub"
    ].iloc[0]

    cash = pd.concat([
        pd.DataFrame({
            "year": [0],
            "cash_flow_rub": [-initial_cost]
        }),
        selected_flows[["year", "cash_flow_rub"]]
    ], ignore_index=True)

    st.plotly_chart(
        px.bar(
            cash,
            x="year",
            y="cash_flow_rub",
            title="Incremental cash flows"
        ),
        width="stretch"
    )

    st.subheader("NPV sensitivity analysis")

    matrix = sensitivity.pivot(
        index="active_minutes_saved",
        columns="churn_reduction_pp",
        values="npv_rub"
    ) / 1e6

    fig = px.imshow(
        matrix,
        text_auto=".2f",
        color_continuous_scale="RdYlGn",
        color_continuous_midpoint=0,
        aspect="auto",
        labels={
            "x": "Churn reduction, pp",
            "y": "Active minutes saved",
            "color": "NPV, M RUB"
        }
    )

    st.plotly_chart(fig, width="stretch")

    st.subheader("Scenario assumptions")
    st.dataframe(
        assumptions,
        width="stretch",
        hide_index=True
    )

else:

    st.subheader("Interactive investment model")

    a, b = st.columns(2)

    with a:
        implementation = st.number_input(
            "Implementation cost, M RUB",
            min_value=0.1,
            value=6.0,
            step=0.5
        ) * 1e6

        fixed = st.number_input(
            "Annual fixed cost, M RUB",
            min_value=0.0,
            value=2.0,
            step=0.25
        ) * 1e6

        minutes = st.slider(
            "Active minutes saved",
            0, 60, 15
        )

        realization = st.slider(
            "Cash realization, %",
            0, 100, 60
        ) / 100

    with b:
        churn = st.slider(
            "Churn reduction, percentage points",
            0.0, 5.0, 1.0, 0.1
        )

        variable = st.slider(
            "AI cost per interaction, RUB",
            0, 100, 30
        )

        discount = st.slider(
            "Discount rate, %",
            0, 40, 18
        ) / 100

    adoption = [0.50, 0.75, 0.90]
    benefits = []
    costs = []
    cash_flows = [-implementation]

    for rate in adoption:

        savings = (
            n_interactions * rate
            * minutes / 60
            * 1200 * realization
        )

        retention = (
            aum * rate * churn / 100
            * 0.01 * 0.5 * 0.70
        )

        operating = (
            fixed
            + n_interactions * rate * variable
        )

        benefits.append(savings + retention)
        costs.append(operating)
        cash_flows.append(
            savings + retention - operating
        )

    npv = sum(
        cf / (1 + discount) ** year
        for year, cf in enumerate(cash_flows)
    )

    total_cost = implementation + sum(costs)

    roi = (
        (sum(benefits) - total_cost)
        / total_cost * 100
    )

    cumulative = np.cumsum(cash_flows)

    payback = None

    for year in range(1, len(cash_flows)):
        if (
            cumulative[year - 1] < 0
            and cumulative[year] >= 0
            and cash_flows[year] > 0
        ):
            payback = (
                year - 1
                - cumulative[year - 1] / cash_flows[year]
            )
            break

    a, b, c = st.columns(3)

    a.metric("NPV", money(npv))
    b.metric("ROI", f"{roi:.2f}%")
    c.metric(
        "Simple payback",
        f"{payback:.2f} years"
        if payback is not None
        else "Not reached"
    )

    if npv > 0:
        st.success("Positive modeled NPV")
    else:
        st.warning("Non-positive modeled NPV")

    chart_data = pd.DataFrame({
        "Year": range(4),
        "Cash flow": cash_flows,
        "Cumulative cash flow": cumulative
    })

    st.plotly_chart(
        px.line(
            chart_data,
            x="Year",
            y=["Cash flow", "Cumulative cash flow"],
            markers=True
        ),
        width="stretch"
    )

    st.caption(
        "Fixed assumptions: adoption 50%, 75%, 90%; "
        "staff cost 1,200 RUB/hour; fee rate 1%; "
        "contribution margin 70%; "
        "half-year retained AUM contribution. "
        "Pre-tax model without terminal value."
    )

    st.download_button(
        "Download scenario cash flows",
        chart_data.to_csv(index=False),
        file_name="custom_investment_scenario.csv",
        mime="text/csv"
    )

st.divider()
st.caption(
    "AI Asset Management | Analytical Portfolio Project"
)
