from pathlib import Path
from itertools import product
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "tables"
OUT.mkdir(parents=True, exist_ok=True)

# Load synthetic business data
def load_data(name):
    files = list((ROOT / "data").rglob(name))
    if len(files) != 1:
        raise ValueError(f"Expected one file: {name}")
    return pd.read_csv(files[0])

clients = load_data("clients.csv")
interactions = load_data("interactions.csv")

N_CLIENTS = len(clients)
INITIAL_AUM = clients["initial_aum_rub"].sum()
ANNUAL_INTERACTIONS = len(interactions)
AVG_AUM = INITIAL_AUM / N_CLIENTS

HORIZON = 3
DISCOUNT_RATE = 0.18

# Illustrative assumptions, not actual company costs
scenarios = [
    {
        "scenario": "Pessimistic",
        "implementation_cost": 8_000_000,
        "annual_fixed_cost": 3_000_000,
        "ai_cost_per_interaction": 50,
        "active_minutes_saved": 5,
        "hourly_staff_cost": 1200,
        "cash_realization": 0.25,
        "churn_reduction_pp": 0.0,
        "fee_rate": 0.01,
        "contribution_margin": 0.70,
        "adoption": [0.30, 0.50, 0.65]
    },
    {
        "scenario": "Base",
        "implementation_cost": 6_000_000,
        "annual_fixed_cost": 2_000_000,
        "ai_cost_per_interaction": 30,
        "active_minutes_saved": 15,
        "hourly_staff_cost": 1200,
        "cash_realization": 0.60,
        "churn_reduction_pp": 1.0,
        "fee_rate": 0.01,
        "contribution_margin": 0.70,
        "adoption": [0.50, 0.75, 0.90]
    },
    {
        "scenario": "Optimistic",
        "implementation_cost": 4_000_000,
        "annual_fixed_cost": 1_500_000,
        "ai_cost_per_interaction": 20,
        "active_minutes_saved": 25,
        "hourly_staff_cost": 1200,
        "cash_realization": 0.80,
        "churn_reduction_pp": 2.0,
        "fee_rate": 0.01,
        "contribution_margin": 0.70,
        "adoption": [0.65, 0.90, 1.00]
    }
]

def evaluate(s, discount_rate=DISCOUNT_RATE):
    annual = []
    cumulative = -s["implementation_cost"]
    payback = np.nan

    for year, adoption in enumerate(s["adoption"], 1):

        ai_interactions = ANNUAL_INTERACTIONS * adoption

        hours_saved = (
            ai_interactions
            * s["active_minutes_saved"] / 60
        )

        capacity_value = (
            hours_saved * s["hourly_staff_cost"]
        )

        cash_savings = (
            capacity_value * s["cash_realization"]
        )

        retained_clients = (
            N_CLIENTS * adoption
            * s["churn_reduction_pp"] / 100
        )

        retained_aum = retained_clients * AVG_AUM

        incremental_fee_revenue = (
            retained_aum * s["fee_rate"] * 0.5
        )

        retention_contribution = (
            incremental_fee_revenue
            * s["contribution_margin"]
        )

        variable_cost = (
            ai_interactions
            * s["ai_cost_per_interaction"]
        )

        operating_cost = (
            s["annual_fixed_cost"] + variable_cost
        )

        benefits = cash_savings + retention_contribution
        cash_flow = benefits - operating_cost

        previous = cumulative
        cumulative += cash_flow

        if (
            np.isnan(payback)
            and previous < 0
            and cumulative >= 0
            and cash_flow > 0
        ):
            payback = year - 1 + (-previous / cash_flow)

        annual.append({
            "scenario": s["scenario"],
            "year": year,
            "adoption_pct": adoption * 100,
            "ai_interactions": ai_interactions,
            "hours_saved": hours_saved,
            "capacity_value_rub": capacity_value,
            "cash_savings_rub": cash_savings,
            "retained_clients": retained_clients,
            "retained_aum_rub": retained_aum,
            "incremental_fee_revenue_rub":
                incremental_fee_revenue,
            "retention_contribution_rub":
                retention_contribution,
            "operating_cost_rub": operating_cost,
            "benefits_rub": benefits,
            "cash_flow_rub": cash_flow,
            "discounted_cash_flow_rub":
                cash_flow / (1 + discount_rate) ** year,
            "cumulative_cash_flow_rub": cumulative,
            "data_type": "scenario_model"
        })

    df = pd.DataFrame(annual)

    total_cost = (
        s["implementation_cost"]
        + df.operating_cost_rub.sum()
    )

    total_benefits = df.benefits_rub.sum()

    npv = (
        -s["implementation_cost"]
        + df.discounted_cash_flow_rub.sum()
    )

    summary = {
        "scenario": s["scenario"],
        "implementation_cost_rub":
            s["implementation_cost"],
        "total_cost_rub": total_cost,
        "total_benefits_rub": total_benefits,
        "net_benefit_rub": total_benefits - total_cost,
        "npv_rub": npv,
        "roi_pct":
            (total_benefits - total_cost) / total_cost * 100,
        "payback_years": payback,
        "discount_rate_pct": discount_rate * 100,
        "positive_npv": npv > 0,
        "data_type": "scenario_model"
    }

    return df, summary


annual_tables = []
summaries = []

for scenario in scenarios:
    annual, summary = evaluate(scenario)
    annual_tables.append(annual)
    summaries.append(summary)

annual = pd.concat(annual_tables, ignore_index=True)
summary = pd.DataFrame(summaries)

# Two-dimensional sensitivity analysis
base = scenarios[1]
sensitivity = []

for minutes, churn_pp in product(
    [0, 5, 10, 15, 20, 25, 30],
    [0, 0.5, 1, 1.5, 2, 2.5, 3]
):
    assumptions = {
        **base,
        "active_minutes_saved": minutes,
        "churn_reduction_pp": churn_pp
    }

    _, result = evaluate(assumptions)

    sensitivity.append({
        "active_minutes_saved": minutes,
        "churn_reduction_pp": churn_pp,
        "npv_rub": result["npv_rub"],
        "roi_pct": result["roi_pct"],
        "positive_npv": result["positive_npv"]
    })

sensitivity = pd.DataFrame(sensitivity)

# Break-even active labor minutes
_, zero_minutes = evaluate({
    **base, "active_minutes_saved": 0
})

_, one_minute = evaluate({
    **base, "active_minutes_saved": 1
})

npv_per_minute = (
    one_minute["npv_rub"] - zero_minutes["npv_rub"]
)

break_even_minutes = max(
    0, -zero_minutes["npv_rub"] / npv_per_minute
)

# Scenario without an assumed churn improvement
_, no_churn_effect = evaluate({
    **base, "churn_reduction_pp": 0
})

break_even = pd.DataFrame([{
    "break_even_active_minutes": break_even_minutes,
    "base_npv_without_churn_effect_rub":
        no_churn_effect["npv_rub"],
    "base_discount_rate_pct": DISCOUNT_RATE * 100
}])

# Financial validation
assert len(annual) == 9
assert len(sensitivity) == 49

assert np.allclose(
    annual.cash_flow_rub,
    annual.benefits_rub - annual.operating_cost_rub
)

assert np.allclose(
    summary.net_benefit_rub,
    summary.total_benefits_rub - summary.total_cost_rub
)

for _, row in summary.iterrows():
    flows = annual[
        annual.scenario == row.scenario
    ]

    assert np.isclose(
        row.npv_rub,
        flows.discounted_cash_flow_rub.sum()
        - row.implementation_cost_rub
    )

assert (
    summary.loc[summary.scenario == "Optimistic", "npv_rub"].iloc[0]
    >
    summary.loc[summary.scenario == "Pessimistic", "npv_rub"].iloc[0]
)

pd.DataFrame(scenarios).to_csv(
    OUT / "financial_assumptions.csv", index=False
)

annual.to_csv(
    OUT / "financial_cash_flows.csv", index=False
)

summary.to_csv(
    OUT / "financial_scenarios.csv", index=False
)

sensitivity.to_csv(
    OUT / "financial_sensitivity.csv", index=False
)

break_even.to_csv(
    OUT / "financial_break_even.csv", index=False
)

print("\n=== BUSINESS BASELINE ===")
print("Clients:", N_CLIENTS)
print("Annual interactions:", ANNUAL_INTERACTIONS)
print(f"Initial AUM: {INITIAL_AUM:,.2f} RUB")

print("\n=== FINANCIAL SCENARIOS ===")
print(summary[[
    "scenario", "npv_rub",
    "roi_pct", "payback_years"
]].round(2).to_string(index=False))

print("\n=== BREAK-EVEN ANALYSIS ===")
print(break_even.T.to_string(header=False))

print("\n=== SENSITIVITY ANALYSIS ===")
print("Scenarios evaluated:", len(sensitivity))

print("\nFINANCIAL VALIDATION: SUCCESS")
print("FINANCIAL MODEL: COMPLETE")
