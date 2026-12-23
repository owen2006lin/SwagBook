---
name: research-code-mlflow
description: Create, configure, run, inspect, and extend local MLflow experiments in research-code/. Use when asked to activate reusable templates or scripts from mlflow-reusable/, write a new experiment in src/ or mlflow/templates-used/, configure YAML experiment files, run single experiments or sweeps, compare local MLflow runs, or link runs to research-context/tree/ and status reports.
---

# Research Code (Local MLflow Workflow)

All experiment code and local MLflow tracking live in `research-code/`. Everything below is relative to `research-code/`.

## Directory boundaries

Keep these four areas strictly separated:

- **`src/`** — **Project-specific code only** (models, datasets, probes, evaluators, custom experiment entrypoints). Do not place MLflow runner plumbing here.
- **`mlflow/`** — **Core always-run MLflow plumbing plus active drop-in components**:
  - `tracking.py`: local SQLite (`mlflow.db`) + `mlartifacts/` setup, git metadata tagging, and `start_experiment_run`.
  - `experiment.py`: `RunContext`, `ExperimentResult`, `execute_single_run`, and template/config resolution.
  - `run_experiment.py`: main experiment CLI entrypoint.
  - `templates-used/<name>/`: active templates discovered automatically by `run_experiment.py`.
  - `scripts-used/<script>.py`: active experiment-agnostic helper scripts.
- **`mlflow-reusable/`** — **Inactive catalog of reusable templates (`templates/`) and scripts (`scripts/`)**. Nothing in this folder is auto-discovered or run by default.
- **`configs/`** — YAML configs for custom project experiments defined in `src/`.

Local MLflow storage (`mlflow.db` and `mlartifacts/`) is created inside `research-code/` and is gitignored.

## Critical invariants

1. **NEVER add `__init__.py` to `research-code/mlflow/`.** The folder shares a name with the third-party `mlflow` Python package; adding `__init__.py` will shadow `import mlflow` and break tracking. Core modules (`tracking`, `experiment`) are imported by putting `research-code/mlflow/` on `sys.path`, and templates are loaded by file path (`spec_from_file_location`).
2. **NEVER edit `mlflow-reusable/` in place for a single project's customization.** Copy (or move if the user asks) the template folder into `mlflow/templates-used/` or the script into `mlflow/scripts-used/`, then edit the active copy. Only modify `mlflow-reusable/` when explicitly asked to add or improve a reusable component.
3. **NEVER commit `mlflow.db`, `mlartifacts/`, or `mlruns/`.**
4. **NEVER fabricate metrics or run IDs.** Always run the code or query `mlflow.db` (e.g., via `compare_runs.py` or `MlflowClient`) before quoting results in `research-context/tree/` or `research-context/status_reports/`.

## Running commands

Run commands from `research-code/` using the project's virtual environment (`.venv/Scripts/python.exe` on Windows, `.venv/bin/python` on POSIX, or `uv run python`). Set `MLFLOW_DISABLE_AGENT_HINT=1` if you want cleaner stdout.

```bash
# List active templates and their configs
python mlflow/run_experiment.py --list-templates

# Run an active template using its default config (default.yaml or baseline.yaml)
python mlflow/run_experiment.py --template <template-name>

# Run an active template with a specific config inside mlflow/templates-used/<name>/configs/
python mlflow/run_experiment.py --template <template-name> --config <config-name> --seed 42

# Run a custom experiment in src/ using a YAML config in configs/
python mlflow/run_experiment.py --config configs/<my_experiment>.yaml
```

## Using reusable components (`mlflow-reusable/`)

Before writing new boilerplate, inspect `mlflow-reusable/templates/` and `mlflow-reusable/scripts/` (or read `mlflow-reusable/README.md`) to see what already exists:

- **Templates**: `dummy-example`, `basic-training`
- **Scripts**: `dummy_script.py`, `compare_runs.py`, `run_sweep.py`

### Activating a reusable template

1. Copy `mlflow-reusable/templates/<name>/` to `mlflow/templates-used/<name>/`.
2. No import edits are needed — templates import `from experiment import ExperimentResult, RunContext`.
3. Customize `mlflow/templates-used/<name>/experiment.py` and `mlflow/templates-used/<name>/configs/*.yaml` for the project.
4. Verify discovery with `python mlflow/run_experiment.py --list-templates`.

### Activating a reusable script

1. Copy `mlflow-reusable/scripts/<script>.py` to `mlflow/scripts-used/<script>.py`.
2. No import edits are needed — scripts compute `RESEARCH_CODE_DIR = Path(__file__).resolve().parents[2]` (identical depth in both `mlflow-reusable/scripts/` and `mlflow/scripts-used/`).
3. Run it directly, e.g.:
   - `python mlflow/scripts-used/compare_runs.py --experiment <exp-name> --metric <metric>`
   - `python mlflow/scripts-used/run_sweep.py --template <template-name> --config sweep`

## Writing new experiments

Every experiment implements one general contract — do not force non-training experiments (probes, evaluations, ablations, analysis) into a training/loss shape:

```python
from typing import Any
from experiment import ExperimentResult, RunContext

def run(params: dict[str, Any], ctx: RunContext) -> ExperimentResult:
    # Log arbitrary values during the run (step-by-step or single-shot)
    ctx.log_metric("probe_score", 0.85, step=100)
    ctx.log_metrics({"kl_div": 0.03, "norm": 1.4}, step=100)
    ctx.log_dict({"details": ...}, "outputs/details.json")

    return ExperimentResult(
        metrics={"final_probe_score": 0.85},
        artifacts={"outputs/summary.json": {"ok": True}},
    )
```

Available `RunContext` methods:
- `ctx.log_metric(key, value, step=None)` / `ctx.log_metrics(metrics, step=None)`
- `ctx.log_params(params)` / `ctx.set_tags(tags)`
- `ctx.log_dict(data, artifact_file)` / `ctx.log_artifact(local_path, artifact_path=None)`
- `ctx.load_config(name)` / `ctx.resolve_config_path(name)` — loads auxiliary YAML files from the active template's `configs/` folder (`ctx.configs_dir`).

### Where to place a new experiment

- **Project-specific experiment**: put the module in `src/<name>.py` defining `run(params, ctx) -> ExperimentResult` and add a YAML config in `configs/<name>.yaml` with `template: "src.<name>:run"`.
- **Self-contained active template** (with multiple template-specific configs): create `mlflow/templates-used/<kebab-name>/experiment.py` and `mlflow/templates-used/<kebab-name>/configs/*.yaml`.
- **New reusable template** (only when asked to add to the library): create it under `mlflow-reusable/templates/<kebab-name>/` and update `mlflow-reusable/README.md`.

### YAML config schema

```yaml
experiment_name: "my-experiment"   # MLflow experiment group in mlflow.db
template: "src.my_probe:run"       # active template folder name OR "module.path:callable"
run_name: "probe-v1"               # optional; defaults to config filename stem
seed: 42                           # optional; merged into params and logged

tags:
  tree_node: "experiment-a1"       # links to research-context/tree/experiment-a1.md
  stage: "probe"

params:                            # arbitrary experiment-specific dictionary
  layer: 12
```

## Authoring new reusable scripts

Scripts in `mlflow-reusable/scripts/` or `mlflow/scripts-used/` must stay experiment-agnostic and use this exact path bootstrap so drag-and-drop works with zero edits:

```python
RESEARCH_CODE_DIR = Path(__file__).resolve().parents[2]
MLFLOW_DIR = RESEARCH_CODE_DIR / "mlflow"
for _p in (str(MLFLOW_DIR), str(RESEARCH_CODE_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from tracking import get_default_tracking_uri
```

## Integrating with `research-context/`

- Always populate `tags.tree_node` in experiment YAML configs when a run corresponds to a node in `research-context/tree/`.
- Activate and run `compare_runs.py` to generate exact Markdown tables (including `Run ID`, `Git` commit, params, and metrics) before updating tree notes or weekly status reports.
- Before reading or editing `research-context/tree/` or `research-context/status_reports/`, read and follow their respective `SKILL.md` files as required by `GEMINI.md`.

## Verification checklist

Before finishing changes in `research-code/`:

1. Confirm `research-code/mlflow/__init__.py` does **not** exist.
2. Compile modified Python files (`python -m py_compile ...`).
3. If templates were added or activated, verify `python mlflow/run_experiment.py --list-templates` lists them and their configs.
4. Confirm `git status` does not include `mlflow.db` or `mlartifacts/`.
