import numpy as np
import pandas as pd

def validate(s, n, aum, interactions, discount):
    if not all(np.isfinite(x) for x in [n,aum,interactions,discount]) or n <= 0 or aum < 0 or interactions < 0 or discount <= -1:
        raise ValueError("Invalid baseline or discount")
    for key in ["implementation_cost", "annual_fixed_cost", "ai_cost_per_interaction", "active_minutes_saved", "hourly_staff_cost"]:
        if not np.isfinite(s[key]) or s[key] < 0:
            raise ValueError(key)
    for x in [s["cash_realization"],s["fee_rate"],s["contribution_margin"],s.get("baseline_churn",.102),*s["adoption"]]:
        if not 0 <= x <= 1:
            raise ValueError("Invalid fraction")
    if not s["adoption"] or not -100*(1-s.get("baseline_churn",.102)) <= s["churn_reduction_pp"] <= 100*s.get("baseline_churn",.102):
        raise ValueError("Invalid adoption or churn reduction")

def evaluate(s, n_clients, initial_aum, annual_interactions, discount_rate=0.18):
    """Incremental pre-tax cash flows; constant baseline, surviving retained cohorts."""
    validate(s, n_clients, initial_aum, annual_interactions, discount_rate)
    avg_aum = initial_aum / n_clients
    retained_stock = 0.0
    baseline_churn = s.get("baseline_churn", 0.102)
    annual = []
    cumulative = -s["implementation_cost"]
    payback = 0.0 if s["implementation_cost"] == 0 else np.nan

    for year, adoption in enumerate(s["adoption"], 1):

        ai_interactions = annual_interactions * adoption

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
            n_clients * adoption
            * s["churn_reduction_pp"] / 100
        )

        surviving_prior = retained_stock * (1 - baseline_churn)
        retained_aum = (surviving_prior + retained_clients) * avg_aum
        average_retained_aum = (retained_stock + surviving_prior + retained_clients) * avg_aum / 2
        retained_stock = surviving_prior + retained_clients

        incremental_fee_revenue = (
            average_retained_aum * s["fee_rate"]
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
            "retained_stock_clients": retained_stock,
            "average_retained_aum_rub": average_retained_aum,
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
            (total_benefits - total_cost) / total_cost * 100 if total_cost else np.nan,
        "payback_years": payback,
        "discount_rate_pct": discount_rate * 100,
        "positive_npv": npv > 0,
        "data_type": "scenario_model"
    }

    return df, summary

