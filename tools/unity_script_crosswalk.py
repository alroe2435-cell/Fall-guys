#!/usr/bin/env python3
"""Evidence-only join of Unity MonoBehaviour references to recovered C# assemblies/types."""
from __future__ import annotations
import argparse, csv, json, re, struct
from collections import Counter, defaultdict
from pathlib import Path

HEADER = re.compile(r"^--- !u!(\d+) &(\-?\d+)", re.M)
GUID_LINE = re.compile(r"^guid:\s*([0-9a-fA-F]{32})\s*$", re.M)
SCRIPT_REF = re.compile(r"m_Script:\s*\{[^}]*fileID:\s*(-?\d+)[^}]*guid:\s*([0-9a-fA-F]{32})", re.S)
NAME = re.compile(r"^  m_Name:\s*(.*)$", re.M)
GAME_OBJECT_REF = re.compile(r"m_GameObject:\s*\{[^}]*fileID:\s*(-?\d+)", re.S)
CLASS_DECL = re.compile(r"\b(class|struct|interface|enum)\s+([A-Za-z_][A-Za-z0-9_]*)(?:\s*<([^>{}]*)>)?")
NAMESPACE = re.compile(r"^\s*namespace\s+([A-Za-z_][A-Za-z0-9_.]*)", re.M)
ASSEMBLY = re.compile(r"<AssemblyName>(.*?)</AssemblyName>", re.S)

def blocks(text):
    hits=list(HEADER.finditer(text))
    for i,h in enumerate(hits):
        yield int(h.group(1)), h.group(2), text[h.start():hits[i+1].start() if i+1<len(hits) else len(text)]


def _md4(data: bytes) -> bytes:
    """Small RFC 1320 MD4 implementation for Unity's managed-DLL MonoScript IDs."""
    message = bytearray(data)
    bit_length = (len(message) * 8) & 0xffffffffffffffff
    message.append(0x80)
    while len(message) % 64 != 56:
        message.append(0)
    message.extend(struct.pack("<Q", bit_length))
    mask = 0xffffffff

    def rol(value, count):
        value &= mask
        return ((value << count) | (value >> (32 - count))) & mask

    a0, b0, c0, d0 = 0x67452301, 0xefcdab89, 0x98badcfe, 0x10325476
    for offset in range(0, len(message), 64):
        x = struct.unpack("<16I", message[offset:offset + 64])
        a, b, c, d = a0, b0, c0, d0
        def f(x, y, z): return (x & y) | (~x & z)
        def g(x, y, z): return (x & y) | (x & z) | (y & z)
        def h(x, y, z): return x ^ y ^ z
        # Round 1
        for i in range(16):
            k = i
            shift = (3, 7, 11, 19)[i % 4]
            if i % 4 == 0: a = rol(a + f(b, c, d) + x[k], shift)
            elif i % 4 == 1: d = rol(d + f(a, b, c) + x[k], shift)
            elif i % 4 == 2: c = rol(c + f(d, a, b) + x[k], shift)
            else: b = rol(b + f(c, d, a) + x[k], shift)
        # Round 2
        order = (0, 4, 8, 12, 1, 5, 9, 13, 2, 6, 10, 14, 3, 7, 11, 15)
        for i, k in enumerate(order):
            shift = (3, 5, 9, 13)[i % 4]
            if i % 4 == 0: a = rol(a + g(b, c, d) + x[k] + 0x5a827999, shift)
            elif i % 4 == 1: d = rol(d + g(a, b, c) + x[k] + 0x5a827999, shift)
            elif i % 4 == 2: c = rol(c + g(d, a, b) + x[k] + 0x5a827999, shift)
            else: b = rol(b + g(c, d, a) + x[k] + 0x5a827999, shift)
        # Round 3
        order = (0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15)
        for i, k in enumerate(order):
            shift = (3, 9, 11, 15)[i % 4]
            if i % 4 == 0: a = rol(a + h(b, c, d) + x[k] + 0x6ed9eba1, shift)
            elif i % 4 == 1: d = rol(d + h(a, b, c) + x[k] + 0x6ed9eba1, shift)
            elif i % 4 == 2: c = rol(c + h(d, a, b) + x[k] + 0x6ed9eba1, shift)
            else: b = rol(b + h(c, d, a) + x[k] + 0x6ed9eba1, shift)
        a0 = (a0 + a) & mask
        b0 = (b0 + b) & mask
        c0 = (c0 + c) & mask
        d0 = (d0 + d) & mask
    return struct.pack("<4I", a0, b0, c0, d0)


def unity_dll_script_file_id(namespace: str, metadata_name: str) -> int:
    """Compute Unity's deterministic MonoScript local ID for a type in a DLL."""
    payload = b"s\x00\x00\x00" + namespace.encode("utf-8") + metadata_name.encode("utf-8")
    return struct.unpack("<i", _md4(payload)[:4])[0]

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
    fileid_index=defaultdict(list)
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
        for kind,name,generic_args in CLASS_DECL.findall(s):
            if "<" in name or ">" in name:
                continue
            metadata_name=name
            if generic_args:
                arity=len([x for x in generic_args.split(",") if x.strip()])
                metadata_name=f"{name}`{arity}"
            file_id=unity_dll_script_file_id(namespace,metadata_name)
            candidate={"name":name,"metadata_name":metadata_name,"namespace":namespace,
                       "assembly":assembly,"source":p.as_posix(),"unity_file_id":file_id}
            type_index[name].append(candidate)
            fileid_index[(assembly,file_id)].append(candidate)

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
            exact_candidates=fileid_index.get((asset_stem,int(script_file_id)),[]) if is_managed_assembly else type_index.get(asset_stem,[])
            if is_managed_assembly and exact_candidates:
                status="dll_fileid_exact_type_match"
            elif is_managed_assembly and assembly_candidates:
                status="assembly_resolved_fileid_no_type_match"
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
            candidates=exact_candidates
            records.append({"container":p.relative_to(a.unity).as_posix(),
                 "component_file_id":fid,"game_object":owner_name,
                 "script_file_id":script_file_id,"script_guid":guid,
                 "script_asset_path":script_path,"assembly_name":asset_stem if is_managed_assembly else "",
                 "match_status":status,"recovered_type_candidates":len(candidates),
                 "candidate_type_names":";".join(sorted({x["name"] for x in candidates})[:40]),
                 "candidate_namespaces":";".join(sorted({x["namespace"] for x in candidates})[:40]),
                 "candidate_assemblies":";".join(sorted({x["assembly"] for x in candidates})),
                 "candidate_source_files":";".join(sorted({x["source"] for x in candidates})[:12]),
                 "candidate_unity_file_ids":";".join(str(x["unity_file_id"]) for x in candidates[:40])})
    def write_csv(path,rows):
        if not rows: path.write_text("",encoding="utf-8"); return
        with path.open("w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    write_csv(a.out/"unity-monobehaviour-script-crosswalk.csv",records)
    write_csv(a.out/"script-guid-usage.csv",[{"script_guid":g,"asset_path":guid_to_path.get(g,""),"serialized_component_references":n} for g,n in usage.most_common()])
    write_csv(a.out/"assembly-type-inventory.csv",[{"assembly":asm,"recovered_type_count":len(ts),"type_names":";".join(sorted({x["name"] for x in ts})),"unity_file_ids":";".join(str(x["unity_file_id"]) for x in ts)} for asm,ts in sorted(types_by_assembly.items())])
    unmatched=[{k:r[k] for k in ("container","game_object","script_guid","script_asset_path","script_file_id","match_status")}
               for r in records if r["match_status"] not in ("dll_fileid_exact_type_match","script_asset_and_type_name_match")]
    summary={"status":"EVIDENCE_CROSSWALK_COMPLETE_NOT_UNITY_VALIDATED",
             "unity_script_meta_guids":len(guid_to_path),"recovered_csharp_files_scanned":len(cs_files),
             "recovered_type_names":len(type_index),"serialized_monobehaviour_components":serialized,
             "components_with_script_guid":len(records),"unique_script_guids_referenced":len(usage),
             "components_with_exact_dll_fileid_type_match":statuses.get("dll_fileid_exact_type_match",0),
             "components_by_match_status":dict(statuses),
             "exact_identity_method":"signed_int32_le(MD4(b's\\x00\\x00\\x00' + UTF8(namespace + metadata_type_name))[0:4]); generic metadata names retain backtick arity.",
             "unmatched_script_references":unmatched,
             "assembly_references":{asm:{"component_references":count,"recovered_type_candidates":len(types_by_assembly.get(asm,[]))} for asm,count in assembly_usage.most_common()},
             "limitations":["An exact DLL fileID hash match identifies the serialized MonoScript type; it does not prove that decompiled method bodies are correct or that the component works at runtime.",
                            "Any unmatched script reference is reported explicitly; no class-name guess is substituted.",
                            "Cpp2IL/ILSpy C# is decompiled approximation, not original source.",
                            "Unity Editor import, compilation, gameplay and Android builds are not tested."]}
    (a.out/"script-crosswalk-summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print(json.dumps(summary,indent=2))
if __name__=="__main__": main()
