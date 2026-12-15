# Institutional Equity Research Desk

## Active Coverage: KCB Group PLC

| Ticker | Rating | Current Price | 12M Target Price | Implied Upside | Cost of Equity | Terminal Growth |
| :--- | :---: | ---: | ---: | ---: | ---: | ---: |
| `KCB (NSE / USE)` | **BUY** | KES 51.50 | **KES 72.30** | **+40.4%** | 16.5% | 6.0% |

> **Spot Price Feed:** Regional Price Feed (`ea_market_prices.csv` as of 2026-12-15) | **Last Refresh:** 2026-12-15 10:43 EAT  
> **Report Document:** *Full PDF report (`KCB_Group_Equity_Research_2026.pdf`) scheduled for upload in this directory.* | **Model Inputs:** [`kcb_inputs.csv`](./kcb_inputs.csv)

---

### 1. Valuation Synthesis & Football Field

| Methodology | Weight | Bear | Base | Bull |
| --- | ---: | ---: | ---: | ---: |
| Residual Income (Excess Return) | 40% | KES 72.19 | KES 94.98 | KES 132.81 |
| Multi-Stage Dividend Discount (DDM) | 40% | KES 33.04 | KES 40.28 | KES 52.00 |
| Justified Price-to-Book (P/B) | 20% | KES 70.52 | KES 90.95 | KES 124.15 |
| **Blended Intrinsic Value / Target** | **100%** | **KES 56.19** | **KES 72.30** | **KES 98.76** |

![Valuation Football Field](./valuation_football_field.png)

---

### 2. Two-Way Sensitivity Matrix: Cost of Equity ($`k_e`$) vs. Terminal Growth ($`g`$)

Blended 50/50 Residual Income and Dividend Discount intrinsic value per share (KES):

| Cost of Equity (ke) | g = 5.00% | g = 5.50% | g = 6.00% | g = 6.50% | g = 7.00% |
| --- | ---: | ---: | ---: | ---: | ---: |
| 15.00% | KES 78.23 | KES 79.77 | KES 81.48 | KES 83.39 | KES 85.54 |
| 15.75% | KES 71.54 | KES 72.71 | KES 74.00 | KES 75.43 | KES 77.02 |
| 16.50% | KES 65.77 | KES 66.66 | KES 67.63 | KES 68.70 | KES 69.88 |
| 17.25% | KES 60.74 | KES 61.41 | KES 62.15 | KES 62.95 | KES 63.83 |
| 18.00% | KES 56.33 | KES 56.83 | KES 57.38 | KES 57.98 | KES 58.63 |

---

### 3. Modeling Standards & Update Architecture
* **Decoupled Data & Engine:** Fundamental forecasts reside in [`kcb_inputs.csv`](./kcb_inputs.csv) and regional share prices reside in [`ea_market_prices.csv`](../model-portfolio/ea_market_prices.csv). Updating either CSV automatically recalculates intrinsic values, implied upside, and charts via GitHub Actions.
* **Clean Surplus Accounting:** Projected book value per share evolves strictly via $`\text{BVPS}_t = \text{BVPS}_{t-1} + \text{EPS}_t - \text{DPS}_t`$.
