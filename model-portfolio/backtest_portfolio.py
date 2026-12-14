import os
from datetime import datetime, timezone, timedelta
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import yfinance as yf

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
INITIAL_CAPITAL_UGX = 100_000_000.0  # UGX 100 Million
REBALANCE_MONTHS = 3                 # Quarterly rebalancing
TX_COST_BPS = 25.0                   # 25 bps regional brokerage & CDS friction


def load_inputs():
    holdings = pd.read_csv(os.path.join(OUTPUT_DIR, "holdings.csv"))
    if not np.isclose(holdings["Target_Weight"].sum(), 1.0):
        raise ValueError("Target weights in holdings.csv must sum to 1.00")

    prices = pd.read_csv(os.path.join(OUTPUT_DIR, "ea_market_prices.csv"))
    prices["Date"] = pd.to_datetime(prices["Date"])
    prices = prices.sort_values("Date").set_index("Date")
    return holdings, prices


def get_live_kes_ugx(fallback_rate):
    try:
        ugx = yf.Ticker("UGX=X").history(period="5d")["Close"].squeeze().dropna()
        kes = yf.Ticker("KES=X").history(period="5d")["Close"].squeeze().dropna()
        if not ugx.empty and not kes.empty:
            return float(ugx.iloc[-1]) / float(kes.iloc[-1]), True
    except Exception as exc:
        print(f"Using stored KES/UGX rate (live FX fallback): {exc}")
    return float(fallback_rate), False


def build_ugx_return_matrix(holdings, prices):
    df = prices.copy()
    live_cross, is_live = get_live_kes_ugx(df["KES_UGX"].iloc[-1])
    df.iloc[-1, df.columns.get_loc("KES_UGX")] = live_cross

    fx_ret = df["KES_UGX"].pct_change().fillna(0.0)
    ret_matrix = pd.DataFrame(index=df.index)

    for _, row in holdings.iterrows():
        tkr = row["Ticker"]
        curr = row["Currency"]
        yld = float(row["Annual_Yield_Pct"])

        if yld > 0.0:
            # Monthly compounded yield for Bank of Uganda bonds & T-bills
            monthly_yld = (1.0 + yld / 100.0) ** (1.0 / 12.0) - 1.0
            s = pd.Series(monthly_yld, index=df.index)
            s.iloc[0] = 0.0
            ret_matrix[tkr] = s
        else:
            local_ret = df[tkr].pct_change().fillna(0.0)
            if curr == "KES":
                # Translate KES equity return into UGX via KES/UGX spot movement
                ret_matrix[tkr] = (1.0 + local_ret) * (1.0 + fx_ret) - 1.0
            else:
                ret_matrix[tkr] = local_ret

    # Regional Benchmark: 25% USE ALSI + 20% NSE NASI (in UGX) + 45% BoU 10Y + 10% BoU 364D
    use_ret = df["USE_ALSI"].pct_change().fillna(0.0)
    nse_local = df["NSE_NASI"].pct_change().fillna(0.0)
    nse_ugx = (1.0 + nse_local) * (1.0 + fx_ret) - 1.0

    bench_ret = (
        0.25 * use_ret
        + 0.20 * nse_ugx
        + 0.45 * ret_matrix["BOU-10Y"]
        + 0.10 * ret_matrix["BOU-364D"]
    )
    bench_ret.iloc[0] = 0.0

    return ret_matrix, bench_ret, live_cross, is_live


def simulate_portfolio(ret_matrix, bench_ret, holdings):
    tickers = holdings["Ticker"].tolist()
    target_w = holdings.set_index("Ticker")["Target_Weight"].loc[tickers].values
    n_periods = len(ret_matrix)

    nav = np.zeros(n_periods)
    nav[0] = INITIAL_CAPITAL_UGX
    curr_w = target_w.copy()

    w_hist = np.zeros((n_periods, len(tickers)))
    w_hist[0] = curr_w
    contrib = np.zeros(len(tickers))
    rb_dates = []

    for t in range(1, n_periods):
        r_t = ret_matrix[tickers].iloc[t].values
        gross = curr_w * (1.0 + r_t)
        port_ret = np.sum(gross) - 1.0
        contrib += curr_w * r_t

        drifted_w = gross / (1.0 + port_ret)
        cost = 0.0

        if t % REBALANCE_MONTHS == 0:
            turnover = np.sum(np.abs(target_w - drifted_w))
            cost = turnover * (TX_COST_BPS / 10_000.0)
            curr_w = target_w.copy()
            rb_dates.append(ret_matrix.index[t])
        else:
            curr_w = drifted_w

        nav[t] = nav[t - 1] * (1.0 + port_ret - cost)
        w_hist[t] = curr_w

    nav_s = pd.Series(nav, index=ret_matrix.index, name="Model Portfolio")
    bench_nav = INITIAL_CAPITAL_UGX * (1.0 + bench_ret).cumprod()
    bench_nav.name = "EAC Strategic Benchmark"
    w_df = pd.DataFrame(w_hist, index=ret_matrix.index, columns=tickers)

    return nav_s, bench_nav, w_df, contrib, rb_dates


def compute_metrics(nav_s, bench_nav, rf_series):
    p_ret = nav_s.pct_change().dropna()
    b_ret = bench_nav.pct_change().dropna()
    rf_m = rf_series.reindex(p_ret.index).fillna(0.0)

    n_m = len(p_ret)
    tot_ret = (nav_s.iloc[-1] / nav_s.iloc[0]) - 1.0
    b_tot_ret = (bench_nav.iloc[-1] / bench_nav.iloc[0]) - 1.0

    cagr = (1.0 + tot_ret) ** (12.0 / n_m) - 1.0
    b_cagr = (1.0 + b_tot_ret) ** (12.0 / n_m) - 1.0

    ann_vol = p_ret.std() * np.sqrt(12.0)
    b_vol = b_ret.std() * np.sqrt(12.0)

    excess = p_ret - rf_m
    sharpe = (excess.mean() / p_ret.std()) * np.sqrt(12.0) if p_ret.std() > 0 else 0.0

    downside = excess[excess < 0]
    down_std = np.sqrt(np.mean(downside ** 2)) * np.sqrt(12.0) if len(downside) > 0 else 0.0
    sortino = (excess.mean() * 12.0) / down_std if down_std > 0 else float("inf")

    dd = (nav_s / nav_s.cummax()) - 1.0
    b_dd = (bench_nav / bench_nav.cummax()) - 1.0

    beta = np.cov(p_ret, b_ret)[0, 1] / np.var(b_ret) if np.var(b_ret) > 0 else 1.0
    active = p_ret - b_ret
    te = active.std() * np.sqrt(12.0)
    ir = (active.mean() * 12.0) / te if te > 0 else 0.0

    sortino_str = f"{sortino:.2f}" if np.isfinite(sortino) else "N/A (0 Neg. Mos)"

    rows = [
        ("Ending NAV (UGX 100M Base)", f"UGX {nav_s.iloc[-1] / 1e6:,.2f}M", f"UGX {bench_nav.iloc[-1] / 1e6:,.2f}M"),
        ("Cumulative Return (1Y)", f"{tot_ret * 100:+.2f}%", f"{b_tot_ret * 100:+.2f}%"),
        ("Annualized Return (CAGR)", f"{cagr * 100:+.2f}%", f"{b_cagr * 100:+.2f}%"),
        ("Annualized Volatility", f"{ann_vol * 100:.2f}%", f"{b_vol * 100:.2f}%"),
        ("Sharpe Ratio (vs. 364D T-Bill)", f"{sharpe:.2f}", "—"),
        ("Sortino Ratio", sortino_str, "—"),
        ("Maximum Drawdown", f"{dd.min() * 100:.2f}%", f"{b_dd.min() * 100:.2f}%"),
        ("Portfolio Beta vs. EAC Bench", f"{beta:.2f}", "1.00"),
        ("Information Ratio", f"{ir:+.2f}", "—"),
    ]
    return pd.DataFrame(rows, columns=["Metric", "Model Portfolio", "EAC Benchmark"]), dd


def generate_tearsheet(nav_s, bench_nav, dd, w_df, holdings, contrib, rb_dates):
    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    plt.rcParams["axes.edgecolor"] = "#CBD5E1"
    plt.rcParams["axes.linewidth"] = 0.8

    fig, axes = plt.subplots(2, 2, figsize=(13.5, 8.5), dpi=180)
    fig.patch.set_facecolor("white")

    # Panel 1: Cumulative NAV in UGX Millions
    ax1 = axes[0, 0]
    ax1.plot(nav_s.index, nav_s.values / 1e6, label="Model Portfolio (Quarterly Rebal.)", color="#1E3A8A", linewidth=2.1, marker="o", markersize=4)
    ax1.plot(bench_nav.index, bench_nav.values / 1e6, label="EAC Benchmark (45% Eq / 45% 10Y / 10% T-Bill)", color="#64748B", linestyle="--", linewidth=1.6)
    for rb in rb_dates:
        ax1.axvline(rb, color="#93C5FD", linestyle=":", linewidth=1.0)
    ax1.set_ylabel("NAV (UGX Millions)", fontsize=8.5)
    ax1.set_title("Cumulative NAV Growth (Base = UGX 100.0M)", fontsize=10.5, fontweight="bold", loc="left", pad=10)
    ax1.grid(True, linestyle="--", alpha=0.4, color="#CBD5E1")
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.legend(frameon=False, fontsize=8, loc="upper left")

    # Panel 2: Underwater Drawdown vs IPS Limit
    ax2 = axes[0, 1]
    ax2.fill_between(dd.index, dd.values * 100, 0, color="#DC2626", alpha=0.22)
    ax2.plot(dd.index, dd.values * 100, color="#B91C1C", linewidth=1.5, marker="o", markersize=3.5)
    ax2.axhline(-12.0, color="#0F172A", linestyle="--", linewidth=1.0, label="IPS Max Drawdown Limit (-12.0%)")
    ax2.set_ylabel("Drawdown (%)", fontsize=8.5)
    ax2.set_title("Underwater Drawdown vs. IPS Risk Limit (%)", fontsize=10.5, fontweight="bold", loc="left", pad=10)
    ax2.grid(True, linestyle="--", alpha=0.4, color="#CBD5E1")
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.legend(frameon=False, fontsize=8.5, loc="lower left")

    # Panel 3: Sleeve Weights Over Time
    ax3 = axes[1, 0]
    sleeve_map = holdings.set_index("Ticker")["Sleeve"].to_dict()
    sleeves = ["Uganda Equities (USE)", "Kenya Equities (NSE)", "Uganda Sovereign Bonds", "Uganda Money Market"]
    sleeve_w = pd.DataFrame(index=w_df.index)
    for sl in sleeves:
        cols = [c for c in w_df.columns if sleeve_map.get(c) == sl]
        sleeve_w[sl] = w_df[cols].sum(axis=1) * 100

    colors_p3 = ["#1D4ED8", "#D97706", "#0F766E", "#94A3B8"]
    ax3.stackplot(sleeve_w.index, sleeve_w.T.values, labels=sleeve_w.columns, colors=colors_p3, alpha=0.86)
    ax3.set_ylim(0, 100)
    ax3.set_ylabel("Portfolio Weight (%)", fontsize=8.5)
    ax3.set_title("Regional Sleeve Allocation & Quarterly Rebalancing (%)", fontsize=10.5, fontweight="bold", loc="left", pad=10)
    ax3.grid(True, linestyle="--", alpha=0.3, color="#CBD5E1")
    ax3.spines[["top", "right"]].set_visible(False)
    ax3.legend(frameon=False, fontsize=7.8, loc="lower left", ncol=2)

    # Panel 4: Cumulative Return Contribution by Position (UGX)
    ax4 = axes[1, 1]
    c_df = pd.DataFrame({
        "Label": holdings["Ticker"] + " (" + holdings["Exchange"] + ")",
        "Contrib_Pct": contrib * 100,
    }).sort_values("Contrib_Pct", ascending=True)
    bar_colors = ["#0F766E" if v >= 0 else "#DC2626" for v in c_df["Contrib_Pct"]]
    bars = ax4.barh(c_df["Label"], c_df["Contrib_Pct"], color=bar_colors, height=0.6)
    ax4.bar_label(bars, fmt="%+.2f%%", padding=4, fontsize=8, color="#1E293B")
    ax4.axvline(0, color="#64748B", linewidth=0.9)
    pad = max(abs(c_df["Contrib_Pct"]).max() * 0.28, 0.8)
    ax4.set_xlim(min(0, c_df["Contrib_Pct"].min()) - pad * 0.3, c_df["Contrib_Pct"].max() + pad)
    ax4.set_title("Cumulative Return Contribution by Security (UGX, %)", fontsize=10.5, fontweight="bold", loc="left", pad=10)
    ax4.grid(True, axis="x", linestyle="--", alpha=0.4, color="#CBD5E1")
    ax4.spines[["top", "right"]].set_visible(False)

    for ax in [ax1, ax2, ax3, ax4]:
        ax.tick_params(axis="x", labelsize=8)
        ax.tick_params(axis="y", labelsize=8)

    plt.tight_layout(pad=2.0)
    plt.savefig(os.path.join(OUTPUT_DIR, "portfolio_tearsheet.png"), bbox_inches="tight")
    plt.close()


def format_md_table(df, alignments):
    cols = df.columns.tolist()
    header = "| " + " | ".join(cols) + " |"
    sep = "| " + " | ".join(alignments) + " |"
    rows = ["| " + " | ".join(str(r[c]) for c in cols) + " |" for _, r in df.iterrows()]
    return "\n".join([header, sep] + rows)


def write_readme(metrics_df, holdings, w_df, contrib, live_cross, is_live):
    eat_tz = timezone(timedelta(hours=3))
    now_eat = datetime.now(eat_tz).strftime("%Y-%m-%d %H:%M EAT")
    fx_source = "Live Yahoo Finance `USD/UGX ÷ USD/KES`" if is_live else "Stored Cross-Rate"

    perf_table = format_md_table(metrics_df, ["---", "---:", "---:"])

    latest_w = w_df.iloc[-1]
    alloc_rows = []
    for idx, row in holdings.iterrows():
        tkr = row["Ticker"]
        curr_w = latest_w[tkr]
        drift_bps = (curr_w - row["Target_Weight"]) * 10_000
        alloc_rows.append({
            "Security": f"{row['Asset_Name']} (`{tkr}`)",
            "Market": f"{row['Exchange']} ({row['Currency']})",
            "Target": f"{row['Target_Weight'] * 100:.1f}%",
            "Current": f"{curr_w * 100:.1f}%",
            "Drift": f"{drift_bps:+.0f} bps",
            "UGX Contrib.": f"{contrib[idx] * 100:+.2f}%",
        })
    alloc_table = format_md_table(pd.DataFrame(alloc_rows), ["---", "---", "---:", "---:", "---:", "---:"])

    readme_text = (
        f"# East African Multi-Asset Model Portfolio (UGX)\n\n"
        f"> **Last Automated Valuation:** {now_eat} | **Live KES/UGX Cross-Rate:** `{live_cross:.2f}` ({fx_source})  \n"
        f"> **Governance:** [Read Full Investment Policy Statement (IPS)](./IPS.md)\n\n"
        f"## 1. Risk-Adjusted Performance Summary (UGX Base = 100.0M)\n\n"
        f"{perf_table}\n\n"
        f"---\n\n"
        f"## 2. Portfolio Tear Sheet & Regional Attribution\n\n"
        f"![East African Model Portfolio Tear Sheet](./portfolio_tearsheet.png)\n\n"
        f"---\n\n"
        f"## 3. Holdings, Cross-Currency Weights & Return Attribution\n\n"
        f"{alloc_table}\n\n"
        f"---\n\n"
        f"### Methodology & Regional Market Notes\n"
        f"* **CMA / URBRA Mandate Alignment:** 100% allocated to East African Community (EAC) securities—combining Uganda Securities Exchange (`USE`) equities (`25%`), Nairobi Securities Exchange (`NSE`) blue-chips (`20%`), and Bank of Uganda sovereign bonds & T-bills (`55%`).\n"
        f"* **Cross-Border Currency Translation (`KES → UGX`):** Kenyan equity returns are translated into UGX using live spot `USD/UGX` and `USD/KES` feeds so currency appreciation/depreciation is captured alongside local share price performance.\n"
        f"* **Monthly Return Grid:** Evaluated on monthly intervals ($\\sqrt{{12}}$ annualization) with quarterly rebalancing and `25 bps` regional brokerage/CDS turnover friction.\n"
    )

    with open(os.path.join(OUTPUT_DIR, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme_text)


if __name__ == "__main__":
    holdings_df, prices_df = load_inputs()
    ret_mat, b_ret, kes_ugx_spot, live_flag = build_ugx_return_matrix(holdings_df, prices_df)
    nav_series, bench_series, weights_df, sleeve_contrib, rebalance_dates = simulate_portfolio(ret_mat, b_ret, holdings_df)
    risk_df, drawdown_s = compute_metrics(nav_series, bench_series, ret_mat["BOU-364D"])
    generate_tearsheet(nav_series, bench_series, drawdown_s, weights_df, holdings_df, sleeve_contrib, rebalance_dates)
    write_readme(risk_df, holdings_df, weights_df, sleeve_contrib, kes_ugx_spot, live_flag)
    print("East African model portfolio updated successfully.")