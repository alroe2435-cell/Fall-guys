#!/usr/bin/env python3
"""Report the exact serialized source of Fall Guy skinned-mesh import gaps.

This is a read-only diagnostic. It never invents weights or substitutes geometry.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path


def summarize(graph_path: Path, manifest_path: Path) -> dict:
    graph = json.loads(graph_path.read_text(encoding="utf-8"))
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    records = {str(item.get("source_path", "")): item for item in manifest.get("meshes", [])}
    renderers = []
    for obj in graph.get("objects", []):
        for renderer in obj.get("skinned_renderers", []):
            mesh = renderer.get("mesh", {})
            source = str(mesh.get("resolved_asset_path", ""))
            record = records.get(source)
            skin = (record or {}).get("skin_data") or {}
            compressed = skin.get("compressed_mesh") or {}
            channels = skin.get("vertex_channels") or []
            renderers.append({
                "game_object": obj.get("name"),
                "renderer_component_file_id": renderer.get("component_file_id"),
                "mesh_guid": mesh.get("guid"),
                "mesh_file_id": mesh.get("file_id"),
                "resolved_asset_path": source or None,
                "manifest_match": record is not None,
                "mesh_name": (record or {}).get("name"),
                "vertex_count": (record or {}).get("vertices"),
                "bind_pose_count": len(skin.get("bind_poses") or []),
                "bone_name_hash_count": len(skin.get("bone_name_hashes") or []),
                "legacy_bone_weight_count": len(skin.get("legacy_bone_weights") or []),
                "vertex_weight_rows": len(skin.get("vertex_bone_weights") or []),
                "vertex_index_rows": len(skin.get("vertex_bone_indices") or []),
                "vertex_channels": channels,
                "compressed_mesh_fields": sorted(compressed.keys()) if isinstance(compressed, dict) else [],
                "compressed_mesh_vector_summaries": {
                    key: {
                        "num_items": value.get("m_NumItems"),
                        "bit_size": value.get("m_BitSize"),
                        "range": value.get("m_Range"),
                        "data_hex_chars": len(str(value.get("m_Data") or "")),
                    }
                    for key, value in compressed.items()
                    if isinstance(value, dict) and ("m_NumItems" in value or "m_Data" in value)
                } if isinstance(compressed, dict) else {},
                "bone_transform_count": len(renderer.get("bone_transform_file_ids") or []),
                "root_bone_transform_file_id": renderer.get("root_bone_transform_file_id"),
            })
    return {
        "status": "SOURCE_DIAGNOSTIC_ONLY",
        "skinned_renderer_count": len(renderers),
        "renderers": renderers,
        "interpretation": "No skin weights are synthesized. Missing rows require decoding the original Unity serialized vertex or compressed-mesh data."
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--graph", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = summarize(args.graph, args.manifest)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
