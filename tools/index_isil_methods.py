#!/usr/bin/env python3
"""Index Cpp2IL ISIL and native disassembly method blocks."""
from __future__ import annotations
import csv,json,re,sys
from collections import Counter
from pathlib import Path
root=Path(sys.argv[1] if len(sys.argv)>1 else "isil-artifact")
out=Path(sys.argv[2] if len(sys.argv)>2 else "report")
out.mkdir(parents=True,exist_ok=True)
base=root/"isil-output"/"IsilDump"
if not base.is_dir():
    candidates=list(root.rglob("IsilDump"))
    if not candidates: raise SystemExit(f"IsilDump directory not found under {root}")
    base=candidates[0]
rows=[]
for p in sorted(base.rglob("*.txt")):
    try: text=p.read_text(encoding="utf-8",errors="replace")
    except OSError: continue
    matches=list(re.finditer(r"(?m)^Method:\s*(.+)$",text))
    assembly=p.relative_to(base).parts[0] if p.relative_to(base).parts else "unknown"
    type_name=p.stem.split("_NestedType_")[0]
    for i,m in enumerate(matches):
        start=m.start()
        end=matches[i+1].start() if i+1<len(matches) else len(text)
        block=text[start:end]
        sig=m.group(1).strip()
        dis=re.search(r"(?ms)^Disassembly:\s*\n(.*?)(?=^ISIL:\s*$|\Z)",block)
        il=re.search(r"(?ms)^ISIL:\s*\n(.*)\Z",block)
        dis_text=dis.group(1) if dis else ""
        il_text=il.group(1) if il else ""
        native_lines=[x.strip() for x in dis_text.splitlines() if x.strip() and not x.strip().startswith("call 000")]
        il_lines=[x for x in il_text.splitlines() if re.match(r"^\s*\d+\s+",x)]
        rows.append({
          "assembly":assembly,"type_file":p.relative_to(base).as_posix(),"type_name":type_name,
          "method_signature":sig,"has_native_disassembly":bool(dis_text.strip()),
          "native_instruction_lines":len(native_lines),"has_isil":bool(il_text.strip()),
          "isil_instruction_count":len(il_lines),"isil_nop_count":sum(bool(re.search(r"\bNop\b",x)) for x in il_lines),
          "contains_unknown_call":("Unknown" in il_text or "unknown" in il_text)
        })
fields=list(rows[0].keys()) if rows else ["assembly","type_file","type_name","method_signature","has_native_disassembly","native_instruction_lines","has_isil","isil_instruction_count","isil_nop_count","contains_unknown_call"]
with (out/"isil-method-index.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
keywords=re.compile(r"player|fallguy|round|game|level|camera|physics|movement|controller|match|obstacle|qualif|elimin|score|team|menu|lobby|network|episode|map|character|costume|animation|ragdoll|jump|dive|grab|gameplay|world|spawn|finish|race|party|bean|input|seesaw|tiptoe|hoop|tailtag|rollout|blockparty|door|egg|wallguys|jumpclub|showdown|fallball",re.I)
focus_assemblies={"MT.FGClient","TheMultiplayerGuys.FGCommon","Assembly-CSharp","Assembly-CSharp-firstpass",
                  "FallGuys.Player.Protocol.Client","FallGuys.Gateway.Protocol.Client","FallGuys.GeneratedProtocol"}
focus=[r for r in rows if r["assembly"] in focus_assemblies and keywords.search(r["type_name"]+" "+r["method_signature"])]
rounds=[r for r in focus if re.search(r"seesaw|tiptoe|hoop|tailtag|rollout|blockparty|door|egg|wallguys|jumpclub|showdown|fallball|fruit|slime|hoard|hex|mountain|whirly|dizzy|parade",r["type_name"]+" "+r["method_signature"],re.I)]
for name,data in [("gameplay-method-index.csv",focus),("round-specific-method-index.csv",rounds)]:
 with (out/name).open("w",newline="",encoding="utf-8") as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(data)
per_assembly=Counter(r["assembly"] for r in rows)
summary={
 "status":"ISIL_METHOD_INDEX_COMPLETE",
 "isil_text_files":len(list(base.rglob("*.txt"))),
 "method_blocks":len(rows),
 "methods_with_native_disassembly":sum(r["has_native_disassembly"] for r in rows),
 "methods_with_isil":sum(r["has_isil"] for r in rows),
 "total_isil_instructions":sum(r["isil_instruction_count"] for r in rows),
 "gameplay_method_candidates":len(focus),
 "round_specific_method_candidates":len(rounds),
 "methods_by_assembly":dict(per_assembly),
 "largest_gameplay_method_bodies":[{"assembly":r["assembly"],"type":r["type_name"],"method":r["method_signature"],"isil_instructions":r["isil_instruction_count"]}
                                   for r in sorted(focus,key=lambda x:x["isil_instruction_count"],reverse=True)[:100]],
 "limitations":[
  "ISIL is an intermediate representation and native disassembly, not original C# source.",
  "Nop instructions and unknown calls can indicate incomplete analysis or preserved control-flow slots.",
  "A method listing does not prove the recovered behavior is semantically exact.",
  "Critical methods must be compared with the C# output and original runtime behavior."
 ]
}
(out/"isil-index-summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
lines=["# Cpp2IL ISIL method index","",f"- ISIL text files: **{summary['isil_text_files']}**",
 f"- Method blocks: **{len(rows)}**",f"- Methods with native disassembly: **{summary['methods_with_native_disassembly']}**",
 f"- Methods with ISIL: **{summary['methods_with_isil']}**",f"- Total ISIL instruction rows: **{summary['total_isil_instructions']}**",
 f"- Gameplay method candidates: **{len(focus)}**",f"- Round-specific method candidates: **{len(rounds)}**","",
 "## Methods with largest recovered ISIL bodies",""]
for r in summary["largest_gameplay_method_bodies"][:60]:
 lines.append(f"- {r['assembly']} / {r['type']}: {r['method']} ({r['isil_instructions']} ISIL rows)")
lines += ["","## Limitations",""]+[f"- {x}" for x in summary["limitations"]]
(out/"ISIL-METHOD-INDEX.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
print("\n".join(lines[:100]))
