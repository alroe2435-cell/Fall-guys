#!/usr/bin/env python3
"""Extract and inspect the verified Project Kudo Android Unity/IL2CPP payload."""
from __future__ import annotations
import argparse
import collections
import csv
import json
import pathlib
import zipfile

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--archive", required=True)
    p.add_argument("--output", required=True)
    args = p.parse_args()
    archive = pathlib.Path(args.archive)
    out = pathlib.Path(args.output)
    payload = out / "payload"
    reports = out / "reports"
    payload.mkdir(parents=True, exist_ok=True)
    reports.mkdir(parents=True, exist_ok=True)

    extracted = []
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            if info.is_dir():
                continue
            name = info.filename.replace("\\", "/")
            low = name.lower()
            wanted = (
                name == "assets/bin/Data/data.unity3d"
                or name == "assets/bin/Data/Managed/Metadata/global-metadata.dat"
                or name in {
                    "assets/bin/Data/RuntimeInitializeOnLoads.json",
                    "assets/bin/Data/ScriptingAssemblies.json",
                    "assets/bin/Data/boot.config",
                    "AndroidManifest.xml",
                    "classes.dex",
                    "resources.arsc",
                }
                or low.endswith(".bank")
                or (low.startswith("lib/") and low.endswith((".so",)))
                or low.startswith("res/") and low.endswith((".png", ".jpg", ".jpeg"))
            )
            if not wanted:
                continue
            target = payload / pathlib.PurePosixPath(name)
            target.parent.mkdir(parents=True, exist_ok=True)
            with z.open(info) as src, target.open("wb") as dst:
                while True:
                    block = src.read(4 * 1024 * 1024)
                    if not block:
                        break
                    dst.write(block)
            extracted.append({"archive_path": name, "payload_path": str(target.relative_to(out)), "bytes": info.file_size})

    required = [
        payload / "assets/bin/Data/data.unity3d",
        payload / "assets/bin/Data/Managed/Metadata/global-metadata.dat",
        payload / "lib/arm64-v8a/libil2cpp.so",
    ]
    missing = [str(x.relative_to(out)) for x in required if not x.is_file()]
    if missing:
        raise SystemExit("Required Android Unity/IL2CPP payload missing: " + ", ".join(missing))

    (reports / "extracted-payload.json").write_text(json.dumps(extracted, indent=2), encoding="utf-8")
    summary = {
        "payload_files_extracted": len(extracted),
        "payload_bytes_extracted": sum(x["bytes"] for x in extracted),
        "unity_data_file": "assets/bin/Data/data.unity3d",
        "il2cpp_metadata": "assets/bin/Data/Managed/Metadata/global-metadata.dat",
        "arm64_native_binary": "lib/arm64-v8a/libil2cpp.so",
        "unitypy_status": "not_started",
        "unitypy_error": None,
        "unity_version_candidates": [],
        "serialized_files": [],
        "object_count": 0,
        "object_type_counts": {},
        "objects_with_names": [],
        "container_entries": [],
        "text_assets": [],
        "notes": [
            "The Android APK payload is evidence from the Kudo build; it is not asserted to be an official Fall Guys release.",
            "UnityPy inventory is structural extraction, not proof that every Unity component is executable or complete.",
        ],
    }
    try:
        import UnityPy
        env = UnityPy.load(str(required[0]))
        objects = list(env.objects)
        counts = collections.Counter()
        rows = []
        named = []
        text_budget = 24 * 1024 * 1024
        text_dir = reports / "text_assets"
        text_dir.mkdir(parents=True, exist_ok=True)
        for obj in objects:
            type_name = getattr(getattr(obj, "type", None), "name", str(getattr(obj, "type", "unknown")))
            counts[type_name] += 1
            row = {
                "type": type_name,
                "path_id": int(getattr(obj, "path_id", 0)),
                "byte_size": int(getattr(obj, "byte_size", 0)),
                "name": "",
            }
            if type_name in {"GameObject", "MonoBehaviour", "MonoScript", "TextAsset", "AssetBundle", "SceneAsset", "AnimationClip", "AnimatorController", "Mesh", "Material", "Texture2D", "AudioClip", "Shader", "PrefabInstance"}:
                try:
                    data = obj.parse_as_dict()
                    if isinstance(data, dict):
                        row["name"] = str(data.get("m_Name") or data.get("name") or "")
                        if row["name"]:
                            named.append(row.copy())
                        if type_name == "TextAsset" and text_budget > 0:
                            content = data.get("m_Script")
                            if isinstance(content, str):
                                raw = content.encode("utf-8")
                            elif isinstance(content, (bytes, bytearray)):
                                raw = bytes(content)
                            else:
                                raw = b""
                            if raw and len(raw) <= min(2 * 1024 * 1024, text_budget):
                                safe = "".join(ch if ch.isalnum() or ch in "._-" else "_" for ch in (row["name"] or f"text_{row['path_id']}"))[:100]
                                target = text_dir / f"{safe}_{row['path_id']}.txt"
                                target.write_bytes(raw)
                                text_budget -= len(raw)
                                summary["text_assets"].append({"name": row["name"], "path_id": row["path_id"], "bytes": len(raw), "report_path": str(target.relative_to(out))})
                except Exception as exc:
                    row["parse_error"] = f"{type(exc).__name__}: {exc}"[:300]
            rows.append(row)

        serialized = []
        for file_obj in getattr(env, "files", {}).values():
            serialized.append({
                "name": str(getattr(file_obj, "name", "")),
                "unity_version": str(getattr(file_obj, "unity_version", "")),
                "version": str(getattr(file_obj, "version", "")),
            })
        container_entries = []
        try:
            for path, pptr in env.container.items():
                container_entries.append({"path": str(path), "path_id": int(getattr(pptr, "m_PathID", 0))})
        except Exception as exc:
            summary["container_error"] = f"{type(exc).__name__}: {exc}"[:500]
        summary.update({
            "unitypy_status": "parsed",
            "serialized_files": serialized,
            "unity_version_candidates": sorted({x["unity_version"] for x in serialized if x["unity_version"]}),
            "object_count": len(objects),
            "object_type_counts": dict(sorted(counts.items(), key=lambda x: (-x[1], x[0]))),
            "objects_with_names": named,
            "container_entries": container_entries,
        })
        with (reports / "unity-object-inventory.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["type", "path_id", "byte_size", "name", "parse_error"])
            writer.writeheader()
            for row in rows:
                writer.writerow({k: row.get(k, "") for k in writer.fieldnames})
        (reports / "unity-container-paths.json").write_text(json.dumps(container_entries, indent=2), encoding="utf-8")
    except Exception as exc:
        summary["unitypy_status"] = "failed"
        summary["unitypy_error"] = f"{type(exc).__name__}: {exc}"[:2000]

    (reports / "kudo-payload-summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    md = [
        "# Project Kudo Android payload — Unity/IL2CPP inspection",
        "",
        f'- Extracted payload files: {summary["payload_files_extracted"]}',
        f'- Extracted bytes: {summary["payload_bytes_extracted"]:,}',
        f'- UnityPy status: **{summary["unitypy_status"]}**',
        f'- Unity object count: {summary["object_count"]:,}',
        f'- Unity version candidates: {", ".join(summary["unity_version_candidates"]) or "not identified"}',
        "",
        "## Unity object type counts",
    ]
    md += [f"- {k}: {v:,}" for k, v in summary["object_type_counts"].items()]
    md += ["", "## UnityPy error", summary["unitypy_error"] or "None"]
    md += ["", "## Important interpretation", *[f"- {x}" for x in summary["notes"]]]
    (reports / "UNITY-INSPECTION.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ("payload_files_extracted", "payload_bytes_extracted", "unitypy_status", "unitypy_error", "unity_version_candidates", "object_count", "object_type_counts")}, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
