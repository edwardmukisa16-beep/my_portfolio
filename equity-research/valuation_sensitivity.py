import os
from datetime import datetime, timezone, timedelta
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(OUTPUT_DIR)
SHARED_PRICES_CSV = os.path.join(REPO_ROOT, "model-portfolio", "ea_market_prices.csv")
INPUTS_CSV = os.path.join(OUTPUT_DIR, "kcb_inputs.csv")


def load_company_config():
    df = pd.read_csv(INPUTS_CSV)
    p = dict(zip(df["Parameter"].str.strip(), df["Value"].astype(str).str.strip()))

    return {
        "name": p["company_name"],
        "ticker": p["ticker"],
        "csv_symbol": p["csv_symbol"],
        "currency": p["currency"],
        "fallback_price": float(p["fallback_price"]),
        "bvps_0": float(p["bvps_0"]),
        "eps_proj": [float(p[f"eps_y{i}"]) for i in range(1, 6)],
        "dps_proj": [float(p[f"dps_y{i}"]) for i in range(1, 6)],
        "cost_of_equity": float(p["cost_of_equity"]),
        "terminal_growth": float(p["terminal_growth"]),
        "sustainable_roe": float(p["sustainable_roe"]),
        "peer_pe_range": (float(p["peer_pe_low"]), float(p["peer_pe_high"])),
        "peer_pb_range": (float(p["peer_pb_low"]), float(p["peer_pb_high"])),
        "pdf_filename": p["pdf_filename"],
    }


def resolve_spot_price(cfg):
    csv_col = cfg.get("csv_symbol")
    if os.path.exists(SHARED_PRICES_CSV) and csv_col:
        try:
            df_p = pd.read_csv(SHARED_PRICES_CSV)
            if csv_col in df_p.columns:
                valid = pd.to_numeric(df_p[csv_col], errors="coerce").dropna()
                if not valid.empty:
                    as_of = df_p.loc[valid.index[-1], "Date"]
                    return float(valid.iloc[-1]), f"Regional Price Feed (`ea_market_prices.csv` as of {as_of})"
        except Exception:
            pass

    return float(cfg["fallback_price"]), "Analyst Model Reference"


def compute_ddm(dps_list, ke, g):
    pv_dividends = sum(dps / ((1 + ke) ** t) for t, dps in enumerate(dps_list, start=1))
    terminal_val = (dps_list[-1] * (1 + g)) / (ke - g)
    pv_terminal = terminal_val / ((1 + ke) ** len(dps_list))
    return pv_dividends + pv_terminal


def compute_residual_income(bvps_0, eps_list, dps_list, ke, g, term_roe):
    bvps = bvps_0
    pv_excess_returns = 0.0

    for t, (eps, dps) in enumerate(zip(eps_list, dps_list), start=1):
        roe_t = eps / bvps
        excess_return = (roe_t - ke) * bvps
        pv_excess_returns += excess_return / ((1 + ke) ** t)
        bvps = bvps + eps - dps  # Clean surplus accounting

    term_excess = (term_roe - ke) * bvps
    pv_term_excess = (term_excess / (ke - g)) / ((1 + ke) ** len(eps_list))
    return bvps_0 + pv_excess_returns + pv_term_excess


def compute_justified_pb(bvps_0, term_roe, ke, g):
    justified_pb = (term_roe - g) / (ke - g)
    return bvps_0 * justified_pb


def generate_sensitivity_matrix(cfg):
    ke_grid = [cfg["cost_of_equity"] + d for d in [-0.015, -0.0075, 0.0, 0.0075, 0.015]]
    g_grid = [cfg["terminal_growth"] + d for d in [-0.010, -0.005, 0.0, 0.005, 0.010]]

    rows = []
    for ke in ke_grid:
        row_dict = {"Cost of Equity (ke)": f"{ke * 100:.2f}%"}
        for g in g_grid:
            ddm_val = compute_ddm(cfg["dps_proj"], ke, g)
            ri_val = compute_residual_income(
                cfg["bvps_0"], cfg["eps_proj"], cfg["dps_proj"], ke, g, cfg["sustainable_roe"]
            )
            blended = 0.50 * ri_val + 0.50 * ddm_val
            row_dict[f"g = {g * 100:.2f}%"] = f"{cfg['currency']} {blended:,.2f}"
        rows.append(row_dict)

    return pd.DataFrame(rows)


def generate_football_field(cfg, spot, ranges_dict):
    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    plt.rcParams["axes.edgecolor"] = "#CBD5E1"
    plt.rcParams["axes.linewidth"] = 0.8

    fig, ax = plt.subplots(figsize=(11, 5.2), dpi=180)
    fig.patch.set_facecolor("white")

    labels = list(ranges_dict.keys())[::-1]
    lows = [ranges_dict[k][0] for k in labels]
    mids = [ranges_dict[k][1] for k in labels]
    highs = [ranges_dict[k][2] for k in labels]
    widths = [h - l for l, h in zip(lows, highs)]

    y_pos = np.arange(len(labels))
    ax.barh(y_pos, widths, left=lows, height=0.45, color="#1E3A8A", alpha=0.85, label="Valuation Range (Bear–Bull)")
    ax.scatter(mids, y_pos, color="#F59E0B", zorder=5, s=55, label="Base Case Point Estimate")

    ax.axvline(spot, color="#DC2626", linestyle="--", linewidth=1.6, label=f"Current Market Price ({cfg['currency']} {spot:,.2f})")

    for y, l, m, h in zip(y_pos, lows, mids, highs):
        ax.text(l - 1.2, y, f"{l:,.1f}", va="center", ha="right", fontsize=8.5, color="#334155")
        ax.text(h + 1.2, y, f"{h:,.1f}", va="center", ha="left", fontsize=8.5, color="#334155")
        ax.text(m, y + 0.30, f"Base: {m:,.1f}", va="bottom", ha="center", fontsize=8, fontweight="bold", color="#0F172A")

    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=9, fontweight="bold")
    ax.set_xlabel(f"Implied Intrinsic Value Per Share ({cfg['currency']})", fontsize=9)
    ax.set_title(
        f"{cfg['name']} — Valuation Football Field ({cfg['currency']} / Share)",
        fontsize=11,
        fontweight="bold",
        loc="left",
        pad=14,
    )

    x_min = min(lows + [spot]) * 0.82
    x_max = max(highs + [spot]) * 1.15
    ax.set_xlim(x_min, x_max)
    ax.grid(True, axis="x", linestyle="--", alpha=0.4, color="#CBD5E1")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=8.5, loc="lower right")

    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "valuation_football_field.png"), bbox_inches="tight")
    plt.close()


def format_md_table(df, alignments):
    cols = df.columns.tolist()
    header = "| " + " | ".join(cols) + " |"
    separator = "| " + " | ".join(alignments) + " |"
    rows = ["| " + " | ".join(str(r[c]) for c in cols) + " |" for _, r in df.iterrows()]
    return "\n".join([header, separator] + rows)


def build_research_page():
    cfg = load_company_config()
    spot, price_source = resolve_spot_price(cfg)
    ke = cfg["cost_of_equity"]
    g = cfg["terminal_growth"]
    curr = cfg["currency"]

    ddm_bear = compute_ddm(cfg["dps_proj"], ke + 0.015, g - 0.010)
    ddm_base = compute_ddm(cfg["dps_proj"], ke, g)
    ddm_bull = compute_ddm(cfg["dps_proj"], ke - 0.015, g + 0.010)

    ri_bear = compute_residual_income(cfg["bvps_0"], cfg["eps_proj"], cfg["dps_proj"], ke + 0.015, g - 0.010, cfg["sustainable_roe"] - 0.015)
    ri_base = compute_residual_income(cfg["bvps_0"], cfg["eps_proj"], cfg["dps_proj"], ke, g, cfg["sustainable_roe"])
    ri_bull = compute_residual_income(cfg["bvps_0"], cfg["eps_proj"], cfg["dps_proj"], ke - 0.015, g + 0.010, cfg["sustainable_roe"] + 0.015)

    jpb_bear = compute_justified_pb(cfg["bvps_0"], cfg["sustainable_roe"] - 0.015, ke + 0.015, g - 0.010)
    jpb_base = compute_justified_pb(cfg["bvps_0"], cfg["sustainable_roe"], ke, g)
    jpb_bull = compute_justified_pb(cfg["bvps_0"], cfg["sustainable_roe"] + 0.015, ke - 0.015, g + 0.010)

    pe_low = cfg["eps_proj"][0] * cfg["peer_pe_range"][0]
    pe_high = cfg["eps_proj"][0] * cfg["peer_pe_range"][1]
    pe_mid = 0.5 * (pe_low + pe_high)

    pb_low = cfg["bvps_0"] * cfg["peer_pb_range"][0]
    pb_high = cfg["bvps_0"] * cfg["peer_pb_range"][1]
    pb_mid = 0.5 * (pb_low + pb_high)

    target_price = 0.40 * ri_base + 0.40 * ddm_base + 0.20 * jpb_base
    upside = ((target_price / spot) - 1.0) * 100
    rating = "BUY" if upside >= 15.0 else ("HOLD" if upside >= -5.0 else "SELL")

    ranges = {
        "Residual Income (40% Wt)": (ri_bear, ri_base, ri_bull),
        "Dividend Discount (40% Wt)": (ddm_bear, ddm_base, ddm_bull),
        "Justified P/B (20% Wt)": (jpb_bear, jpb_base, jpb_bull),
        "Peer P/E Multiples": (pe_low, pe_mid, pe_high),
        "Peer P/B Multiples": (pb_low, pb_mid, pb_high),
    }

    generate_football_field(cfg, spot, ranges)
    sens_df = generate_sensitivity_matrix(cfg)
    sens_table = format_md_table(sens_df, ["---", "---:", "---:", "---:", "---:", "---:"])

    summary_rows = [
        {"Methodology": "Residual Income (Excess Return)", "Weight": "40%", "Bear": f"{curr} {ri_bear:,.2f}", "Base": f"{curr} {ri_base:,.2f}", "Bull": f"{curr} {ri_bull:,.2f}"},
        {"Methodology": "Multi-Stage Dividend Discount (DDM)", "Weight": "40%", "Bear": f"{curr} {ddm_bear:,.2f}", "Base": f"{curr} {ddm_base:,.2f}", "Bull": f"{curr} {ddm_bull:,.2f}"},
        {"Methodology": "Justified Price-to-Book (P/B)", "Weight": "20%", "Bear": f"{curr} {jpb_bear:,.2f}", "Base": f"{curr} {jpb_base:,.2f}", "Bull": f"{curr} {jpb_bull:,.2f}"},
        {"Methodology": "**Blended Intrinsic Value / Target**", "Weight": "**100%**", "Bear": f"**{curr} {0.4*ri_bear+0.4*ddm_bear+0.2*jpb_bear:,.2f}**", "Base": f"**{curr} {target_price:,.2f}**", "Bull": f"**{curr} {0.4*ri_bull+0.4*ddm_bull+0.2*jpb_bull:,.2f}**"},
    ]
    val_table = format_md_table(pd.DataFrame(summary_rows), ["---", "---:", "---:", "---:", "---:"])

    pdf_path = os.path.join(OUTPUT_DIR, cfg["pdf_filename"])
    pdf_link = (
        f"[Download Full Institutional Equity Research Report (PDF)](./{cfg['pdf_filename']})"
        if os.path.exists(pdf_path)
        else f"*Full PDF report (`{cfg['pdf_filename']}`) scheduled for upload in this directory.*"
    )

    eat_tz = timezone(timedelta(hours=3))
    now_eat = datetime.now(eat_tz).strftime("%Y-%m-%d %H:%M EAT")

    readme_text = (
        f"# Institutional Equity Research Desk\n\n"
        f"## Active Coverage: {cfg['name']}\n\n"
        f"| Ticker | Rating | Current Price | 12M Target Price | Implied Upside | Cost of Equity | Terminal Growth |\n"
        f"| :--- | :---: | ---: | ---: | ---: | ---: | ---: |\n"
        f"| `{cfg['ticker']}` | **{rating}** | {curr} {spot:,.2f} | **{curr} {target_price:,.2f}** | **{upside:+.1f}%** | {ke*100:.1f}% | {g*100:.1f}% |\n\n"
        f"> **Spot Price Feed:** {price_source} | **Last Refresh:** {now_eat}  \n"
        f"> **Report Document:** {pdf_link} | **Model Inputs:** [`kcb_inputs.csv`](./kcb_inputs.csv)\n\n"
        f"---\n\n"
        f"### 1. Valuation Synthesis & Football Field\n\n"
        f"{val_table}\n\n"
        f"![Valuation Football Field](./valuation_football_field.png)\n\n"
        f"---\n\n"
        f"### 2. Two-Way Sensitivity Matrix: Cost of Equity ($`k_e`$) vs. Terminal Growth ($`g`$)\n\n"
        f"Blended 50/50 Residual Income and Dividend Discount intrinsic value per share ({curr}):\n\n"
        f"{sens_table}\n\n"
        f"---\n\n"
        f"### 3. Modeling Standards & Update Architecture\n"
        f"* **Decoupled Data & Engine:** Fundamental forecasts reside in [`kcb_inputs.csv`](./kcb_inputs.csv) and regional share prices reside in [`ea_market_prices.csv`](../model-portfolio/ea_market_prices.csv). Updating either CSV automatically recalculates intrinsic values, implied upside, and charts via GitHub Actions.\n"
        f"* **Clean Surplus Accounting:** Projected book value per share evolves strictly via $`\\text{{BVPS}}_t = \\text{{BVPS}}_{{t-1}} + \\text{{EPS}}_t - \\text{{DPS}}_t`$.\n"
    )

    with open(os.path.join(OUTPUT_DIR, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme_text)


if __name__ == "__main__":
    build_research_page()
    print("Equity research valuation summary and football field chart generated cleanly.")