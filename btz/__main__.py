"""Command-line interface for the replication."""

import argparse
from hashlib import sha256
from pathlib import Path

from .data import build_panel, fetch_sources, read_panel, source_hashes
from .model import estimate
from .report import write_outputs

DEFAULT_DATA = Path("data/raw")


def main() -> None:
    parser = argparse.ArgumentParser(description="Replicate Bollerslev, Tauchen, and Zhou (2009).")
    commands = parser.add_subparsers(dest="command", required=True)
    fetch = commands.add_parser("fetch", help="Download the public input files.")
    fetch.add_argument("--data-dir", type=Path, default=DEFAULT_DATA)
    fetch.add_argument("--refresh", action="store_true", help="Replace cached source files.")

    run = commands.add_parser("run", help="Estimate the model and write the results.")
    run.add_argument("--data-dir", type=Path, default=DEFAULT_DATA)
    run.add_argument("--panel", type=Path, help="Use a prepared monthly panel in CSV format.")
    run.add_argument("--return-series", choices=("total", "price"), default="total")
    run.add_argument("--format", choices=("all", "csv", "json", "markdown"), default="all")
    run.add_argument("--output-dir", type=Path, default=Path("output"))
    run.add_argument("--figures", action="store_true", help="Also write two figures as PNG files.")
    args = parser.parse_args()

    try:
        if args.command == "fetch":
            fetch_sources(args.data_dir, args.refresh)
            print(f"Source files are ready in {args.data_dir}.")
            return

        if args.panel is None:
            hashes = source_hashes(args.data_dir)
            panel = build_panel(args.data_dir, args.return_series)
            source = args.return_series
        else:
            panel = read_panel(args.panel)
            hashes = {args.panel.name: sha256(args.panel.read_bytes()).hexdigest()}
            source = "custom monthly panel"
        tables = estimate(panel)
        write_outputs(tables, panel, args.output_dir, args.format, source, hashes, args.figures)
        fit = tables["table_2_comparison"].set_index("horizon_months").loc[3]
        print(f"Three-month VRP coefficient {fit.vrp_coefficient:.3f}, "
              f"Hodrick t {fit.vrp_t:.3f}, adjusted R² {fit.adj_r2_pct:.2f}%.")
        print(f"Results written to {args.output_dir}.")
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
