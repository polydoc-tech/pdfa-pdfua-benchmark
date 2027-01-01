"""Runs inside the WeasyPrint image. Reads the tags of every PDF under /run/pdf and
prints them as JSON: headings, alternative texts, and counts of the other elements."""

import json
import re
import subprocess
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pikepdf


def headings(path):
    """[level, text] of every heading tag. Poppler prints the tags as an indented tree."""
    tree = subprocess.run(
        ["pdfinfo", "-struct-text", "-enc", "UTF-8", str(path)], check=True, text=True, capture_output=True
    ).stdout
    found = []
    # A heading tag can hold another one, and the outer one owns the text of both.
    parents = []
    for line in tree.splitlines():
        indent = len(line) - len(line.lstrip())
        parents = [(depth, item) for depth, item in parents if indent > depth]
        if match := re.match(r" *(H[1-6])\b", line):
            found.append([match[1], ""])
            parents.append((indent, found[-1]))
        elif line.lstrip().startswith('"'):
            for _, item in parents:
                item[1] += line.strip()[1:-1]
    return found


def tags(path):
    with pikepdf.open(path) as pdf:
        root = pdf.Root.get("/StructTreeRoot")
        found = {"headings": headings(path), "alts": []}
        counts = Counter()
        if root is None:
            return {**found, **counts}
        roles = {str(k): str(v) for k, v in (root.get("/RoleMap") or {}).items()}
        stack = [root.get("/K")]
        seen = set()
        while stack:
            node = stack.pop()
            if isinstance(node, pikepdf.Array):
                stack.extend(reversed(list(node)))
                continue
            if not isinstance(node, pikepdf.Dictionary) or (node.is_indirect and node.objgen in seen):
                continue
            if node.is_indirect:
                seen.add(node.objgen)
            kind = str(node.get("/S", ""))
            for _ in range(5):
                kind = roles.get(kind, kind)
            kind = kind.lstrip("/")
            if kind == "Figure" and str(node.get("/Alt", "")).strip():
                found["alts"].append(str(node["/Alt"]))
            elif kind in ("TH", "LI", "Link", "Table"):
                counts[kind] += 1
            if "/K" in node:
                stack.append(node["/K"])
        return {**found, **counts}


if __name__ == "__main__":
    folder = Path("/run/pdf")
    pdfs = sorted(folder.rglob("*.pdf"))
    with ProcessPoolExecutor(8) as pool:
        found = dict(zip((pdf.relative_to(folder).as_posix() for pdf in pdfs), pool.map(tags, pdfs)))
    print(json.dumps(found))
