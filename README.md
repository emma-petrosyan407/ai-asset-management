# AI Asset Management
### Business Analytics, Financial Modeling & Investment Decision Support

## Project Overview

An end-to-end analytical project evaluating the
economic feasibility of artificial intelligence
adoption in an asset management company.

The objective is to determine whether AI adoption
creates sufficient business value to justify
implementation and operating costs.

## Executive Summary

The analysis suggests that immediate full-scale
implementation is not financially justified
under the base-case assumptions.

A controlled pilot is recommended before
committing to a full-scale investment.

| Scenario | Three-year NPV | ROI |
|---|---:|---:|
| Pessimistic | -15.00M RUB | -96.23% |
| Base | -3.72M RUB | -18.03% |
| Optimistic | +11.51M RUB | +195.17% |

Key findings:

- Break-even active time saving: 25.76 minutes
  per interaction under base-case assumptions.
- Base-case NPV without retention benefits:
  -6.02M RUB.
- Negative NPV in 98.66% of illustrative
  Monte Carlo simulations.

## Dataset

The reproducible synthetic dataset includes:

- 5,000 clients
- 60,000 monthly client observations
- 19,098 client interactions
- 240 market events

## Analytical Framework

### 1. Data Engineering and SQL

- Synthetic data generation
- Relational data structure
- SQL transformations and aggregations
- Data quality and financial reconciliation

### 2. Client and Business Analytics

- Assets under management (AUM)
- Client segmentation
- Net capital flows
- Management fee revenue
- Customer retention and churn
- Operational efficiency

### 3. Statistical Analysis

- Treatment and control group comparison
- Hypothesis testing
- Confidence intervals
- Client-level aggregation
- Statistical power and sample size planning

### 4. Financial Modeling

- Three-year investment model
- Discounted cash flow analysis
- NPV, ROI and payback period
- Operational cost savings
- Customer retention economics
- Scenario and break-even analysis

### 5. Risk and Uncertainty

- Sensitivity analysis
- Monte Carlo simulation
- 10,000 simulated outcomes
- Downside risk assessment
- Alternative retention assumptions

### 6. Business Intelligence

Interactive Streamlit dashboard with seven pages:

1. Executive Overview
2. Client Analytics
3. Experiment Analysis
4. Financial Impact
5. Risk & Sensitivity
6. Investment Simulator
7. Methodology

The investment simulator supports seven
adjustable financial and operational parameters.

## Technology Stack

- Python
- SQL / SQLite
- Pandas
- NumPy
- SciPy
- Jupyter Notebook
- Streamlit
- Plotly
- Git / GitHub
- unittest

## Project Structure

    src/          Data generation and analytical models
    sql/          SQL transformations
    notebooks/    Exploratory and financial analysis
    dashboard/    Interactive Streamlit application
    tests/        Automated tests
    docs/         Methodology and business recommendations
    reports/      Generated analytical outputs

## Quality Assurance

| Validation | Result |
|---|---:|
| Automated tests | 15/15 |
| Financial reconciliation | 9/9 |
| Simulator business logic | 7/7 |
| Simulator numerical reconciliation | 49/49 |
| Dashboard regression | 7/7 |
| Clean-copy dashboard validation | 7/7 |
| Fresh environment pipeline | Passed |

## How to Run

Clone the repository:

    git clone https://github.com/emma-petrosyan407/ai-asset-management.git
    cd ai-asset-management

Create a virtual environment:

    python3 -m venv .venv
    source .venv/bin/activate

Install dependencies:

    python -m pip install -r requirements.txt

Generate data and run the analytical pipeline:

    bash run_pipeline.sh

Launch the dashboard:

    python -m streamlit run dashboard/app.py

Generated datasets and intermediate outputs
are recreated by the analytical pipeline.

## Documentation

- [Executive Decision Report](docs/EXECUTIVE_REPORT.md)
- [Project Charter](docs/PROJECT_CHARTER.md)
- [Statistical Review](docs/STATISTICAL_REVIEW.md)
- [Financial Review](docs/FINANCE_REVIEW.md)
- [Uncertainty Analysis](docs/UNCERTAINTY.md)

## Limitations

All business data are synthetic.

Experimental findings demonstrate statistical
methods and do not establish real-world AI
effectiveness.

Financial results represent modeled scenarios,
not realized company performance.

Monte Carlo probabilities depend on illustrative
input distributions.

This project evaluates the economics of AI adoption
rather than implementing a production AI system.

## Author

Emma Petrosyan

Faculty of Economics
Lomonosov Moscow State University

## Dashboard Preview

Interactive Streamlit dashboard with seven analytical pages.

![Executive Overview](docs/screenshots/01_overview.png)

### Dashboard pages

- [Executive Overview](docs/screenshots/01_overview.png)
- [Client Analytics](docs/screenshots/02_clients.png)
- [Experiment Analysis](docs/screenshots/03_experiment.png)
- [Financial Impact](docs/screenshots/04_finance.png)
- [Risk & Sensitivity](docs/screenshots/05_risk.png)
- [Investment Simulator](docs/screenshots/06_simulator.png)
- [Methodology](docs/screenshots/07_methodology.png)
