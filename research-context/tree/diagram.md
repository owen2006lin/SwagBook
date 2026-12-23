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

    click root href "https://github.com/owen2006lin/SwagBook/blob/master/research-context/tree/root.md" "Open root.md" _blank
    click hypothesis-a href "https://github.com/owen2006lin/SwagBook/blob/master/research-context/tree/hypothesis-a.md" "Open hypothesis-a.md" _blank
    click hypothesis-b href "https://github.com/owen2006lin/SwagBook/blob/master/research-context/tree/hypothesis-b.md" "Open hypothesis-b.md" _blank
    click experiment-a1 href "https://github.com/owen2006lin/SwagBook/blob/master/research-context/tree/experiment-a1.md" "Open experiment-a1.md" _blank
```

Clicking a node opens its file in a new tab. Links point at the `master` branch of the GitHub repo; update them if the repo or branch changes.

## Nodes

- [Research Question](root.md)
  - [Hypothesis A](hypothesis-a.md)
    - [Experiment A1](experiment-a1.md)
  - [Hypothesis B](hypothesis-b.md)
