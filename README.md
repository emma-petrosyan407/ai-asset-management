# AI Asset Management
### AI Adoption & Financial Decision Analytics

## Project Overview

An analytical portfolio project evaluating the
business and financial feasibility of AI-assisted
client servicing in asset management.

The project combines business analytics,
financial modeling, experimental design,
SQL and interactive business intelligence.

## Business Problem

Can AI-assisted servicing improve operational
efficiency and client retention while generating
positive incremental financial value?

## Data

The project uses reproducible synthetic data:

- 5,000 clients
- 60,000 monthly client observations
- 19,098 service interactions
- 240 market events
- RUB 18.37 billion in initial AUM
- RUB 187.49 million in annual fee revenue

## Analytical Framework

- Data generation and quality validation
- SQL-based business analytics
- Client segmentation and AUM analysis
- AI versus control group comparison
- Statistical hypothesis testing
- Experimental design and sample size planning
- Three-year financial modeling
- NPV, ROI and payback analysis
- Break-even analysis
- Sensitivity analysis across 49 scenarios

## Financial Results

| Scenario | NPV | ROI |
|---|---:|---:|
| Pessimistic | -15.00M RUB | -96.23% |
| Base | -5.05M RUB | -33.70% |
| Optimistic | +8.17M RUB | +140.22% |

The base scenario requires approximately
29.6 active employee minutes saved per
AI-assisted interaction to achieve break-even.

## Business Recommendation

Conduct a controlled pilot before committing
to full-scale implementation.

Validate actual labor savings, incremental
retention, recommendation suitability and
the conversion of operational improvements
into financial benefits.

## Interactive Dashboard

Four analytical modules:

1. Executive Overview
2. Analytical Results
3. Financial Impact
4. Investment Simulator

The simulator supports interactive changes
to implementation costs, labor savings,
retention assumptions and discount rates.

## Technology Stack

Python, Pandas, NumPy, SQL, SciPy,
Streamlit, Plotly and Git.

## Installation

Create and activate a Python virtual environment,
then install the project dependencies:

    pip install -r requirements.txt

Generate synthetic data:

    python src/generate_data.py

Run the complete analytical pipeline:

    bash run_pipeline.sh

Launch the dashboard:

    python -m streamlit run dashboard/app.py

## Quality Assurance

- Synthetic data validation
- SQL calculation validation
- Financial model validation
- Dashboard page tests: 4/4 passed
- Base scenario simulator reconciliation

## Documentation

- [Project Charter](docs/PROJECT_CHARTER.md)
- [Executive Decision Report](docs/EXECUTIVE_REPORT.md)

## Limitations

All business data are synthetic.

Financial outcomes are modeled estimates,
not realized company results.

Synthetic experiments do not establish
real-world AI effectiveness.

The project evaluates AI adoption rather
than implementing a production AI system.

## Author

Emma Petrosyan
Faculty of Economics, Lomonosov Moscow State University

