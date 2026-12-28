#!/usr/bin/env python3
"""Compare two recovered Unity See Saw scene graphs without assuming variant equivalence."""
from __future__ import annotations
import argparse
import collections
import json
from pathlib import Path

def summarize(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    objects = data.get("objects")
    if not isinstance(objects, list):
        raise ValueError(f"{path}: expected an objects array")
    component_counts = collections.Counter()
    collider_counts = collections.Counter()
    mesh_refs = set()
    names = set()
    rigidbody_masses = []
    collider_count = joint_count = light_count = rigidbody_count = mesh_instance_count = 0
    for obj in objects:
        if not isinstance(obj, dict):
            continue
        name = str(obj.get("name", ""))
        if name:
            names.add(name)
        component_counts.update(str(x) for x in obj.get("component_types", []) if x)
        colliders = obj.get("colliders", []) or []
        collider_count += len(colliders)
        collider_counts.update(str(x.get("type", "Unknown")) for x in colliders if isinstance(x, dict))
        meshes = obj.get("mesh_references", []) or []
        mesh_instance_count += len(meshes)
        for entry in meshes:
            if not isinstance(entry, dict):
                continue
            mesh = entry.get("mesh", {}) or {}
            if isinstance(mesh, dict):
                mesh_refs.add((str(mesh.get("guid", "")), str(mesh.get("file_id", ""))))
        rigidbodies = obj.get("rigidbodies", []) or []
        rigidbody_count += len(rigidbodies)
        for body in rigidbodies:
            if isinstance(body, dict) and isinstance(body.get("mass"), (int, float)):
                rigidbody_masses.append(float(body["mass"]))
        joint_count += len(obj.get("joints", []) or [])
        light_count += len(obj.get("lights", []) or [])
    return {
        "source_file": path.name,
        "object_count": len(objects),
        "named_object_count": len(names),
        "mesh_instance_count": mesh_instance_count,
        "unique_mesh_reference_count": len(mesh_refs),
        "collider_count": collider_count,
        "collider_type_counts": dict(sorted(collider_counts.items())),
        "rigidbody_count": rigidbody_count,
        "rigidbody_mass_values": sorted(rigidbody_masses),
        "joint_count": joint_count,
        "light_count": light_count,
        "component_type_counts": dict(sorted(component_counts.items())),
        "object_names": sorted(names),
        "mesh_references": sorted([{"guid": g, "file_id": fid} for g, fid in mesh_refs], key=lambda x: (x["guid"], x["file_id"])),
    }

def compare(path_a: Path, path_b: Path) -> dict:
    a = summarize(path_a)
    b = summarize(path_b)
    names_a, names_b = set(a["object_names"]), set(b["object_names"])
    meshes_a = {(x["guid"], x["file_id"]) for x in a["mesh_references"]}
    meshes_b = {(x["guid"], x["file_id"]) for x in b["mesh_references"]}
    all_components = sorted(set(a["component_type_counts"]) | set(b["component_type_counts"]))
    return {
        "scene_a": a,
        "scene_b": b,
        "comparison": {
            "object_name_overlap_count": len(names_a & names_b),
            "object_names_only_a": sorted(names_a - names_b),
            "object_names_only_b": sorted(names_b - names_a),
            "object_name_jaccard": len(names_a & names_b) / len(names_a | names_b) if names_a | names_b else 1.0,
            "shared_mesh_reference_count": len(meshes_a & meshes_b),
            "mesh_references_only_a": len(meshes_a - meshes_b),
            "mesh_references_only_b": len(meshes_b - meshes_a),
            "component_type_deltas_b_minus_a": {
                key: b["component_type_counts"].get(key, 0) - a["component_type_counts"].get(key, 0)
                for key in all_components
            },
            "count_deltas_b_minus_a": {
                key: b[key] - a[key]
                for key in ("object_count", "mesh_instance_count", "collider_count", "rigidbody_count", "joint_count", "light_count")
            },
        },
        "interpretation": "Structural comparison only; neither scene is assumed to be the official playable round without component and runtime validation.",
    }

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scene-a", required=True)
    parser.add_argument("--scene-b", required=True)
    parser.add_argument("--output-json", required=True)
    parser.add_argument("--output-md", required=True)
    args = parser.parse_args()
    result = compare(Path(args.scene_a), Path(args.scene_b))
    Path(args.output_json).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output_json).write_text(json.dumps(result, indent=2), encoding="utf-8")
    a, b, diff = result["scene_a"], result["scene_b"], result["comparison"]
    lines = [
        "# See Saw original scene-variant comparison",
        "",
        f'- Scene A: {a["source_file"]} — {a["object_count"]} objects, {a["mesh_instance_count"]} meshes, {a["collider_count"]} colliders, {a["rigidbody_count"]} rigidbodies, {a["joint_count"]} joints, {a["light_count"]} lights.',
        f'- Scene B: {b["source_file"]} — {b["object_count"]} objects, {b["mesh_instance_count"]} meshes, {b["collider_count"]} colliders, {b["rigidbody_count"]} rigidbodies, {b["joint_count"]} joints, {b["light_count"]} lights.',
        f'- Shared object names: {diff["object_name_overlap_count"]}; name Jaccard similarity: {diff["object_name_jaccard"]:.3f}.',
        f'- Shared mesh references: {diff["shared_mesh_reference_count"]}.',
        "",
        "## Structural deltas (B minus A)",
        "",
    ]
    for key, value in diff["count_deltas_b_minus_a"].items():
        lines.append(f"- {key}: {value:+d}")
    lines.extend(["", "## Component type deltas (B minus A)", ""])
    for key, value in diff["component_type_deltas_b_minus_a"].items():
        if value:
            lines.append(f"- {key}: {value:+d}")
    lines.extend([
        "",
        "This is a structural comparison only. It does not establish which variant is the correct playable Season 1 round.",
    ])
    Path(args.output_md).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"scene_a": a["source_file"], "scene_b": b["source_file"], "count_deltas": diff["count_deltas_b_minus_a"], "object_name_jaccard": diff["object_name_jaccard"]}, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
