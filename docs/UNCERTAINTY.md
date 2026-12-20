# Monte Carlo and Financial Risk Analysis

## Methodology

- 10,000 simulations per scenario
- Random seed: 2026
- Independent triangular input distributions
- Three-year investment horizon
- Discount rate: 18%
- Incremental pre-tax cash flows

## Input assumptions

| Parameter | Minimum | Mode | Maximum |
|---|---:|---:|---:|
| Implementation cost, RUB | 4000000 | 6000000 | 8000000 |
| Annual fixed cost, RUB | 1500000 | 2000000 | 3000000 |
| Cost per interaction, RUB | 20 | 30 | 50 |
| Active minutes saved | 5 | 15 | 25 |
| Cash realization | 0.25 | 0.60 | 0.80 |
| Churn reduction, pp | -1 | 1 | 2 |

## Results

Main uncertainty scenario:
- Median NPV: -5.48 million RUB
- Negative NPV share: 98.66%

Zero retention effect scenario:
- Median NPV: -7.06 million RUB
- Negative NPV share: 99.98%

## Validation

- Reproducibility checks
- Missing value checks
- Negative retention scenarios
- Financial reconciliation across 30 sampled simulations
- 15 automated tests passed

## Business recommendation

Conduct a limited pilot before full-scale implementation.
Measure active working time savings, actual cost realization,
customer retention and implementation expenses.

## Limitations

The model uses synthetic business data and illustrative
parameter distributions rather than empirical forecasts.
Input independence is a simplifying assumption.
Simulation frequencies are conditional on these assumptions.
Spearman correlations do not establish causality.
