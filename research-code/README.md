# Research Code (Local MLflow Template)

A lightweight, experiment-agnostic template for running and tracking local experiments with **MLflow** — whether you are training a model, measuring probes during fine-tuning, running evaluations/ablations, or analyzing data.

## Layout

- **`src/`** holds code that always runs. Core MLflow plumbing lives in `src/mlflow/` to keep it cleanly separated from your project-specific modules in `src/`.
- **`mlflow/`** holds optional, reusable MLflow assets: self-contained experiment templates (`mlflow/templates/`) and optional experiment-agnostic helper scripts (`mlflow/scripts/`).

```text
research-code/
├── src/                         # Core code (always needed)
│   ├── __init__.py
│   └── mlflow/                  # Core MLflow plumbing (separated from project code)
│       ├── tracking.py          # Local SQLite + artifact store setup & run wrapper
│       ├── experiment.py        # RunContext, ExperimentResult, template loader & runner
│       └── run_experiment.py    # Main experiment runner CLI
├── mlflow/                      # Optional templates & experiment-agnostic scripts
│   ├── scripts/                 # Optional, experiment-agnostic helper scripts
│   │   ├── compare_runs.py      # Print a Markdown comparison table of local runs
│   │   └── run_sweep.py         # Run a nested-run parameter grid sweep
│   └── templates/               # Self-contained experiment templates (code + configs)
│       └── basic-training/
│           ├── experiment.py    # Defines `run(params, ctx) -> ExperimentResult`
│           └── configs/
│               ├── baseline.yaml
│               └── sweep.yaml
├── configs/                     # Project-level configs (for custom experiments outside templates/)
├── pyproject.toml
├── requirements.txt
└── .gitignore                   # Ignores mlflow.db and mlartifacts/
```

> **Note:** Neither `research-code/mlflow/` nor `research-code/src/mlflow/` has an `__init__.py` file — keeping `__init__.py` out of both directories ensures they never shadow the installed `mlflow` Python package.

## How Templates Work

Every template is a self-contained folder under `mlflow/templates/<template-name>/`:

- `experiment.py` defines `run(params: dict[str, Any], ctx: RunContext) -> ExperimentResult`.
- `configs/` holds YAML configs specific to that template.

Whenever the main loop (`src/mlflow/run_experiment.py`) runs with `--template <name>`, it looks inside `mlflow/templates/<name>/` for both the experiment implementation and its configs. Inside an experiment, `ctx.load_config("extra.yaml")` also resolves auxiliary configs from that same template folder.

For project-specific experiments outside `mlflow/templates/`, put your module in `src/` and point `template` in your YAML config to `"src.my_module:run"`.

## How Local Tracking Is Configured

[src/mlflow/tracking.py](src/mlflow/tracking.py) anchors MLflow storage inside `research-code/` regardless of your working directory:

- **Backend store (metadata)**: `research-code/mlflow.db` (SQLite — supports fast search and the local Model Registry)
- **Artifact store (files)**: `research-code/mlartifacts/` (configs, checkpoints, probe outputs, plots, models)

Both are gitignored. Every run automatically records `git.commit`, `git.branch`, `git.dirty`, `experiment.template`, flattened parameters, and a copy of its YAML config.

## Quickstart

From `research-code/`:

```bash
# Option A: uv
uv sync

# Option B: venv + pip
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # or: source .venv/bin/activate
pip install -r requirements.txt
```

### 1. List available templates & run the main loop

```bash
# List templates and their configs
python src/mlflow/run_experiment.py --list-templates

# Run using the default config in mlflow/templates/basic-training/configs/
python src/mlflow/run_experiment.py --template basic-training

# Or pick a specific config inside that template folder
python src/mlflow/run_experiment.py --template basic-training --config baseline --seed 7
```

### 2. Optional helper scripts (`mlflow/scripts/`)

```bash
# Run a nested parameter grid sweep
python mlflow/scripts/run_sweep.py --template basic-training --config sweep

# List local experiments
python mlflow/scripts/compare_runs.py

# Compare runs in an experiment
python mlflow/scripts/compare_runs.py --experiment example-baseline --metric best_val_loss
```

### 3. Inspect runs in the MLflow UI

From `research-code/`:

```bash
mlflow ui --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlartifacts
```

Then open `http://127.0.0.1:5000` in your browser.
