#!/usr/bin/env python3
"""Extract and inspect the verified Project Kudo Android Unity/IL2CPP payload.

Sensitive TextAsset values are never written to reports or workflow artifacts.
Only allowlisted structural summaries are emitted for game configuration data.
"""
from __future__ import annotations
import argparse
import collections
import csv
import hashlib
import json
import pathlib
import zipfile

SENSITIVE_NAME_PARTS = ("key", "secret", "token", "password", "credential", "private", "auth", "connectionstring")
ROUND_FIELDS = (
    "id", "display_name", "scene_name", "level_archetype", "archetype",
    "is_final_round", "min_participants", "max_participants", "team_count",
    "qualification_percentage", "duration", "has_timer", "timer_visibility_threshold",
    "loading_screen_name", "level_badge_name",
)
ARCHETYPE_FIELDS = ("id", "name", "soundbank", "sound_bank", "soundevent", "sound_event", "tag_colour")

def raw_text_asset(data: dict) -> bytes:
    value = data.get("m_Script")
    if isinstance(value, str):
        return value.encode("utf-8")
    if isinstance(value, (bytes, bytearray)):
        return bytes(value)
    return b""

def summarize_kudo_content(data: dict) -> dict:
    counts = {k: len(v) for k, v in data.items() if isinstance(v, list)}
    rounds = [
        {k: row.get(k) for k in ROUND_FIELDS if k in row}
        for row in data.get("levels_round", [])
        if isinstance(row, dict)
    ]
    archetypes = [
        {k: row.get(k) for k in ARCHETYPE_FIELDS if k in row}
        for row in data.get("levels_archetype", [])
        if isinstance(row, dict)
    ]
    return {
        "content_version": data.get("_meta", {}).get("_content_version") if isinstance(data.get("_meta"), dict) else None,
        "collection_counts": counts,
        "round_count": len(rounds),
        "rounds": rounds,
        "archetypes": archetypes,
        "localized_string_count": len(data.get("localised_strings", [])) if isinstance(data.get("localised_strings"), list) else 0,
    }

def summarize_cms_data(data: dict) -> dict:
    counts = {k: len(v) for k, v in data.items() if isinstance(v, list)}
    meta = data.get("_meta", {})
    meta_totals = {}
    if isinstance(meta, dict):
        for key, value in meta.items():
            if isinstance(value, dict) and isinstance(value.get("total"), int):
                meta_totals[key] = value["total"]
    return {"collection_counts": counts, "declared_meta_totals": meta_totals}

def summarize_localized_strings(data) -> dict:
    if isinstance(data, list):
        ids = [row.get("id") for row in data[:20] if isinstance(row, dict) and isinstance(row.get("id"), str)]
        return {"entry_count": len(data), "sample_ids_only": ids}
    if isinstance(data, dict):
        ids = [key for key in list(data.keys())[:20] if isinstance(key, str)]
        return {"entry_count": len(data), "sample_ids_only": ids}
    return {"parsed": False, "type": type(data).__name__}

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
                or (low.startswith("lib/") and low.endswith(".so"))
                or (low.startswith("res/") and low.endswith((".png", ".jpg", ".jpeg")))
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
        "text_asset_inventory": [],
        "kudo_content_summary": None,
        "cms_data_summary": None,
        "build_info_summary": None,
        "sensitive_text_assets_redacted": 0,
        "notes": [
            "The Android APK payload is evidence from the Kudo build; it is not asserted to be an official Fall Guys release.",
            "UnityPy inventory is structural extraction, not proof that every Unity component is executable or complete.",
            "TextAsset contents are not exported. Key-, token-, credential-, and authentication-like names are redacted; selected game data is summarized without raw values.",
        ],
    }
    try:
        import UnityPy
        env = UnityPy.load(str(required[0]))
        objects = list(env.objects)
        counts = collections.Counter()
        rows = []
        named = []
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
                        if type_name == "TextAsset":
                            raw = raw_text_asset(data)
                            lower_name = row["name"].lower()
                            sensitive = any(part in lower_name for part in SENSITIVE_NAME_PARTS)
                            entry = {
                                "name": row["name"],
                                "path_id": row["path_id"],
                                "bytes": len(raw),
                                "classification": "sensitive_candidate_redacted" if sensitive else "not_exported",
                                "content_exported": False,
                            }
                            summary["text_asset_inventory"].append(entry)
                            if sensitive:
                                summary["sensitive_text_assets_redacted"] += 1
                                continue
                            try:
                                decoded = raw.decode("utf-8")
                            except UnicodeDecodeError:
                                decoded = ""
                            if lower_name == "kudocontent" and decoded:
                                try:
                                    summary["kudo_content_summary"] = summarize_kudo_content(json.loads(decoded))
                                    entry["classification"] = "game_catalog_structural_summary"
                                except Exception:
                                    entry["classification"] = "json_parse_failed_no_content_export"
                            elif lower_name == "cms_data" and decoded:
                                try:
                                    summary["cms_data_summary"] = summarize_cms_data(json.loads(decoded))
                                    entry["classification"] = "cms_structural_summary"
                                except Exception:
                                    entry["classification"] = "json_parse_failed_no_content_export"
                            elif lower_name.startswith("localised_strings") and decoded:
                                try:
                                    summary.setdefault("localized_text_asset_summaries", []).append({
                                        "name": row["name"],
                                        **summarize_localized_strings(json.loads(decoded)),
                                    })
                                    entry["classification"] = "localized_ids_only"
                                except Exception:
                                    entry["classification"] = "localized_parse_failed_no_content_export"
                            elif lower_name == "buildinfo" and decoded:
                                lines = [line.strip() for line in decoded.splitlines() if line.strip()]
                                summary["build_info_summary"] = {
                                    "date": lines[0] if len(lines) > 0 else None,
                                    "time": lines[1] if len(lines) > 1 else None,
                                    "build_revision": lines[2] if len(lines) > 2 else None,
                                }
                                entry["classification"] = "build_metadata_only"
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
        f'- TextAssets with key-like names redacted: {summary["sensitive_text_assets_redacted"]}',
        "",
        "## Unity object type counts",
    ]
    md += [f"- {k}: {v:,}" for k, v in summary["object_type_counts"].items()]
    if summary["kudo_content_summary"]:
        kc = summary["kudo_content_summary"]
        md += ["", "## KudoContent structural summary", f'- Content version: {kc["content_version"]}', f'- Round records: {kc["round_count"]}', f'- Localization records: {kc["localized_string_count"]}']
        md += [f'- {k}: {v:,}' for k, v in kc["collection_counts"].items()]
    if summary["cms_data_summary"]:
        md += ["", "## CMS structural summary"]
        md += [f'- {k}: {v:,}' for k, v in summary["cms_data_summary"]["collection_counts"].items()]
    md += ["", "## UnityPy error", summary["unitypy_error"] or "None"]
    md += ["", "## Important interpretation", *[f"- {x}" for x in summary["notes"]]]
    (reports / "UNITY-INSPECTION.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ("payload_files_extracted", "payload_bytes_extracted", "unitypy_status", "unitypy_error", "unity_version_candidates", "object_count", "object_type_counts", "kudo_content_summary", "cms_data_summary", "sensitive_text_assets_redacted")}, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
