import os
from datetime import datetime, timezone, timedelta
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
INPUTS_CSV = os.path.join(OUTPUT_DIR, "attribution_inputs.csv")


def run_brinson_fachler():
    df = pd.read_csv(INPUTS_CSV)

    wp = df["Portfolio_Weight"].values
    wb = df["Benchmark_Weight"].values
    rp = df["Portfolio_Return_Pct"].values / 100.0
    rb = df["Benchmark_Return_Pct"].values / 100.0

    if not (np.isclose(wp.sum(), 1.0) and np.isclose(wb.sum(), 1.0)):
        raise ValueError("Portfolio and Benchmark weights must each sum to 1.00")

    total_rp = float(np.sum(wp * rp))
    total_rb = float(np.sum(wb * rb))
    active_return = total_rp - total_rb

    # Brinson-Fachler Decomposition
    alloc_effect = (wp - wb) * (rb - total_rb)
    select_effect = wb * (rp - rb)
    interact_effect = (wp - wb) * (rp - rb)
    total_effect = alloc_effect + select_effect + interact_effect

    res = pd.DataFrame({
        "Sleeve": df["Asset_Sleeve"],
        "Port. Wt": [f"{w * 100:.1f}%" for w in wp],
        "Bench. Wt": [f"{w * 100:.1f}%" for w in wb],
        "Active Wt": [f"{(p - b) * 100:+.1f}%" for p, b in zip(wp, wb)],
        "Port. Ret": [f"{r * 100:.2f}%" for r in rp],
        "Bench. Ret": [f"{r * 100:.2f}%" for r in rb],
        "Allocation": [f"{a * 10_000:+.0f} bps" for a in alloc_effect],
        "Selection": [f"{s * 10_000:+.0f} bps" for s in select_effect],
        "Interaction": [f"{i * 10_000:+.0f} bps" for i in interact_effect],
        "Total Effect": [f"{t * 10_000:+.0f} bps" for t in total_effect],
        "alloc_bps": alloc_effect * 10_000,
        "select_bps": select_effect * 10_000,
        "interact_bps": interact_effect * 10_000,
        "total_bps": total_effect * 10_000,
    })

    summary = {
        "total_rp_pct": total_rp * 100,
        "total_rb_pct": total_rb * 100,
        "active_bps": active_return * 10_000,
        "alloc_bps": float(np.sum(alloc_effect) * 10_000),
        "select_bps": float(np.sum(select_effect) * 10_000),
        "interact_bps": float(np.sum(interact_effect) * 10_000),
    }

    return res, summary


def generate_attribution_chart(res, summary):
    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    plt.rcParams["axes.edgecolor"] = "#CBD5E1"
    plt.rcParams["axes.linewidth"] = 0.8

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.2), dpi=180)
    fig.patch.set_facecolor("white")

    # Panel 1: Sleeve-Level Attribution Decomposition (bps)
    sleeves = res["Sleeve"].tolist()
    y = np.arange(len(sleeves))
    h = 0.25

    ax1.barh(y - h, res["alloc_bps"], height=h, color="#1D4ED8", label="Allocation Effect")
    ax1.barh(y, res["select_bps"], height=h, color="#0F766E", label="Selection Effect")
    ax1.barh(y + h, res["interact_bps"], height=h, color="#D97706", label="Interaction Effect")
    ax1.axvline(0, color="#64748B", linewidth=0.9)

    ax1.set_yticks(y)
    ax1.set_yticklabels(sleeves, fontsize=8.5, fontweight="bold")
    ax1.invert_yaxis()
    ax1.set_xlabel("Active Return Contribution (bps)", fontsize=8.5)
    ax1.set_title("Brinson-Fachler Effects by Regional Sleeve (bps)", fontsize=10.5, fontweight="bold", loc="left", pad=12)
    ax1.grid(True, axis="x", linestyle="--", alpha=0.4, color="#CBD5E1")
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.legend(frameon=False, fontsize=8, loc="lower right")

    # Panel 2: Total Active Return Bridge (bps)
    labels = ["Allocation\nEffect", "Selection\nEffect", "Interaction\nEffect", "Total Active\nExcess Return"]
    vals = [summary["alloc_bps"], summary["select_bps"], summary["interact_bps"], summary["active_bps"]]
    colors = ["#1D4ED8", "#0F766E", "#D97706", "#1E293B"]

    bars = ax2.bar(labels, vals, color=colors, width=0.52)
    ax2.axhline(0, color="#64748B", linewidth=0.9)
    for bar, v in zip(bars, vals):
        offset = 3 if v >= 0 else -11
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            v + offset,
            f"{v:+.0f} bps",
            ha="center",
            va="bottom" if v >= 0 else "top",
            fontsize=8.5,
            fontweight="bold",
            color="#0F172A",
        )

    pad = max(abs(v) for v in vals) * 0.25 + 15
    ax2.set_ylim(min(0, min(vals)) - pad * 0.4, max(vals) + pad)
    ax2.set_ylabel("Basis Points (bps)", fontsize=8.5)
    ax2.set_title("Total Active Return Attribution Bridge (bps)", fontsize=10.5, fontweight="bold", loc="left", pad=12)
    ax2.grid(True, axis="y", linestyle="--", alpha=0.4, color="#CBD5E1")
    ax2.spines[["top", "right"]].set_visible(False)

    for ax in [ax1, ax2]:
        ax.tick_params(axis="x", labelsize=8)
        ax.tick_params(axis="y", labelsize=8)

    plt.tight_layout(pad=2.0)
    plt.savefig(os.path.join(OUTPUT_DIR, "attribution_bridge.png"), bbox_inches="tight")
    plt.close()


def write_readme(res, summary):
    display_cols = [
        "Sleeve", "Port. Wt", "Bench. Wt", "Active Wt",
        "Port. Ret", "Bench. Ret", "Allocation", "Selection", "Interaction", "Total Effect"
    ]
    header = "| " + " | ".join(display_cols) + " |"
    sep = "| " + " | ".join(["---"] + ["---:"] * (len(display_cols) - 1)) + " |"
    rows = ["| " + " | ".join(str(r[c]) for c in display_cols) + " |" for _, r in res.iterrows()]

    total_row = (
        f"| **Total Portfolio** | **100.0%** | **100.0%** | **0.0%** | "
        f"**{summary['total_rp_pct']:.2f}%** | **{summary['total_rb_pct']:.2f}%** | "
        f"**{summary['alloc_bps']:+.0f} bps** | **{summary['select_bps']:+.0f} bps** | "
        f"**{summary['interact_bps']:+.0f} bps** | **{summary['active_bps']:+.0f} bps** |"
    )
    md_table = "\n".join([header, sep] + rows + [total_row])

    eat_tz = timezone(timedelta(hours=3))
    now_eat = datetime.now(eat_tz).strftime("%Y-%m-%d %H:%M EAT")

    readme_text = (
        f"# Quantitative Methodology Templates\n\n"
        f"## Sanitized Brinson-Fachler Performance Attribution Framework\n\n"
        f"> **Compliance & Data Notice:** All weights and returns below represent a sanitized, public-market demonstration model (`UGX` base) designed to showcase institutional performance attribution mechanics without exposing any non-public client or manager records.  \n"
        f"> **Last Verification Run:** {now_eat}\n\n"
        f"### 1. Attribution Summary Table (Active Excess Return = `{summary['active_bps']:+.0f} bps`)\n\n"
        f"{md_table}\n\n"
        f"---\n\n"
        f"### 2. Attribution Decomposition Visuals\n\n"
        f"![Brinson-Fachler Attribution Bridge](./attribution_bridge.png)\n\n"
        f"---\n\n"
        f"### 3. Mathematical Specification (Brinson-Fachler Convention)\n\n"
        f"For each regional asset sleeve $`i`$, active excess return ($`R_p - R_b`$) is decomposed into three orthogonal components:\n\n"
        f"$$\n"
        f"\\text{{Allocation}}_i = (w_{{p,i}} - w_{{b,i}}) \\times (R_{{b,i}} - R_b)\n"
        f"$$\n\n"
        f"$$\n"
        f"\\text{{Selection}}_i = w_{{b,i}} \\times (R_{{p,i}} - R_{{b,i}})\n"
        f"$$\n\n"
        f"$$\n"
        f"\\text{{Interaction}}_i = (w_{{p,i}} - w_{{b,i}}) \\times (R_{{p,i}} - R_{{b,i}})\n"
        f"$$\n\n"
        f"Where $`w_{{p,i}}`$ and $`w_{{b,i}}`$ denote portfolio and benchmark sleeve weights, $`R_{{p,i}}`$ and $`R_{{b,i}}`$ denote sleeve total returns in UGX, and $`R_b = \\sum_i w_{{b,i}} R_{{b,i}}`$ is total benchmark return.\n"
    )

    with open(os.path.join(OUTPUT_DIR, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme_text)


if __name__ == "__main__":
    res_df, sum_dict = run_brinson_fachler()
    generate_attribution_chart(res_df, sum_dict)
    write_readme(res_df, sum_dict)
    print("Brinson-Fachler attribution table and bridge chart generated successfully.")