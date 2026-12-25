#!/usr/bin/env python3
"""Audit decompiled C# quality and identify gameplay-critical placeholder hotspots."""
from __future__ import annotations
import csv,json,sys
from collections import Counter,defaultdict
from pathlib import Path
root=Path(sys.argv[1] if len(sys.argv)>1 else "decompiled-source")
out=Path(sys.argv[2] if len(sys.argv)>2 else "report")
out.mkdir(parents=True,exist_ok=True)
critical={
 "ClientGameManager.cs","ClientGameOverlayViewModel.cs","FallGuysCharacterController.cs",
 "FallGuysCharacterControllerInput.cs","MotorAgent.cs","MotorFunctionMovement.cs",
 "MotorFunctionJump.cs","MotorFunctionDive.cs","MotorFunctionGrab.cs","MotorFunctionRagdoll.cs",
 "GameManager.cs","GameSession.cs","PhysicsManager.cs","PhysicsSimulator.cs",
 "FG_NetworkManager.cs","FG_NetworkGame.cs","UnityNetworkMessageHandler.cs",
 "NetworkTimeManager.cs","MPGNetMotorAgent.cs","PlayerCameraController.cs"
}
rows=[]
assembly_stats=defaultdict(Counter)
for p in sorted(root.rglob("*.cs")):
    rel=p.relative_to(root).as_posix()
    assembly=rel.split("/",1)[0]
    s=p.read_text(encoding="utf-8",errors="replace")
    stats={
      "note_decompiler_issue":s.count("NoteDecompilerIssue"),
      "il_comments":s.count("//IL_"),
      "not_implemented":s.count("NotImplementedException"),
      "throw_null":s.count("throw null"),
      "default_return":s.count("return default"),
      "lines":s.count("\n")+1,
      "bytes":p.stat().st_size
    }
    if any(stats[k] for k in ("note_decompiler_issue","il_comments","not_implemented","throw_null","default_return")):
      rows.append({"assembly":assembly,"path":rel,"critical":p.name in critical,**stats})
    for k,v in stats.items(): assembly_stats[assembly][k]+=v
rows.sort(key=lambda r:(not r["critical"],-(r["note_decompiler_issue"]+r["il_comments"]),r["path"]))
fields=["assembly","path","critical","note_decompiler_issue","il_comments","not_implemented","throw_null","default_return","lines","bytes"]
with (out/"decompiler-issue-index.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
assembly_rows=[]
for a,c in sorted(assembly_stats.items()):
 assembly_rows.append({"assembly":a,**c})
with (out/"assembly-decompiler-quality.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.DictWriter(f,fieldnames=["assembly","lines","bytes","note_decompiler_issue","il_comments","not_implemented","throw_null","default_return"]);w.writeheader();w.writerows(assembly_rows)
core=[r for r in rows if r["critical"]]
summary={
 "status":"DECOMPILED_SOURCE_QUALITY_AUDIT_COMPLETE",
 "source_file_count":len(list(root.rglob("*.cs"))),
 "files_with_decompiler_markers":len(rows),
 "critical_files_audited":len(core),
 "total_note_decompiler_issue_markers":sum(c["note_decompiler_issue"] for c in assembly_stats.values()),
 "total_il_comment_markers":sum(c["il_comments"] for c in assembly_stats.values()),
 "critical_file_metrics":core,
 "limitations":[
  "Marker counts identify decompiler uncertainty, not necessarily broken behavior; some IL comments document type conversions that may be harmless.",
  "Absence of a marker does not prove semantic equivalence to the original binary.",
  "This is a static text audit; method behavior still requires review and runtime validation."
 ]
}
(out/"decompiler-quality-summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
lines=["# Recovered C# quality and risk index","",
 f"- C# source files scanned: **{summary['source_file_count']}**",
 f"- Files with decompiler markers: **{len(rows)}**",
 f"- Critical gameplay files with markers: **{len(core)}**",
 f"- NoteDecompilerIssue markers: **{summary['total_note_decompiler_issue_markers']}**",
 f"- IL conversion comments: **{summary['total_il_comment_markers']}**","",
 "## Critical gameplay source files",""]
for r in sorted(core,key=lambda x:-(x["note_decompiler_issue"]+x["il_comments"])):
 lines.append(f"- {r['path']}: {r['note_decompiler_issue']} NoteDecompilerIssue, {r['il_comments']} IL comments")
lines += ["","## Interpretation",""]+[f"- {x}" for x in summary["limitations"]]
(out/"DECOMPILER-QUALITY-REPORT.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
print("\n".join(lines))
