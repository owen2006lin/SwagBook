# Research Template

A lightweight template for organizing research context alongside your code, built to be read and maintained with AI agents.

## Research tree

A Mermaid diagram and linked set of node notes in [research-context/tree/](research-context/tree/) that map where your research has been and where it is going — questions, hypotheses, experiments, dead ends, and outside sources.

- See [research-context/tree/README.md](research-context/tree/README.md) for how it works and example prompts.
- Open [research-context/tree/diagram.md](research-context/tree/diagram.md) on GitHub to browse the graph and click into any node.

## Status reports

End-of-week status probes in [research-context/status_reports/](research-context/status_reports/) that recap **Results**, **Discovery**, **Novelty Check**, and **Story**, with templates for full weekly recaps, quick pulses, and milestone reviews.

- See [research-context/status_reports/README.md](research-context/status_reports/README.md) for templates and usage.

## Research code (local MLflow experiments)

An experiment-agnostic local MLflow workflow in [research-code/](research-code/) that keeps your project code (`src/`), active MLflow runners (`mlflow/`), run writeups (`runs/`), and reusable boilerplate library (`mlflow-reusable/`) cleanly separated, with a **Major vs. Minor run** system for agent-assisted execution.

- See [research-code/README.md](research-code/README.md) for the workflow overview, major/minor runs, setup, and basic usage.
- See [research-code/mlflow-reusable/README.md](research-code/mlflow-reusable/README.md) for the catalog of drag-and-drop templates and helper scripts.

## Working with agents

Gemini automatically discovers the skills for all sections via [GEMINI.md](GEMINI.md). With other agents, point them to the relevant skill first:

- Tree: `research-context/tree/tree-skill/SKILL.md`
- Status reports: `research-context/status_reports/status-reports-skill/SKILL.md`
- MLflow setup & reusable components: `research-code/mlflow-setup-skill/SKILL.md`
- Running experiments (major & minor runs): `research-code/mlflow-run-skill/SKILL.md`
