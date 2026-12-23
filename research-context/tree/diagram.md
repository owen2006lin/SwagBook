# Research Tree

Each node in the diagram has a matching file in this folder, named after its id (for example, `root` is `root.md`).

```mermaid
graph TD
    root["Research Question"]
    hypothesis-a["Hypothesis A"]
    hypothesis-b["Hypothesis B"]
    experiment-a1["Experiment A1"]

    root --> hypothesis-a
    root --> hypothesis-b
    hypothesis-a --> experiment-a1
```
