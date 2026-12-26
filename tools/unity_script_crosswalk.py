#!/usr/bin/env python3
"""Evidence-only join of Unity MonoBehaviour references to recovered C# assemblies/types."""
from __future__ import annotations
import argparse, csv, json, re
from collections import Counter, defaultdict
from pathlib import Path

HEADER = re.compile(r"^--- !u!(\d+) &(\-?\d+)", re.M)
GUID_LINE = re.compile(r"^guid:\s*([0-9a-fA-F]{32})\s*$", re.M)
SCRIPT_REF = re.compile(r"m_Script:\s*\{[^}]*fileID:\s*(-?\d+)[^}]*guid:\s*([0-9a-fA-F]{32})", re.S)
NAME = re.compile(r"^  m_Name:\s*(.*)$", re.M)
GAME_OBJECT_REF = re.compile(r"m_GameObject:\s*\{[^}]*fileID:\s*(-?\d+)", re.S)
CLASS_DECL = re.compile(r"\b(class|struct|interface|enum)\s+([A-Za-z_][A-Za-z0-9_]*)")
NAMESPACE = re.compile(r"^\s*namespace\s+([A-Za-z_][A-Za-z0-9_.]*)", re.M)
ASSEMBLY = re.compile(r"<AssemblyName>(.*?)</AssemblyName>", re.S)

def blocks(text):
    hits=list(HEADER.finditer(text))
    for i,h in enumerate(hits):
        yield int(h.group(1)), h.group(2), text[h.start():hits[i+1].start() if i+1<len(hits) else len(text)]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--unity",required=True,type=Path)
    ap.add_argument("--csharp",required=True,type=Path)
    ap.add_argument("--out",required=True,type=Path)
    a=ap.parse_args()
    assets=a.unity/"Assets"
    if not assets.is_dir(): raise SystemExit(f"Missing Unity Assets directory: {assets}")
    a.out.mkdir(parents=True,exist_ok=True)

    guid_to_path={}
    for meta in assets.rglob("*.meta"):
        try: s=meta.read_text(errors="ignore")
        except OSError: continue
        m=GUID_LINE.search(s)
        if m: guid_to_path[m.group(1).lower()]=meta.with_suffix("").relative_to(a.unity).as_posix()

    type_index=defaultdict(list)
    cs_files=list(a.csharp.rglob("*.cs"))
    for p in cs_files:
        try: s=p.read_text(encoding="utf-8",errors="replace")
        except OSError: continue
        ns=NAMESPACE.search(s); namespace=ns.group(1) if ns else ""
        assembly=""
        for parent in p.parents:
            for projfile in parent.glob("*.csproj"):
                try: ps=projfile.read_text(errors="ignore")
                except OSError: continue
                am=ASSEMBLY.search(ps); assembly=am.group(1).strip() if am else projfile.stem
                break
            if assembly: break
        if not assembly:
            # ILSpy writes each assembly beneath a directory named after that assembly.
            assembly=p.parent.name
        for kind,name in CLASS_DECL.findall(s):
            type_index[name].append({"name":name,"namespace":namespace,"assembly":assembly,"source":p.as_posix()})

    types_by_assembly=defaultdict(list)
    for name, candidates in type_index.items():
        for candidate in candidates:
            types_by_assembly[candidate["assembly"]].append({"name":name,**candidate})

    records=[]; usage=Counter(); statuses=Counter(); assembly_usage=Counter()
    serialized=0
    containers=list(assets.rglob("*.unity"))+list(assets.rglob("*.prefab"))
    for p in containers:
        try: content=p.read_text(encoding="utf-8",errors="replace")
        except OSError: continue
        parsed=list(blocks(content)); go_names={}
        for cid,fid,chunk in parsed:
            if cid==1:
                nm=NAME.search(chunk)
                go_names[fid]=nm.group(1).strip() if nm else ""
        component_owner={}
        for cid,fid,chunk in parsed:
            if cid==1:
                for comp in re.findall(r"component:\s*\{[^}]*fileID:\s*(-?\d+)",chunk):
                    component_owner[comp]=go_names.get(fid,"")
        for cid,fid,chunk in parsed:
            if cid!=114: continue
            serialized+=1
            sm=SCRIPT_REF.search(chunk)
            if not sm: continue
            script_file_id=sm.group(1)
            guid=sm.group(2).lower()
            script_path=guid_to_path.get(guid,"")
            asset_stem=Path(script_path).stem if script_path else ""
            is_managed_assembly=bool(script_path and Path(script_path).suffix.lower()==".dll")
            assembly_candidates=types_by_assembly.get(asset_stem,[]) if is_managed_assembly else []
            exact_candidates=type_index.get(asset_stem,[]) if not is_managed_assembly else []
            if is_managed_assembly and assembly_candidates:
                status="assembly_resolved_type_candidates_need_monoscript_identity"
            elif is_managed_assembly:
                status="assembly_resolved_no_recovered_type_index"
            elif script_path and exact_candidates:
                status="script_asset_and_type_name_match"
            elif script_path:
                status="script_asset_resolved_type_not_found"
            else:
                status="unresolved_script_guid"
            owner=GAME_OBJECT_REF.search(chunk)
            goid=owner.group(1) if owner else ""
            owner_name=component_owner.get(fid,go_names.get(goid,""))
            usage[guid]+=1; statuses[status]+=1
            if is_managed_assembly: assembly_usage[asset_stem]+=1
            candidates=assembly_candidates if is_managed_assembly else exact_candidates
            records.append({"container":p.relative_to(a.unity).as_posix(),
                 "component_file_id":fid,"game_object":owner_name,
                 "script_file_id":script_file_id,"script_guid":guid,
                 "script_asset_path":script_path,"assembly_name":asset_stem if is_managed_assembly else "",
                 "match_status":status,"recovered_type_candidates":len(candidates),
                 "candidate_type_names":";".join(sorted({x["name"] for x in candidates})[:40]),
                 "candidate_namespaces":";".join(sorted({x["namespace"] for x in candidates})[:40]),
                 "candidate_assemblies":";".join(sorted({x["assembly"] for x in candidates})),
                 "candidate_source_files":";".join(sorted({x["source"] for x in candidates})[:12])})
    def write_csv(path,rows):
        if not rows: path.write_text("",encoding="utf-8"); return
        with path.open("w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    write_csv(a.out/"unity-monobehaviour-script-crosswalk.csv",records)
    write_csv(a.out/"script-guid-usage.csv",[{"script_guid":g,"asset_path":guid_to_path.get(g,""),"serialized_component_references":n} for g,n in usage.most_common()])
    write_csv(a.out/"assembly-type-inventory.csv",[{"assembly":asm,"recovered_type_count":len(ts),"type_names":";".join(sorted({x["name"] for x in ts}))} for asm,ts in sorted(types_by_assembly.items())])
    summary={"status":"EVIDENCE_CROSSWALK_COMPLETE_NOT_UNITY_VALIDATED",
             "unity_script_meta_guids":len(guid_to_path),"recovered_csharp_files_scanned":len(cs_files),
             "recovered_type_names":len(type_index),"serialized_monobehaviour_components":serialized,
             "components_with_script_guid":len(records),"unique_script_guids_referenced":len(usage),
             "components_by_match_status":dict(statuses),
             "assembly_references":{asm:{"component_references":count,"recovered_type_candidates":len(types_by_assembly.get(asm,[]))} for asm,count in assembly_usage.most_common()},
             "limitations":["Unity MonoBehaviour references to managed DLLs identify an assembly plus a script fileID; assembly-level type lists are candidates, not exact component-to-class matches.",
                            "The script fileID is preserved for a later join against Unity MonoScript/type metadata; this report does not guess its meaning.",
                            "Cpp2IL/ILSpy C# is decompiled approximation, not original source.",
                            "Unity Editor import, compilation, gameplay and Android builds are not tested."]}
    (a.out/"script-crosswalk-summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print(json.dumps(summary,indent=2))
if __name__=="__main__": main()
