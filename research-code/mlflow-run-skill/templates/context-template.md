---
run_slug: YYYY-MM-DD-short-slug
tier: minor          # minor | major
status: draft        # draft | awaiting-signoff | running | completed | failed
signed_off: false    # not-required (for minor) | false | true (required before running major)
signed_off_at: null  # YYYY-MM-DD (for major runs)
tree_node: null      # e.g. experiment-a1 (links to research-context/tree/<id>.md)
experiment_name: ""
run_id: null         # populated after MLflow run finishes
---

# Run Context: <Short Title>

## Motivation

Why are we running this experiment right now? What question or observation prompted it?

## Hypothesis & Criteria

- **Hypothesis / Expected outcome:** What do we expect to see?
- **Success criteria** *(required for major runs)*: What concrete metric/behavior confirms the hypothesis?
- **Falsification / pivot criteria** *(required for major runs)*: What result would refute it or make this a dead end?

## Planned Execution

- **Target / Template:** `<active-template-name>` or `src.<module>:run`
- **Config file:** `configs/<file>.yaml` (or `mlflow/templates-used/<name>/configs/<file>.yaml`)
- **Key parameters / sweep grid:**
  - `param_a`: ...
  - `seed`: ...
- **Metrics to log (to `mlflow.db`):** ...
- **Artifacts to log (to `mlartifacts/`):** ...
- **Estimated cost / runtime** *(for major runs)*: ...

## Sign-Off *(Major runs only)*

- [ ] Motivation and hypothesis reviewed
- [ ] Parameters, config, and compute scope approved
- [ ] Ready to execute through MLflow
