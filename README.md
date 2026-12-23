# Research Template

## The research tree

The research tree is a map of where your research has been and where it is going: the question you started from, the directions you tried, what they led to, and which ones you dropped. You don't edit it by hand. You tell an agent what happened, and it updates the tree for you.

### What it looks like

```mermaid
graph TD
    q["Research Question"]
    h1["Hypothesis 1"]
    h2["Hypothesis 2"]
    r1["<s>Result 1</s><br/>dead end"]:::deadEnd
    e2["Experiment 2"]
    p("Outside paper"):::external
    next["Next direction"]

    q --> h1
    q --> h2
    h1 --> r1
    h2 --> e2
    e2 --> next
    p --> next

    classDef deadEnd fill:#fdecea,stroke:#d32f2f,stroke-width:2px,color:#d32f2f,text-decoration:line-through
    classDef external stroke-dasharray:5 5
```

- **A box** is a step: a question, hypothesis, experiment, result or direction.
- **Red and crossed out** means a dead end: that direction stops there.
- **A dashed, rounded box** is an outside source, such as a paper, that influenced a decision without being part of the tree.
- **Two arrows into one box** means it came from both. Branches can rejoin.

This is only an example. The real tree is in [research-context/tree/diagram.md](research-context/tree/diagram.md). Open it on GitHub and click any box to read the notes behind it.

### Working with it

Just tell an agent what you want, in plain words. For example:

- "What does the research tree look like right now?"
- "Add an experiment under Hypothesis B called Experiment B1, testing whether X holds when Y."
- "Experiment B1 failed. Mark it as a dead end and note why."
- "I read [paper]. Add it as an outside source, and add a new direction that follows from it and from Experiment E."
- "Rename Node D to Pilot Study."
- "Summarize every dead end and why we dropped it."

The agent keeps the diagram and the notes behind each box in step. It runs a check afterwards to confirm nothing is out of sync.

### Which agents know how

Gemini is pointed to the tree's instructions in [GEMINI.md](GEMINI.md). With other agents, start by saying: "Read `research-context/tree/tree-skill/SKILL.md` first."
