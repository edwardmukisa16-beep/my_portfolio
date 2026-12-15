# East African Capital Markets, Equity Research & Quantitative Portfolio Showcase

An institutional-style investment research and portfolio analytics repository focused on **East African capital markets (`USE` & `NSE`)**, **sovereign fixed-income curves (`Bank of Uganda`)**, and **automated macro/FX monitoring**.

---

## Executive Desk Directory

| Workstream | Core Focus & Methodology | Key Outputs |
| :--- | :--- | :--- |
| **[1. East Africa Macro & FX Monitor](./market-dashboard/)** | Automated weekday pipeline tracking `Brent Crude`, `Gold`, `USD/UGX`, `USD/KES`, `KES/UGX`, and Bank of Uganda `3Y–20Y` vs. US Treasury yield curves | [Live Market Table & 6-Panel Chart](./market-dashboard/README.md) |
| **[2. East African Multi-Asset Model Portfolio](./model-portfolio/)** | Rules-based `UGX 100M` mandate (`CMA`/`URBRA` regional alignment) combining `USE` & `NSE` equities (`45%`) with `BoU` bonds & T-bills (`55%`) | [Investment Policy Statement](./model-portfolio/IPS.md) · [Backtest Tear Sheet](./model-portfolio/README.md) |
| **[3. Institutional Equity Research Desk](./equity-research/)** | Fundamental bank coverage (`KCB Group PLC`) utilizing Residual Income, Multi-Stage DDM, Justified P/B, and two-way sensitivity matrices | [Valuation Summary & Football Field](./equity-research/README.md) |
| **[4. Quantitative Methodology Templates](./methodology-templates/)** | Sanitized Brinson-Fachler performance attribution engine decomposing active UGX excess return into Allocation, Selection, and Interaction effects | [Attribution Table & Bridge Chart](./methodology-templates/README.md) |

---

## Live Automated Dashboards

### East Africa Macro, Terms-of-Trade & Sovereign Yield Monitor
*Refreshed automatically every weekday at 21:00 EAT via Python (`yfinance`, FRED CSV, `pandas`, `matplotlib`) and GitHub Actions.*

![East Africa Macro & FX Snapshot](./market-dashboard/market_snapshot.png)

---

### East African Multi-Asset Model Portfolio Tear Sheet (`Base = UGX 100.0M`)
*Quarterly rebalanced strategy incorporating live `KES/UGX` cross-currency translation for Nairobi-listed equities and primary auction yields for Bank of Uganda 10Y (`17.00%`) and 15Y (`17.93%`) bonds.*

![East African Model Portfolio Tear Sheet](./model-portfolio/portfolio_tearsheet.png)

---

## Equity Valuation & Attribution Highlights

* **Equity Valuation (`KCB Group PLC`):** Blended intrinsic value derived from 5-year clean-surplus Residual Income (`40%`), Dividend Discount (`40%`), and Justified P/B (`20%`) models — [View Football Field & $k_e$ vs. $g$ Sensitivity Matrix](./equity-research/README.md).
* **Performance Attribution (`Brinson-Fachler`):** Orthogonal decomposition of portfolio alpha across regional equity and sovereign fixed-income sleeves — [View Attribution Bridge](./methodology-templates/README.md).

---

### Technical Stack & Governance Standards
* **Languages & Libraries:** Python (`pandas`, `numpy`, `matplotlib`, `yfinance`), GitHub Actions CI/CD, Markdown/LaTeX financial documentation.
* **Data Integrity & Compliance:** Built exclusively on public market feeds, audited annual reports, and sanitized demonstration weights in strict adherence to CFA Institute Standards on confidentiality and fair representation.