# Investment Policy Statement (IPS)
**Strategy Name:** East African Multi-Asset Total Return Strategy  
**Base Currency:** Ugandan Shilling (UGX)  
**Initial Notional Capital:** UGX 100,000,000 (Indexed Base = 100.00)  
**Regulatory Alignment:** Modeled on Capital Markets Authority (CMA) Uganda & URBRA Regional Investment Guidelines  
**Strategic Benchmark:** 45% Regional Equities (25% USE All Share / 20% NSE All Share in UGX) + 45% BoU 10Y Bond + 10% BoU 364D T-Bill

---

## 1. Mandate & Return Objective
The portfolio seeks to deliver consistent real total returns in UGX over a 3-to-5-year horizon by capturing **high-carry Bank of Uganda sovereign yields** alongside **dividend-paying East African blue-chip equities** across Kampala (USE) and Nairobi (NSE).
* **Primary Return Target:** Outperform the Blended East African Benchmark by **+150 bps annualized** net of modeled regional brokerage/CDS transaction friction (`25 bps` per rebalance turnover).
* **Income & Capital Growth Balance:** Anchor portfolio cash flows with sovereign fixed income while using regional banking, telecom, and consumer staples equities to compound long-term real wealth.

## 2. Risk Tolerance & Governance Constraints
* **Volatility Budget:** Target annualized portfolio volatility between **6.0% and 10.0%**.
* **Maximum Drawdown Limit:** Hard risk-committee review triggered if peak-to-trough drawdown exceeds **-12.0%**.
* **Single-Issuer Concentration Caps:**
  * Maximum single equity position: **15.0%** of total NAV at rebalance.
  * Maximum single sovereign bond issue: **30.0%** of total NAV at rebalance.
* **Cross-Border Currency Limit:** Non-UGX East African currency exposure (KES-denominated NSE equities) is capped at **30.0%** of total NAV to limit unhedged `UGX/KES` exchange-rate volatility.
* **Prohibited Activities:** No leverage, short selling, unlisted private debt, or non-EAC offshore securities.

## 3. Strategic Asset Allocation (SAA) & Rebalancing Bands

| Sleeve | Security / Instrument | Exchange / Issuer | Ticker | Target | Min | Max |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: |
| **Uganda Equities** | MTN Uganda Limited | USE (UGX) | `MTNU` | **10.0%** | 7.0% | 14.0% |
| **Uganda Equities** | Stanbic Uganda Holdings Ltd | USE (UGX) | `SBU` | **9.0%** | 6.0% | 13.0% |
| **Uganda Equities** | Bank of Baroda Uganda Ltd | USE (UGX) | `BOBU` | **6.0%** | 3.0% | 10.0% |
| **Kenya Equities** | Safaricom PLC | NSE (KES → UGX) | `SCOM` | **6.0%** | 3.0% | 10.0% |
| **Kenya Equities** | Equity Group Holdings PLC | NSE (KES → UGX) | `EQTY` | **5.0%** | 3.0% | 8.0% |
| **Kenya Equities** | KCB Group PLC | NSE (KES → UGX) | `KCB` | **5.0%** | 3.0% | 8.0% |
| **Kenya Equities** | East African Breweries PLC | NSE (KES → UGX) | `EABL` | **4.0%** | 2.0% | 7.0% |
| **Sovereign Bonds** | BoU 15-Year Treasury Bond (`17.925%`) | Bank of Uganda | `BOU-15Y` | **25.0%** | 20.0% | 30.0% |
| **Sovereign Bonds** | BoU 10-Year Treasury Bond (`17.000%`) | Bank of Uganda | `BOU-10Y` | **20.0%** | 15.0% | 25.0% |
| **Money Market** | BoU 364-Day Treasury Bill (`13.250%`) | Bank of Uganda | `BOU-364D` | **10.0%** | 5.0% | 20.0% |
| **Total Portfolio** | | | | **100.0%** | | |

## 4. Valuation, FX Translation & Rebalancing Policy
* **Cross-Border FX Translation (`KES → UGX`):** Kenyan equities trade in KES on the Nairobi Securities Exchange and are marked-to-market in UGX using the live cross-rate $`\text{UGX/KES}_t = \frac{\text{UGX/USD}_t}{\text{KES/USD}_t}`$ (UGX per 1 KES):

$$
R_{\text{UGX},t} = (1 + R_{\text{KES},t}) \times \frac{\text{UGX/KES}_t}{\text{UGX/KES}_{t-1}} - 1
$$

* **Return Frequency Convention:** Portfolio risk metrics are evaluated on monthly return intervals ($\sqrt{12}$ annualization) to avoid artificial volatility compression from thinly traded regional counters, while `UGX/KES` currency marks update daily via automated market feeds.
* **Rebalancing Schedule:** Calendar rebalancing occurs **quarterly** back to strategic target weights, applying `25 bps` friction to one-way turnover.