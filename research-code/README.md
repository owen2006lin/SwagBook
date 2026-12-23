# Research Code (Local MLflow Workflow)

A lightweight, experiment-agnostic local MLflow workflow built for any kind of research experiment — model training, fine-tuning with intermediate probes, evaluations, ablations, or data analysis.

## How the workflow works

```mermaid
flowchart LR
    subgraph Reusable["mlflow-reusable/ (Catalog)"]
        RT["templates/<br/>basic-training, dummy-example"]
        RS["scripts/<br/>compare_runs, run_sweep, dummy_script"]
    end

    subgraph Active["mlflow/ (Active Runner)"]
        TU["templates-used/"]
        SU["scripts-used/"]
        RUN["run_experiment.py"]
    end

    SRC["src/<br/>(Project-specific code)"]
    CFG["configs/<br/>(Project YAML configs)"]
    DB[("mlflow.db<br/>(Params, metrics, tags)")]
    ART["mlartifacts/<br/>(Configs, JSONs, models)"]
    UI["MLflow UI<br/>(localhost:5000)"]

    RT -. "drag & drop" .-> TU
    RS -. "drag & drop" .-> SU
    TU --> RUN
    SRC --> RUN
    CFG --> RUN
    RUN --> DB
    RUN --> ART
    DB --> UI
    ART --> UI
    DB --> SU
```

The workspace is split into four clean areas:

| Folder | Role | Always needed? |
| :--- | :--- | :--- |
| **`src/`** | Your project-specific code only (models, datasets, probes, evaluators). | Yes |
| **`mlflow/`** | Core MLflow runner (`tracking.py`, `experiment.py`, `run_experiment.py`) plus two active drop-in folders: `templates-used/` and `scripts-used/`. | Yes |
| **`configs/`** | YAML configs for custom project experiments written in `src/`. | Yes |
| **`mlflow-reusable/`** | Library of preexisting templates and helper scripts. Ignored until you copy or drag something into `mlflow/`. See [mlflow-reusable/README.md](mlflow-reusable/README.md). | Optional |

### Where runs are stored

All tracking is **local** and gitignored:

- **`mlflow.db`** (SQLite) — Stores experiments, runs, parameters, step-by-step metrics, and tags (`git.commit`, `git.branch`, `git.dirty`, `experiment.template`, and any custom tags like `tree_node`).
- **`mlartifacts/`** — Stores output files per run (an exact snapshot of the YAML config, `summary/metrics.json`, and any artifacts your experiment logs).

> **Important:** Do not add an `__init__.py` file inside `research-code/mlflow/`. Keeping it without `__init__.py` prevents it from shadowing the installed `mlflow` Python package.

---

## Setup

From `research-code/`:

```bash
# Option A: uv (recommended)
uv sync

# Option B: standard venv + pip
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

*(If using `uv`, prefix the `python` commands below with `uv run`, or activate `.venv` first.)*

---

## Basic usage

### 1. Run an active template

`mlflow/run_experiment.py` automatically discovers templates in `mlflow/templates-used/` and looks inside each template's folder for both `experiment.py` and its `configs/*.yaml`:

```bash
# List active templates and their configs
python mlflow/run_experiment.py --list-templates

# Run the included dummy-example template using its default config
python mlflow/run_experiment.py --template dummy-example

# Override config, seed, or run name from the CLI
python mlflow/run_experiment.py --template dummy-example --config default --seed 7 --run-name demo-seed7
```

### 2. Run an active helper script

Scripts in `mlflow/scripts-used/` operate on your local `mlflow.db` across any experiment type:

```bash
python mlflow/scripts-used/dummy_script.py
```

### 3. Activate a reusable template or script (drag & drop)

Browse [mlflow-reusable/README.md](mlflow-reusable/README.md), then copy or drag what you want into `mlflow/` — **no import edits required**:

- **Template**: Copy `mlflow-reusable/templates/basic-training/` into `mlflow/templates-used/basic-training/`, then run:
  ```bash
  python mlflow/run_experiment.py --template basic-training
  ```
- **Script**: Copy `mlflow-reusable/scripts/compare_runs.py` into `mlflow/scripts-used/compare_runs.py`, then run:
  ```bash
  python mlflow/scripts-used/compare_runs.py --experiment example-baseline --metric best_val_loss
  ```

When you no longer need the starter `dummy-example/` or `dummy_script.py` in `mlflow/`, simply delete them.

### 4. Write your own project experiment in `src/`

Every experiment implements one small function — no training loop or loss assumptions:

```python
# src/my_probe.py
from typing import Any
from experiment import ExperimentResult, RunContext

def run(params: dict[str, Any], ctx: RunContext) -> ExperimentResult:
    # Log arbitrary values at any step (fine-tune checkpoints, layers, eval batches, etc.)
    ctx.log_metrics({"probe_acc": 0.86, "kl_div": 0.04}, step=100)
    ctx.log_dict({"details": "..."}, "outputs/probe.json")

    return ExperimentResult(
        metrics={"final_probe_acc": 0.86},
        artifacts={"outputs/summary.json": {"status": "ok"}},
    )
```

Create a config in `configs/my_probe.yaml`:

```yaml
experiment_name: "layer-probes"
template: "src.my_probe:run"
run_name: "probe-layer-12"
seed: 42

tags:
  tree_node: "experiment-a1"   # links back to research-context/tree/experiment-a1.md

params:
  layer: 12
  batch_size: 32
```

Run it with the same main loop:

```bash
python mlflow/run_experiment.py --config configs/my_probe.yaml
```

### 5. View runs in the MLflow UI

From `research-code/`:

```bash
mlflow ui --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlartifacts
```

Open `http://127.0.0.1:5000` in your browser to compare curves, parameters, tags, and artifacts.

---

## Working with agents

Gemini automatically discovers the instructions for this workflow via [GEMINI.md](../GEMINI.md). With other agents, point them to `research-code/mlflow-skill/SKILL.md` first.

Example prompts:

- *"Activate the `basic-training` template and `compare_runs.py` script from `mlflow-reusable/`."*
- *"Create a fine-tune probing experiment in `src/` that logs cosine similarity every 50 steps and links to tree node `experiment-e`."*
- *"Run a sweep over `learning_rate` and `regularization`, then print a comparison table for this week's status report."*
