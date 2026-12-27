#!/usr/bin/env python3
"""Extract structural Unity YAML graphs for every recovered scene with shared GUID indexing."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

try:
    from tools.inspect_unity_scene_for_godot import build_guid_index, inspect_scene
except ImportError:
    from inspect_unity_scene_for_godot import build_guid_index, inspect_scene


def extract_all_scenes(assets_root: Path, output_dir: Path) -> dict:
    scene_paths = sorted(assets_root.rglob("*.unity"))
    guid_index = build_guid_index(assets_root)
    entries = []
    for scene_path in scene_paths:
        graph = inspect_scene(scene_path, assets_root, guid_index)
        relative = scene_path.relative_to(assets_root).with_suffix(".json")
        destination = output_dir / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(
            json.dumps(graph, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        entries.append({
            "scene_name": scene_path.name,
            "source_scene": graph["source_scene"],
            "graph_path": relative.as_posix(),
            "game_object_count": graph["game_object_count"],
            "transform_count": graph["transform_count"],
            "component_count": graph["component_count"],
            "prefab_instance_count": graph["prefab_instance_count"],
            "unresolved_mesh_guid_count": len(graph["unresolved_mesh_guids"]),
        })
    index = {
        "schema": "unity-all-scene-graphs-index/v1",
        "scene_count": len(entries),
        "guid_count": len(guid_index),
        "scenes": entries,
        "limitations": [
            "Scene graphs preserve serialized structure and source references; they are not complete playable Godot rounds.",
            "Prefab inheritance, Unity MonoBehaviour semantics, materials, shaders, animation state machines, audio events and round rules still require dedicated conversion and runtime validation.",
            "Scene names are not treated as proof of Season 1 round identity.",
        ],
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "scene-graphs-index.json").write_text(
        json.dumps(index, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return index


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--assets-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    index = extract_all_scenes(args.assets_root, args.output)
    print(json.dumps({
        "scene_count": index["scene_count"],
        "guid_count": index["guid_count"],
        "total_game_objects": sum(item["game_object_count"] for item in index["scenes"]),
        "total_components": sum(item["component_count"] for item in index["scenes"]),
        "unresolved_mesh_guid_references": sum(item["unresolved_mesh_guid_count"] for item in index["scenes"]),
    }, indent=2))


if __name__ == "__main__":
    main()
