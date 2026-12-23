"""Local MLflow tracking utilities.

Uses a local SQLite database (`mlflow.db`) for metadata and a local directory
(`mlartifacts/`) for artifacts, both anchored to `research-code/` so runs are
always recorded in the same place regardless of your current working directory.
"""

from __future__ import annotations

import os
import subprocess
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

import mlflow
from mlflow.tracking import MlflowClient

MLFLOW_DIR = Path(__file__).resolve().parent
RESEARCH_CODE_DIR = MLFLOW_DIR.parent
DEFAULT_DB_PATH = RESEARCH_CODE_DIR / "mlflow.db"
DEFAULT_ARTIFACTS_DIR = RESEARCH_CODE_DIR / "mlartifacts"


def get_default_tracking_uri(db_path: Path = DEFAULT_DB_PATH) -> str:
    """Return a cross-platform SQLite tracking URI (works on Windows and POSIX)."""
    return f"sqlite:///{db_path.resolve().as_posix()}"


def setup_mlflow(
    experiment_name: str,
    tracking_uri: str | None = None,
    artifacts_dir: Path = DEFAULT_ARTIFACTS_DIR,
) -> str:
    """Configure MLflow for local tracking and ensure the experiment exists.

    Precedence for tracking URI:
    1. Explicit `tracking_uri` argument
    2. `MLFLOW_TRACKING_URI` environment variable
    3. Local SQLite DB at `research-code/mlflow.db`
    """
    uri = tracking_uri or os.environ.get("MLFLOW_TRACKING_URI") or get_default_tracking_uri()
    mlflow.set_tracking_uri(uri)

    artifacts_dir.mkdir(parents=True, exist_ok=True)
    client = MlflowClient(tracking_uri=uri)
    experiment = client.get_experiment_by_name(experiment_name)
    if experiment is None:
        client.create_experiment(
            name=experiment_name,
            artifact_location=artifacts_dir.resolve().as_uri(),
        )

    mlflow.set_experiment(experiment_name)
    return uri


def get_git_metadata(repo_dir: Path = RESEARCH_CODE_DIR) -> dict[str, str]:
    """Capture current git commit and dirty state if inside a git repository."""
    def _run_git(args: list[str]) -> str | None:
        try:
            result = subprocess.run(
                ["git", *args],
                cwd=repo_dir,
                capture_output=True,
                text=True,
                check=True,
            )
            return result.stdout.strip()
        except (OSError, subprocess.CalledProcessError):
            return None

    tags: dict[str, str] = {}
    commit = _run_git(["rev-parse", "--short", "HEAD"])
    branch = _run_git(["rev-parse", "--abbrev-ref", "HEAD"])
    status = _run_git(["status", "--porcelain"])

    if commit:
        tags["git.commit"] = commit
    if branch:
        tags["git.branch"] = branch
    if status is not None:
        tags["git.dirty"] = "true" if status else "false"
    return tags


def flatten_dict(
    data: dict[str, Any],
    parent_key: str = "",
    sep: str = ".",
) -> dict[str, Any]:
    """Flatten nested config dicts so they log cleanly as MLflow parameters."""
    items: dict[str, Any] = {}
    for key, value in data.items():
        full_key = f"{parent_key}{sep}{key}" if parent_key else str(key)
        if isinstance(value, dict):
            items.update(flatten_dict(value, parent_key=full_key, sep=sep))
        else:
            items[full_key] = value
    return items


@contextmanager
def start_experiment_run(
    experiment_name: str,
    run_name: str | None = None,
    params: dict[str, Any] | None = None,
    tags: dict[str, Any] | None = None,
    config_path: Path | None = None,
    nested: bool = False,
) -> Iterator[mlflow.ActiveRun]:
    """Context manager that starts a local MLflow run with standard metadata."""
    setup_mlflow(experiment_name)

    merged_tags = get_git_metadata()
    if tags:
        merged_tags.update({str(k): str(v) for k, v in tags.items()})

    with mlflow.start_run(run_name=run_name, nested=nested) as run:
        if merged_tags:
            mlflow.set_tags(merged_tags)
        if params:
            mlflow.log_params(flatten_dict(params))
        if config_path is not None and config_path.exists():
            mlflow.log_artifact(str(config_path), artifact_path="config")
        yield run
