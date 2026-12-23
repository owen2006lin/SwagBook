"""Main experiment runner for local MLflow workflows.

When using a template (`--template <name>` or `template: <name>` in YAML), this
runner looks inside `research-code/mlflow/templates-used/<name>/` for both the
experiment implementation (`experiment.py`) and any configs specific to it
(`configs/*.yaml`).

Examples:
    python mlflow/run_experiment.py --list-templates
    python mlflow/run_experiment.py --template dummy-example
    python mlflow/run_experiment.py --template dummy-example --config default
    python mlflow/run_experiment.py --config configs/my_project_run.yaml
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

import yaml

MLFLOW_DIR = Path(__file__).resolve().parent
RESEARCH_CODE_DIR = MLFLOW_DIR.parent
for _p in (str(MLFLOW_DIR), str(RESEARCH_CODE_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from experiment import (
    execute_single_run,
    list_template_configs,
    list_templates,
    resolve_template_config,
)


def load_config(config_path: Path) -> dict[str, Any]:
    with config_path.open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def parse_args() -> tuple[argparse.ArgumentParser, argparse.Namespace]:
    parser = argparse.ArgumentParser(description="Run a local MLflow-tracked experiment.")
    parser.add_argument(
        "--template",
        type=str,
        default=None,
        help="Active template name in mlflow/templates-used/ (e.g. dummy-example) or 'src.my_module:run'.",
    )
    parser.add_argument(
        "--config",
        type=str,
        default=None,
        help=(
            "Config file path, or config name inside mlflow/templates-used/<template>/configs/ "
            "(e.g. default or default.yaml)."
        ),
    )
    parser.add_argument("--run-name", type=str, default=None, help="Override run_name from config.")
    parser.add_argument("--seed", type=int, default=None, help="Override seed from config.")
    parser.add_argument(
        "--list-templates",
        action="store_true",
        help="List active templates and their configs in mlflow/templates-used/ and exit.",
    )
    return parser, parser.parse_args()


def main() -> None:
    parser, args = parse_args()
    if args.list_templates:
        templates = list_templates()
        if not templates:
            print(
                "No active templates in mlflow/templates-used/. "
                "Drag a folder from mlflow-reusable/templates/ here, or use a 'src.my_module:run' target."
            )
        else:
            print("Active templates (mlflow/templates-used/):")
            for name in templates:
                configs = [p.name for p in list_template_configs(name)]
                cfg_str = ", ".join(configs) if configs else "(no configs)"
                print(f"  - {name}  [configs: {cfg_str}]")
        return

    if args.template is None and args.config is None:
        parser.error("Provide --template <name> and/or --config <path> (or --list-templates).")

    if args.template is not None:
        config_path = resolve_template_config(args.template, args.config)
    else:
        config_path = Path(args.config)
        if not config_path.is_file():
            parser.error(f"Config file not found: {config_path}")

    config = load_config(config_path)
    template = args.template or config["template"]
    experiment_name = config["experiment_name"]
    run_name = args.run_name or config.get("run_name", config_path.stem)
    seed = args.seed if args.seed is not None else config.get("seed")
    params = config.get("params", {})
    tags = config.get("tags", {})

    run_id, result = execute_single_run(
        experiment_name=experiment_name,
        template=template,
        run_name=run_name,
        params=params,
        seed=int(seed) if seed is not None else None,
        tags=tags,
        config_path=config_path,
    )

    metrics_str = ", ".join(f"{k}={v:.4f}" for k, v in result.metrics.items()) or "(none)"
    print(f"Finished run '{run_name}' (id={run_id}) | metrics: {metrics_str}")


if __name__ == "__main__":
    main()
