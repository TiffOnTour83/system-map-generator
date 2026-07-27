"""Tests for the model, layout, and both generators."""

import json
import sys
from pathlib import Path

import pytest

sys.path.append(str(Path(__file__).resolve().parents[1]))

from sysmap.canvas import to_canvas  # noqa: E402
from sysmap.mermaid import to_mermaid  # noqa: E402
from sysmap.model import MapValidationError, from_dict, layered_layout  # noqa: E402

VALID = {
    "title": "Demo",
    "nodes": [
        {"id": "a", "label": "Source", "kind": "people"},
        {"id": "b", "label": "Middle", "kind": "new"},
        {"id": "c", "label": "Store", "kind": "data"},
    ],
    "edges": [
        {"from": "a", "to": "b", "label": "sends"},
        {"from": "b", "to": "c", "label": "persists", "style": "one-way"},
    ],
}


def test_valid_map_loads():
    system = from_dict(VALID)
    assert system.title == "Demo"
    assert len(system.nodes) == 3
    assert len(system.edges) == 2


@pytest.mark.parametrize(
    "mutation, fragment",
    [
        (lambda d: d.pop("title"), "title"),
        (lambda d: d["nodes"].append({"id": "a", "label": "dup"}), "duplicate"),
        (lambda d: d["edges"].append({"from": "a", "to": "ghost"}), "unknown node"),
        (lambda d: d["nodes"].append({"id": "x", "label": "x", "kind": "alien"}), "unknown kind"),
        (lambda d: d["edges"].append({"from": "a", "to": "b", "style": "wat"}), "unknown style"),
    ],
)
def test_invalid_maps_are_rejected(mutation, fragment):
    data = json.loads(json.dumps(VALID))
    mutation(data)
    with pytest.raises(MapValidationError) as excinfo:
        from_dict(data)
    assert fragment in str(excinfo.value)


def test_layout_orders_by_flow_depth():
    system = from_dict(VALID)
    positions = layered_layout(system)
    assert positions["a"][0] < positions["b"][0] < positions["c"][0]


def test_layout_survives_cycles():
    data = json.loads(json.dumps(VALID))
    data["edges"].append({"from": "c", "to": "a", "label": "feedback"})
    positions = layered_layout(from_dict(data))
    assert len(positions) == 3  # completes without infinite recursion


def test_canvas_is_valid_json_with_all_nodes():
    system = from_dict(VALID)
    canvas = json.loads(to_canvas(system))
    ids = {n["id"] for n in canvas["nodes"]}
    assert {"a", "b", "c", "title"} <= ids
    assert len(canvas["edges"]) == 2


def test_mermaid_encodes_styles_and_shapes():
    system = from_dict(VALID)
    mermaid = to_mermaid(system)
    assert mermaid.startswith("flowchart LR")
    assert 'a(["Source"])' in mermaid           # people -> stadium
    assert 'c[("Store")]' in mermaid            # data -> cylinder
    assert "-->|persists (one-way)|" not in mermaid  # style shown via arrow, not label
    assert "b -->|persists| c" in mermaid


def test_fallback_edges_render_dotted():
    data = json.loads(json.dumps(VALID))
    data["edges"].append({"from": "a", "to": "c", "label": "backup", "style": "fallback"})
    mermaid = to_mermaid(from_dict(data))
    assert "a -.->|backup| c" in mermaid


def test_example_file_generates_end_to_end(tmp_path):
    example = Path(__file__).resolve().parents[1] / "examples" / "cross-team-intake.json"
    from sysmap.__main__ import main

    code = main([str(example), "--out", str(tmp_path)])
    assert code == 0
    assert (tmp_path / "cross-team-intake.canvas").exists()
    assert (tmp_path / "cross-team-intake.mmd").exists()
