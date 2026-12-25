#!/usr/bin/env python3
"""Correlate Unity serialized MonoBehaviour script GUIDs with recovered IL2CPP C# types."""
from __future__ import annotations
import argparse, csv, json, re
from collections import Counter, defaultdict
from pathlib import Path

HEADER = re.compile(r"^--- !u!(\d+) &(\-?\d+)", re.M)
GUID_LINE = re.compile(r"^guid:\s*([0-9a-fA-F]{32})\s*$", re.M)
SCRIPT_REF = re.compile(r"m_Script:\s*\{[^}]*guid:\s*([0-9a-fA-F]{32})", re.S)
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
                am=ASSEMBLY.search(ps); assembly=am.group(1) if am else projfile.stem
                break
            if assembly: break
        for kind,name in CLASS_DECL.findall(s):
            type_index[name].append({"namespace":namespace,"assembly":assembly,"source":p.as_posix()})

    records=[]; usage=Counter(); unresolved=Counter()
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
            guid=sm.group(1).lower(); script_path=guid_to_path.get(guid,"")
            base=Path(script_path).stem if script_path else ""
            candidates=type_index.get(base,[]) if base else []
            if script_path and candidates: status="guid_path_and_type_name_match"
            elif script_path: status="guid_resolved_type_not_found"
            elif candidates: status="type_name_only_no_guid_path"
            else: status="unresolved"
            owner=GAME_OBJECT_REF.search(chunk)
            goid=owner.group(1) if owner else ""
            owner_name=component_owner.get(fid,go_names.get(goid,""))
            usage[guid]+=1
            if status!="guid_path_and_type_name_match": unresolved[status]+=1
            records.append({"container":p.relative_to(a.unity).as_posix(),"component_file_id":fid,
                 "game_object":owner_name,"script_guid":guid,"script_asset_path":script_path,
                 "script_class_candidate":base,"match_status":status,
                 "recovered_type_candidates":len(candidates),
                 "candidate_namespaces":";".join(sorted({x["namespace"] for x in candidates})),
                 "candidate_assemblies":";".join(sorted({x["assembly"] for x in candidates})),
                 "candidate_source_files":";".join(x["source"] for x in candidates[:8])})
    def write_csv(path,rows):
        if not rows: path.write_text("",encoding="utf-8"); return
        with path.open("w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    write_csv(a.out/"unity-monobehaviour-script-crosswalk.csv",records)
    write_csv(a.out/"script-guid-usage.csv",[{"script_guid":g,"asset_path":guid_to_path.get(g,""),"serialized_component_references":n} for g,n in usage.most_common()])
    summary={"status":"EVIDENCE_CROSSWALK_COMPLETE_NOT_UNITY_VALIDATED",
             "unity_script_meta_guids":len(guid_to_path),"recovered_csharp_files_scanned":len(cs_files),
             "recovered_type_names":len(type_index),"serialized_monobehaviour_components":serialized,
             "components_with_script_guid":len(records),"unique_script_guids_referenced":len(usage),
             "guid_path_and_type_name_match":sum(r["match_status"]=="guid_path_and_type_name_match" for r in records),
             "guid_resolved_type_not_found":unresolved["guid_resolved_type_not_found"],
             "type_name_only_no_guid_path":unresolved["type_name_only_no_guid_path"],
             "unresolved_script_guid":unresolved["unresolved"],
             "limitations":["Cpp2IL/ILSpy C# is decompiled approximation, not original source.",
                            "A script GUID path or matching class name is not proof of correct runtime semantics.",
                            "Namespace/assembly candidate joins may be ambiguous; inspect CSV rows before editing.",
                            "Unity Editor import, compile, gameplay and platform builds are not tested."]}
    (a.out/"script-crosswalk-summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print(json.dumps(summary,indent=2))
if __name__=="__main__": main()
