---
name: research-tree
description: Read, add to, or edit the research tree in research-context/tree, a Mermaid diagram (diagram.md) whose nodes are Markdown files in the same folder. Use when asked about the tree's contents or structure, or to add, rename, connect, remove, or mark nodes (dead ends, outside sources, folders).
---

# Research tree

The tree lives in `research-context/tree/`. It has two parts that must always agree:

- **`diagram.md`**: a Mermaid graph of the nodes, with a click link on each node and a plain linked list of the nodes under the graph (the "backup list").
- **Node files**: one Markdown file per node, named after the node's id.

Everything below is relative to `research-context/tree/`. `diagram.md`, `README.md`, and the `tree-skill/` folder are not nodes.

After any change, run the checker and fix what it reports:

```
python tree-skill/scripts/check_tree.py
```

## Reading the tree

- For a list of every node with its label, parents, children and status, run `python tree-skill/scripts/check_tree.py --list`.
- For the shape of the tree, read the Mermaid block in `diagram.md`.
- For what a node says, read its file: `<id>.md`, or `<id>/<id>.md` for a folder node.

## Node files

Every node file starts with a header:

```
---
id: hypothesis-a
label: Hypothesis A
parent: root
children: [experiment-a1]
---

# Hypothesis A

Body text.
```

- `id`: lowercase words joined by hyphens. It must equal the file name without `.md`.
- `label`: the text shown in the diagram.
- `parent`: one parent id, or `null` for a node with no parent.
- `parents: [a, b]`: use this instead of `parent` when a node has more than one parent.
- `children: [...]`: child ids, or `[]`.
- `status: dead-end`: optional; see dead ends below.

Every link is recorded on both sides: if A lists B in `children`, B lists A in `parent` or `parents`.

## Adding a node

Say the new node has id `new-id` and label `New Label`, under parent `parent-id`:

1. Create `new-id.md` with the header above and a short body.
2. Add `new-id` to `children` in the parent's file.
3. In the Mermaid block of `diagram.md`, add:
   - a definition with the other definitions: `    new-id["New Label"]`
   - an arrow with the other arrows: `    parent-id --> new-id`
   - a click line with the other click lines:
     `    click new-id href "https://github.com/owen2006lin/SwagBook/blob/master/research-context/tree/new-id.md" "Open new-id.md" _blank`
4. In the backup list under the graph, add `- [New Label](new-id.md)`, indented under its parent. A node with several parents appears under each of them.
5. Run the checker.

Click links must be full GitHub URLs. GitHub draws the diagram on a separate domain, so relative links like `./new-id.md` don't work there.

## Special kinds of node

- **More than one parent:** use `parents: [a, b]` in the node's file, add the node to each parent's `children`, and add one arrow per parent. Example: `experiment-e`.
- **Outside source** (a paper or other source not reached from the tree): `parent: null`. In the diagram it is a rounded node with the `external` class: `    new-source("New Source / Paper"):::external`. List it under "Outside sources" in the backup list. Example: `new-source`.
- **Dead end** (a direction that stops here): add `status: dead-end` to the file and say so in its body, for example a `# ~~Label~~ (dead end)` heading and a **Status: dead end** line. In the diagram, strike the label through and add the `deadEnd` class: `    result-a["<s>Result A</s><br/>dead end"]:::deadEnd`. In the backup list, write `- [~~Label~~](result-a.md) (dead end)`. Example: `result-a`.
- **Folder:** the node is a folder `name/` holding a file `name/name.md`, which has the node header and links to the other files in the folder. Those other files are not nodes. The diagram's definition uses the slanted shape, `    folder[/"folder/"/]`, and its click link and backup-list entry point to `folder/folder.md`. Example: `folder`.

The `deadEnd` and `external` classes are defined by `classDef` lines at the end of the Mermaid block.

## Editing

- **Change a label:** update `label` and the `#` heading in the file, the definition in the diagram, the backup list, and any text in other files that names it (search for the old label).
- **Rename an id:** rename the file (or folder and its `name.md`), then replace the old id in every node file's `parent`, `parents` and `children`, and in `diagram.md`: the definition, arrows, click line and URL, and backup list. Search the whole folder for the old id afterwards.
- **Move or reconnect a node:** change the `parent`/`parents` and `children` on both sides, and change the arrows and the backup list to match.
- **Remove a node:** delete its file, remove its id from its parents' `children` and its children's `parent`/`parents`, and remove its definition, arrows, click line and backup-list entries. Decide with the user what happens to children left with no parent.

## Checker

`tree-skill/scripts/check_tree.py` reports:

- node files missing from the diagram, and diagram nodes with no file
- ids that don't match their file names
- links recorded on only one side, and arrows that don't match the node files
- missing or wrong click links, and nodes missing from the backup list
- a `status: dead-end` without the `deadEnd` class, or the class without the status

It exits with 0 when everything agrees and 1 when it finds a problem. It doesn't check labels, outside-source styling, or the indentation of the backup list, so check those by eye.
