"""CLI: python -m sysmap <system.json> [--out DIR]

Generates <name>.canvas (Obsidian) and <name>.mmd (Mermaid) from one JSON
description. The human describes the system; the machine draws it.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .canvas import to_canvas
from .mermaid import to_mermaid
from .model import MapValidationError, load


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="sysmap", description=__doc__)
    parser.add_argument("source", help="system description JSON file")
    parser.add_argument("--out", default=".", help="output directory (default: current)")
    args = parser.parse_args(argv)

    try:
        system = load(args.source)
    except FileNotFoundError:
        print(f"error: file not found: {args.source}", file=sys.stderr)
        return 2
    except MapValidationError as exc:
        print(f"error: invalid system description: {exc}", file=sys.stderr)
        return 2

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = Path(args.source).stem

    canvas_path = out_dir / f"{stem}.canvas"
    canvas_path.write_text(to_canvas(system), encoding="utf-8")
    mermaid_path = out_dir / f"{stem}.mmd"
    mermaid_path.write_text(to_mermaid(system), encoding="utf-8")

    print(f"{system.title}: {len(system.nodes)} nodes, {len(system.edges)} edges")
    print(f"  -> {canvas_path}")
    print(f"  -> {mermaid_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
