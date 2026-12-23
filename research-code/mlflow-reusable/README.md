# Reusable MLflow Components (`mlflow-reusable/`)

This folder is a catalog of optional, reusable **templates** and **helper scripts**. Nothing here runs automatically — to activate any component for your project, copy or drag it into `../mlflow/`:

- Templates (`templates/<name>/`) → copy into `../mlflow/templates-used/<name>/`
- Scripts (`scripts/<file>.py`) → copy into `../mlflow/scripts-used/<file>.py`

Both templates and scripts are designed to work immediately after moving/copying with **zero import changes**.

---

## Available templates (`templates/`)

Each template is a self-contained folder with `experiment.py` (defining `run(params, ctx) -> ExperimentResult`) and a `configs/` folder containing YAML configs specific to that template.

| Template | What it does | Included configs | How to run after copying to `mlflow/templates-used/` |
| :--- | :--- | :--- | :--- |
| [`dummy-example/`](templates/dummy-example/) | Minimal 5-step signal measurement example illustrating the general `(params, ctx) -> ExperimentResult` contract. | `default.yaml` | `python mlflow/run_experiment.py --template dummy-example` |
| [`basic-training/`](templates/basic-training/) | Iterative training loop boilerplate logging per-epoch `train_loss`, `val_loss`, `val_accuracy`, summary metrics, and weights. | `baseline.yaml`, `sweep.yaml` | `python mlflow/run_experiment.py --template basic-training` |

---

## Available scripts (`scripts/`)

Experiment-agnostic utilities that work with any experiment logged to `mlflow.db`.

| Script | What it does | How to run after copying to `mlflow/scripts-used/` |
| :--- | :--- | :--- |
| [`dummy_script.py`](scripts/dummy_script.py) | Minimal script that connects to `mlflow.db` and prints each experiment's run count. | `python mlflow/scripts-used/dummy_script.py` |
| [`compare_runs.py`](scripts/compare_runs.py) | Queries `mlflow.db`, sorts runs by a chosen metric, and prints a Markdown table ready to paste into `research-context/tree/` notes or status reports. | `python mlflow/scripts-used/compare_runs.py --experiment <name> --metric <metric>` |
| [`run_sweep.py`](scripts/run_sweep.py) | Runs a Cartesian grid sweep as nested child runs under one parent sweep run and logs the best trial on the parent. | `python mlflow/scripts-used/run_sweep.py --template <name> --config sweep` |

---

## Adding new reusable components

- **New template**: Create `templates/<my-template>/experiment.py` defining `def run(params: dict[str, Any], ctx: RunContext) -> ExperimentResult` (importing `from experiment import ExperimentResult, RunContext`) and add starter YAML configs under `templates/<my-template>/configs/`.
- **New script**: Create `scripts/<my_script>.py` using the same path bootstrap as `dummy_script.py` (`RESEARCH_CODE_DIR = Path(__file__).resolve().parents[2]` and `MLFLOW_DIR = RESEARCH_CODE_DIR / "mlflow"`) so it works unchanged once copied into `mlflow/scripts-used/`.
