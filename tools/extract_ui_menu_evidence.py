#!/usr/bin/env python3
"""Extract source-backed menu, settings, HUD and navigation evidence without inventing UI."""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

UI_TERMS = re.compile(
    r"(main.?menu|menu|settings|options|hud|overlay|lobby|screen|panel|"
    r"popup|navigation|view.?model|button|dialog|customis|customiz|"
    r"store|shop|currency|reward|progress|season|episode|matchmaking)",
    re.I,
)
CLASS_RE = re.compile(
    r"\b(?:public|internal|private|protected)?\s*(?:sealed\s+|abstract\s+|partial\s+|static\s+)*"
    r"\b(class|interface|struct|enum)\s+([A-Za-z_]\w*)"
)
METHOD_RE = re.compile(
    r"(?m)^\s*(?:(?:public|private|protected|internal|static|virtual|override|async|sealed|new|extern)\s+)+"
    r"[\w<>,.\[\]?]+\s+([A-Za-z_]\w*)\s*\("
)
ASSET_EXTENSIONS = {
    ".prefab", ".unity", ".mat", ".shader", ".asset", ".png", ".jpg",
    ".jpeg", ".tga", ".spriteatlas", ".ttf", ".otf"
}


def extract(csharp_root: Path, assets_root: Path, output: Path) -> dict:
    if not csharp_root.is_dir() or not assets_root.is_dir():
        raise SystemExit("Recovered C# and Unity Assets directories are required")
    output.mkdir(parents=True, exist_ok=True)
    type_rows = []
    cs_files = sorted(csharp_root.rglob("*.cs"))
    for path in cs_files:
        raw = path.read_text(encoding="utf-8", errors="replace")
        classes = [(kind, name) for kind, name in CLASS_RE.findall(raw) if UI_TERMS.search(name)]
        if not classes:
            continue
        methods = sorted({name for name in METHOD_RE.findall(raw) if UI_TERMS.search(name)})
        type_rows.append({
            "source_file": path.relative_to(csharp_root).as_posix(),
            "types": [{"kind": kind, "name": name} for kind, name in classes],
            "ui_related_method_names": methods,
            "source_kind": "decompiled_cpp2il_csharp_approximation",
        })
    asset_rows = []
    for path in sorted(assets_root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in ASSET_EXTENSIONS:
            continue
        relative = path.relative_to(assets_root).as_posix()
        if UI_TERMS.search(relative):
            asset_rows.append({
                "asset_path": relative,
                "extension": path.suffix.lower(),
                "bytes": path.stat().st_size,
            })
    summary = {
        "status": "UI_AND_MENU_SOURCE_EVIDENCE_INDEXED_NOT_RECREATED",
        "csharp_files_scanned": len(cs_files),
        "candidate_source_files": len(type_rows),
        "candidate_ui_types": sum(len(row["types"]) for row in type_rows),
        "candidate_ui_methods": sum(len(row["ui_related_method_names"]) for row in type_rows),
        "candidate_unity_ui_assets": len(asset_rows),
        "source_files": type_rows,
        "unity_asset_candidates": asset_rows,
        "limitations": [
            "C# files are decompiled approximations, not original editable source.",
            "Name/path matches are discovery leads, not proof of visual hierarchy or behavior.",
            "No menu layout, text, prices, navigation, purchase result or setting default is fabricated.",
            "Exact UI reconstruction still requires serialized prefab hierarchy, sprites, fonts, localization and runtime behavior validation.",
        ],
    }
    (output / "ui-menu-evidence-summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    lines = [
        "# Original Fall Guys UI and menu evidence",
        "",
        "**Evidence index only; no replacement UI is claimed as original.**",
        "",
        f"- Decompiled C# files scanned: {summary['csharp_files_scanned']}",
        f"- Candidate source files: {summary['candidate_source_files']}",
        f"- Candidate UI-related types: {summary['candidate_ui_types']}",
        f"- Candidate UI-related method names: {summary['candidate_ui_methods']}",
        f"- Unity UI-related asset candidates: {summary['candidate_unity_ui_assets']}",
        "",
        "## Source candidates",
        "",
    ]
    for row in type_rows:
        names = ", ".join(item["name"] for item in row["types"])
        methods = ", ".join(row["ui_related_method_names"][:30]) or "no matching method names"
        lines.append(f"- **{names}** — {row['source_file']}; methods: {methods}")
    lines += ["", "## Unity asset candidates", ""]
    lines += [f"- {row['asset_path']} ({row['bytes']} bytes)" for row in asset_rows]
    lines += ["", "## Accuracy boundaries", ""] + [f"- {item}" for item in summary["limitations"]]
    (output / "UI-MENU-EVIDENCE.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--csharp", type=Path, required=True)
    parser.add_argument("--assets-root", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    summary = extract(args.csharp, args.assets_root, args.out)
    print(json.dumps({key: summary[key] for key in (
        "status", "csharp_files_scanned", "candidate_source_files",
        "candidate_ui_types", "candidate_unity_ui_assets"
    )}, indent=2))


if __name__ == "__main__":
    main()
