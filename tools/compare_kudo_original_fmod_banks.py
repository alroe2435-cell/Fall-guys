#!/usr/bin/env python3
"""Compare FMOD banks in the original Windows archive and Kudo Android APK."""
from __future__ import annotations
import argparse
import collections
import hashlib
import json
import pathlib
import zipfile

def digest_member(z: zipfile.ZipFile, info: zipfile.ZipInfo) -> str:
    h = hashlib.sha256()
    with z.open(info) as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def inventory(path: pathlib.Path):
    found = []
    with zipfile.ZipFile(path) as z:
        for info in z.infolist():
            if info.is_dir() or not info.filename.lower().endswith(".bank"):
                continue
            found.append({
                "path": info.filename,
                "name": pathlib.PurePosixPath(info.filename.replace("\\", "/")).name,
                "bytes": info.file_size,
                "sha256": digest_member(z, info),
            })
    return found

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--original", required=True)
    p.add_argument("--kudo", required=True)
    p.add_argument("--output", required=True)
    args = p.parse_args()
    original_path, kudo_path = pathlib.Path(args.original), pathlib.Path(args.kudo)
    out = pathlib.Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    original, kudo = inventory(original_path), inventory(kudo_path)
    old_by_name = collections.defaultdict(list)
    new_by_name = collections.defaultdict(list)
    for item in original:
        old_by_name[item["name"]].append(item)
    for item in kudo:
        new_by_name[item["name"]].append(item)
    common = sorted(set(old_by_name) & set(new_by_name))
    comparisons = []
    for name in common:
        for old in old_by_name[name]:
            for new in new_by_name[name]:
                comparisons.append({
                    "name": name,
                    "original_path": old["path"],
                    "kudo_path": new["path"],
                    "original_bytes": old["bytes"],
                    "kudo_bytes": new["bytes"],
                    "original_sha256": old["sha256"],
                    "kudo_sha256": new["sha256"],
                    "identical": old["sha256"] == new["sha256"],
                })
    identical = [x for x in comparisons if x["identical"]]
    different = [x for x in comparisons if not x["identical"]]
    original_only = sorted(set(old_by_name) - set(new_by_name))
    kudo_only = sorted(set(new_by_name) - set(old_by_name))
    result = {
        "original_archive": original_path.name,
        "kudo_archive": kudo_path.name,
        "original_bank_count": len(original),
        "kudo_bank_count": len(kudo),
        "original_unique_names": len(old_by_name),
        "kudo_unique_names": len(new_by_name),
        "same_name_pair_count": len(comparisons),
        "identical_pair_count": len(identical),
        "different_pair_count": len(different),
        "original_only_names": original_only,
        "kudo_only_names": kudo_only,
        "comparisons": comparisons,
        "original_inventory": original,
        "kudo_inventory": kudo,
    }
    (out / "bank-comparison.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    lines = [
        "# Kudo vs original Fall Guys FMOD bank comparison",
        "",
        f'- Original Windows archive banks: {len(original)} ({len(old_by_name)} unique names)',
        f'- Kudo Android archive banks: {len(kudo)} ({len(new_by_name)} unique names)',
        f'- Same-name comparisons: {len(comparisons)}',
        f'- Byte-identical pairs (SHA-256): **{len(identical)}**',
        f'- Same-name but different content: **{len(different)}**',
        f'- Original-only names: {len(original_only)}',
        f'- Kudo-only names: {len(kudo_only)}',
        "",
        "## Byte-identical banks",
    ]
    lines += [f'- {x["name"]} — {x["original_bytes"]:,} bytes' for x in identical]
    lines += ["", "## Same name, different hash"]
    lines += [f'- {x["name"]}: original {x["original_bytes"]:,} bytes; Kudo {x["kudo_bytes"]:,} bytes' for x in different]
    lines += ["", "## Kudo-only bank names"]
    lines += [f"- {x}" for x in kudo_only]
    lines += ["", "## Original-only bank names"]
    lines += [f"- {x}" for x in original_only]
    (out / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("original_bank_count", "kudo_bank_count", "same_name_pair_count", "identical_pair_count", "different_pair_count", "original_only_names", "kudo_only_names")}, indent=2))

if __name__ == "__main__":
    main()
