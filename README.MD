# East African Capital Markets & Quantitative Portfolio Showcase

An institutional-style investment analytics repository focused on **East African capital markets (`USE` & `NSE`)**, **Bank of Uganda sovereign yield curves (`3Y–20Y`)**, and **automated macro, oil, and regional FX monitoring**.

---

## Executive Desk Directory

| Workstream | Core Focus & Methodology | Key Outputs |
| :--- | :--- | :--- |
| **[1. East Africa Macro, Oil & Fixed Income Monitor](./market-dashboard/)** | Automated weekday pipeline tracking `Brent Crude` (`USD/Barrel`), regional FX (`UGX/USD`, `KES/USD`, `UGX/KES`), and Bank of Uganda `3Y–20Y` vs. US Treasury yield curves with macro inflation commentary | [Live Market Table & 6-Panel Chart](./market-dashboard/README.md) |
| **[2. East African Multi-Asset Model Portfolio](./model-portfolio/)** | Rules-based `UGX 100M` mandate (`CMA`/`URBRA` regional alignment) combining `USE` (`MTNU`, `SBU`, `BOBU`) & `NSE` (`SCOM`, `EQTY`, `KCB`, `EABL`) equities (`45%`) with `BoU` bonds & T-bills (`55%`) | [Investment Policy Statement](./model-portfolio/IPS.md) · [Backtest Tear Sheet](./model-portfolio/README.md) |

---

## Live Automated Dashboards

### East Africa Macro, Brent Crude Oil & Sovereign Yield Monitor
*Refreshed automatically every weekday at 21:00 EAT via Python (`yfinance`, FRED CSV, `pandas`, `matplotlib`) and GitHub Actions.*

![East Africa Macro & FX Snapshot](./market-dashboard/market_snapshot.png)

---

### East African Multi-Asset Model Portfolio Tear Sheet (`Base = UGX 100.0M`)
*Quarterly rebalanced strategy incorporating live `UGX/KES` cross-currency translation for Nairobi-listed equities and primary auction yields for Bank of Uganda 10Y (`17.00%`) and 15Y (`17.93%`) bonds.*

![East African Model Portfolio Tear Sheet](./model-portfolio/portfolio_tearsheet.png)

---

### Technical Stack & Governance Standards
* **Languages & Automation:** Python (`pandas`, `numpy`, `matplotlib`, `yfinance`), GitHub Actions CI/CD, Markdown/LaTeX financial documentation.
* **Data Integrity & Compliance:** Built exclusively on public market feeds and sanitized portfolio parameters in strict adherence to CFA Institute Standards on confidentiality and fair representation.