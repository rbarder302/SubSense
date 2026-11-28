# SubSense

**Make every dollar count.**

SubSense is a personal finance application that transforms recurring
subscription expenses into personalized wealth-building strategies
while preserving the lifestyle preferences of its users.

## The Problem

Subscription-based services have become a significant part of everyday
consumer spending. However, traditional subscription trackers focus
primarily on expense visibility rather than helping users make
strategic financial decisions.

SubSense bridges this gap by connecting subscription management,
personalized financial optimization, and long-term investment planning.

## Key Features

### Financial Overview
- Interactive subscription spending dashboard
- Monthly and annual spending projections
- Spending breakdown by category
- Potential savings and investment projections
- Personalized spending insights

### Subscription Management
- Add, edit, and remove subscriptions
- Categorize recurring expenses
- Plan subscription cancellations
- Track potential monthly and annual savings

### Savings Optimizer
- Define personalized financial goals
- Customize investment horizons and assumed annual returns
- Establish personal spending priorities
- Assign subscription usage frequencies
- Protect essential subscriptions from cancellation recommendations
- Generate personalized subscription cancellation plans
- Measure lifestyle value preservation
- Visualize projected long-term investment growth

## Optimization Methodology

SubSense uses a goal-based optimization algorithm designed to
minimize lifestyle disruption while satisfying a user's financial
savings requirements.

Each subscription receives a weighted utility score:

**Subscription Utility = Usage Frequency × Category Importance**

The optimizer evaluates eligible subscription combinations based on:

1. Meeting the required monthly savings target
2. Minimizing total weighted utility loss
3. Minimizing the number of cancellations
4. Minimizing unnecessary excess savings

Protected subscriptions are excluded from cancellation recommendations.

For larger subscription portfolios, a heuristic approach is used
to maintain computational efficiency.

## Lifestyle Preservation Score

The Lifestyle Preservation Score measures the percentage of
estimated subscription utility retained after implementing
a recommended savings plan.

This allows users to evaluate the trade-off between financial
progress and their personal lifestyle preferences.

## Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Application logic and financial optimization |
| Streamlit | Interactive web application |
| Pandas | Data processing and analysis |
| Plotly | Interactive financial visualizations |
| HTML & CSS | Custom user interface and styling |

## Installation

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Launch the application:

```bash
python -m streamlit run app.py
```

Open the local URL displayed in your terminal.

## Project Background

SubSense was developed as a FinTech capstone project at the
University of Florida through the Finance Professional
Development Program's FinTech Track.

The project combines personal finance, product design,
financial modeling, and computational optimization to address
a real-world consumer financial problem.

## Disclaimer

SubSense is an educational financial planning tool and does not
provide investment advice or execute subscription cancellations.

Investment projections are hypothetical and exclude taxes,
fees, and inflation. Actual investment returns may vary.
Lifestyle utility scores are based on subjective user preferences
and are not empirically validated measures of quality of life.

---

**SubSense — Spend intentionally. Invest thoughtfully.**