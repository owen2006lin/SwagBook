---
name: research-code-mlflow-run
description: Plan, execute, and document local MLflow experiments in research-code/ using the Major and Minor run workflow. Use when asked to make a minor run, make a major run, run an experiment or sweep, draft a run context.md, obtain sign-off before a major run, inspect mlflow.db and mlartifacts/, or write a results.md pointing to logged database metrics and artifacts.
---

# Research Code — Running Experiments (Major & Minor Runs)

This skill governs **how to plan, execute, and document experiments** in `research-code/`. Everything below is relative to `research-code/`.

For workspace layout, invariants, and activating reusable components from `mlflow-reusable/`, also follow `research-code/mlflow-setup-skill/SKILL.md`.

## Major vs. Minor runs

Every tracked run has a folder under `runs/<YYYY-MM-DD>-<slug>/` containing two Markdown files:

- **`context.md`** — Why we are running this experiment, what we expect, and what will be executed.
- **`results.md`** — Exact outcomes referencing the `run_id`, metrics in `mlflow.db`, and artifact paths in `mlartifacts/`.

| Aspect | Minor run (`tier: minor`) | Major run (`tier: major`) |
| :--- | :--- | :--- |
| **When to use** | Quick sanity checks, small probes, fast ablations, low-cost exploratory runs. | Expensive training/fine-tuning, multi-trial sweeps, key hypothesis tests, milestone benchmarks. |
| **Sign-off before running?** | **No.** Draft `context.md`, create script/config, run through MLflow, and write `results.md` in one flow. | **YES — HARD GATE.** Draft `context.md` and **STOP**. Do not run MLflow until the user explicitly signs off. |
| **Templates** | `mlflow-run-skill/templates/context-template.md` & `results-template.md` | Same templates, with explicit success/falsification criteria and sign-off fields filled out. |

**If the user doesn't specify major vs. minor:** ask which tier they want — or if it's clearly a quick smoke/sanity test they asked to run right away, treat it as `minor`; if it looks expensive, multi-run, or a headline result, treat it as `major` and ask for sign-off first.

---

## Minor run procedure (autonomous)

When the user asks for a **minor run**:

1. **Create the run folder & draft `runs/<YYYY-MM-DD>-<slug>/context.md`**
   - Start from `mlflow-run-skill/templates/context-template.md`.
   - Set frontmatter `tier: minor`, `status: running`, `signed_off: not-required`.
   - Clearly state the motivation, hypothesis/question, planned script/template, parameters, and what metrics/artifacts will be logged.
2. **Prepare the experiment code & YAML config**
   - Either reuse/customize an active template in `mlflow/templates-used/` (copying from `mlflow-reusable/templates/` first if needed — never edit `mlflow-reusable/` in place), OR create a project-specific module in `src/<name>.py` implementing:
     ```python
     def run(params: dict[str, Any], ctx: RunContext) -> ExperimentResult: ...
     ```
   - Create/update the YAML config (in `configs/<slug>.yaml` for `src/` experiments, or `mlflow/templates-used/<template>/configs/` for template runs).
   - Always include these tags in the YAML config so `mlflow.db` links back to the run docs and research tree:
     ```yaml
     tags:
       run_tier: "minor"
       run_doc: "runs/<YYYY-MM-DD>-<slug>"
       tree_node: "<node-id-if-applicable>"
     ```
3. **Run through MLflow**
   - Execute from `research-code/` using the project venv (`.venv/Scripts/python.exe` on Windows, `.venv/bin/python` on POSIX, or `uv run python`):
     ```bash
     python mlflow/run_experiment.py --config configs/<slug>.yaml
     # or for an active template:
     python mlflow/run_experiment.py --template <name> --config <cfg>
     ```
   - Record the exact `run_id`(s) printed by MLflow (or exit error if it fails).
4. **Inspect `mlflow.db` and `mlartifacts/`, then draft `runs/<YYYY-MM-DD>-<slug>/results.md`**
   - Read the actual logged parameters, metrics (including step metrics if relevant), and artifact paths from `mlflow.db` and `mlartifacts/<run_id>/artifacts/` (using `MlflowClient`, `sqlite3`, or an active `compare_runs.py` in `mlflow/scripts-used/`).
   - Start from `mlflow-run-skill/templates/results-template.md`.
   - Fill in exact `experiment_name`, `run_id`, `git.commit`, `mlflow.db` metric values, and clickable/exact paths to every logged file under `mlartifacts/<run_id>/artifacts/`.
   - Summarize what the numbers mean relative to `context.md` and suggest next steps.
5. **Finalize `context.md` status**
   - Update `context.md` frontmatter `status: completed` (or `status: failed` if the run errored) and add the `run_id`.

---

## Major run procedure (sign-off required)

When the user asks for a **major run**:

### Phase 1 — Draft & stop for sign-off

1. **Create `runs/<YYYY-MM-DD>-<slug>/context.md`** from `mlflow-run-skill/templates/context-template.md`.
   - Set frontmatter:
     ```yaml
     tier: major
     status: awaiting-signoff
     signed_off: false
     signed_off_at: null
     ```
   - Fill out **all** sections thoroughly:
     - Motivation and link to the relevant node in `research-context/tree/` (if any)
     - Hypothesis + explicit **Success / Falsification criteria** (what outcome confirms vs. refutes the hypothesis)
     - Planned script/template, exact parameters/sweep grid, seed(s), and estimated runtime/compute cost
     - Exact metrics and artifacts to be logged
2. **STOP here and ask the user for sign-off.**
   - Do **NOT** execute `run_experiment.py`, `run_sweep.py`, or write to `mlflow.db` yet.
   - Present a concise summary of the plan and link directly to `runs/<YYYY-MM-DD>-<slug>/context.md`.
   - If the user asks for changes, update `context.md` and wait for explicit approval again.

### Phase 2 — Execute & document (only after explicit user sign-off)

3. **Record sign-off in `context.md`**:
   - Update frontmatter: `signed_off: true`, `signed_off_at: YYYY-MM-DD`, `status: running`.
4. **Prepare the script/config & run through MLflow**:
   - Set `tags.run_tier: "major"` and `tags.run_doc: "runs/<YYYY-MM-DD>-<slug>"` in the YAML config.
   - Execute via `mlflow/run_experiment.py` (or an active script in `mlflow/scripts-used/`, e.g., `run_sweep.py`).
5. **Inspect `mlflow.db` + `mlartifacts/` & draft `runs/<YYYY-MM-DD>-<slug>/results.md`**:
   - Pull exact numbers from `mlflow.db` and verify every artifact file exists under `mlartifacts/<run_id>/artifacts/`.
   - Evaluate the outcome explicitly against the pre-registered **Success / Falsification criteria** from `context.md`.
   - Note whether `research-context/tree/` or `research-context/status_reports/` should be updated (follow their skills before editing them).
6. **Finalize `context.md` status**:
   - Update frontmatter `status: completed` (or `status: failed`) and record the `run_id`(s).

---

## General experiment contract (`RunContext` & `ExperimentResult`)

Do not assume every experiment is training + loss. Any experiment script implements:

```python
from typing import Any
from experiment import ExperimentResult, RunContext

def run(params: dict[str, Any], ctx: RunContext) -> ExperimentResult:
    # Step-by-step or single-shot measurements
    ctx.log_metric("metric_name", value, step=step)
    ctx.log_metrics({"a": 1.0, "b": 2.0}, step=step)
    ctx.log_dict({"details": ...}, "outputs/details.json")
    # ctx.log_artifact(local_path, artifact_path="plots")
    # aux_cfg = ctx.load_config("extra.yaml")  # for template-folder configs

    return ExperimentResult(
        metrics={"summary_metric": 0.91},
        artifacts={"outputs/report.json": {"status": "ok"}},
    )
```

## Grounding & honesty rules

- **Never fabricate or round-away metrics, run IDs, or artifact paths.** Every number in `results.md` must come directly from `mlflow.db` or an actual artifact file in `mlartifacts/`.
- **Keep failed runs documented.** If a run crashes or gives a negative result, still write `results.md` recording the failure mode, `run_id` (if created), and what was learned.
- **Keep `mlflow.db` and `mlartifacts/` out of git.** Commit `runs/<slug>/context.md`, `runs/<slug>/results.md`, your `src/` code, and YAML configs — never the local MLflow database or artifacts.
