---
name: research-code-mlflow-setup
description: Set up, organize, and extend the local MLflow workspace in research-code/. Use when asked to activate reusable templates or scripts from mlflow-reusable/, add new reusable templates or helper scripts, troubleshoot local MLflow setup/tracking, or organize files across src/, mlflow/, mlflow-reusable/, and configs/. Do not use this skill alone to execute experiments — read mlflow-run-skill/SKILL.md for running major and minor experiments.
---

# Research Code — MLflow Setup & Reusable Components

This skill covers the **structure, setup, invariants, and reusable components** of `research-code/`. Everything below is relative to `research-code/`.

For actually running experiments (major vs. minor runs, drafting `context.md` / `results.md`, and logging results), read and follow `research-code/mlflow-run-skill/SKILL.md`.

## Directory boundaries

Keep these five areas strictly separated:

- **`src/`** — **Project-specific code only** (models, datasets, probes, evaluators, custom experiment modules). Do not place MLflow runner plumbing here.
- **`mlflow/`** — **Core always-run MLflow plumbing plus active drop-in components**:
  - `tracking.py`: local SQLite (`mlflow.db`) + `mlartifacts/` setup, git metadata tagging, and `start_experiment_run`.
  - `experiment.py`: `RunContext`, `ExperimentResult`, `execute_single_run`, and template/config resolution.
  - `run_experiment.py`: main experiment CLI entrypoint.
  - `templates-used/<name>/`: active templates discovered automatically by `run_experiment.py`.
  - `scripts-used/<script>.py`: active experiment-agnostic helper scripts.
- **`mlflow-reusable/`** — **Inactive catalog of reusable templates (`templates/`) and scripts (`scripts/`)**. Nothing here is auto-discovered or run by default.
- **`configs/`** — YAML configs for custom project experiments defined in `src/`.
- **`runs/`** — Human-readable run folders (`runs/<YYYY-MM-DD>-<slug>/`) holding `context.md` and `results.md` (tracked in git).

Local MLflow storage (`mlflow.db` and `mlartifacts/`) is created at the root of `research-code/` and is gitignored.

## Critical invariants

1. **NEVER add `__init__.py` to `research-code/mlflow/`.** The folder shares a name with the installed `mlflow` Python package; adding `__init__.py` shadows `import mlflow` and breaks tracking. Core modules (`tracking`, `experiment`) are imported by putting `research-code/mlflow/` on `sys.path`, and templates are loaded by file path (`spec_from_file_location`).
2. **NEVER edit `mlflow-reusable/` in place for one-off project customizations.** Copy (or move if the user asks) the template folder into `mlflow/templates-used/` or the script into `mlflow/scripts-used/`, then customize the active copy. Only edit `mlflow-reusable/` when explicitly asked to add or improve a reusable component.
3. **NEVER commit `mlflow.db`, `mlartifacts/`, or `mlruns/`.**
4. **Keep `src/` strictly project-specific.** Do not move `tracking.py`, `experiment.py`, or `run_experiment.py` into `src/`.

## Environment setup

From `research-code/`:

- Preferred (`uv`): `uv sync` (creates `.venv` from `pyproject.toml` / `uv.lock`).
- Standard venv: `python -m venv .venv` then `pip install -r requirements.txt`.
- Run Python commands using `.venv/Scripts/python.exe` (Windows), `.venv/bin/python` (POSIX), or `uv run python`.
- Set `MLFLOW_DISABLE_AGENT_HINT=1` when invoking MLflow CLI/scripts for cleaner output.

## Using reusable components (`mlflow-reusable/`)

Inspect `mlflow-reusable/README.md` (or list `mlflow-reusable/templates/` and `mlflow-reusable/scripts/`) before writing new boilerplate:

- **Templates**: `dummy-example`, `basic-training`
- **Scripts**: `dummy_script.py`, `compare_runs.py`, `run_sweep.py`

### Activating a reusable template

1. Copy `mlflow-reusable/templates/<name>/` into `mlflow/templates-used/<name>/`.
2. No import edits are needed — templates import `from experiment import ExperimentResult, RunContext`.
3. Customize `mlflow/templates-used/<name>/experiment.py` and `mlflow/templates-used/<name>/configs/*.yaml` as needed.
4. Verify discovery with `python mlflow/run_experiment.py --list-templates`.

### Activating a reusable script

1. Copy `mlflow-reusable/scripts/<script>.py` into `mlflow/scripts-used/<script>.py`.
2. No import edits are needed — scripts compute `RESEARCH_CODE_DIR = Path(__file__).resolve().parents[2]` (identical depth in both folders).
3. Run directly, e.g. `python mlflow/scripts-used/compare_runs.py`.

## Authoring new reusable components

### New reusable template (`mlflow-reusable/templates/<kebab-name>/`)

Create:
- `experiment.py` defining `def run(params: dict[str, Any], ctx: RunContext) -> ExperimentResult` (importing `from experiment import ExperimentResult, RunContext`).
- `configs/*.yaml` with starter configs (`default.yaml` or `baseline.yaml` for `--template <name>` default resolution).
- Update `mlflow-reusable/README.md` to list the new template.

### New reusable script (`mlflow-reusable/scripts/<snake_name>.py`)

Keep scripts experiment-agnostic and include this exact path bootstrap so drag-and-drop into `mlflow/scripts-used/` works with zero edits:

```python
RESEARCH_CODE_DIR = Path(__file__).resolve().parents[2]
MLFLOW_DIR = RESEARCH_CODE_DIR / "mlflow"
for _p in (str(MLFLOW_DIR), str(RESEARCH_CODE_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from tracking import get_default_tracking_uri
```

Update `mlflow-reusable/README.md` to list the new script.

## Verification checklist

Before finishing any setup or structural change in `research-code/`:

1. Confirm `research-code/mlflow/__init__.py` does **not** exist.
2. Compile modified Python files (`python -m py_compile ...`).
3. If templates were added or activated, confirm `python mlflow/run_experiment.py --list-templates` lists them and their configs.
4. Confirm `git status` does not include `mlflow.db`, `mlartifacts/`, or `mlruns/`.
