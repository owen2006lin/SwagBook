"""Check that the research tree's diagram and node files agree, or list the nodes.

Usage:
    python check_tree.py [TREE_DIR]          # check; exits 1 if problems are found
    python check_tree.py --list [TREE_DIR]   # print every node and its links

TREE_DIR defaults to the tree folder this script lives in (two levels up).
"""

import re
import sys
from pathlib import Path

NOT_NODES = {"diagram.md", "README.md"}
SKILL_DIR = "tree-skill"


def parse_frontmatter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\r?\n(.*?)\r?\n---", text, re.S)
    if not m:
        return None
    data = {}
    for line in m.group(1).splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        value = value.strip()
        if value.startswith("[") and value.endswith("]"):
            value = [v.strip() for v in value[1:-1].split(",") if v.strip()]
        elif value in ("null", "~", ""):
            value = None
        data[key.strip()] = value
    return data


def load_nodes(tree):
    """Return {id: {"path": relative path, "meta": frontmatter}}."""
    nodes, problems = {}, []
    candidates = [p for p in tree.glob("*.md") if p.name not in NOT_NODES]
    for d in tree.iterdir():
        if d.is_dir() and d.name != SKILL_DIR and not d.name.startswith("."):
            f = d / f"{d.name}.md"
            if f.exists():
                candidates.append(f)
            else:
                problems.append(f"folder {d.name}/ has no {d.name}/{d.name}.md file")
    for path in candidates:
        rel = path.relative_to(tree).as_posix()
        meta = parse_frontmatter(path)
        if meta is None:
            problems.append(f"{rel}: no frontmatter header")
            continue
        expected_id = path.stem
        if meta.get("id") != expected_id:
            problems.append(f"{rel}: id is {meta.get('id')!r}, expected {expected_id!r}")
        nodes[expected_id] = {"path": rel, "meta": meta}
    return nodes, problems


def parents_of(meta):
    if "parents" in meta:
        return meta["parents"] or []
    p = meta.get("parent")
    if isinstance(p, list):
        return p
    return [p] if p else []


def parse_diagram(tree):
    text = (tree / "diagram.md").read_text(encoding="utf-8")
    m = re.search(r"```mermaid\s*\n(.*?)```", text, re.S)
    block = m.group(1) if m else ""
    defs, edges, clicks = {}, set(), {}
    for line in block.splitlines():
        s = line.strip()
        if not s or s.startswith(("graph", "flowchart", "classDef", "%%")):
            continue
        c = re.match(r"click\s+([\w-]+)\s+href\s+\"([^\"]+)\"", s)
        if c:
            clicks[c.group(1)] = c.group(2)
            continue
        e = re.match(r"([\w-]+)\s*-->\s*([\w-]+)$", s)
        if e:
            edges.add((e.group(1), e.group(2)))
            continue
        d = re.match(r"([\w-]+)\s*[\[\(\{>].*?(?::::([\w-]+))?$", s)
        if d:
            defs[d.group(1)] = d.group(2)
    return text, defs, edges, clicks


def check(tree):
    nodes, problems = load_nodes(tree)
    text, defs, edges, clicks = parse_diagram(tree)

    for nid in nodes.keys() - defs.keys():
        problems.append(f"{nodes[nid]['path']}: node {nid!r} is not in the diagram")
    for nid in defs.keys() - nodes.keys():
        problems.append(f"diagram: node {nid!r} has no node file")

    file_edges = set()
    for nid, n in nodes.items():
        for p in parents_of(n["meta"]):
            file_edges.add((p, nid))
            if p in nodes and nid not in (nodes[p]["meta"].get("children") or []):
                problems.append(f"{nodes[p]['path']}: children is missing {nid!r} (it lists {p!r} as a parent)")
        for c in n["meta"].get("children") or []:
            file_edges.add((nid, c))
            if c in nodes and nid not in parents_of(nodes[c]["meta"]):
                problems.append(f"{nodes[c]['path']}: parent(s) is missing {nid!r} (it lists {c!r} as a child)")
    for a, b in sorted(file_edges - edges):
        problems.append(f"diagram: missing arrow {a} --> {b} (it is in the node files)")
    for a, b in sorted(edges - file_edges):
        problems.append(f"diagram: arrow {a} --> {b} is not in the node files")

    for nid, n in nodes.items():
        url = clicks.get(nid)
        if url is None:
            problems.append(f"diagram: node {nid!r} has no click link")
        elif not url.endswith("/research-context/tree/" + n["path"]):
            problems.append(f"diagram: click link for {nid!r} should end with research-context/tree/{n['path']}, got {url}")
        if f"]({n['path']})" not in text:
            problems.append(f"diagram: backup list has no link to {n['path']}")
        dead = n["meta"].get("status") == "dead-end"
        if dead != (defs.get(nid) == "deadEnd") and nid in defs:
            problems.append(f"{n['path']}: status: dead-end and the :::deadEnd class must go together")
    return nodes, problems


def main(argv):
    list_mode = "--list" in argv
    args = [a for a in argv if a != "--list"]
    tree = Path(args[0]) if args else Path(__file__).resolve().parents[2]
    nodes, problems = check(tree)
    if list_mode:
        for nid in sorted(nodes):
            m = nodes[nid]["meta"]
            status = f" [{m['status']}]" if m.get("status") else ""
            print(f"{nid}{status}: {m.get('label')} ({nodes[nid]['path']})")
            print(f"    parents:  {', '.join(parents_of(m)) or '-'}")
            print(f"    children: {', '.join(m.get('children') or []) or '-'}")
    if problems:
        print(f"{len(problems)} problem(s):")
        for p in problems:
            print(f"  - {p}")
        return 1
    if not list_mode:
        print(f"OK: {len(nodes)} nodes, diagram and node files agree.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
