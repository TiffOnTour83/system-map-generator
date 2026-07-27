"""Mermaid flowchart generator.

Mermaid renders natively on GitHub and in Obsidian, which means a generated
map is immediately visible anywhere the JSON travels — no image files.
"""

from __future__ import annotations

from .model import SystemMap

_KIND_CLASS = {
    "new": "newSys",
    "legacy": "legacy",
    "people": "people",
    "data": "data",
    "external": "external",
}

_CLASS_DEFS = """
classDef newSys fill:#e6f4ea,stroke:#2e9e5b,color:#1a3c28;
classDef legacy fill:#fdf0e3,stroke:#d97b29,color:#4a2d10;
classDef people fill:#e8f0fe,stroke:#4a7fd4,color:#1d3557;
classDef data fill:#f3e8fd,stroke:#8e5bd4,color:#3c1d57;
classDef external fill:#fdeaea,stroke:#c0392b,color:#571d1d;
""".strip()


def _node_shape(kind: str, node_id: str, label: str) -> str:
    if kind == "people":
        return f'{node_id}(["{label}"])'      # stadium
    if kind == "data":
        return f'{node_id}[("{label}")]'      # cylinder
    return f'{node_id}["{label}"]'            # rectangle


def to_mermaid(system: SystemMap) -> str:
    lines = ["flowchart LR", f"    %% {system.title}"]
    for node in system.nodes:
        lines.append(f"    {_node_shape(node.kind, node.id, node.label)}")
    for edge in system.edges:
        label = f"|{edge.label}|" if edge.label else ""
        if edge.style == "fallback":
            arrow = "-.->"
        elif edge.style == "two-way":
            arrow = "<-->"
        else:
            arrow = "-->"
        lines.append(f"    {edge.source} {arrow}{label} {edge.target}")
    for node in system.nodes:
        lines.append(f"    class {node.id} {_KIND_CLASS.get(node.kind, 'newSys')}")
    lines.append("    " + _CLASS_DEFS.replace("\n", "\n    "))
    return "\n".join(lines)
