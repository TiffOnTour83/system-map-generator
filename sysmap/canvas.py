"""Obsidian Canvas (.canvas) generator.

Canvas files are plain JSON, which makes them a perfect agent-writable
format: the map lands directly in an Obsidian vault, editable but never
hand-drawn.
"""

from __future__ import annotations

import json

from .model import SystemMap, layered_layout

# Obsidian canvas palette indices; chosen so meaning survives at a glance:
# green = built new, orange = legacy (touch nothing), cyan = people,
# purple = data stores, red = external.
_KIND_COLOR = {"new": "4", "legacy": "2", "people": "5", "data": "6", "external": "1"}
_KIND_BADGE = {
    "new": "🟢",
    "legacy": "🟠",
    "people": "👤",
    "data": "🗄️",
    "external": "🌐",
}

_NODE_W, _NODE_H = 280, 130
_GAP_X, _GAP_Y = 160, 70


def to_canvas(system: SystemMap) -> str:
    positions = layered_layout(system)
    nodes = [
        {
            "id": "title",
            "type": "text",
            "text": f"# {system.title}",
            "x": -40,
            "y": -180,
            "width": 640,
            "height": 80,
            "color": "6",
        }
    ]
    for node in system.nodes:
        col, row = positions[node.id]
        badge = _KIND_BADGE.get(node.kind, "")
        text = f"{badge} **{node.label}**"
        if node.note:
            text += f"\n{node.note}"
        nodes.append(
            {
                "id": node.id,
                "type": "text",
                "text": text,
                "x": col * (_NODE_W + _GAP_X),
                "y": row * (_NODE_H + _GAP_Y),
                "width": _NODE_W,
                "height": _NODE_H,
                "color": _KIND_COLOR.get(node.kind, "4"),
            }
        )

    edges = []
    for i, edge in enumerate(system.edges):
        label = edge.label
        if edge.style == "one-way":
            label = (label + " (one-way)").strip()
        elif edge.style == "fallback":
            label = (label + " (fallback)").strip()
        src_col = positions[edge.source][0]
        dst_col = positions[edge.target][0]
        edges.append(
            {
                "id": f"e{i}",
                "fromNode": edge.source,
                "fromSide": "right" if dst_col >= src_col else "left",
                "toNode": edge.target,
                "toSide": "left" if dst_col >= src_col else "right",
                "label": label,
            }
        )

    return json.dumps({"nodes": nodes, "edges": edges}, indent=1)
