#!/usr/bin/env python3
"""Summarize offline IL2CPP metadata extraction without claiming source recovery."""
from __future__ import annotations
import json, re
from collections import Counter
from pathlib import Path
import sys
root = Path(sys.argv[1] if len(sys.argv) > 1 else "il2cpp-output")
report = Path(sys.argv[2] if len(sys.argv) > 2 else "report")
report.mkdir(parents=True, exist_ok=True)
if not root.is_dir(): raise SystemExit(f"IL2CPP output directory does not exist: {root}")
files = sorted(p for p in root.rglob("*") if p.is_file())
exts = Counter(p.suffix.lower() or "[no extension]" for p in files)
dump_files = [p for p in files if p.name.lower() == "dump.cs"]
dummy_dlls = [p for p in files if p.suffix.lower() == ".dll"]
text = "\n".join(p.read_text(errors="replace") for p in dump_files)
type_pattern = re.compile(r"^\s*(?:(?:public|private|protected|internal|static|abstract|sealed|partial|unsafe|new)\s+)*(?:class|struct|interface|enum|delegate)\s+([A-Za-z_][\w.]*)", re.M)
types = type_pattern.findall(text)
method_lines = [line.strip() for line in text.splitlines() if re.search(r"//\s*(?:RVA|Offset|VA):", line)]
field_lines = [line.strip() for line in text.splitlines() if re.search(r"//\s*Offset:\s*0x", line)]
namespaces = re.findall(r"^//\s*Namespace:\s*(.*)$", text, re.M)
interesting = []
keywords = re.compile(r"player|controller|physics|round|level|fall|game|match|network|camera|audio|ui|obstacle|qualif|elimin|score|team|input|movement|animation", re.I)
all_lines = text.splitlines()
for match in re.finditer(r"(?m)^\s*(?:(?:public|private|protected|internal|static|abstract|sealed|partial|unsafe|new)\s+)*(?:class|struct|interface|enum)\s+([A-Za-z_][\w.]*)", text):
    name = match.group(1)
    if keywords.search(name):
        line_no = text.count("\n", 0, match.start()) + 1
        excerpt = "\n".join(all_lines[max(0,line_no-2):min(len(all_lines),line_no+9)])
        interesting.append({"type": name, "line": line_no, "excerpt": excerpt[:1600]})
string_count = None
for p in [p for p in files if p.name.lower() == "stringliteral.json"]:
    try:
        obj = json.loads(p.read_text(errors="replace"))
        string_count = len(obj) if hasattr(obj, "__len__") else None
    except Exception: pass
summary = {
    "status": "IL2CPP_METADATA_DUMP_COMPLETED_NOT_SOURCE_RECOVERY" if dump_files or dummy_dlls else "IL2CPP_DUMP_NO_EXPECTED_OUTPUT",
    "output_root": str(root), "output_file_count": len(files),
    "extension_counts": dict(exts.most_common()),
    "dump_cs_files": [str(p.relative_to(root)) for p in dump_files],
    "dummy_dll_count": len(dummy_dlls),
    "dump_cs_bytes": sum(p.stat().st_size for p in dump_files),
    "approx_type_declaration_count": len(types),
    "approx_type_namespace_marker_count": len(namespaces),
    "method_address_comment_count": len(method_lines),
    "field_offset_comment_count": len(field_lines),
    "stringliteral_json_count": string_count,
    "gameplay_related_type_candidates": interesting,
    "limitations": [
        "Il2CppDumper restores metadata and dummy managed assemblies; dummy DLLs do not contain original executable C# method bodies.",
        "dump.cs provides recovered type/member metadata and native method address/offset references, not original C# source.",
        "Native GameAssembly machine code remains compiled code; no source-level equivalence is claimed.",
        "Candidate type names are search leads and require manual validation against scene/prefab references.",
        "No game build or runtime behavior is produced by this metadata extraction."
    ]
}
(report / "il2cpp-extraction-summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
lines = ["# IL2CPP metadata extraction report", "",
    f"- Status: **{summary['status']}**", f"- Files emitted: **{len(files)}**",
    f"- Dummy managed DLLs: **{len(dummy_dlls)}**",
    f"- Approximate type declarations in dump.cs: **{len(types)}**",
    f"- Method address/offset markers: **{len(method_lines)}**",
    f"- Field offset markers: **{len(field_lines)}**",
    f"- stringliteral.json entries: **{string_count if string_count is not None else 'not parsed'}**",
    "", "## Gameplay-related type-name leads", ""]
for item in interesting[:250]: lines.append(f"- {item['type']} (dump.cs line {item['line']})")
lines += ["", "## Output file inventory", ""]
for ext, count in exts.most_common(): lines.append(f"- {ext}: {count}")
lines += ["", "## What this does and does not recover", ""]
lines += [f"- {x}" for x in summary["limitations"]]
(report / "IL2CPP-EXTRACTION-REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines[:100]))
