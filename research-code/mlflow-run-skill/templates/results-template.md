---
run_slug: YYYY-MM-DD-short-slug
tier: minor          # minor | major
status: completed    # completed | failed
experiment_name: ""
run_id: ""           # full MLflow run UUID from mlflow.db
git_commit: ""       # git.commit tag recorded in mlflow.db
tree_node: null
---

# Run Results: <Short Title>

## Run Reference (MLflow Database)

| Field | Value |
| :--- | :--- |
| **Context doc** | [context.md](context.md) |
| **Database** | `research-code/mlflow.db` |
| **Experiment** | `<experiment_name>` (ID: `<experiment_id>`) |
| **Run Name / ID** | `<run_name>` / `<run_id>` |
| **Status** | `FINISHED` (or `FAILED`) |
| **Git Commit** | `<git.commit>` (dirty: `<git.dirty>`) |

## Logged Parameters (`mlflow.db` → `params`)

| Parameter | Value |
| :--- | :--- |
| `...` | `...` |

## Logged Metrics (`mlflow.db` → `latest_metrics` / `metrics`)

| Metric | Value | Step | Notes |
| :--- | :--- | :--- | :--- |
| `...` | `...` | `...` | ... |

*(For sweeps or multi-run comparisons, paste the Markdown table from `compare_runs.py` here.)*

## Logged Artifacts (`mlartifacts/<run_id>/artifacts/`)

- `mlartifacts/<run_id>/artifacts/config/<config>.yaml` — Exact input config snapshot.
- `mlartifacts/<run_id>/artifacts/summary/metrics.json` — Summary metrics JSON.
- `mlartifacts/<run_id>/artifacts/<path>` — Description of artifact contents.

## Interpretation & Verdict

- **Outcome vs. Hypothesis:** Did the numbers match the hypothesis (and success/falsification criteria from `context.md`)?
- **Key Takeaways / Anomalies:** What did we learn? Any surprises or caveats?
- **Next Steps:** Follow-up run, parameter change, or updates needed in `research-context/tree/` / `research-context/status_reports/`.
