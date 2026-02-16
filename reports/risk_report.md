# Crypto Risk Analysis Report

## Objective

The objective of this analysis is to evaluate the risk and return characteristics of two major cryptocurrency assets — Bitcoin (BTC) and Ethereum (ETH) — and to assess whether diversification through an equal-weight (50/50) portfolio improves the overall risk profile.

---

## Data

- **Source:** CoinGecko public API  
- **Frequency:** Daily data  
- **Period:** Last 365 days  
- **Assets:** BTC/USD, ETH/USD  
- **Timestamps:** Handled in UTC  

---

## Methodology

The following steps were performed:

1. Load daily price data from CSV files.
2. Compute simple daily returns using `pct_change()`.
3. Construct cumulative return series.
4. Estimate the following risk metrics:
   - Mean daily return
   - Annualized volatility (√252 scaling)
   - Value at Risk (VaR 95%, 99%)
   - Conditional Value at Risk (CVaR 95%, 99%)
   - Maximum drawdown
   - Sharpe ratio (no risk-free rate applied)
5. Align BTC and ETH returns by timestamp.
6. Compute correlation between assets.
7. Construct an equal-weight (50/50) portfolio:

   `portfolio_return = 0.5 × BTC_return + 0.5 × ETH_return`

8. Compute portfolio-level risk metrics using the same methodology.

---

## Results

### Individual Assets

- Ethereum exhibits substantially higher annualized volatility than Bitcoin.
- Both assets experience significant drawdowns during the analyzed period.
- Sharpe ratios are negative for both assets over the sample window.
- BTC and ETH returns are highly correlated (~0.84), limiting diversification benefits.

### 50/50 Portfolio

- Portfolio volatility is lower than Ethereum but higher than Bitcoin.
- Diversification slightly improves the Sharpe ratio relative to BTC alone.
- Maximum drawdown remains significant due to strong correlation between assets.

---

## Key Insights

- Crypto assets exhibit high volatility compared to traditional financial instruments.
- Diversification within highly correlated crypto assets provides limited but measurable risk reduction.
- Risk-adjusted performance remains unstable over short-to-medium time horizons.

---

## Limitations

- The analysis uses simple daily returns and does not account for intraday dynamics.
- No risk-free rate is included in the Sharpe ratio calculation.
- Transaction costs, slippage, and liquidity constraints are not considered.
- The portfolio assumes static equal weights (no rebalancing strategy).
- Results are based on historical data and may not generalize to future market conditions.
- The sample period is limited to 365 days.

---

## Conclusion

Combining BTC and ETH into an equal-weight portfolio moderately improves the risk-adjusted profile, but the strong correlation between major crypto assets limits the effectiveness of diversification. Crypto assets remain highly volatile and subject to substantial drawdowns.
