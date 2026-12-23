"""Reusable, experiment-agnostic script: run a parameter grid sweep with nested MLflow runs.

Drag and drop this file into `mlflow/scripts-used/` to activate it for your
project. No import changes are needed.

Examples (once in `mlflow/scripts-used/`):
    python mlflow/scripts-used/run_sweep.py --template basic-training --config sweep
    python mlflow/scripts-used/run_sweep.py --config configs/my_sweep.yaml
"""

from __future__ import annotations

import argparse
import itertools
import sys
from pathlib import Path
from typing import Any

import mlflow
import yaml

RESEARCH_CODE_DIR = Path(__file__).resolve().parents[2]
MLFLOW_DIR = RESEARCH_CODE_DIR / "mlflow"
for _p in (str(MLFLOW_DIR), str(RESEARCH_CODE_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from experiment import execute_single_run, resolve_template_config
from tracking import start_experiment_run


def parse_args() -> tuple[argparse.ArgumentParser, argparse.Namespace]:
    parser = argparse.ArgumentParser(description="Run a parameter sweep with nested MLflow runs.")
    parser.add_argument(
        "--template",
        type=str,
        default=None,
        help="Template folder name in mlflow/templates-used/ (looks up sweep config inside its folder).",
    )
    parser.add_argument(
        "--config",
        type=str,
        default=None,
        help="Sweep YAML config path, or config name inside mlflow/templates-used/<template>/configs/.",
    )
    return parser, parser.parse_args()


def main() -> None:
    parser, args = parse_args()
    if args.template is None and args.config is None:
        parser.error("Provide --template <name> and/or --config <path>.")

    if args.template is not None:
        config_path = resolve_template_config(args.template, args.config or "sweep")
    else:
        config_path = Path(args.config)
        if not config_path.is_file():
            parser.error(f"Sweep config file not found: {config_path}")

    with config_path.open("r", encoding="utf-8") as fh:
        config: dict[str, Any] = yaml.safe_load(fh)

    experiment_name = config["experiment_name"]
    template = args.template or config["template"]
    sweep_name = config.get("sweep_name", config_path.stem)
    seed = config.get("seed")
    optimize_metric: str | None = config.get("optimize_metric")
    optimize_mode: str = config.get("optimize_mode", "min")
    base_params: dict[str, Any] = config.get("base_params", {})
    grid: dict[str, list[Any]] = config["grid"]
    parent_tags: dict[str, Any] = {
        **config.get("tags", {}),
        "experiment.template": template,
        "run_type": "sweep_parent",
    }

    grid_keys = list(grid.keys())
    combinations = list(itertools.product(*(grid[k] for k in grid_keys)))

    best_score: float | None = None
    best_run_id: str | None = None
    best_params: dict[str, Any] = {}

    parent_params: dict[str, Any] = {"num_trials": len(combinations), **base_params}
    if seed is not None:
        parent_params["seed"] = int(seed)

    with start_experiment_run(
        experiment_name=experiment_name,
        run_name=sweep_name,
        params=parent_params,
        tags=parent_tags,
        config_path=config_path,
    ) as parent_run:
        for idx, values in enumerate(combinations, start=1):
            override = dict(zip(grid_keys, values))
            trial_params = {**base_params, **override}
            suffix = "-".join(f"{k}={v}" for k, v in override.items())
            trial_name = f"{sweep_name}-{idx:02d}-{suffix}"

            child_tags = {**config.get("tags", {}), "run_type": "sweep_trial"}
            run_id, result = execute_single_run(
                experiment_name=experiment_name,
                template=template,
                run_name=trial_name,
                params=trial_params,
                seed=int(seed) if seed is not None else None,
                tags=child_tags,
                nested=True,
            )

            if optimize_metric and optimize_metric in result.metrics:
                score = float(result.metrics[optimize_metric])
                is_better = (
                    best_score is None
                    or (optimize_mode == "min" and score < best_score)
                    or (optimize_mode == "max" and score > best_score)
                )
                if is_better:
                    best_score = score
                    best_run_id = run_id
                    best_params = override
                print(f"[{idx}/{len(combinations)}] {trial_name} -> {optimize_metric}={score:.4f}")
            else:
                summary = ", ".join(f"{k}={v:.4f}" for k, v in result.metrics.items()) or "(no metrics)"
                print(f"[{idx}/{len(combinations)}] {trial_name} -> {summary}")

        if optimize_metric and best_score is not None and best_run_id is not None:
            mlflow.log_metric(f"best_{optimize_metric}", best_score)
            mlflow.set_tag("best_child_run_id", best_run_id)
            mlflow.log_dict(
                {"best_run_id": best_run_id, optimize_metric: best_score, "params": best_params},
                "summary/best_trial.json",
            )
            print(
                f"\nSweep '{sweep_name}' (parent id={parent_run.info.run_id}) complete. "
                f"Best trial: {best_run_id} ({optimize_metric}={best_score:.4f}, params={best_params})"
            )
        else:
            print(f"\nSweep '{sweep_name}' (parent id={parent_run.info.run_id}) complete.")


if __name__ == "__main__":
    main()
