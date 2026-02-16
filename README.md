# Crypto Risk Metrics: BTC vs ETH + 50/50 Portfolio

This project analyzes financial risk metrics for Bitcoin (BTC) and Ethereum (ETH) using historical daily price data from CoinGecko.

The goal of the project is to demonstrate practical skills in:
- Data collection via API
- Financial return calculations
- Risk analysis
- Portfolio construction
- Clean, reproducible project structure

---

## Implemented Risk Metrics

For each asset and portfolio:

- Daily returns
- Cumulative return (growth of $1)
- Daily volatility
- Annualized volatility
- Value at Risk (VaR 95%, 99%)
- Conditional Value at Risk (CVaR 95%, 99%)
- Maximum drawdown
- Sharpe ratio (risk-free rate assumed 0)
- 30-day rolling volatility
- 30-day rolling Sharpe ratio

---

## Portfolio Construction

An equal-weight (50/50) BTC–ETH portfolio is constructed using matrix-style return aggregation:

```
portfolio_return = 0.5 * btc_return + 0.5 * eth_return
```

Portfolio-level risk metrics are computed using the same methodology as for individual assets.

---

## Key Observations (365-day window)

- ETH exhibits higher volatility than BTC.
- BTC and ETH are strongly correlated (~0.84), limiting diversification benefits.
- A 50/50 portfolio reduces volatility relative to ETH.
- Portfolio drawdown remains significant due to high correlation.
- Risk-adjusted performance (Sharpe ratio) varies across assets depending on period.

---

## Project Structure

project_04_crypto-risk-metrics/
├─ data/ # Generated CSVs (ignored by git)
├─ notebooks/
│ └─ risk_analysis.ipynb # Main analysis notebook
├─ scripts/
│ └─ fetch_data.py # CoinGecko downloader
├─ reports/ # Optional exported outputs
├─ requirements.txt
└─ README.md

---

## How to Run

### 1. Create virtual environment

```bash
python -m venv .venv
source .venv/Scripts/activate   # Windows Git Bash
pip install -r requirements.txt
```

### 2. Fetch Data

```bash
python scripts/fetch_data.py --coin bitcoin --vs usd --days 365
python scripts/fetch_data.py --coin ethereum --vs usd --days 365
```

### 3. Run Notebook
```bash
jupyter notebook
```

Open:
notebooks/risk_analysis.ipynb

---

## Methodology Overview

Load daily price data from CSV.

Compute simple daily returns using pct_change().

Construct cumulative return series.

Estimate risk metrics from daily returns.

Align BTC and ETH returns by timestamp.

Compute correlation matrix.

Construct equal-weight portfolio.

Compare risk-adjusted performance.

---

## Data Source

CoinGecko public API
All timestamps handled in UTC.

---

## Future Improvements

- Add configurable risk-free rate
- Compare log returns vs simple returns
- Add rolling correlation
- Add efficient frontier and optimization
- Add transaction costs and periodic rebalancing

---

## Notes

This is a structured portfolio project focused on clarity, reproducibility, and financial risk analysis in Python.

---

## Key Findings

- ETH exhibits substantially higher volatility than BTC over the analyzed period (≈65% vs ≈38% annualized).

- BTC and ETH returns are highly correlated (≈0.84), limiting diversification benefits.

- The equal-weight (50/50) portfolio reduces volatility relative to ETH but remains riskier than BTC.

- ETH experiences the deepest drawdowns (≈-62%), while BTC drawdowns are slightly milder (≈-50%).

- The 50/50 portfolio improves risk-adjusted performance relative to BTC alone, but the Sharpe ratio remains negative across all assets during the period.

Overall, diversification moderately improves the risk-adjusted profile, but high correlation between major crypto assets limits its effectiveness.


---

## Limitations

- The analysis uses simple daily returns and does not account for intraday dynamics.
- No risk-free rate is included in the Sharpe ratio calculation.
- Transaction costs, slippage, and liquidity constraints are not considered.
- The portfolio assumes static equal weights (no rebalancing strategy).
- Results are based on historical data and may not generalize to future market conditions.
- The sample period is limited to 365 days.
---
