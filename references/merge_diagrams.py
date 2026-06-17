#!/usr/bin/env python3
"""Merge all .excalidraw files in a directory into one grid-layout scene.

Usage:
    python merge_diagrams.py [directory] [--output name.excalidraw] [--cols N]

Defaults:
    directory: ./diagrams
    output:    <directory>/combined.excalidraw
    cols:      ceil(sqrt(N))

Each source file's elements are:
  - prefixed (id / containerId / boundElements / bindings / groupIds) to avoid collisions
  - re-seeded (seed / versionNonce offset per file)
  - centered inside a uniform grid cell
  - labeled with the source file name above the cell
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path


CELL_PADDING = 200
LABEL_HEIGHT = 60
LABEL_GAP = 20


def load(path: Path) -> dict:
    with path.open() as f:
        return json.load(f)


def bbox(elements: list) -> tuple[float, float, float, float]:
    if not elements:
        return (0.0, 0.0, 0.0, 0.0)
    xs, ys = [], []
    for e in elements:
        x = e.get("x", 0)
        y = e.get("y", 0)
        w = e.get("width", 0)
        h = e.get("height", 0)
        xs.extend([x, x + w])
        ys.extend([y, y + h])
    return (min(xs), min(ys), max(xs), max(ys))


def namespace(elements: list, prefix: str) -> list:
    """Rewrite ids / containerIds / boundElements / bindings / groupIds with a prefix."""
    id_map = {e["id"]: f"{prefix}__{e['id']}" for e in elements if "id" in e}
    group_map: dict[str, str] = {}

    for e in elements:
        if "id" in e and e["id"] in id_map:
            e["id"] = id_map[e["id"]]

        if e.get("containerId") in id_map:
            e["containerId"] = id_map[e["containerId"]]

        if isinstance(e.get("boundElements"), list):
            for ref in e["boundElements"]:
                if isinstance(ref, dict) and ref.get("id") in id_map:
                    ref["id"] = id_map[ref["id"]]

        for key in ("startBinding", "endBinding"):
            b = e.get(key)
            if isinstance(b, dict) and b.get("elementId") in id_map:
                b["elementId"] = id_map[b["elementId"]]

        if isinstance(e.get("groupIds"), list):
            new_groups = []
            for g in e["groupIds"]:
                if g not in group_map:
                    group_map[g] = f"{prefix}__{g}"
                new_groups.append(group_map[g])
            e["groupIds"] = new_groups

    return elements


def offset(elements: list, dx: float, dy: float) -> list:
    for e in elements:
        if "x" in e:
            e["x"] += dx
        if "y" in e:
            e["y"] += dy
    return elements


def reseed(elements: list, delta: int) -> list:
    for e in elements:
        if "seed" in e:
            e["seed"] += delta
        if "versionNonce" in e:
            e["versionNonce"] += delta
    return elements


def make_label(text: str, x: float, y: float, width: float, seed: int) -> dict:
    return {
        "type": "text",
        "id": f"label__{seed}",
        "x": x,
        "y": y,
        "width": width,
        "height": LABEL_HEIGHT,
        "text": text,
        "originalText": text,
        "fontSize": 32,
        "fontFamily": 3,
        "textAlign": "center",
        "verticalAlign": "top",
        "strokeColor": "#1e40af",
        "backgroundColor": "transparent",
        "fillStyle": "solid",
        "strokeWidth": 1,
        "strokeStyle": "solid",
        "roughness": 0,
        "opacity": 100,
        "angle": 0,
        "seed": seed,
        "version": 1,
        "versionNonce": seed + 1,
        "isDeleted": False,
        "groupIds": [],
        "boundElements": None,
        "link": None,
        "locked": False,
        "containerId": None,
        "lineHeight": 1.25,
    }


def merge(directory: Path, output: Path, cols: int | None) -> None:
    files = sorted(
        p for p in directory.glob("*.excalidraw") if p.resolve() != output.resolve()
    )
    if not files:
        raise SystemExit(f"No .excalidraw files found in {directory}")

    n = len(files)
    if cols is None:
        cols = math.ceil(math.sqrt(n))
    rows = math.ceil(n / cols)

    diagrams = []
    max_w = max_h = 0.0
    merged_files: dict = {}

    for path in files:
        data = load(path)
        elements = data.get("elements", [])
        x0, y0, x1, y1 = bbox(elements)
        w, h = x1 - x0, y1 - y0
        diagrams.append({"name": path.stem, "data": data, "bbox": (x0, y0), "w": w, "h": h})
        max_w = max(max_w, w)
        max_h = max(max_h, h)
        for k, v in (data.get("files") or {}).items():
            merged_files[k] = v

    cell_w = max_w + CELL_PADDING
    cell_h = max_h + CELL_PADDING + LABEL_HEIGHT + LABEL_GAP

    merged: list = []
    for i, d in enumerate(diagrams):
        row, col = divmod(i, cols)
        cell_x = col * cell_w
        cell_y = row * cell_h

        merged.append(
            make_label(d["name"], cell_x, cell_y, cell_w, seed=900000 + i * 100)
        )

        elements = d["data"].get("elements", [])
        x0, y0 = d["bbox"]
        dx = cell_x + (cell_w - d["w"]) / 2 - x0
        dy = cell_y + LABEL_HEIGHT + LABEL_GAP + (max_h - d["h"]) / 2 - y0

        elements = namespace(elements, d["name"].replace("-", "_"))
        elements = reseed(elements, delta=10_000_000 * (i + 1))
        elements = offset(elements, dx, dy)
        merged.extend(elements)

    out = {
        "type": "excalidraw",
        "version": 2,
        "source": "https://excalidraw.com",
        "elements": merged,
        "appState": {"viewBackgroundColor": "#ffffff", "gridSize": 20},
        "files": merged_files,
    }

    with output.open("w") as f:
        json.dump(out, f, indent=2)

    print(f"Merged {n} diagrams into {output}")
    print(f"Grid: {cols} cols x {rows} rows")
    print(f"Cell size: {cell_w:.0f} x {cell_h:.0f}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "directory",
        nargs="?",
        default="diagrams",
        type=Path,
        help="Directory containing .excalidraw files",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Output filename (default: combined.excalidraw inside directory)",
    )
    parser.add_argument(
        "--cols", type=int, default=None, help="Grid columns (default: ceil(sqrt(N)))"
    )
    args = parser.parse_args()

    directory = args.directory.resolve()
    output = (
        Path(args.output).resolve()
        if args.output
        else directory / "combined.excalidraw"
    )
    merge(directory, output, args.cols)


if __name__ == "__main__":
    main()
