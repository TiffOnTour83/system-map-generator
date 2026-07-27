# sysmap — system maps you never draw by hand

Describe a system in plain JSON — its parts, and how data and responsibility flow between them — and get back finished visuals: an **Obsidian Canvas** file and a **Mermaid** diagram. The human supplies the understanding; the machine does the drawing.

Born from a rule I hold in my own systems-mapping practice: the map should be *generated*, not illustrated. If a diagram takes design effort to produce, it won't be kept current — and a stale system map is worse than none.

## Example

One JSON file in ([`examples/cross-team-intake.json`](examples/cross-team-intake.json)), two artifacts out. The Mermaid version renders right here:

```mermaid
flowchart LR
    %% Cross-Team Intake — Current State
    requesters(["Requesting Team"])
    intake_form["Intake Form"]
    tracking["Tracking Workspace"]
    legacy_sheet["Legacy Sheet (70 cols)"]
    legacy_form["Legacy Form"]
    ops(["Operations Team"])
    requesters -->|single intake point| intake_form
    intake_form -->|submit| tracking
    tracking -->|row copied| legacy_sheet
    legacy_sheet -->|status sync, 3 cols| tracking
    legacy_form -->|old habit| legacy_sheet
    legacy_form -.->|caught by trigger| tracking
    legacy_sheet -->|assignments| ops
    class requesters people
    class intake_form newSys
    class tracking newSys
    class legacy_sheet legacy
    class legacy_form legacy
    class ops people
    classDef newSys fill:#e6f4ea,stroke:#2e9e5b,color:#1a3c28;
    classDef legacy fill:#fdf0e3,stroke:#d97b29,color:#4a2d10;
    classDef people fill:#e8f0fe,stroke:#4a7fd4,color:#1d3557;
    classDef data fill:#f3e8fd,stroke:#8e5bd4,color:#3c1d57;
    classDef external fill:#fdeaea,stroke:#c0392b,color:#571d1d;
```

The same JSON also produces `cross-team-intake.canvas` — drop it into an Obsidian vault and the map opens as an editable Canvas with the layout already done.

This example encodes a real integration pattern: a neutral tracking layer built *beside* a legacy system rather than through it — one-way sync so the new layer can never corrupt the old one, and a fallback trigger that catches requests still arriving through the legacy form instead of policing them away.

## Describe a system

```json
{
  "title": "My System",
  "nodes": [
    { "id": "team", "label": "Requesting Team", "kind": "people" },
    { "id": "api",  "label": "Intake API",      "kind": "new", "note": "optional detail line" },
    { "id": "db",   "label": "Records Store",   "kind": "data" }
  ],
  "edges": [
    { "from": "team", "to": "api", "label": "submits" },
    { "from": "api",  "to": "db",  "label": "persists", "style": "one-way" }
  ]
}
```

**Node kinds** carry meaning at a glance — `new` (built, green), `legacy` (untouched, orange), `people` (blue), `data` (purple), `external` (red).
**Edge styles** describe how flow behaves: `flow`, `one-way`, `two-way`, `fallback` (rendered dotted).

Descriptions are validated before anything renders: duplicate ids, dangling edges, unknown kinds and styles are all rejected with a message that says exactly what's wrong.

## Run it

```bash
python -m sysmap examples/cross-team-intake.json --out maps/
```

No dependencies — standard library only. Python 3.10+.

## Layout

Nodes are placed by flow depth: sources in the first column, everything else one column right of its deepest predecessor (cycle-safe). Deterministic and boring on purpose — the goal is a map a human rarely needs to adjust, in formats (Canvas, Mermaid) a human *can* adjust when they want to.

## Tests

```bash
pip install pytest && pytest -v
```

Twelve tests cover model validation (every rejection path), layout ordering and cycle safety, Canvas JSON integrity, Mermaid shape/style encoding, and the CLI end-to-end. CI runs on every push.

## Roadmap

- Icon-image nodes for Canvas (logo inventory support)
- Current-state → future-state pairing: generate both maps from one file with `add` / `remove` / `rewire` annotations
- Excalidraw output for polished, client-facing exports
