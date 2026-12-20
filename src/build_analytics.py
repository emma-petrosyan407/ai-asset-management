from pathlib import Path
import sqlite3
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/synthetic"
OUT = ROOT / "reports/tables"
DB = ROOT / "data/processed/asset_management.db"

OUT.mkdir(parents=True, exist_ok=True)
DB.parent.mkdir(parents=True, exist_ok=True)

with sqlite3.connect(DB) as conn:

    for name in [
        "clients",
        "market_events",
        "client_monthly",
        "interactions"
    ]:
        df = pd.read_csv(DATA / f"{name}.csv")
        df.to_sql(
            name, conn,
            if_exists="replace",
            index=False
        )
        print(f"LOADED: {name} | {len(df):,}")

    conn.executescript("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_clients
            ON clients(client_id);

        CREATE UNIQUE INDEX IF NOT EXISTS idx_monthly
            ON client_monthly(client_id, month);

        CREATE UNIQUE INDEX IF NOT EXISTS idx_events
            ON market_events(event_id);

        CREATE UNIQUE INDEX IF NOT EXISTS idx_interactions
            ON interactions(interaction_id);
    """)

    results = {}

    for path in sorted((ROOT / "sql").glob("*.sql")):
        df = pd.read_sql_query(path.read_text(), conn)
        df["data_type"] = "synthetic"
        df.to_csv(OUT / f"{path.stem}.csv", index=False)
        results[path.stem] = df
        print(f"SQL PASS: {path.stem} | {len(df)} rows")

monthly = results["monthly_kpis"]
segments = results["client_segments"]
experiment = results["experiment_metrics"]
outcomes = results["client_outcomes"]

assert len(monthly) == 12
assert segments["clients"].sum() == len(pd.read_csv(DATA / "clients.csv"))
assert outcomes["clients"].sum() == segments["clients"].sum()
assert experiment["interactions"].sum() == len(pd.read_csv(DATA / "interactions.csv"))

assert np.allclose(
    monthly["opening_aum"]
    + monthly["investment_pnl"]
    + monthly["net_flow"],
    monthly["closing_aum"],
    atol=1, rtol=0
)

assert np.isclose(
    monthly["fee_revenue"].sum(),
    segments["annual_fee_revenue"].sum(),
    atol=0.01, rtol=0
)

assert np.allclose(
    monthly["closing_aum"].iloc[:-1],
    monthly["opening_aum"].iloc[1:],
    atol=0.01, rtol=0
)

print("\n=== EXECUTIVE SUMMARY ===")

print("Initial AUM:",
      round(monthly.opening_aum.iloc[0], 2))

print("Final AUM:",
      round(monthly.closing_aum.iloc[-1], 2))

print("Annual net flow:",
      round(monthly.net_flow.sum(), 2))

print("Investment PnL:",
      round(monthly.investment_pnl.sum(), 2))

print("Annual fee revenue:",
      round(monthly.fee_revenue.sum(), 2))

print("Annual churn rate:",
      round(monthly.churned_clients.sum()
            / outcomes["clients"].sum() * 100, 2), "%")

print("\n=== AI VS CONTROL ===")
print(experiment.to_string(index=False))

print("\n=== CLIENT OUTCOMES ===")
print(outcomes.to_string(index=False))

print("\nSQL VALIDATION: SUCCESS")
print("BUSINESS ANALYTICS: COMPLETE")
