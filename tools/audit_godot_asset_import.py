#!/usr/bin/env python3
"""Inventory original AssetRipper exports for loss-aware Godot conversion.

This tool never rewrites source assets. It records source paths, sizes, SHA-256,
Unity GUIDs (when a neighboring .meta file exists), and likely import routes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

CATEGORIES = {
    "model": {".fbx", ".obj", ".gltf", ".glb", ".dae"},
    "texture": {".png", ".jpg", ".jpeg", ".webp", ".tga", ".bmp", ".exr", ".hdr"},
    "audio": {".wav", ".ogg", ".mp3", ".flac", ".aiff"},
    "animation_or_controller": {".anim", ".controller"},
    "unity_scene_or_prefab": {".unity", ".prefab"},
    "unity_serialized_resource": {".asset", ".mat", ".physicmaterial", ".rendertexture"},
    "shader": {".shader", ".compute", ".shadervariants"},
}
SUPPORTED = {ext for values in CATEGORIES.values() for ext in values}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def unity_guid(meta_path: Path) -> str | None:
    if not meta_path.is_file():
        return None
    try:
        match = re.search(r"(?m)^guid:\\s*([0-9a-fA-F]{32})\\s*$", meta_path.read_text(errors="replace"))
        return match.group(1).lower() if match else None
    except OSError:
        return None


def classify(path: Path) -> str | None:
    suffix = path.suffix.lower()
    for category, extensions in CATEGORIES.items():
        if suffix in extensions:
            return category
    return None


def audit(root: Path) -> dict:
    if not root.is_dir():
        raise ValueError(f"Asset root does not exist or is not a directory: {root}")
    entries = []
    counts = Counter()
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        category = classify(path)
        if category is None:
            continue
        rel = path.relative_to(root).as_posix()
        record = {
            "path": rel,
            "category": category,
            "bytes": path.stat().st_size,
            "sha256": sha256(path),
            "unity_guid": unity_guid(Path(str(path) + ".meta")),
        }
        entries.append(record)
        counts[category] += 1
    return {
        "schema": "fall-guys-godot-asset-import-audit/v1",
        "source": "AssetRipper reconstructed Unity project",
        "source_assets_root": str(root),
        "source_files_audited": len(entries),
        "category_counts": dict(sorted(counts.items())),
        "conversion_policy": {
            "direct_import_candidates": ["model", "texture", "audio"],
            "requires_semantic_reconstruction": [
                "animation_or_controller",
                "unity_scene_or_prefab",
                "unity_serialized_resource",
                "shader",
            ],
            "warning": "File-format compatibility does not prove semantic or visual fidelity.",
        },
        "assets": entries,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--assets-root", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    report = audit(args.assets_root)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\\n", encoding="utf-8")
    print(json.dumps({
        "source_files_audited": report["source_files_audited"],
        "category_counts": report["category_counts"],
        "output": str(args.output),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
