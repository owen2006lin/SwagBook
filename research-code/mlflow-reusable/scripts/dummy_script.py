"""Dummy example script (copy/drag this file into `mlflow/scripts-used/` to activate).

Demonstrates the minimal boilerplate for an experiment-agnostic local MLflow
helper script. No import changes are needed when moved into `mlflow/scripts-used/`.

Example (once in `mlflow/scripts-used/`):
    python mlflow/scripts-used/dummy_script.py
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import mlflow
from mlflow.tracking import MlflowClient

RESEARCH_CODE_DIR = Path(__file__).resolve().parents[2]
MLFLOW_DIR = RESEARCH_CODE_DIR / "mlflow"
for _p in (str(MLFLOW_DIR), str(RESEARCH_CODE_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from tracking import get_default_tracking_uri


def main() -> None:
    tracking_uri = os.environ.get("MLFLOW_TRACKING_URI") or get_default_tracking_uri()
    mlflow.set_tracking_uri(tracking_uri)
    client = MlflowClient(tracking_uri=tracking_uri)

    experiments = client.search_experiments()
    print(f"Tracking store: {tracking_uri}")
    if not experiments:
        print("No local experiments recorded yet.")
        return

    for exp in experiments:
        runs = client.search_runs(experiment_ids=[exp.experiment_id])
        print(f"  - {exp.name}: {len(runs)} run(s)")


if __name__ == "__main__":
    main()
