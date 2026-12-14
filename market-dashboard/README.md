# Automated Macro & FX Market Dashboard

> **Last Automated Refresh:** 2026-12-14 23:57 EAT (2026-12-14 20:57 UTC)  
> **Pipeline:** Python (`yfinance`, `pandas`, `matplotlib`) + GitHub Actions CI/CD

## Market Snapshot & Volatility Monitor

| Asset | Category | Latest | 1D Change | 1M Change | YTD | 30D Ann. Vol |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| S&P 500 | Global Equities | 6,995.78 | -1.00% | -7.86% | +2.00% | 28.0% |
| US 10Y Yield | Fixed Income | 4.86% | -2 bps | -24 bps | +67 bps | 18.9% |
| Brent Crude | Commodities | $84.80 | +0.04% | -11.50% | +39.59% | 54.9% |
| Gold | Commodities | $3,688.20 | -1.48% | -5.07% | -14.81% | 30.8% |
| USD / UGX | East Africa FX | 4,331.2 | +3.45% | +8.29% | +20.82% | 16.9% |
| USD / KES | East Africa FX | 130.00 | +0.72% | +0.78% | +1.49% | 22.5% |

---

## Cross-Asset & Regional FX Visuals

![Market Dashboard Snapshot](./market_snapshot.png)

---

### Methodology Notes
* **Realized Volatility:** Computed as the 30-trading-day standard deviation of daily logarithmic returns, annualized by $\sqrt{252}$.
* **Yield Conventions:** Fixed-income yield changes (US 10Y Treasury) are expressed in basis points (`bps`); equities, commodities, and spot FX rates are expressed in percentage changes.
* **Data Source:** Public end-of-day market feeds retrieved programmatically via Yahoo Finance.
