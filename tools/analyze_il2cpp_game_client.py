#!/usr/bin/env python3
"""Index IL2CPP metadata by Unity assembly and expose game-client type/method leads."""
from __future__ import annotations
import csv, json, re, sys
from bisect import bisect_right
from pathlib import Path

root=Path(sys.argv[1] if len(sys.argv)>1 else "il2cpp-artifact")
out=Path(sys.argv[2] if len(sys.argv)>2 else "report")
out.mkdir(parents=True,exist_ok=True)
candidates=list(root.rglob("dump.cs"))
if not candidates: raise SystemExit(f"dump.cs not found under {root}")
dump=candidates[0]
text=dump.read_text(encoding="utf-8",errors="replace")
lines=text.splitlines()
image_pat=re.compile(r"^// Image \d+: (.+?) - (\d+)$")
images=[]
for line in lines:
    m=image_pat.match(line.strip())
    if m: images.append({"assembly":m.group(1),"start":int(m.group(2))})
images.sort(key=lambda x:x["start"])
starts=[x["start"] for x in images]
for i,item in enumerate(images):
    item["end"]=images[i+1]["start"] if i+1<len(images) else 2**31

type_pat=re.compile(r"// TypeDefIndex:\s*(\d+)")
namespace_pat=re.compile(r"^// Namespace:\s*(.*)$")
type_rows=[]
method_rows=[]
current_ns=""
type_matches=list(type_pat.finditer(text))
for ti,m in enumerate(type_matches):
    line_start=text.rfind("\n",0,m.start())+1
    next_line=text.find("\n",m.end())
    decl=text[line_start: next_line if next_line>=0 else len(text)].strip()
    idx=int(m.group(1))
    # Namespace is the closest preceding namespace marker.
    nspos=text.rfind("// Namespace:",0,line_start)
    ns=""
    if nspos>=0:
        nslineend=text.find("\n",nspos)
        nsline=text[nspos:nslineend if nslineend>=0 else len(text)]
        nm=namespace_pat.match(nsline.strip())
        if nm: ns=nm.group(1).strip()
    asm_i=bisect_right(starts,idx)-1
    assembly=images[asm_i]["assembly"] if asm_i>=0 and idx<images[asm_i]["end"] else "unknown"
    block_end=type_matches[ti+1].start() if ti+1<len(type_matches) else len(text)
    block=text[line_start:block_end]
    name_match=re.search(r"\b(?:class|struct|interface|enum|delegate)\s+([^\s:{]+)",decl)
    type_name=name_match.group(1) if name_match else decl
    base=""
    if name_match:
        tail=decl[name_match.end():]
        bm=re.search(r":\s*(.*?)\s*// TypeDefIndex",tail)
        if bm: base=bm.group(1).strip()
    methods_section=""
    mm=re.search(r"(?m)^\s*// Methods\s*$",block)
    if mm: methods_section=block[mm.end():]
    method_end=re.search(r"(?m)^\s*// (?:Nested Types|Events)\s*$",methods_section)
    if method_end: methods_section=methods_section[:method_end.start()]
    method_count=0
    native_count=0
    for rm in re.finditer(r"(?m)^\s*// RVA:\s*(\S+)(?:\s+Offset:\s*(\S+))?(?:\s+VA:\s*(\S+))?",methods_section):
        method_count+=1
        rva,offset,va=rm.group(1),rm.group(2) or "",rm.group(3) or ""
        if rva.startswith("0x"): native_count+=1
        after=methods_section[rm.end():]
        sig=next((x.strip() for x in after.splitlines() if x.strip() and not x.strip().startswith("//")), "")
        method_rows.append({"assembly":assembly,"type_index":idx,"namespace":ns,"type_name":type_name,
                            "method_signature":sig,"rva":rva,"offset":offset,"va":va})
    field_count=0
    fm=re.search(r"(?m)^\s*// Fields\s*$",block)
    if fm:
        ftext=block[fm.end():]
        fend=re.search(r"(?m)^\s*// (?:Properties|Methods|Events|Nested Types)\s*$",ftext)
        if fend: ftext=ftext[:fend.start()]
        field_count=sum(1 for x in ftext.splitlines() if ";" in x and not x.strip().startswith("//"))
    type_rows.append({"assembly":assembly,"type_index":idx,"namespace":ns,"type_name":type_name,
                      "declaration":decl,"base_type":base,"field_count":field_count,
                      "method_count":method_count,"native_method_count":native_count})

def write_csv(path,rows):
    if not rows:return
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
write_csv(out/"assembly-type-inventory.csv",type_rows)
write_csv(out/"assembly-method-rva-index.csv",method_rows)

focus_assemblies={"MT.FGClient.dll","Assembly-CSharp.dll","Assembly-CSharp-firstpass.dll",
                  "FallGuys.Player.Protocol.Client.dll","FallGuys.Gateway.Protocol.Client.dll",
                  "FallGuys.GeneratedProtocol.dll"}
focus_types=[r for r in type_rows if r["assembly"] in focus_assemblies]
keywords=re.compile(r"player|fallguy|round|game|level|camera|physics|movement|controller|match|obstacle|qualif|elimin|score|team|menu|lobby|network|episode|map|character|costume|animation|ragdoll|jump|dive|grab|gameplay|world|spawn|finish|race|party|bean|input|clientgame|gamestate|content",re.I)
gameplay=[r for r in focus_types if keywords.search(r["type_name"]+" "+r["namespace"]+" "+r["declaration"])]
gameplay_indexes={(r["assembly"],r["type_index"]) for r in gameplay}
gameplay_methods=[m for m in method_rows if (m["assembly"],m["type_index"]) in gameplay_indexes]
write_csv(out/"game-client-type-index.csv",gameplay)
write_csv(out/"game-client-method-rva-index.csv",gameplay_methods)

assembly_counts={}
for a in images:
    assembly_counts[a["assembly"]]=sum(1 for r in type_rows if r["assembly"]==a["assembly"])
focus_summary={a:assembly_counts.get(a,0) for a in sorted(focus_assemblies)}
high_value_terms=re.compile(r"ClientGameManager|ClientGameState|GameManager|ClientGameOverlayViewModel|ClientQualificationOverlayViewModel|GameStateEvents|PlayerUtils|PlayerController|FallGuy|Round|Episode|Matchmaking|MainMenu|Prefab_UI_Lobby|Prefab_UI_Round|GamefuelContent|CharacterCustomiser|Physics|Movement|Camera|Spawn",re.I)
high_value=[r for r in gameplay if high_value_terms.search(r["type_name"])]
summary={
 "status":"ASSEMBLY_AWARE_IL2CPP_GAME_CLIENT_INDEX_COMPLETE",
 "dump_path":str(dump),"dump_bytes":dump.stat().st_size,
 "assembly_count":len(images),"total_type_declarations":len(type_rows),
 "total_method_rva_entries":len(method_rows),
 "focus_assembly_type_counts":focus_summary,
 "focus_assembly_type_total":len(focus_types),
 "gameplay_related_type_candidates":len(gameplay),
 "gameplay_related_method_entries":len(gameplay_methods),
 "high_value_type_candidates":[{"assembly":r["assembly"],"type_index":r["type_index"],"namespace":r["namespace"],
                                "type_name":r["type_name"],"methods":r["method_count"],"native_methods":r["native_method_count"]}
                               for r in high_value],
 "limitations":[
  "This report indexes IL2CPP metadata and native method addresses; it does not restore original editable C# source.",
  "A native RVA is a location reference into the Windows GameAssembly binary, not a recovered method body.",
  "Type names and signatures are strong discovery leads but do not establish exact runtime behavior.",
  "Cpp2IL method-body recovery is a separate approximate step and must be validated independently.",
  "Protocol/client service declarations do not prove that the original backend is available or can be reused."
 ]
}
(out/"game-client-index-summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
lines=["# Fall Guys game-client IL2CPP index","",
 f"- Status: **{summary['status']}**",f"- IL2CPP image/assembly records: **{len(images)}**",
 f"- Total type declarations: **{len(type_rows)}**",f"- Total method RVA entries: **{len(method_rows)}**",
 f"- Focus-assembly type declarations: **{len(focus_types)}**",
 f"- Gameplay-related type candidates: **{len(gameplay)}**",
 f"- Gameplay-related method RVA entries: **{len(gameplay_methods)}**","",
 "## Key assemblies",""]
for a,n in focus_summary.items(): lines.append(f"- {a}: {n} types")
lines += ["","## High-value game-client classes",""]
for r in high_value:
 lines.append(f"- {r['assembly']} — {r['type_name']} (TypeDefIndex {r['type_index']}, {r['method_count']} methods, {r['native_method_count']} native RVAs)")
lines += ["","## Accuracy boundaries",""]+[f"- {x}" for x in summary["limitations"]]
(out/"GAME-CLIENT-IL2CPP-INDEX.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
print("\n".join(lines[:120]))
