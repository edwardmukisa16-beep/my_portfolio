import os
from datetime import datetime, timezone, timedelta
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import yfinance as yf

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))

ASSETS = {
    "S&P 500": {"ticker": "^GSPC", "category": "Global Equities", "fmt": "{:,.2f}", "is_yield": False},
    "US 10Y Yield": {"ticker": "^TNX", "category": "Fixed Income", "fmt": "{:.2f}%", "is_yield": True},
    "Brent Crude": {"ticker": "BZ=F", "category": "Commodities", "fmt": "${:,.2f}", "is_yield": False},
    "Gold": {"ticker": "GC=F", "category": "Commodities", "fmt": "${:,.2f}", "is_yield": False},
    "USD / UGX": {"ticker": "UGX=X", "category": "East Africa FX", "fmt": "{:,.1f}", "is_yield": False},
    "USD / KES": {"ticker": "KES=X", "category": "East Africa FX", "fmt": "{:,.2f}", "is_yield": False},
}


def fetch_market_data():
    summary_rows = []
    series_map = {}

    for name, meta in ASSETS.items():
        try:
            hist = yf.Ticker(meta["ticker"]).history(period="1y")
            close = hist["Close"].squeeze().dropna()
            if len(close) < 30:
                continue

            series_map[name] = close
            latest = float(close.iloc[-1])
            prev_1d = float(close.iloc[-2])
            prev_1m = float(close.iloc[-22]) if len(close) >= 22 else float(close.iloc[0])

            ytd_slice = close[close.index.year == close.index[-1].year]
            ytd_start = float(ytd_slice.iloc[0]) if not ytd_slice.empty else float(close.iloc[0])

            if meta["is_yield"]:
                chg_1d = f"{(latest - prev_1d) * 100:+.0f} bps"
                chg_1m = f"{(latest - prev_1m) * 100:+.0f} bps"
                chg_ytd = f"{(latest - ytd_start) * 100:+.0f} bps"
            else:
                chg_1d = f"{((latest / prev_1d) - 1) * 100:+.2f}%"
                chg_1m = f"{((latest / prev_1m) - 1) * 100:+.2f}%"
                chg_ytd = f"{((latest / ytd_start) - 1) * 100:+.2f}%"

            log_returns = np.log(close / close.shift(1)).dropna()
            vol_30d = float(log_returns.tail(30).std() * np.sqrt(252) * 100)

            summary_rows.append({
                "Asset": name,
                "Category": meta["category"],
                "Latest": meta["fmt"].format(latest),
                "1D Change": chg_1d,
                "1M Change": chg_1m,
                "YTD": chg_ytd,
                "30D Ann. Vol": f"{vol_30d:.1f}%",
                "vol_num": vol_30d,
            })
        except Exception as exc:
            print(f"Skipping {name} ({meta['ticker']}): {exc}")

    return pd.DataFrame(summary_rows), series_map


def generate_chart(df, series_map):
    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    plt.rcParams["axes.edgecolor"] = "#CBD5E1"
    plt.rcParams["axes.linewidth"] = 0.8

    fig, axes = plt.subplots(2, 2, figsize=(13, 8), dpi=180)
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

    # Panel 3: US 10Y Treasury Yield
    ax3 = axes[1, 0]
    if "US 10Y Yield" in series_map:
        s_tnx = series_map["US 10Y Yield"]
        ax3.plot(s_tnx.index, s_tnx.values, color="#334155", linewidth=1.8)
        ax3.fill_between(s_tnx.index, s_tnx.values, s_tnx.min() * 0.98, color="#94A3B8", alpha=0.18)
    ax3.set_title("US 10-Year Treasury Yield (%)", fontsize=10.5, fontweight="bold", loc="left", pad=10)
    ax3.grid(True, linestyle="--", alpha=0.4, color="#CBD5E1")
    ax3.spines[["top", "right"]].set_visible(False)

    # Panel 4: 30-Day Annualized Volatility Comparison
    ax4 = axes[1, 1]
    if not df.empty:
        df_sorted = df.sort_values("vol_num", ascending=True)
        bars = ax4.barh(df_sorted["Asset"], df_sorted["vol_num"], color="#2563EB", height=0.55)
        ax4.bar_label(bars, fmt="%.1f%%", padding=4, fontsize=8.5, color="#1E293B")
        ax4.set_xlim(0, df_sorted["vol_num"].max() * 1.22)
    ax4.set_title("30-Day Annualized Realized Volatility (%)", fontsize=10.5, fontweight="bold", loc="left", pad=10)
    ax4.grid(True, axis="x", linestyle="--", alpha=0.4, color="#CBD5E1")
    ax4.spines[["top", "right"]].set_visible(False)

    for ax in [ax1, ax2, ax3]:
        ax.tick_params(axis="x", labelsize=8)
        ax.tick_params(axis="y", labelsize=8)

    plt.tight_layout(pad=2.0)
    chart_path = os.path.join(OUTPUT_DIR, "market_snapshot.png")
    plt.savefig(chart_path, bbox_inches="tight")
    plt.close()


def write_markdown(df):
    eat_tz = timezone(timedelta(hours=3))
    now_eat = datetime.now(eat_tz).strftime("%Y-%m-%d %H:%M EAT")
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    table_cols = ["Asset", "Category", "Latest", "1D Change", "1M Change", "YTD", "30D Ann. Vol"]
    display_df = df[table_cols]

    header = "| " + " | ".join(table_cols) + " |"
    separator = "| " + " | ".join(["---", "---", "---:", "---:", "---:", "---:", "---:"]) + " |"
    rows = [
        "| " + " | ".join(str(row[col]) for col in table_cols) + " |"
        for _, row in display_df.iterrows()
    ]
    md_table = "\n".join([header, separator] + rows)

    readme_content = (
        f"# Automated Macro & FX Market Dashboard\n\n"
        f"> **Last Automated Refresh:** {now_eat} ({now_utc})  \n"
        f"> **Pipeline:** Python (`yfinance`, `pandas`, `matplotlib`) + GitHub Actions CI/CD\n\n"
        f"## Market Snapshot & Volatility Monitor\n\n"
        f"{md_table}\n\n"
        f"---\n\n"
        f"## Cross-Asset & Regional FX Visuals\n\n"
        f"![Market Dashboard Snapshot](./market_snapshot.png)\n\n"
        f"---\n\n"
        f"### Methodology Notes\n"
        f"* **Realized Volatility:** Computed as the 30-trading-day standard deviation of daily logarithmic returns, annualized by $\\sqrt{{252}}$.\n"
        f"* **Yield Conventions:** Fixed-income yield changes (US 10Y Treasury) are expressed in basis points (`bps`); equities, commodities, and spot FX rates are expressed in percentage changes.\n"
        f"* **Data Source:** Public end-of-day market feeds retrieved programmatically via Yahoo Finance.\n"
    )

    readme_path = os.path.join(OUTPUT_DIR, "README.md")
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(readme_content)


if __name__ == "__main__":
    summary_df, price_series = fetch_market_data()
    if not summary_df.empty:
        generate_chart(summary_df, price_series)
        write_markdown(summary_df)
        print("Dashboard updated successfully.")
    else:
        raise RuntimeError("No market data retrieved; aborting README overwrite.")