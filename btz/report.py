"""Write the result tables and figures."""

import json
from pathlib import Path

import pandas as pd

from .data import END, START


def markdown_table(table: pd.DataFrame) -> str:
    header = "| " + " | ".join(str(column).replace("_", " ") for column in table) + " |"
    alignment = "| " + " | ".join("---:" if kind.kind in "if" else "---" for kind in table.dtypes) + " |"
    rows = [header, alignment]
    for row in table.itertuples(index=False, name=None):
        cells = [f"{cell:.3f}" if isinstance(cell, float) else str(cell) for cell in row]
        rows.append("| " + " | ".join(cells) + " |")
    return "\n".join(rows)


def write_markdown(
    tables: dict[str, pd.DataFrame], output: Path, source: str,
) -> None:
    comparison = tables["table_2_comparison"][[
        "horizon_months", "n", "vrp_coefficient", "paper_vrp_coefficient", "vrp_t",
        "paper_vrp_t", "adj_r2_pct", "paper_adj_r2_pct",
    ]]
    regression_names = {
        "table_3_monthly": "Table 3. Monthly return regressions",
        "table_4_quarterly": "Table 4. Quarterly return regressions",
        "table_5_annual": "Table 5. Annual return regressions",
        "table_6_tradeoff": "Table 6. Risk-return regressions",
        "robustness": "Other variance measures at three months",
    }
    sections = [
        "# Replication results",
        f"Monthly sample from {START} through {END}. Return series: {source}.",
        "## Table 1. Summary statistics",
        markdown_table(tables["table_1_summary"]),
        "### Correlation matrix",
        markdown_table(tables["table_1_correlation"]),
        "### Check against the published variance moments",
        markdown_table(tables["table_1_variance_check"]),
        "## Table 2. Variance risk premium regressions",
        "The t-statistics use the Hodrick covariance estimate. Adjusted R² is in percent.",
        markdown_table(comparison),
    ]
    for key, title in regression_names.items():
        table = tables[key][["horizon_months", "model", "term", "coefficient", "hodrick_t", "adj_r2_pct"]]
        sections.extend([f"## {title}", markdown_table(table)])
    (output / "report.md").write_text("\n\n".join(sections) + "\n", encoding="utf-8")


def write_figures(panel: pd.DataFrame, tables: dict[str, pd.DataFrame], output: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    months = panel.index.to_timestamp(how="end").normalize()
    fig, axes = plt.subplots(3, 1, figsize=(9, 6), sharex=True, layout="constrained")
    for axis, key, label in zip(axes, ("iv", "rv", "vrp"), (
        "Implied variance", "Realized variance", "Variance risk premium",
    ), strict=True):
        axis.plot(months, panel[key], color="#223e65", linewidth=1.35)
        axis.set_title(label, loc="left", fontsize=12)
        axis.set_ylabel("Percent squared")
        axis.grid(axis="y", alpha=0.25)
    fig.suptitle("Monthly S&P 500 variance, 1990–2007", fontsize=14)
    fig.savefig(output / "figure_2_variance.png", dpi=150)
    plt.close(fig)

    curve = tables["figure_3_horizons"].query("term == 'vrp'")
    published = tables["table_2_comparison"]
    horizon = curve["horizon_months"]
    coefficient = curve["coefficient"]
    margin = 1.96 * curve["hodrick_se"]
    fig, axes = plt.subplots(2, 1, figsize=(8, 6), sharex=True, layout="constrained")
    axes[0].plot(horizon, coefficient, color="#223e65", label="Replication")
    axes[0].fill_between(horizon, coefficient - margin, coefficient + margin,
                         color="#9eb4d2", alpha=0.45, label="95% confidence interval")
    axes[0].scatter(published["horizon_months"], published["paper_vrp_coefficient"],
                    color="#a44a25", zorder=3, label="Published estimates")
    axes[0].set_ylabel("VRP coefficient")
    axes[0].legend(frameon=False, loc="upper right")
    axes[1].plot(horizon, curve["adj_r2_pct"], color="#223e65")
    axes[1].scatter(published["horizon_months"], published["paper_adj_r2_pct"],
                    color="#a44a25", zorder=3)
    axes[1].set_ylabel("Adjusted R² (%)")
    axes[1].set_xlabel("Forecast horizon (months)")
    axes[1].set_xticks(published["horizon_months"])
    for axis in axes:
        axis.axhline(0, linewidth=0.6, color="#747474")
        axis.grid(axis="y", alpha=0.25)
    fig.suptitle("Return predictability by forecast horizon", fontsize=14)
    fig.savefig(output / "figure_3_predictability.png", dpi=150)
    plt.close(fig)


def write_outputs(
    tables: dict[str, pd.DataFrame], panel: pd.DataFrame, output: Path,
    format_name: str, source: str, hashes: dict[str, str], figures: bool,
) -> None:
    output.mkdir(parents=True, exist_ok=True)
    if format_name in ("csv", "all"):
        for name, table in tables.items():
            table.to_csv(output / f"{name}.csv", index=False, float_format="%.10g")
    if format_name in ("json", "all"):
        records = {name: json.loads(table.to_json(orient="records")) for name, table in tables.items()}
        (output / "results.json").write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")
    if format_name in ("markdown", "all"):
        write_markdown(tables, output, source)
    metadata = {"sample_start": START, "sample_end": END, "months": len(panel),
                "return_series": source, "source_sha256": hashes}
    (output / "provenance.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    if figures:
        write_figures(panel, tables, output)
