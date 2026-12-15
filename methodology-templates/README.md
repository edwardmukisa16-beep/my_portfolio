# Quantitative Methodology Templates

## Sanitized Brinson-Fachler Performance Attribution Framework

> **Compliance & Data Notice:** All weights and returns below represent a sanitized, public-market demonstration model (`UGX` base) designed to showcase institutional performance attribution mechanics without exposing any non-public client or manager records.  
> **Last Verification Run:** 2026-12-15 10:51 EAT

### 1. Attribution Summary Table (Active Excess Return = `+120 bps`)

| Sleeve | Port. Wt | Bench. Wt | Active Wt | Port. Ret | Bench. Ret | Allocation | Selection | Interaction | Total Effect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Uganda Equities (USE) | 23.0% | 25.0% | -2.0% | 16.80% | 13.20% | +13 bps | +90 bps | -7 bps | +95 bps |
| Kenya Equities (NSE - UGX) | 22.0% | 20.0% | +2.0% | 34.10% | 36.10% | +33 bps | -40 bps | -4 bps | -11 bps |
| Uganda Sovereign Bonds | 48.0% | 45.0% | +3.0% | 17.51% | 17.00% | -7 bps | +23 bps | +2 bps | +17 bps |
| Uganda Money Market | 7.0% | 10.0% | -3.0% | 13.25% | 13.25% | +19 bps | +0 bps | -0 bps | +19 bps |
| **Total Portfolio** | **100.0%** | **100.0%** | **0.0%** | **20.70%** | **19.50%** | **+57 bps** | **+73 bps** | **-10 bps** | **+120 bps** |

---

### 2. Attribution Decomposition Visuals

![Brinson-Fachler Attribution Bridge](./attribution_bridge.png)

---

### 3. Mathematical Specification (Brinson-Fachler Convention)

For each regional asset sleeve $`i`$, active excess return ($`R_p - R_b`$) is decomposed into three orthogonal components:

$$
\text{Allocation}_i = (w_{p,i} - w_{b,i}) \times (R_{b,i} - R_b)
$$

$$
\text{Selection}_i = w_{b,i} \times (R_{p,i} - R_{b,i})
$$

$$
\text{Interaction}_i = (w_{p,i} - w_{b,i}) \times (R_{p,i} - R_{b,i})
$$

Where $`w_{p,i}`$ and $`w_{b,i}`$ denote portfolio and benchmark sleeve weights, $`R_{p,i}`$ and $`R_{b,i}`$ denote sleeve total returns in UGX, and $`R_b = \sum_i w_{b,i} R_{b,i}`$ is total benchmark return.
