#!/usr/bin/env python3
"""Evidence-first, non-destructive inventory of the Project Kudo ZIP."""
from __future__ import annotations
import argparse
import collections
import hashlib
import json
import pathlib
import re
import zipfile

TEXT_EXTS = {".txt", ".md", ".json", ".yaml", ".yml", ".xml", ".ini", ".cfg", ".config", ".cs", ".asmdef", ".toml", ".properties", ".gradle", ".kts", ".py", ".gd", ".shader", ".compute"}
KEYWORDS = ("globalgamemanagers", "global-metadata", "gameassembly", "unityplayer", "assembly-csharp", "assetbundle", "manifest", "projectversion", "physics", "character", "controller", "animation", "scene", "level", "round", "network", "matchmaking", "server", "kudo", "il2cpp", "catalog", "prefab", "scriptableobject")

def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--archive", required=True)
    p.add_argument("--output", required=True)
    args = p.parse_args()
    archive_path = pathlib.Path(args.archive)
    out = pathlib.Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    digest = sha256_file(archive_path)
    result = {
        "archive": archive_path.name,
        "archive_bytes": archive_path.stat().st_size,
        "archive_sha256": digest,
        "zip_opened": False,
        "zip_integrity_test": "not_run",
        "entries": 0,
        "files": 0,
        "directories": 0,
        "uncompressed_bytes": 0,
        "compressed_bytes": 0,
        "unsafe_paths": [],
        "duplicate_paths": [],
        "extension_counts": {},
        "top_level_counts": {},
        "largest_files": [],
        "keyword_matches": [],
        "nested_archives": [],
        "unity_indicators": [],
        "text_samples": [],
    }
    rows = []
    with zipfile.ZipFile(archive_path, "r") as z:
        result["zip_opened"] = True
        infos = z.infolist()
        result["entries"] = len(infos)
        seen = set()
        ext_counts = collections.Counter()
        top_counts = collections.Counter()
        text_budget = 24 * 1024 * 1024
        for info in infos:
            name = info.filename
            normalized = name.replace("\\", "/")
            parts = pathlib.PurePosixPath(normalized).parts
            if normalized.startswith("/") or any(part == ".." for part in parts):
                result["unsafe_paths"].append(name)
            if name in seen:
                result["duplicate_paths"].append(name)
            seen.add(name)
            if info.is_dir():
                result["directories"] += 1
                continue
            result["files"] += 1
            result["uncompressed_bytes"] += info.file_size
            result["compressed_bytes"] += info.compress_size
            ext = pathlib.PurePosixPath(name).suffix.lower() or "[no extension]"
            ext_counts[ext] += 1
            if parts:
                top_counts[parts[0]] += 1
            rows.append({"path": name, "bytes": info.file_size, "compressed_bytes": info.compress_size, "crc": f"{info.CRC:08x}"})
            lower = name.lower()
            if any(k in lower for k in KEYWORDS):
                result["keyword_matches"].append({"path": name, "bytes": info.file_size})
            if ext in {".apk", ".aab", ".zip", ".7z", ".rar", ".unitypackage"}:
                result["nested_archives"].append({"path": name, "bytes": info.file_size, "type": ext})
            if any(token in lower for token in ("globalgamemanagers", "global-metadata.dat", "gameassembly", "unityplayer", "resources.assets", "sharedassets", "level0", "data/managed", "il2cpp")):
                result["unity_indicators"].append({"path": name, "bytes": info.file_size})
            if ext in TEXT_EXTS and info.file_size <= 1024 * 1024 and text_budget > 0:
                raw = z.read(info)
                if b"\\x00" not in raw[:4096]:
                    decoded = raw.decode("utf-8", errors="replace")
                    text_name = re.sub(r"[^A-Za-z0-9_.-]+", "_", name.replace("/", "__"))[:150]
                    target = out / "text_samples" / text_name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text(decoded[:256 * 1024], encoding="utf-8")
                    text_budget -= len(raw)
                    result["text_samples"].append({"archive_path": name, "report_path": str(target.relative_to(out)), "bytes_read": len(raw)})
        result["extension_counts"] = dict(sorted(ext_counts.items(), key=lambda x: (-x[1], x[0])))
        result["top_level_counts"] = dict(sorted(top_counts.items(), key=lambda x: (-x[1], x[0])))
        result["largest_files"] = sorted(rows, key=lambda x: x["bytes"], reverse=True)[:100]
        result["zip_integrity_test"] = "passed" if z.testzip() is None else "failed"
    (out / "inventory.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    with (out / "file_manifest.tsv").open("w", encoding="utf-8") as f:
        f.write("bytes\tcompressed_bytes\tcrc32\tpath\n")
        for row in sorted(rows, key=lambda x: x["path"].lower()):
            f.write(f'{row["bytes"]}\t{row["compressed_bytes"]}\t{row["crc"]}\t{row["path"]}\n')
    lines = [
        "# Project Kudo ZIP — first-pass inventory",
        "",
        f'- Archive: `{result["archive"]}`',
        f'- Size: {result["archive_bytes"]:,} bytes',
        f'- SHA-256: `{digest}`',
        f'- ZIP integrity test: **{result["zip_integrity_test"]}**',
        f'- Entries: {result["entries"]:,} ({result["files"]:,} files, {result["directories"]:,} directories)',
        f'- Uncompressed total: {result["uncompressed_bytes"]:,} bytes',
        f'- Unsafe paths: {len(result["unsafe_paths"])}; duplicate paths: {len(result["duplicate_paths"])}',
        "",
        "## File types",
    ]
    lines += [f"- `{k}`: {v:,}" for k, v in result["extension_counts"].items()]
    lines += ["", "## Top-level folders"]
    lines += [f"- `{k}`: {v:,} files" for k, v in result["top_level_counts"].items()]
    lines += ["", "## Unity / IL2CPP indicators"]
    lines += [f'- `{x["path"]}` ({x["bytes"]:,} bytes)' for x in result["unity_indicators"][:200]]
    lines += ["", "## APKs and nested archives"]
    lines += [f'- `{x["path"]}` ({x["bytes"]:,} bytes; {x["type"]})' for x in result["nested_archives"][:200]]
    lines += ["", "## Largest files"]
    lines += [f'- `{x["path"]}` ({x["bytes"]:,} bytes)' for x in result["largest_files"][:50]]
    lines += ["", "## Relevant filename matches"]
    lines += [f'- `{x["path"]}` ({x["bytes"]:,} bytes)' for x in result["keyword_matches"][:300]]
    lines += ["", "## Extracted small text/config samples"]
    lines += [f'- `{x["archive_path"]}` → `{x["report_path"]}`' for x in result["text_samples"]]
    (out / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("archive_sha256", "zip_integrity_test", "entries", "files", "directories", "uncompressed_bytes", "extension_counts", "unity_indicators", "nested_archives")}, indent=2))
    if result["unsafe_paths"] or result["zip_integrity_test"] != "passed":
        return 2
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
