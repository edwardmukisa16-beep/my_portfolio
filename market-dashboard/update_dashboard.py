import os
from datetime import datetime, timezone, timedelta
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import yfinance as yf

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))

YF_ASSETS = {
    "S&P 500": {"ticker": "^GSPC", "category": "Global Equities", "fmt": "{:,.2f}"},
    "Brent Crude": {"ticker": "BZ=F", "category": "Commodities", "fmt": "${:,.2f}"},
    "Gold": {"ticker": "GC=F", "category": "Commodities", "fmt": "${:,.2f}"},
    "USD / UGX": {"ticker": "UGX=X", "category": "East Africa FX", "fmt": "{:,.1f}"},
    "USD / KES": {"ticker": "KES=X", "category": "East Africa FX", "fmt": "{:,.2f}"},
}

FRED_YIELDS = {
    "US 3Y Yield": "DGS3",
    "US 10Y Yield": "DGS10",
    "US 20Y Yield": "DGS20",
}


def compute_metrics(name, category, close, fmt, is_yield=False):
    latest = float(close.iloc[-1])
    prev_1d = float(close.iloc[-2])
    prev_1m = float(close.iloc[-22]) if len(close) >= 22 else float(close.iloc[0])

    ytd_slice = close[close.index.year == close.index[-1].year]
    ytd_start = float(ytd_slice.iloc[0]) if not ytd_slice.empty else float(close.iloc[0])

    if is_yield:
        chg_1d = f"{(latest - prev_1d) * 100:+.0f} bps"
        chg_1m = f"{(latest - prev_1m) * 100:+.0f} bps"
        chg_ytd = f"{(latest - ytd_start) * 100:+.0f} bps"
    else:
        chg_1d = f"{((latest / prev_1d) - 1) * 100:+.2f}%"
        chg_1m = f"{((latest / prev_1m) - 1) * 100:+.2f}%"
        chg_ytd = f"{((latest / ytd_start) - 1) * 100:+.2f}%"

    log_returns = np.log(close / close.shift(1)).dropna()
    vol_30d = float(log_returns.tail(30).std() * np.sqrt(252) * 100)

    return {
        "Asset": name,
        "Category": category,
        "Latest": fmt.format(latest),
        "1D Change": chg_1d,
        "1M Change": chg_1m,
        "YTD": chg_ytd,
        "30D Ann. Vol": f"{vol_30d:.1f}%",
        "vol_num": vol_30d,
    }


def fetch_market_data():
    summary_rows = []
    series_map = {}

    # 1. Fetch Equities, Commodities & East African FX via Yahoo Finance
    for name, meta in YF_ASSETS.items():
        try:
            hist = yf.Ticker(meta["ticker"]).history(period="1y")
            close = hist["Close"].squeeze().dropna()
            if len(close) < 30:
                continue
            series_map[name] = close
            summary_rows.append(compute_metrics(name, meta["category"], close, meta["fmt"], is_yield=False))
        except Exception as exc:
            print(f"Skipping {name} ({meta['ticker']}): {exc}")

    # 2. Fetch US Treasury Term Structure (3Y, 10Y, 20Y) via FRED Keyless CSV
    for name, fred_id in FRED_YIELDS.items():
        try:
            url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={fred_id}"
            df_fred = pd.read_csv(url)
            date_col, val_col = df_fred.columns[0], df_fred.columns[1]
            df_fred[date_col] = pd.to_datetime(df_fred[date_col])
            df_fred[val_col] = pd.to_numeric(df_fred[val_col], errors="coerce")
            close = df_fred.dropna().set_index(date_col)[val_col].tail(252)
            if len(close) < 30:
                continue
            series_map[name] = close
            summary_rows.append(compute_metrics(name, "US Treasuries", close, "{:.2f}%", is_yield=True))
        except Exception as exc:
            print(f"Skipping {name} ({fred_id}): {exc}")

    return pd.DataFrame(summary_rows), series_map


def load_uganda_bonds():
    csv_path = os.path.join(OUTPUT_DIR, "uganda_bonds.csv")
    if os.path.exists(csv_path):
        return pd.read_csv(csv_path)
    return pd.DataFrame()


def generate_chart(df, series_map, ug_bonds):
    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    plt.rcParams["axes.edgecolor"] = "#CBD5E1"
    plt.rcParams["axes.linewidth"] = 0.8

    fig, axes = plt.subplots(3, 2, figsize=(13.5, 11), dpi=180)
    fig.patch.set_facecolor("white")

    # Panel 1: Normalized Global Risk Assets (Base = 100)
    ax1 = axes[0, 0]
    colors_p1 = {"S&P 500": "#1E3A8A", "Gold": "#D97706", "Brent Crude": "#0F766E"}
    for asset, color in colors_p1.items():
        if asset in series_map:
            s = series_map[asset]
            norm = (s / s.iloc[0]) * 100
            ax1.plot(norm.index, norm.values, label=asset, color=color, linewidth=1.8)
    ax1.set_title("Global Cross-Asset Performance (1Y, Base = 100)", fontsize=10.5, fontweight="bold", loc="left", pad=10)
    ax1.grid(True, linestyle="--", alpha=0.4, color="#CBD5E1")
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.legend(frameon=False, fontsize=8.5, loc="upper left")

    # Panel 2: East African FX (Dual Axis)
    ax2 = axes[0, 1]
    if "USD / UGX" in series_map:
        s_ugx = series_map["USD / UGX"]
        l1 = ax2.plot(s_ugx.index, s_ugx.values, color="#1D4ED8", linewidth=1.8, label="USD/UGX (Left)")
        ax2.set_ylabel("UGX", color="#1D4ED8", fontsize=8.5)
        ax2.tick_params(axis="y", labelcolor="#1D4ED8", labelsize=8)
    if "USD / KES" in series_map:
        ax2_r = ax2.twinx()
        s_kes = series_map["USD / KES"]
        l2 = ax2_r.plot(s_kes.index, s_kes.values, color="#DC2626", linewidth=1.6, linestyle="--", label="USD/KES (Right)")
        ax2_r.set_ylabel("KES", color="#DC2626", fontsize=8.5)
        ax2_r.tick_params(axis="y", labelcolor="#DC2626", labelsize=8)
        ax2_r.spines["top"].set_visible(False)
        lines = (l1 if "USD / UGX" in series_map else []) + l2
        labels = [l.get_label() for l in lines]
        ax2.legend(lines, labels, frameon=False, fontsize=8.5, loc="upper left")
    ax2.set_title("East African Currency Monitor (1Y Spot)", fontsize=10.5, fontweight="bold", loc="left", pad=10)
    ax2.grid(True, linestyle="--", alpha=0.4, color="#CBD5E1")
    ax2.spines["top"].set_visible(False)

    # Panel 3: US Treasury Yields (3Y, 10Y, 20Y)
    ax3 = axes[1, 0]
    us_colors = {"US 3Y Yield": "#0284C7", "US 10Y Yield": "#1E293B", "US 20Y Yield": "#B91C1C"}
    for label, color in us_colors.items():
        if label in series_map:
            s_y = series_map[label]
            ax3.plot(s_y.index, s_y.values, label=label, color=color, linewidth=1.7)
    ax3.set_title("US Treasury Yields: 3Y, 10Y & 20Y (1Y Daily, %)", fontsize=10.5, fontweight="bold", loc="left", pad=10)
    ax3.grid(True, linestyle="--", alpha=0.4, color="#CBD5E1")
    ax3.spines[["top", "right"]].set_visible(False)
    ax3.legend(frameon=False, fontsize=8.5, loc="upper left")

    # Panel 4: Bank of Uganda Treasury Bond Yield Curve (3Y, 10Y, 15Y, 20Y Highlighted)
    ax4 = axes[1, 1]
    if not ug_bonds.empty:
        ug_sorted = ug_bonds.sort_values("Maturity_Years")
        ax4.plot(ug_sorted["Maturity_Years"], ug_sorted["Yield_Pct"], color="#0F766E", linewidth=2.2, marker="o", markersize=6)
        for _, row in ug_sorted.iterrows():
            ax4.annotate(
                f"{row['Tenor']}\n({row['Yield_Pct']:.2f}%)",
                (row["Maturity_Years"], row["Yield_Pct"]),
                textcoords="offset points",
                xytext=(0, 8),
                ha="center",
                fontsize=7.8,
                fontweight="bold" if row["Maturity_Years"] in [3, 10, 15, 20] else "normal",
                color="#0F172A",
            )
        ax4.set_ylim(ug_sorted["Yield_Pct"].min() - 1.0, ug_sorted["Yield_Pct"].max() + 1.5)
        ax4.set_xlim(0, ug_sorted["Maturity_Years"].max() + 2)
        ax4.set_xlabel("Maturity (Years)", fontsize=8.5)
    ax4.set_title("Bank of Uganda Treasury Bond Yield Curve (%)", fontsize=10.5, fontweight="bold", loc="left", pad=10)
    ax4.grid(True, linestyle="--", alpha=0.4, color="#CBD5E1")
    ax4.spines[["top", "right"]].set_visible(False)

    # Panel 5: US 20Y - 3Y Term Spread (bps)
    ax5 = axes[2, 0]
    if "US 20Y Yield" in series_map and "US 3Y Yield" in series_map:
        spread = (series_map["US 20Y Yield"] - series_map["US 3Y Yield"]).dropna() * 100
        ax5.plot(spread.index, spread.values, color="#4F46E5", linewidth=1.7)
        ax5.axhline(0, color="#64748B", linestyle=":", linewidth=1)
        ax5.fill_between(spread.index, spread.values, 0, color="#6366F1", alpha=0.14)
    ax5.set_title("US Treasury 20Y–3Y Term Spread (bps)", fontsize=10.5, fontweight="bold", loc="left", pad=10)
    ax5.grid(True, linestyle="--", alpha=0.4, color="#CBD5E1")
    ax5.spines[["top", "right"]].set_visible(False)

    # Panel 6: 30-Day Annualized Realized Volatility
    ax6 = axes[2, 1]
    if not df.empty:
        df_sorted = df.sort_values("vol_num", ascending=True)
        bars = ax6.barh(df_sorted["Asset"], df_sorted["vol_num"], color="#2563EB", height=0.58)
        ax6.bar_label(bars, fmt="%.1f%%", padding=4, fontsize=8, color="#1E293B")
        ax6.set_xlim(0, df_sorted["vol_num"].max() * 1.24)
    ax6.set_title("30-Day Annualized Realized Volatility (%)", fontsize=10.5, fontweight="bold", loc="left", pad=10)
    ax6.grid(True, axis="x", linestyle="--", alpha=0.4, color="#CBD5E1")
    ax6.spines[["top", "right"]].set_visible(False)

    for ax in [ax1, ax2, ax3, ax4, ax5]:
        ax.tick_params(axis="x", labelsize=8)
        ax.tick_params(axis="y", labelsize=8)

    plt.tight_layout(pad=2.0)
    chart_path = os.path.join(OUTPUT_DIR, "market_snapshot.png")
    plt.savefig(chart_path, bbox_inches="tight")
    plt.close()


def format_md_table(df, cols, alignments):
    header = "| " + " | ".join(cols) + " |"
    separator = "| " + " | ".join(alignments) + " |"
    rows = [
        "| " + " | ".join(str(row[c]) for c in cols) + " |"
        for _, row in df[cols].iterrows()
    ]
    return "\n".join([header, separator] + rows)


def write_markdown(df, ug_bonds):
    eat_tz = timezone(timedelta(hours=3))
    now_eat = datetime.now(eat_tz).strftime("%Y-%m-%d %H:%M EAT")
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    live_cols = ["Asset", "Category", "Latest", "1D Change", "1M Change", "YTD", "30D Ann. Vol"]
    live_align = ["---", "---", "---:", "---:", "---:", "---:", "---:"]
    live_table = format_md_table(df, live_cols, live_align)

    ug_section = ""
    if not ug_bonds.empty:
        ug_display = ug_bonds.copy()
        ug_display["Cut-Off Yield"] = ug_display["Yield_Pct"].map(lambda x: f"{x:.3f}%")
        ug_cols = ["Tenor", "Cut-Off Yield", "Auction_Date", "ISIN"]
        ug_align = ["---", "---:", "---", "---"]
        ug_table = format_md_table(ug_display, ug_cols, ug_align)
        ug_section = (
            f"## Bank of Uganda Benchmark Treasury Bonds\n\n"
            f"{ug_table}\n\n"
            f"---\n\n"
        )

    readme_content = (
        f"# Automated Macro, Fixed Income & FX Market Dashboard\n\n"
        f"> **Last Automated Refresh:** {now_eat} ({now_utc})  \n"
        f"> **Pipeline:** Python (`yfinance`, FRED CSV, `pandas`, `matplotlib`) + GitHub Actions CI/CD\n\n"
        f"## Global Cross-Asset & US Treasury Monitor (3Y, 10Y, 20Y)\n\n"
        f"{live_table}\n\n"
        f"---\n\n"
        f"{ug_section}"
        f"## Term Structure, Regional FX & Volatility Visuals\n\n"
        f"![Market Dashboard Snapshot](./market_snapshot.png)\n\n"
        f"---\n\n"
        f"### Methodology Notes\n"
        f"* **US Treasury Term Structure:** Daily constant-maturity yields (`DGS3`, `DGS10`, `DGS20`) retrieved automatically from Federal Reserve Economic Data (FRED); changes are reported in basis points (`bps`).\n"
        f"* **Uganda Government Yield Curve:** Primary market cut-off yields across benchmark maturities (including 3Y, 10Y, 15Y, and 20Y bonds) sourced from Bank of Uganda auction releases.\n"
        f"* **Realized Volatility:** 30-trading-day standard deviation of daily logarithmic returns annualized by $\\sqrt{{252}}$.\n"
    )

    readme_path = os.path.join(OUTPUT_DIR, "README.md")
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(readme_content)


if __name__ == "__main__":
    summary_df, price_series = fetch_market_data()
    ug_df = load_uganda_bonds()
    if not summary_df.empty:
        generate_chart(summary_df, price_series, ug_df)
        write_markdown(summary_df, ug_df)
        print("Dashboard updated successfully.")
    else:
        raise RuntimeError("No market data retrieved; aborting README overwrite.")