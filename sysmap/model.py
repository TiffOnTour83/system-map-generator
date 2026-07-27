"""System description model and validation.

A system map is described in plain JSON: nodes (the parts) and edges (how
data or responsibility flows between them). The generator does the drawing.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

# Node kinds carry the map's glance-level meaning:
# what's newly built vs. legacy-untouched vs. people vs. data stores.
KINDS = ("new", "legacy", "people", "data", "external")

# Edge styles: how flow behaves, not just that it exists.
EDGE_STYLES = ("flow", "one-way", "two-way", "fallback")


@dataclass
class Node:
    id: str
    label: str
    kind: str = "new"
    note: str = ""


@dataclass
class Edge:
    source: str
    target: str
    label: str = ""
    style: str = "flow"


@dataclass
class SystemMap:
    title: str
    nodes: list[Node] = field(default_factory=list)
    edges: list[Edge] = field(default_factory=list)

    def node_ids(self) -> set[str]:
        return {n.id for n in self.nodes}


class MapValidationError(ValueError):
    """Raised when a system description is structurally invalid."""


def load(path: str | Path) -> SystemMap:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return from_dict(data)


def from_dict(data: dict) -> SystemMap:
    errors: list[str] = []
    title = data.get("title") or ""
    if not title:
        errors.append("missing 'title'")

    nodes = [
        Node(
            id=str(n.get("id", "")),
            label=str(n.get("label", n.get("id", ""))),
            kind=str(n.get("kind", "new")),
            note=str(n.get("note", "")),
        )
        for n in data.get("nodes", [])
    ]
    if not nodes:
        errors.append("no nodes defined")

    seen: set[str] = set()
    for node in nodes:
        if not node.id:
            errors.append("node with empty id")
        elif node.id in seen:
            errors.append(f"duplicate node id '{node.id}'")
        seen.add(node.id)
        if node.kind not in KINDS:
            errors.append(f"node '{node.id}' has unknown kind '{node.kind}' (use {KINDS})")

    edges = [
        Edge(
            source=str(e.get("from", "")),
            target=str(e.get("to", "")),
            label=str(e.get("label", "")),
            style=str(e.get("style", "flow")),
        )
        for e in data.get("edges", [])
    ]
    ids = {n.id for n in nodes}
    for edge in edges:
        if edge.source not in ids:
            errors.append(f"edge references unknown node '{edge.source}'")
        if edge.target not in ids:
            errors.append(f"edge references unknown node '{edge.target}'")
        if edge.style not in EDGE_STYLES:
            errors.append(
                f"edge {edge.source}->{edge.target} has unknown style "
                f"'{edge.style}' (use {EDGE_STYLES})"
            )

    if errors:
        raise MapValidationError("; ".join(errors))
    return SystemMap(title=title, nodes=nodes, edges=edges)


def layered_layout(system: SystemMap) -> dict[str, tuple[int, int]]:
    """Assign each node a (column, row) based on flow depth.

    Sources (nothing points at them) sit in column 0; every other node sits
    one column right of its deepest predecessor. Simple, deterministic, and
    good enough that a human rarely needs to move anything.
    """
    incoming: dict[str, list[str]] = {n.id: [] for n in system.nodes}
    outgoing: dict[str, list[str]] = {n.id: [] for n in system.nodes}
    for e in system.edges:
        incoming[e.target].append(e.source)
        outgoing[e.source].append(e.target)

    depth: dict[str, int] = {}

    def resolve(node_id: str, trail: frozenset[str]) -> int:
        if node_id in depth:
            return depth[node_id]
        preds = [p for p in incoming[node_id] if p not in trail]  # cycle-safe
        d = 0 if not preds else 1 + max(
            resolve(p, trail | {node_id}) for p in preds
        )
        depth[node_id] = d
        return d

    for node in system.nodes:
        resolve(node.id, frozenset())

    rows: dict[int, int] = {}
    positions: dict[str, tuple[int, int]] = {}
    for node in system.nodes:
        col = depth[node.id]
        row = rows.get(col, 0)
        rows[col] = row + 1
        positions[node.id] = (col, row)
    return positions
