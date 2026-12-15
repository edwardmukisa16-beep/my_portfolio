# East Africa Macro, Commodity & Fixed Income Monitor

> **Last Automated Refresh:** 2026-12-15 10:04 EAT (2026-12-15 07:04 UTC)  
> **Scope:** Regional FX (`UGX`, `KES`), Terms-of-Trade Commodities (`Brent Crude`, `Gold`), and Sovereign Yield Curves

## 1. Automated Macro & Commodity Commentary

* **Brent Crude Oil ($85.06/bbl | 1M: -11.25%, YTD: +40.02%, 30D Vol: 45.1%):** Crude remains elevated on a year-to-date basis while pulling back over the past month. Because Uganda and Kenya are net importers of refined fuel, elevated crude prices widen the regional import bill, increase interbank USD demand, and transmit into transport and Energy, Fuel & Utilities (EFU) inflation—a key driver behind Bank of Uganda monetary tightening. Conversely, sustained oil prices above $80/bbl support long-term fiscal and upstream investment economics for Uganda's Lake Albert oil projects (Tilenga, Kingfisher, and EACOP).
* **Gold Bullion ($3,716.30/oz | 1M: -4.37%, YTD: -14.17%, 30D Vol: 30.4%):** Spot gold is consolidating lower over the trailing 30 trading days against a backdrop of elevated US real yields and US Dollar strength. As gold is Uganda's largest single export earner by value and a core East African commodity export, price swings directly shape regional export receipts and current-account FX inflows—acting as a natural balance-of-payments counterweight to refined petroleum imports.
* **East African FX & Sovereign Curve (`USD/UGX` 4,331.2, YTD +20.82% | `USD/KES` 130.13, YTD +1.59%):** Regional currency trajectories (`KES/UGX` at `33.28`) reflect the tug-of-war between energy import outflows, commodity export receipts, and central bank liquidity management. On the domestic fixed-income side, Bank of Uganda 10-Year (`17.00%`) and 15-Year (`17.93%`) cut-off yields continue to offer substantial nominal carry to compensate investors for imported energy inflation and FX risk.

---

## 2. Live Commodity, Regional FX & Benchmark Yield Monitor

| Asset | Category | Latest | 1D Change | 1M Change | YTD | 30D Ann. Vol |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Brent Crude | Energy (Import Driver) | $85.06 | +0.33% | -11.25% | +40.02% | 45.1% |
| Gold | Precious Metals (Export Driver) | $3,716.30 | +0.72% | -4.37% | -14.17% | 30.4% |
| USD / UGX | East Africa FX | 4,331.2 | +2.59% | +7.92% | +20.82% | 15.6% |
| USD / KES | East Africa FX | 130.13 | +3.08% | +0.84% | +1.59% | 24.0% |
| KES / UGX | East Africa FX | 33.28 | -0.47% | +7.02% | +18.93% | 27.2% |
| US 3Y Yield | Global Rate Benchmark | 4.72% | -3 bps | -2 bps | +117 bps | 24.0% |
| US 10Y Yield | Global Rate Benchmark | 4.88% | -5 bps | -10 bps | +69 bps | 19.1% |
| US 20Y Yield | Global Rate Benchmark | 5.30% | -5 bps | -9 bps | +49 bps | 14.8% |

---

## Bank of Uganda Benchmark Treasury Bonds

| Tenor | Cut-Off Yield | Auction_Date | ISIN |
| --- | ---: | --- | --- |
| 2-Year | 16.000% | 2026-10-28 | UG12G0911285 |
| 3-Year | 15.900% | 2026-11-25 | UG12G0609291 |
| 5-Year | 16.800% | 2026-10-28 | UG12H1305327 |
| 10-Year | 17.000% | 2026-11-25 | UG12K1405378 |
| 15-Year | 17.925% | 2026-10-28 | UG12K0509410 |
| 20-Year | 17.750% | 2026-11-25 | UG12L1608466 |

---

## 3. Regional Visuals & Term Structure

![Market Dashboard Snapshot](./market_snapshot.png)

---

### Methodology Notes
* **Terms-of-Trade Selection:** Tracks **Brent Crude** (Uganda/Kenya refined petroleum import cost & inflation driver) and **Gold** (Uganda's top export earner & current-account FX buffer), removing unrelated US equity indices.
* **Uganda Government Yield Curve:** Primary market cut-off yields across benchmark maturities (3Y, 10Y, 15Y, and 20Y) sourced from Bank of Uganda auction releases.
* **Global Rate Benchmark:** Daily US Treasury yields (`DGS3`, `DGS10`, `DGS20` via FRED) serve as the global risk-free rate and USD opportunity-cost reference.
* **Realized Volatility:** 30-trading-day standard deviation of daily logarithmic returns annualized by $\sqrt{252}$.
