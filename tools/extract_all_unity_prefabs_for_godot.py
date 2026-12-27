#!/usr/bin/env python3
"""Extract every Unity prefab hierarchy using one shared source GUID index."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

try:
    from tools.inspect_unity_scene_for_godot import build_guid_index, inspect_scene
except ImportError:
    from inspect_unity_scene_for_godot import build_guid_index, inspect_scene


def extract_all_prefabs(assets_root: Path, output_dir: Path) -> dict:
    prefab_paths = sorted(assets_root.rglob("*.prefab"))
    guid_index = build_guid_index(assets_root)
    entries = []
    for prefab_path in prefab_paths:
        graph = inspect_scene(prefab_path, assets_root, guid_index)
        relative = prefab_path.relative_to(assets_root).with_suffix(".json")
        destination = output_dir / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(
            json.dumps(graph, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        entries.append({
            "prefab_name": prefab_path.name,
            "source_prefab": graph["source_scene"],
            "graph_path": relative.as_posix(),
            "game_object_count": graph["game_object_count"],
            "transform_count": graph["transform_count"],
            "component_count": graph["component_count"],
            "prefab_instance_count": graph["prefab_instance_count"],
            "unresolved_mesh_guid_count": len(graph["unresolved_mesh_guids"]),
        })
    index = {
        "schema": "unity-all-prefab-graphs-index/v1",
        "prefab_count": len(entries),
        "guid_count": len(guid_index),
        "prefabs": entries,
        "limitations": [
            "Prefab graphs preserve serialized hierarchy and source references; they do not instantiate Unity nested-prefab semantics or MonoBehaviour behavior.",
            "A prefab name/path is not proof of a complete UI screen, cosmetic behavior or gameplay system.",
            "Materials, shaders, animation controllers, localization, audio and runtime data bindings require separate conversion.",
        ],
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "prefab-graphs-index.json").write_text(
        json.dumps(index, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return index


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--assets-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    index = extract_all_prefabs(args.assets_root, args.output)
    print(json.dumps({
        "prefab_count": index["prefab_count"],
        "guid_count": index["guid_count"],
        "total_game_objects": sum(item["game_object_count"] for item in index["prefabs"]),
        "total_components": sum(item["component_count"] for item in index["prefabs"]),
        "unresolved_mesh_guid_references": sum(item["unresolved_mesh_guid_count"] for item in index["prefabs"]),
    }, indent=2))


if __name__ == "__main__":
    main()
