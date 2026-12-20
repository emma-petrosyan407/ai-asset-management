from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import norm, fisher_exact

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "tables"
OUT.mkdir(parents=True, exist_ok=True)

# Observed synthetic client-level outcomes
outcomes = pd.read_csv(OUT / "client_outcomes.csv").set_index("experiment_group")
assert outcomes.index.is_unique and set(outcomes.index) == {"AI", "Control"}
n_ai, n_control = (int(outcomes.loc[g, "clients"]) for g in ("AI", "Control"))
churn_ai, churn_control = (int(outcomes.loc[g, "churned_clients"]) for g in ("AI", "Control"))
assert n_ai > 0 and n_control > 0
assert 0 <= churn_ai <= n_ai and 0 <= churn_control <= n_control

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
    "relative_change_pct": effect / p_control * 100 if p_control else np.nan,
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
        if not 0 <= p2 < p1 < 1:
            continue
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
            "feasible_with_5000_clients": n * 2 <= n_ai + n_control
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

# Exploratory reached-client estimand; bootstrap independent clients within arms.
from scipy.stats import ttest_ind
client = pd.read_csv(OUT / 'client_interaction_outcomes.csv')
assert client.client_id.is_unique
rng = np.random.default_rng(2026)
rows = []
for metric in ['response_minutes', 'acceptance', 'suitability', 'human_review']:
    x, y = [client.loc[client.experiment_group.eq(g), metric].to_numpy() for g in ['AI','Control']]
    draws = np.array([rng.choice(x, len(x)).mean()-rng.choice(y,len(y)).mean() for _ in range(4000)])
    lo, hi = np.quantile(draws, [.025,.975])
    rows.append(dict(metric=metric, ai_clients=len(x), control_clients=len(y), ai_mean=x.mean(), control_mean=y.mean(), difference=x.mean()-y.mean(), ci_lower=lo, ci_upper=hi, p_value=ttest_ind(x,y,equal_var=False).pvalue, estimand='reached clients; exploratory', data_type='synthetic'))
res = pd.DataFrame(rows)
# Holm correction across four exploratory endpoints.
order = np.argsort(res.p_value.to_numpy())
adj = np.empty(len(res)); adj[order] = np.minimum(1,np.maximum.accumulate(res.p_value.to_numpy()[order]*np.arange(len(res),0,-1)))
res['holm_p_value'] = adj
res.to_csv(OUT / 'experiment_client_operational.csv',index=False)
print(res.to_string(index=False))
