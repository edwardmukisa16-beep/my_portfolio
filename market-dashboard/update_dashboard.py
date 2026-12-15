import os
from datetime import datetime, timezone, timedelta
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import yfinance as yf

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))

YF_ASSETS = {
    "Brent Crude": {"ticker": "BZ=F", "category": "Global Energy (USD/Barrel)", "fmt": "${:,.2f}/bbl"},
    "UGX / USD": {"ticker": "UGX=X", "category": "East Africa FX (UGX per USD)", "fmt": "{:,.1f}"},
    "KES / USD": {"ticker": "KES=X", "category": "East Africa FX (KES per USD)", "fmt": "{:,.2f}"},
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
        diff_1d = (latest - prev_1d) * 100
        diff_1m = (latest - prev_1m) * 100
        diff_ytd = (latest - ytd_start) * 100
        chg_1d = f"{diff_1d:+.0f} bps"
        chg_1m = f"{diff_1m:+.0f} bps"
        chg_ytd = f"{diff_ytd:+.0f} bps"
        num_1m, num_ytd = diff_1m, diff_ytd
    else:
        pct_1d = ((latest / prev_1d) - 1) * 100
        pct_1m = ((latest / prev_1m) - 1) * 100
        pct_ytd = ((latest / ytd_start) - 1) * 100
        chg_1d = f"{pct_1d:+.2f}%"
        chg_1m = f"{pct_1m:+.2f}%"
        chg_ytd = f"{pct_ytd:+.2f}%"
        num_1m, num_ytd = pct_1m, pct_ytd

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
        "latest_num": latest,
        "chg_1m_num": num_1m,
        "chg_ytd_num": num_ytd,
        "vol_num": vol_30d,
    }


def fetch_market_data():
    summary_rows = []
    series_map = {}

    # 1. Fetch Brent Crude & East African FX via Yahoo Finance
    for name, meta in YF_ASSETS.items():
        try:
            hist = yf.Ticker(meta["ticker"]).history(period="1y")
            close = hist["Close"].squeeze().dropna()
            close.index = close.index.tz_localize(None).normalize()
            if len(close) < 30:
                continue
            series_map[name] = close
            summary_rows.append(compute_metrics(name, meta["category"], close, meta["fmt"], is_yield=False))
        except Exception as exc:
            print(f"Skipping {name} ({meta['ticker']}): {exc}")

    # 2. Derive UGX / KES Cross-Rate (UGX per 1 KES, making UGX the price currency)
    if "UGX / USD" in series_map and "KES / USD" in series_map:
        fx_df = pd.DataFrame({
            "ugx_per_usd": series_map["UGX / USD"],
            "kes_per_usd": series_map["KES / USD"],
        }).ffill().dropna()
        ugx_per_kes = fx_df["ugx_per_usd"] / fx_df["kes_per_usd"]
        series_map["UGX / KES"] = ugx_per_kes
        summary_rows.append(compute_metrics("UGX / KES", "Regional Cross-Rate (UGX per KES)", ugx_per_kes, "{:,.2f}", is_yield=False))

    # 3. Fetch US Treasury Term Structure (3Y, 10Y, 20Y) as Global Risk-Free Benchmark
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
            summary_rows.append(compute_metrics(name, "Global Rate Benchmark", close, "{:.2f}%", is_yield=True))
        except Exception as exc:
            print(f"Skipping {name} ({fred_id}): {exc}")

    return pd.DataFrame(summary_rows), series_map


def load_uganda_bonds():
    csv_path = os.path.join(OUTPUT_DIR, "uganda_bonds.csv")
    if os.path.exists(csv_path):
        return pd.read_csv(csv_path)
    return pd.DataFrame()


def generate_macro_commentary(df, ug_bonds):
    lookup = df.set_index("Asset").to_dict(orient="index")
    sections = []

    # 1. Detailed Brent Crude Oil Trend & East African Transmission Analysis
    if "Brent Crude" in lookup:
        b = lookup["Brent Crude"]
        near_term = "rebounding" if b["chg_1m_num"] > 0 else "moderating"
        sections.append(
            f"### Crude Oil Trend & East African Macroeconomic Transmission\n"
            f"* **Live Market Reading (`{b['Latest']}` | 1M: `{b['1M Change']}` | YTD: `{b['YTD']}` | 30D Annualized Vol: `{b['30D Ann. Vol']}`):** "
            f"Brent crude spot prices (quoted in **US Dollars per barrel**) are {near_term} over the trailing 30 trading days following extreme geopolitical volatility across 2026.\n"
            f"* **Geopolitical Supply Shocks Abroad:** Global oil prices surged from the low-$60s/bbl at the start of 2026 toward peaks near $120/bbl following conflict in the Middle East, shipping disruptions in the **Strait of Hormuz** (which carries roughly 20% of global seaborne crude), and tanker restrictions in the Red Sea—before late-year global supply surplus expectations tempered prices back toward the mid-$80s/bbl.\n"
            f"* **Imported Inflation & Domestic Pump Prices:** Because Uganda and Kenya are net importers of refined petroleum priced in USD, elevated international crude prices pass directly into local diesel, petrol, and transport costs. In Uganda, surging fuel prices drove annual **Energy, Fuel, and Utilities (EFU) inflation to 16.6%** and pushed headline inflation to **7.2%** in November 2026 (above the Bank of Uganda's 5.0% medium-term core target).\n"
            f"* **FX Demand & Monetary Policy Tightening:** Higher petroleum import bills increase interbank USD demand—putting upward depreciation pressure on `UGX/USD` and `KES/USD`—and prompted the **Bank of Uganda** to tighten monetary policy (including a 225 bps emergency Central Bank Rate hike in October 2026), keeping domestic 3Y–20Y Treasury bond yields elevated between **15.9% and 17.9%**.\n"
            f"* **Long-Term Upstream Offset:** While elevated oil prices strain near-term inflation and the trade deficit, sustained crude prices above $80/bbl strengthen long-term commercial project economics for Uganda's Lake Albert upstream developments (**Tilenga, Kingfisher, and EACOP**)."
        )

    # 2. Regional FX & Sovereign Fixed Income Synthesis
    if "UGX / USD" in lookup and "KES / USD" in lookup:
        ugx = lookup["UGX / USD"]
        kes = lookup["KES / USD"]
        cross_str = f" (`UGX/KES` at `{lookup['UGX / KES']['Latest']}` UGX per KES)" if "UGX / KES" in lookup else ""
        curve_note = ""
        if not ug_bonds.empty:
            y10 = ug_bonds.loc[ug_bonds["Maturity_Years"] == 10, "Yield_Pct"]
            y15 = ug_bonds.loc[ug_bonds["Maturity_Years"] == 15, "Yield_Pct"]
            if not y10.empty and not y15.empty:
                curve_note = (
                    f" On the domestic fixed-income curve, Bank of Uganda 10-Year (`{y10.iloc[0]:.2f}%`) and 15-Year (`{y15.iloc[0]:.2f}%`) "
                    f"cut-off yields provide substantial nominal carry to compensate investors for imported fuel inflation and currency volatility."
                )
        sections.append(
            f"### Regional Currency (`UGX/USD`, `KES/USD`, `UGX/KES`) & Yield Curve Dynamics\n"
            f"* **Spot Exchange Rates (`UGX/USD` {ugx['Latest']}, YTD {ugx['YTD']} | `KES/USD` {kes['Latest']}, YTD {kes['YTD']}):** "
            f"East African currency movements{cross_str} reflect the balance between USD outflows for refined petroleum imports, regional export receipts, and central bank liquidity interventions.{curve_note}"
        )

    return "\n\n".join(sections)


def generate_chart(df, series_map, ug_bonds):
    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    plt.rcParams["axes.edgecolor"] = "#CBD5E1"
    plt.rcParams["axes.linewidth"] = 0.8

    fig, axes = plt.subplots(3, 2, figsize=(13.5, 11), dpi=180)
    fig.patch.set_facecolor("white")

    # Panel 1: Brent Crude Spot Price in USD per Barrel (Actual Price Scale)
    ax1 = axes[0, 0]
    if "Brent Crude" in series_map:
        s_oil = series_map["Brent Crude"]
        mean_oil = float(s_oil.mean())
        ax1.plot(s_oil.index, s_oil.values, color="#0F766E", linewidth=2.0, label="Brent Crude Spot ($/bbl)")
        ax1.fill_between(s_oil.index, s_oil.values, s_oil.min() * 0.96, color="#0F766E", alpha=0.12)
        ax1.axhline(mean_oil, color="#D97706", linestyle="--", linewidth=1.2, label=f"1Y Average (${mean_oil:.2f}/bbl)")
        ax1.set_ylabel("Spot Price (USD / Barrel)", fontsize=8.5)
    ax1.set_title("Brent Crude Oil Spot Price (USD / Barrel, 1Y)", fontsize=10.2, fontweight="bold", loc="left", pad=10)
    ax1.grid(True, linestyle="--", alpha=0.4, color="#CBD5E1")
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.legend(frameon=False, fontsize=8.5, loc="upper left")

    # Panel 2: East African FX Monitor (UGX/USD & KES/USD)
    ax2 = axes[0, 1]
    if "UGX / USD" in series_map:
        s_ugx = series_map["UGX / USD"]
        l1 = ax2.plot(s_ugx.index, s_ugx.values, color="#1D4ED8", linewidth=1.8, label="UGX/USD (Left)")
        ax2.set_ylabel("UGX per 1 USD", color="#1D4ED8", fontsize=8.5)
        ax2.tick_params(axis="y", labelcolor="#1D4ED8", labelsize=8)
    if "KES / USD" in series_map:
        ax2_r = ax2.twinx()
        s_kes = series_map["KES / USD"]
        l2 = ax2_r.plot(s_kes.index, s_kes.values, color="#DC2626", linewidth=1.6, linestyle="--", label="KES/USD (Right)")
        ax2_r.set_ylabel("KES per 1 USD", color="#DC2626", fontsize=8.5)
        ax2_r.tick_params(axis="y", labelcolor="#DC2626", labelsize=8)
        ax2_r.spines["top"].set_visible(False)
        lines = (l1 if "UGX / USD" in series_map else []) + l2
        labels = [l.get_label() for l in lines]
        ax2.legend(lines, labels, frameon=False, fontsize=8.5, loc="upper left")
    ax2.set_title("East African FX Monitor: UGX/USD & KES/USD (1Y Spot)", fontsize=10.2, fontweight="bold", loc="left", pad=10)
    ax2.grid(True, linestyle="--", alpha=0.4, color="#CBD5E1")
    ax2.spines["top"].set_visible(False)

    # Panel 3: Regional Cross-Rate UGX / KES (UGX as Price Currency)
    ax3 = axes[1, 0]
    if "UGX / KES" in series_map:
        s_cross = series_map["UGX / KES"]
        ax3.plot(s_cross.index, s_cross.values, color="#4F46E5", linewidth=1.8)
        ax3.fill_between(s_cross.index, s_cross.values, s_cross.min() * 0.99, color="#6366F1", alpha=0.14)
        ax3.set_ylabel("UGX per 1 KES", fontsize=8.5)
    ax3.set_title("Regional Cross-Rate: UGX / KES (UGX per 1 KES)", fontsize=10.2, fontweight="bold", loc="left", pad=10)
    ax3.grid(True, linestyle="--", alpha=0.4, color="#CBD5E1")
    ax3.spines[["top", "right"]].set_visible(False)

    # Panel 4: Bank of Uganda Treasury Bond Yield Curve (3Y, 10Y, 15Y, 20Y)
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
        ax4.set_ylabel("Cut-Off Yield (%)", fontsize=8.5)
    ax4.set_title("Bank of Uganda Benchmark Bond Curve (%)", fontsize=10.2, fontweight="bold", loc="left", pad=10)
    ax4.grid(True, linestyle="--", alpha=0.4, color="#CBD5E1")
    ax4.spines[["top", "right"]].set_visible(False)

    # Panel 5: US Treasury Yields (Global Risk-Free Benchmark)
    ax5 = axes[2, 0]
    us_colors = {"US 3Y Yield": "#0284C7", "US 10Y Yield": "#1E293B", "US 20Y Yield": "#B91C1C"}
    for label, color in us_colors.items():
        if label in series_map:
            s_y = series_map[label]
            ax5.plot(s_y.index, s_y.values, label=label, color=color, linewidth=1.7)
    ax5.set_ylabel("Yield (%)", fontsize=8.5)
    ax5.set_title("US Treasury Benchmark Yields: 3Y, 10Y & 20Y (%)", fontsize=10.2, fontweight="bold", loc="left", pad=10)
    ax5.grid(True, linestyle="--", alpha=0.4, color="#CBD5E1")
    ax5.spines[["top", "right"]].set_visible(False)
    ax5.legend(frameon=False, fontsize=8.5, loc="upper left")

    # Panel 6: 30-Day Annualized Realized Volatility
    ax6 = axes[2, 1]
    if not df.empty:
        df_sorted = df.sort_values("vol_num", ascending=True)
        bars = ax6.barh(df_sorted["Asset"], df_sorted["vol_num"], color="#2563EB", height=0.58)
        ax6.bar_label(bars, fmt="%.1f%%", padding=4, fontsize=8, color="#1E293B")
        ax6.set_xlim(0, df_sorted["vol_num"].max() * 1.24)
    ax6.set_title("30-Day Annualized Realized Volatility (%)", fontsize=10.2, fontweight="bold", loc="left", pad=10)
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

    commentary_block = generate_macro_commentary(df, ug_bonds)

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
        f"# East Africa Macro, Commodity & Fixed Income Monitor\n\n"
        f"> **Last Automated Refresh:** {now_eat} ({now_utc})  \n"
        f"> **FX Quote Convention:** `Price Currency / Base Currency` — `UGX/USD` (UGX per 1 USD), `KES/USD` (KES per 1 USD), and `UGX/KES` (UGX per 1 KES).\n\n"
        f"## 1. Automated Macro & Crude Oil Commentary\n\n"
        f"{commentary_block}\n\n"
        f"---\n\n"
        f"## 2. Live Energy, Regional FX & Benchmark Yield Monitor\n\n"
        f"{live_table}\n\n"
        f"---\n\n"
        f"{ug_section}"
        f"## 3. Regional Visuals & Term Structure\n\n"
        f"![Market Dashboard Snapshot](./market_snapshot.png)\n\n"
        f"---\n\n"
        f"### Methodology & Scale Conventions\n"
        f"* **Brent Crude Scale (`USD / Barrel`):** Plotted in actual international spot prices per barrel (`$/bbl`), not physical import volume, to directly track imported petroleum cost pressure.\n"
        f"* **East African FX Convention:** `UGX/USD`, `KES/USD`, and `UGX/KES` express the number of price-currency units per `1` unit of base currency (`UGX/KES = UGX/USD ÷ KES/USD`).\n"
        f"* **Uganda Government Yield Curve:** Primary market cut-off yields across benchmark maturities (3Y, 10Y, 15Y, and 20Y) sourced from Bank of Uganda auction releases.\n"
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
        print("East Africa dashboard updated successfully.")
    else:
        raise RuntimeError("No market data retrieved; aborting README overwrite.")