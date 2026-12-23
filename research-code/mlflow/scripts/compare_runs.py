"""Optional, experiment-agnostic script: compare local MLflow runs from the CLI.

Displays whichever parameters and metrics you pass via `--params` / `--metrics`,
or auto-selects varying parameters and common metrics. Outputs a Markdown table
suitable for `research-context/tree/` notes or status reports.

Examples:
    python mlflow/scripts/compare_runs.py
    python mlflow/scripts/compare_runs.py --experiment example-baseline --metric best_val_loss
    python mlflow/scripts/compare_runs.py --experiment my-finetune --metric probe_score --descending --params lr,layer --metrics probe_score,kl_div
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import mlflow
from mlflow.entities import Run
from mlflow.tracking import MlflowClient

RESEARCH_CODE_DIR = Path(__file__).resolve().parents[2]
if str(RESEARCH_CODE_DIR) not in sys.path:
    sys.path.insert(0, str(RESEARCH_CODE_DIR))

from src.mlflow.tracking import get_default_tracking_uri


def _parse_csv(raw: str | None) -> list[str]:
    if not raw:
        return []
    return [item.strip() for item in raw.split(",") if item.strip()]


def _auto_select_params(runs: list[Run], limit: int = 3) -> list[str]:
    """Prefer parameters whose values vary across runs."""
    values_by_key: dict[str, set[str]] = {}
    for run in runs:
        for key, value in run.data.params.items():
            values_by_key.setdefault(key, set()).add(value)
    varying = [k for k, vals in sorted(values_by_key.items()) if len(vals) > 1]
    if varying:
        return varying[:limit]
    return sorted(values_by_key.keys())[:limit]


def _auto_select_metrics(runs: list[Run], primary: str | None, limit: int = 4) -> list[str]:
    counts: dict[str, int] = {}
    for run in runs:
        for key in run.data.metrics:
            counts[key] = counts.get(key, 0) + 1
    ordered = sorted(counts.keys(), key=lambda k: (-counts[k], k))
    selected: list[str] = []
    if primary and primary in counts:
        selected.append(primary)
    for key in ordered:
        if key not in selected:
            selected.append(key)
        if len(selected) >= limit:
            break
    return selected


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Compare runs in a local MLflow experiment.")
    parser.add_argument(
        "--experiment",
        type=str,
        default=None,
        help="Experiment name (omit to list available local experiments).",
    )
    parser.add_argument(
        "--metric",
        type=str,
        default=None,
        help="Metric to sort by (defaults to most recent start time).",
    )
    parser.add_argument("--descending", action="store_true", help="Sort descending (use for accuracy/F1).")
    parser.add_argument(
        "--params",
        type=str,
        default=None,
        help="Comma-separated parameter names to include as columns.",
    )
    parser.add_argument(
        "--metrics",
        type=str,
        default=None,
        help="Comma-separated metric names to include as columns.",
    )
    parser.add_argument("--top", type=int, default=10, help="Maximum number of runs to display.")
    parser.add_argument("--include-parents", action="store_true", help="Include sweep parent runs.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    tracking_uri = os.environ.get("MLFLOW_TRACKING_URI") or get_default_tracking_uri()
    mlflow.set_tracking_uri(tracking_uri)
    client = MlflowClient(tracking_uri=tracking_uri)

    if not args.experiment:
        experiments = client.search_experiments()
        if not experiments:
            print(f"No experiments found in {tracking_uri}.")
            return
        print("Available experiments (pass --experiment <name> to compare runs):")
        for exp in experiments:
            print(f"  - {exp.name}")
        return

    experiment = client.get_experiment_by_name(args.experiment)
    if experiment is None:
        print(f"Experiment '{args.experiment}' not found in {tracking_uri}.")
        return

    if args.metric:
        order_dir = "DESC" if args.descending else "ASC"
        order_by = [f"metrics.`{args.metric}` {order_dir}"]
        sort_label = f"{args.metric} {order_dir}"
    else:
        order_by = ["attributes.start_time DESC"]
        sort_label = "start_time DESC"

    runs = client.search_runs(
        experiment_ids=[experiment.experiment_id],
        order_by=order_by,
        max_results=max(args.top * 2, 50),
    )

    if not args.include_parents:
        runs = [r for r in runs if r.data.tags.get("run_type") != "sweep_parent"]

    runs = runs[: args.top]
    if not runs:
        print(f"No runs found in experiment '{args.experiment}'.")
        return

    param_cols = _parse_csv(args.params) or _auto_select_params(runs)
    metric_cols = _parse_csv(args.metrics) or _auto_select_metrics(runs, primary=args.metric)

    headers = [
        "Run Name",
        "Run ID",
        "Template",
        "Tree Node",
        *param_cols,
        *metric_cols,
        "Git",
    ]
    rows: list[list[str]] = []
    for run in runs:
        params = run.data.params
        metrics = run.data.metrics
        tags = run.data.tags
        rows.append(
            [
                run.info.run_name or "-",
                run.info.run_id[:8],
                tags.get("experiment.template", "-"),
                tags.get("tree_node", "-"),
                *[params.get(p, "-") for p in param_cols],
                *[f"{metrics[m]:.4f}" if m in metrics else "-" for m in metric_cols],
                tags.get("git.commit", "-"),
            ]
        )

    print(f"\nExperiment: {args.experiment} (sorted by {sort_label})\n")
    print("| " + " | ".join(headers) + " |")
    print("| " + " | ".join(["---"] * len(headers)) + " |")
    for row in rows:
        print("| " + " | ".join(row) + " |")


if __name__ == "__main__":
    main()
