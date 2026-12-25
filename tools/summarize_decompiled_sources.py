#!/usr/bin/env python3
"""Inventory ILSpy C# source emitted from Cpp2IL recovered assemblies."""
from __future__ import annotations
import csv,json,re,sys
from collections import Counter
from pathlib import Path
root=Path(sys.argv[1] if len(sys.argv)>1 else "decompiled-source")
report=Path(sys.argv[2] if len(sys.argv)>2 else "report")
report.mkdir(parents=True,exist_ok=True)
rows=[]
for p in sorted(root.rglob("*.cs")):
    rel=p.relative_to(root).as_posix()
    assembly=rel.split("/",1)[0]
    try:
        content=p.read_text(encoding="utf-8",errors="replace")
    except OSError:
        content=""
    rows.append({"assembly":assembly,"path":rel,"bytes":p.stat().st_size,
                 "lines":content.count("\n")+1,
                 "type_declarations":len(re.findall(r"\b(?:class|struct|interface|enum|record)\s+[A-Za-z_]",content))})
per=Counter()
for r in rows:
    per[r["assembly"]]+=1
status_file=report/"decompile-status.csv"
statuses=[]
if status_file.exists():
    with status_file.open(encoding="utf-8",newline="") as f:
        statuses=list(csv.DictReader(f))
with (report/"csharp-source-inventory.csv").open("w",encoding="utf-8",newline="") as f:
    w=csv.DictWriter(f,fieldnames=["assembly","path","bytes","lines","type_declarations"])
    w.writeheader();w.writerows(rows)
summary={
 "status":"ILSPY_CSHARP_DECOMPILATION_COMPLETED" if rows else "NO_CSHARP_FILES_EMITTED",
 "source_files":len(rows),
 "assemblies_with_source":len(per),
 "total_source_bytes":sum(r["bytes"] for r in rows),
 "total_source_lines":sum(r["lines"] for r in rows),
 "approx_type_declarations":sum(r["type_declarations"] for r in rows),
 "per_assembly_source_file_counts":dict(per),
 "assembly_decompile_status":statuses,
 "limitations":[
  "These C# files are decompiled approximations from Cpp2IL-recovered IL, not original developer-authored source.",
  "Cpp2IL reported that 49,781 of 49,784 methods were decompiled in its run; individual methods may still be approximate or incomplete.",
  "ILSpy may emit error comments or omit parts where the IL cannot be represented as C#.",
  "The generated projects are for analysis and are not guaranteed to compile or reproduce runtime behavior.",
  "Review and validate gameplay-critical methods against the native binary and original behavior before porting."
 ]
}
(report/"csharp-source-summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
lines=["# Decompiled C# source inventory","",
 f"- Status: **{summary['status']}**",f"- C# files: **{len(rows)}**",
 f"- Assemblies with source: **{len(per)}**",f"- Total C# lines: **{summary['total_source_lines']}**",
 f"- Approximate type declarations: **{summary['approx_type_declarations']}**","",
 "## Files per assembly",""]
for a,n in per.most_common(): lines.append(f"- {a}: {n} C# files")
lines += ["","## Accuracy boundaries",""]+[f"- {x}" for x in summary["limitations"]]
(report/"DECOMPILED-CSHARP-INVENTORY.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
print("\n".join(lines))
