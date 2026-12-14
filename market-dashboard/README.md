# Automated Macro, Fixed Income & FX Market Dashboard

> **Last Automated Refresh:** 2026-12-15 00:19 EAT (2026-12-14 21:19 UTC)  
> **Pipeline:** Python (`yfinance`, FRED CSV, `pandas`, `matplotlib`) + GitHub Actions CI/CD

## Global Cross-Asset & US Treasury Monitor (3Y, 10Y, 20Y)

| Asset | Category | Latest | 1D Change | 1M Change | YTD | 30D Ann. Vol |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| S&P 500 | Global Equities | 6,984.58 | -1.15% | -8.01% | +1.84% | 28.0% |
| Brent Crude | Commodities | $84.78 | +0.01% | -11.52% | +39.56% | 54.9% |
| Gold | Commodities | $3,685.00 | -1.57% | -5.16% | -14.89% | 30.9% |
| USD / UGX | East Africa FX | 4,331.2 | +3.45% | +8.29% | +20.82% | 16.9% |
| USD / KES | East Africa FX | 130.00 | +0.72% | +0.78% | +1.49% | 22.5% |
| US 3Y Yield | US Treasuries | 4.75% | +1 bps | +17 bps | +120 bps | 23.9% |
| US 10Y Yield | US Treasuries | 4.93% | +1 bps | +5 bps | +74 bps | 19.3% |
| US 20Y Yield | US Treasuries | 5.35% | +0 bps | +6 bps | +54 bps | 15.1% |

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

## Term Structure, Regional FX & Volatility Visuals

![Market Dashboard Snapshot](./market_snapshot.png)

---

### Methodology Notes
* **US Treasury Term Structure:** Daily constant-maturity yields (`DGS3`, `DGS10`, `DGS20`) retrieved automatically from Federal Reserve Economic Data (FRED); changes are reported in basis points (`bps`).
* **Uganda Government Yield Curve:** Primary market cut-off yields across benchmark maturities (including 3Y, 10Y, 15Y, and 20Y bonds) sourced from Bank of Uganda auction releases.
* **Realized Volatility:** 30-trading-day standard deviation of daily logarithmic returns annualized by $\sqrt{252}$.
