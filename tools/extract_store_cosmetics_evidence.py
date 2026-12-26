#!/usr/bin/env python3
"""Evidence-only extractor for the original Fall Guys store, cosmetics and CMS systems."""
from __future__ import annotations
import argparse, json, re
from pathlib import Path

TARGETS = [
    "StoreManagerViewModel", "StoreRemoteService", "SteamStoreRemoteService",
    "StoreService", "StoreSectionViewModel", "StoreItemSlot",
    "StoreItemViewModel", "StoreRemainingTimeViewModel", "StoreKudosManager",
    "StorePurchaseUIViewModel", "StoreTweenMenu", "StoreTweenItem",
    "GamefuelContentService", "PlayerCosmeticsService", "OutfitMenuViewModel",
    "CostumeMenuOptionViewModel", "CostumeMenuVisualsHandler",
    "CosmeticsCollectionItemHandler", "BaseCosmeticItemHandler",
    "UpperCostumePieceItemHandler", "LowerCostumePieceItemHandler",
    "MonolithicCostumeItemHandler", "StoreDtoExtensions",
    "CMSStoreBundlesData", "CMSStoreBundlesSchema",
    "GetCosmeticsCollectionQuery", "CosmeticsCollectionDto",
    "CurrencyDefinition", "StoreCategory",
]
METHOD = re.compile(r"^Method: (.+)$", re.M)
DECL = re.compile(r"(?m)^\s*(?:(?:public|private|protected|internal|static|virtual|override|unsafe|async|extern|new|sealed|abstract|readonly)\s+)+[^;={}]+\([^;{}]*\)\s*(?:\{|=>)")
ISSUES = ("NoteDecompilerIssue", "NotImplementedException", "throw null")

def method_blocks(text):
    hits=list(METHOD.finditer(text))
    for i,m in enumerate(hits):
        yield m.group(1).strip(), text[m.end():hits[i+1].start() if i+1<len(hits) else len(text)].strip()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--csharp",type=Path,required=True)
    ap.add_argument("--isil",type=Path,required=True)
    ap.add_argument("--out",type=Path,required=True)
    a=ap.parse_args()
    if not a.csharp.is_dir() or not a.isil.is_dir():
        raise SystemExit("Both recovered C# and ISIL directories are required")
    a.out.mkdir(parents=True,exist_ok=True)
    srcdir=a.out/"decompiled-source"; srcdir.mkdir(exist_ok=True)
    rows=[]; selected=[]; missing=[]
    cs_files=list(a.csharp.rglob("*.cs"))
    for typ in TARGETS:
        cs_matches=[p for p in cs_files if p.stem==typ]
        il_matches=list(a.isil.rglob(typ+".txt"))
        if not cs_matches: missing.append(typ+":CSharp")
        if not il_matches: missing.append(typ+":ISIL")
        for idx,p in enumerate(cs_matches):
            raw=p.read_text(encoding="utf-8",errors="replace")
            outname=typ+(f"-{idx+1}" if len(cs_matches)>1 else "")+".cs"
            (srcdir/outname).write_text(raw,encoding="utf-8")
            rows.append({"type":typ,"evidence":"decompiled_csharp","path":p.as_posix(),
                         "bytes":len(raw.encode()),"decompiler_issue_markers":sum(raw.count(x) for x in ISSUES),
                         "declared_method_signatures":len(DECL.findall(raw))})
        for p in il_matches:
            raw=p.read_text(encoding="utf-8",errors="replace")
            methods=list(method_blocks(raw))
            for sig,body in methods:
                selected.append({"type":typ,"signature":sig,"has_disassembly":"Disassembly:" in body,
                                 "has_isil":"ISIL:" in body,"body":body})
            rows.append({"type":typ,"evidence":"native_disassembly_and_isil","path":p.as_posix(),
                         "bytes":len(raw.encode()),"method_blocks":len(methods),
                         "methods_with_isil":sum("ISIL:" in b for _,b in methods)})
    report=["# Original Fall Guys store and cosmetics evidence dossier","",
            "**Evidence extraction only. This is not reconstructed C#, a backend, or a playable build.**","",
            "The supplied Windows x64 IL2CPP client contains explicit store, cosmetics, currency and CMS systems. The sections below preserve the decompiled source files and native-disassembly/ISIL method bodies for review. Decompiler issue markers are counted and must be resolved before compilation.","",
            "## Inventory",""]
    for r in rows:
        report.append("- **{}** — {}; {}; {}".format(r["type"],r["evidence"],r["path"],
                       ", ".join("{}: {}".format(k,v) for k,v in r.items() if k not in ("type","evidence","path"))))
    report += ["","## Native method dossiers",""]
    for item in selected:
        report += ["### {}.{}".format(item["type"],item["signature"]),"","ISIL / native evidence:","",item["body"],""]
    if missing:
        report += ["## Missing evidence files",""]+["- "+x for x in missing]
    (a.out/"STORE-COSMETICS-EVIDENCE.md").write_text("\n".join(report),encoding="utf-8")
    summary={"status":"STORE_AND_COSMETICS_EVIDENCE_EXTRACTED_NOT_RECONSTRUCTED",
             "target_types":len(TARGETS),"evidence_records":len(rows),
             "decompiled_source_files":sum(r["evidence"]=="decompiled_csharp" for r in rows),
             "isil_type_files":sum(r["evidence"]=="native_disassembly_and_isil" for r in rows),
             "native_method_bodies":len(selected),"missing_evidence":missing,
             "key_systems":["StoreRemoteService refresh/update loops and store queries",
                            "StoreItemSlot expiration metadata and refresh",
                            "StoreRemainingTimeViewModel countdown display",
                            "StoreManagerViewModel purchase flow",
                            "GamefuelContentService CMS content download/cache",
                            "PlayerCosmeticsService and outfit/loadout management"],
             "limitations":["Cpp2IL/ILSpy C# is approximate and contains unresolved decompiler issues",
                            "ISIL/native disassembly is evidence, not original C#",
                            "store inventory/rotation may depend on live CMS/backend responses and server time",
                            "no server credentials or authoritative live store data are present in the Windows client archive",
                            "no Unity Editor compilation, online service integration, gameplay test or APK build is performed"]}
    (a.out/"store-cosmetics-summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print(json.dumps(summary,indent=2))
if __name__=="__main__": main()
