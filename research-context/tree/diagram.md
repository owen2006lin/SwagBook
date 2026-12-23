# Research Tree

Each node in the diagram has a matching file here, named after its id (for example, `root` is `root.md`). A folder node links to a file inside that folder with the folder's name (`folder` is `folder/folder.md`), which links to the other files there.

```mermaid
graph TD
    root["Research Question"]
    hypothesis-a["Hypothesis A"]
    hypothesis-b["Hypothesis B"]
    experiment-a1["Experiment A1"]
    direction-c["Direction C"]
    node-d["Node D"]
    node-e["Node E"]
    folder[/"folder/"/]

    root --> hypothesis-a
    root --> hypothesis-b
    hypothesis-a --> experiment-a1
    root --> direction-c
    direction-c --> node-d
    node-d --> node-e
    hypothesis-b --> node-e
    root --> folder

    click root href "https://github.com/owen2006lin/SwagBook/blob/master/research-context/tree/root.md" "Open root.md" _blank
    click hypothesis-a href "https://github.com/owen2006lin/SwagBook/blob/master/research-context/tree/hypothesis-a.md" "Open hypothesis-a.md" _blank
    click hypothesis-b href "https://github.com/owen2006lin/SwagBook/blob/master/research-context/tree/hypothesis-b.md" "Open hypothesis-b.md" _blank
    click experiment-a1 href "https://github.com/owen2006lin/SwagBook/blob/master/research-context/tree/experiment-a1.md" "Open experiment-a1.md" _blank
    click direction-c href "https://github.com/owen2006lin/SwagBook/blob/master/research-context/tree/direction-c.md" "Open direction-c.md" _blank
    click node-d href "https://github.com/owen2006lin/SwagBook/blob/master/research-context/tree/node-d.md" "Open node-d.md" _blank
    click node-e href "https://github.com/owen2006lin/SwagBook/blob/master/research-context/tree/node-e.md" "Open node-e.md" _blank
    click folder href "https://github.com/owen2006lin/SwagBook/blob/master/research-context/tree/folder/folder.md" "Open folder/folder.md" _blank
```

A node can have more than one parent (Node E is reached from both Hypothesis B and Node D); its file lists them under `parents`.

Clicking a node opens its file in a new tab. Links point at the `master` branch of the GitHub repo; update them if the repo or branch changes.

## Nodes

- [Research Question](root.md)
  - [Hypothesis A](hypothesis-a.md)
    - [Experiment A1](experiment-a1.md)
  - [Hypothesis B](hypothesis-b.md)
    - [Node E](node-e.md)
  - [Direction C](direction-c.md)
    - [Node D](node-d.md)
      - [Node E](node-e.md)
  - [folder/](folder/folder.md)
