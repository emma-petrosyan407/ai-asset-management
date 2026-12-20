from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import norm, fisher_exact

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "tables"
OUT.mkdir(parents=True, exist_ok=True)

# Observed synthetic client-level outcomes
n_ai = 2500
n_control = 2500
churn_ai = 224
churn_control = 255

p_ai = churn_ai / n_ai
p_control = churn_control / n_control

effect = p_ai - p_control

se = np.sqrt(
    p_ai * (1 - p_ai) / n_ai
    + p_control * (1 - p_control) / n_control
)

ci_low = effect - 1.96 * se
ci_high = effect + 1.96 * se

_, p_value = fisher_exact([
    [churn_ai, n_ai - churn_ai],
    [churn_control, n_control - churn_control]
])

results = pd.DataFrame([{
    "metric": "Annual client churn",
    "ai_clients": n_ai,
    "control_clients": n_control,
    "ai_churn_pct": p_ai * 100,
    "control_churn_pct": p_control * 100,
    "effect_pp": effect * 100,
    "relative_change_pct": effect / p_control * 100,
    "ci_lower_pp": ci_low * 100,
    "ci_upper_pp": ci_high * 100,
    "p_value": p_value,
    "significant": p_value < 0.05,
    "data_type": "synthetic"
}])

results.to_csv(
    OUT / "experiment_churn_results.csv",
    index=False
)

# Sample size planning
rows = []

for power in [0.80, 0.90]:
    for mde_pp in [0.5, 1.0, 1.5, 2.0, 3.0]:
        p1 = p_control
        p2 = p1 - mde_pp / 100
        p_avg = (p1 + p2) / 2

        z_alpha = norm.ppf(0.975)
        z_beta = norm.ppf(power)

        n = (
            z_alpha * np.sqrt(2 * p_avg * (1 - p_avg))
            + z_beta * np.sqrt(
                p1 * (1 - p1) + p2 * (1 - p2)
            )
        ) ** 2 / (p1 - p2) ** 2

        n = int(np.ceil(n))

        rows.append({
            "baseline_churn_pct": p1 * 100,
            "mde_pp": mde_pp,
            "alpha": 0.05,
            "power": power,
            "clients_per_group": n,
            "total_clients": n * 2,
            "feasible_with_5000_clients": n * 2 <= 5000
        })

plan = pd.DataFrame(rows)

plan.to_csv(
    OUT / "experiment_sample_size.csv",
    index=False
)

print("\n=== CHURN EXPERIMENT ===")
print(results.T.to_string(header=False))

print("\n=== SAMPLE SIZE PLANNING ===")
print(plan.to_string(index=False))

print("\n=== BUSINESS CONCLUSION ===")

if p_value < 0.05:
    print("Statistical difference detected.")
else:
    print("Insufficient evidence of a churn difference.")

print("Synthetic results do not prove real AI effectiveness.")
print("EXPERIMENT DESIGN: COMPLETE")
