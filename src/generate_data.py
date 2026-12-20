from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "synthetic"
OUT.mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng(42)
n = 5000

# 1. Client profiles

clients = pd.DataFrame({
    "client_id": np.arange(1, n + 1),
    "age": rng.integers(25, 76, n),
    "risk_profile": rng.choice(
        ["Conservative", "Balanced", "Aggressive"],
        n, p=[0.35, 0.45, 0.20]
    ),
    "tenure_months": rng.integers(1, 121, n),
    "initial_aum_rub": np.round(
        rng.lognormal(np.log(2000000), 1.1, n), 2
    )
})

clients["segment"] = pd.cut(
    clients["initial_aum_rub"],
    bins=[0, 1000000, 5000000, np.inf],
    labels=["Mass", "Affluent", "Premium"]
)

clients["annual_fee_rate"] = clients["segment"].map({
    "Mass": 0.015,
    "Affluent": 0.012,
    "Premium": 0.009
}).astype(float)

clients["experiment_group"] = rng.permutation(
    np.repeat(["Control", "AI"], n // 2)
)

# 2. Synthetic market events

events = pd.DataFrame({
    "event_id": np.arange(1, 241),
    "event_date": pd.Timestamp("2025-01-01")
        + pd.to_timedelta(
            rng.integers(0, 365, 240), unit="D"
        ),
    "event_type": rng.choice(
        ["Rate decision", "Market correction",
         "Earnings", "Currency movement"],
        240
    ),
    "severity": rng.choice(
        ["Low", "Medium", "High"],
        240, p=[0.4, 0.4, 0.2]
    )
}).sort_values("event_date")

# 3. Monthly asset dynamics

aum = clients["initial_aum_rub"].to_numpy().copy()
fees = clients["annual_fee_rate"].to_numpy()
active = np.ones(n, dtype=bool)

monthly_frames = []

for month in pd.date_range(
    "2025-01-01", periods=12, freq="MS"
):
    opening = aum.copy()
    active_start = active.copy()

    market_return = rng.normal(0.005, 0.025)

    investment_pnl = np.round(
        opening * market_return, 2
    )

    available = opening + investment_pnl

    churn = active & (rng.random(n) < 0.008)

    net_flow = np.where(
        active,
        np.round(opening * rng.normal(
            0.002, 0.025, n
        ), 2),
        0
    )

    net_flow = np.maximum(net_flow, -available)
    net_flow[churn] = -available[churn]

    closing = np.round(available + net_flow, 2)

    fee_revenue = np.round(
        (opening + closing) / 2 * fees / 12, 2
    )

    active = active & ~churn

    monthly_frames.append(pd.DataFrame({
        "client_id": clients["client_id"],
        "month": month,
        "opening_aum_rub": opening,
        "investment_pnl_rub": investment_pnl,
        "net_flow_rub": net_flow,
        "closing_aum_rub": closing,
        "fee_revenue_rub": fee_revenue,
        "active_start": active_start.astype(int),
        "churned": churn.astype(int),
        "active_end": active.astype(int)
    }))

    aum = closing

monthly = pd.concat(
    monthly_frames, ignore_index=True
)

# 4. Simulated client interactions

interactions = pd.DataFrame({
    "interaction_id": np.arange(1, 20001),
    "client_id": rng.choice(
        clients["client_id"], 20000
    ),
    "event_id": rng.choice(
        events["event_id"], 20000
    )
})

interactions = interactions.merge(
    clients[["client_id", "experiment_group"]],
    on="client_id"
).merge(
    events[["event_id", "event_date", "severity"]],
    on="event_id"
)

interactions["month"] = (
    interactions["event_date"]
    .dt.to_period("M").dt.to_timestamp()
)

interactions = interactions.merge(
    monthly[["client_id", "month", "active_start"]],
    on=["client_id", "month"]
)

interactions = interactions[
    interactions["active_start"] == 1
].copy()

ai = interactions["experiment_group"].eq("AI")
m = len(interactions)

interactions["response_minutes"] = np.round(
    rng.lognormal(
        np.log(np.where(ai, 15, 45)), 0.5
    ), 2
)

interactions["recommendation_accepted"] = (
    rng.random(m) < np.where(ai, 0.55, 0.45)
).astype(int)

interactions["suitability_passed"] = (
    rng.random(m) < np.where(ai, 0.97, 0.95)
).astype(int)

interactions["human_review_required"] = (
    (interactions["severity"] == "High")
    | (interactions["suitability_passed"] == 0)
).astype(int)

# 5. Data validation

assert clients["client_id"].is_unique
assert events["event_id"].is_unique
assert interactions["interaction_id"].is_unique

assert len(monthly) == n * 12

assert not monthly.duplicated(
    ["client_id", "month"]
).any()

assert (monthly["closing_aum_rub"] >= 0).all()

assert np.allclose(
    monthly["opening_aum_rub"]
    + monthly["investment_pnl_rub"]
    + monthly["net_flow_rub"],
    monthly["closing_aum_rub"],
    atol=0.01, rtol=0
)

assert monthly.groupby(
    "client_id"
)["churned"].sum().max() <= 1

assert interactions["client_id"].isin(
    clients["client_id"]
).all()

assert interactions["event_id"].isin(
    events["event_id"]
).all()

# 6. Save datasets

tables = {
    "clients": clients,
    "market_events": events,
    "client_monthly": monthly,
    "interactions": interactions
}

for name, df in tables.items():
    df["data_type"] = "synthetic"
    df.to_csv(OUT / f"{name}.csv", index=False)
    print(f"{name}: {len(df):,} rows")

print("\nINITIAL AUM:",
      f"{clients.initial_aum_rub.sum():,.2f} RUB")

print("TOTAL FEE REVENUE:",
      f"{monthly.fee_revenue_rub.sum():,.2f} RUB")

print("DATA VALIDATION: SUCCESS")
print("SYNTHETIC DATA GENERATION: COMPLETE")
