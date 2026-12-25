#!/usr/bin/env python3
"""Build a whole-project GUID, script, prefab hierarchy and dependency crosswalk."""
from __future__ import annotations
import csv, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else "extracted")
out = Path(sys.argv[2] if len(sys.argv) > 2 else "report")
if not (root / "Assets").is_dir():
    candidates = [p for p in root.rglob("Assets") if (p.parent / "ProjectSettings").is_dir() and (p.parent / "Packages").is_dir()]
    if not candidates: raise SystemExit("Could not locate an exported Unity project root containing Assets, ProjectSettings and Packages.")
    root = candidates[0].parent
assets = root / "Assets"
out.mkdir(parents=True, exist_ok=True)
TEXT_EXTS = {".unity",".prefab",".asset",".mat",".anim",".controller",".overridecontroller",".meta",".shader",".compute",".cginc",".json",".txt"}
HEADER = re.compile(r"^--- !u!(\d+) &(-?\d+)", re.M)
GUID = re.compile(r"\bguid:\s*([0-9a-fA-F]{32})")
SCRIPT_GUID = re.compile(r"m_Script:\s*\{[^}]*guid:\s*([0-9a-fA-F]{32})")
BUILTIN_GUIDS = {"0000000000000000f000000000000000", "0000000000000000e000000000000000"}
FILEID = re.compile(r"fileID:\s*(-?\d+)")
CLASS = {1:"GameObject",4:"Transform",20:"Camera",23:"MeshRenderer",33:"MeshFilter",54:"Rigidbody",65:"BoxCollider",82:"AudioSource",95:"Animator",108:"Light",114:"MonoBehaviour",135:"SphereCollider",136:"CapsuleCollider",137:"SkinnedMeshRenderer",198:"ParticleSystem",199:"ParticleSystemRenderer",212:"SpriteRenderer",222:"CanvasRenderer",223:"Canvas",224:"RectTransform",225:"CanvasGroup"}
def rel(p): return p.relative_to(root).as_posix()
def field(text, name):
    m = re.search(r"^\s*" + re.escape(name) + r":\s*(.*)$", text, re.M)
    return m.group(1).strip() if m else ""
def ref_ids(block):
    return [int(x) for x in re.findall(r"fileID:\s*(-?\d+)", block)]
def write_csv(path, rows, fields=None):
    if not rows and not fields: return
    names = fields or list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=names); w.writeheader(); w.writerows(rows)

files = sorted(p for p in assets.rglob("*") if p.is_file())
meta_guid = {}
for p in files:
    if p.suffix == ".meta":
        m = re.search(r"^guid:\s*([0-9a-fA-F]{32})\s*$", p.read_text(errors="ignore"), re.M)
        if m: meta_guid[m.group(1).lower()] = rel(p.with_suffix(""))
serialized = {}
for p in files:
    if p.suffix.lower() in TEXT_EXTS and p.suffix != ".meta":
        try: serialized[p] = p.read_text(encoding="utf-8", errors="replace")
        except OSError: pass

asset_rows=[]
for p in files:
    asset_rows.append({"path":rel(p),"extension":p.suffix.lower() or "[none]","bytes":p.stat().st_size,
                       "guid":next((g.lower() for g,path in meta_guid.items() if path==rel(p)), "")})
write_csv(out/"asset-index.csv",asset_rows)

dependency_rows=[]
script_rows=[]
script_counts=Counter()
asset_edge_counts=Counter()
for p, content in serialized.items():
    source=rel(p)
    for g in GUID.findall(content):
        key=g.lower()
        target=meta_guid.get(key,"")
        dependency_rows.append({"source":source,"target_guid":key,"target_path":target,
                                "resolved":bool(target),"reference_kind":"asset" if target else ("unity_builtin" if key in BUILTIN_GUIDS else "unresolved"),
                                "source_kind":p.suffix.lower()})
        asset_edge_counts[source]+=1
    for g in SCRIPT_GUID.findall(content):
        key=g.lower()
        target=meta_guid.get(key,"")
        script_counts[key]+=1
        script_rows.append({"source":source,"script_guid":key,"script_asset_path":target,
                            "resolved":bool(target),"source_kind":p.suffix.lower()})
write_csv(out/"asset-guid-dependencies.csv",dependency_rows,["source","target_guid","target_path","resolved","reference_kind","source_kind"])
write_csv(out/"script-guid-crosswalk.csv",script_rows,["source","script_guid","script_asset_path","resolved","source_kind"])

prefab_hierarchy=[]
prefab_components=[]
prefab_script_rows=[]
prefab_summaries=[]
for p in sorted(assets.rglob("*.prefab")):
    content=serialized.get(p, p.read_text(errors="replace"))
    docs=list(HEADER.finditer(content))
    objects={}
    transforms={}
    classes={}
    chunks={}
    for i,h in enumerate(docs):
        end=docs[i+1].start() if i+1<len(docs) else len(content)
        chunk=content[h.start():end]
        cid=int(h.group(1)); fid=int(h.group(2))
        classes[fid]=cid; chunks[fid]=chunk
        if cid==1:
            objects[fid]={"name":field(chunk,"m_Name"),"components":[int(x) for x in re.findall(r"- component:\s*\{fileID:\s*(-?\d+)", chunk)]}
        elif cid in (4,224):
            go_match=re.search(r"m_GameObject:\s*\{fileID:\s*(-?\d+)",chunk)
            parent_match=re.search(r"m_Father:\s*\{fileID:\s*(-?\d+)",chunk)
            transforms[fid]={"go":int(go_match.group(1)) if go_match else None,
                             "parent":int(parent_match.group(1)) if parent_match else 0}
    transform_for_go={v["go"]:tid for tid,v in transforms.items() if v["go"] is not None}
    for go_id,obj in objects.items():
        transform_id=transform_for_go.get(go_id)
        parent_transform=transforms.get(transform_id,{}).get("parent",0) if transform_id else 0
        parent_go=transforms.get(parent_transform,{}).get("go") if parent_transform else None
        component_names=[]
        script_guids=[]
        for component_id in obj["components"]:
            cid=classes.get(component_id,0)
            cname=CLASS.get(cid,f"UnityClassID_{cid}" if cid else "MissingComponent")
            component_names.append(cname)
            ctext=chunks.get(component_id,"")
            sg=SCRIPT_GUID.search(ctext)
            editor_class=field(ctext,"m_EditorClassIdentifier")
            if sg: script_guids.append(sg.group(1).lower())
            prefab_components.append({"prefab":rel(p),"game_object_id":go_id,"game_object_name":obj["name"],
                                      "component_file_id":component_id,"component_type":cname,
                                      "script_guid":sg.group(1).lower() if sg else "",
                                      "script_asset_path":meta_guid.get(sg.group(1).lower(),"") if sg else "",
                                      "editor_class_identifier":editor_class})
            if cid==114 and sg:
                prefab_script_rows.append({"prefab":rel(p),"game_object_name":obj["name"],
                                           "component_file_id":component_id,"script_guid":sg.group(1).lower(),
                                           "script_asset_path":meta_guid.get(sg.group(1).lower(),""),
                                           "editor_class_identifier":editor_class})
        prefab_hierarchy.append({"prefab":rel(p),"game_object_id":go_id,"game_object_name":obj["name"],
                                 "parent_game_object_id":parent_go if parent_go is not None else "",
                                 "parent_game_object_name":objects.get(parent_go,{}).get("name","") if parent_go is not None else "",
                                 "component_types":";".join(component_names),"script_guids":";".join(script_guids)})
    counts=Counter(CLASS.get(int(h.group(1)),f"UnityClassID_{h.group(1)}") for h in docs)
    names=[o["name"] for o in objects.values() if o["name"]]
    prefab_summaries.append({"prefab":rel(p),"serialized_objects":len(docs),"game_objects":len(objects),
                             "mono_behaviours":counts["MonoBehaviour"],"animators":counts["Animator"],
                             "rigidbodies":counts["Rigidbody"],"lights":counts["Light"],
                             "colliders":counts["BoxCollider"]+counts["SphereCollider"]+counts["CapsuleCollider"],
                             "names":" | ".join(names[:100])})
write_csv(out/"prefab-hierarchy.csv",prefab_hierarchy)
write_csv(out/"prefab-component-inventory.csv",prefab_components)
write_csv(out/"prefab-script-class-map.csv",prefab_script_rows)
write_csv(out/"prefab-deep-summary.csv",prefab_summaries)

scene_script_rows=[]
for p, content in serialized.items():
    if p.suffix.lower() != ".unity": continue
    docs=list(HEADER.finditer(content))
    chunks=[]
    for i,h in enumerate(docs):
        end=docs[i+1].start() if i+1<len(docs) else len(content)
        chunks.append((int(h.group(1)),content[h.start():end]))
    object_names={int(re.search(r"^--- !u!1 &(-?\\d+)",chunk,re.M).group(1)):field(chunk,"m_Name")
                  for cid,chunk in chunks if cid==1 and re.search(r"^--- !u!1 &(-?\\d+)",chunk,re.M)}
    for cid,chunk in chunks:
        if cid!=114: continue
        sg=SCRIPT_GUID.search(chunk)
        if not sg: continue
        go_match=re.search(r"m_GameObject:\\s*\\{fileID:\\s*(-?\\d+)",chunk)
        go_id=int(go_match.group(1)) if go_match else 0
        editor_class=field(chunk,"m_EditorClassIdentifier")
        scene_script_rows.append({"scene":rel(p),"game_object_name":object_names.get(go_id,""),
                                  "game_object_id":go_id,"script_guid":sg.group(1).lower(),
                                  "script_asset_path":meta_guid.get(sg.group(1).lower(),""),
                                  "editor_class_identifier":editor_class})
write_csv(out/"scene-script-class-map.csv",scene_script_rows)
all_class_rows=[{"source_kind":"prefab",**r} for r in prefab_script_rows]+[{"source_kind":"scene",**r} for r in scene_script_rows]
write_csv(out/"script-class-identifier-map.csv",all_class_rows)

ui_tokens=("menu","settings","setting","customiser","customizer","lobby","store","hud","result","profile","title","character","screen","ingame")
ui_rows=[r for r in prefab_summaries if any(t in r["prefab"].lower() for t in ui_tokens) or "_ui_" in r["prefab"].lower() or "mainmenu" in r["prefab"].lower()]
write_csv(out/"ui-prefab-deep-index.csv",ui_rows)

unresolved=sum(r["reference_kind"]=="unresolved" for r in dependency_rows)
builtin_refs=sum(r["reference_kind"]=="unity_builtin" for r in dependency_rows)
unresolved_scripts=sum(not r["resolved"] for r in script_rows)
summary={
 "status":"WHOLE_PROJECT_ASSET_GRAPH_COMPLETE_NOT_UNITY_RUNTIME_VALIDATED",
 "project_root":str(root),"asset_files":len(files),"serialized_files_scanned":len(serialized),
 "unique_asset_guids":len(meta_guid),"dependency_reference_occurrences":len(dependency_rows),
 "unresolved_dependency_occurrences":unresolved,"unity_builtin_reference_occurrences":builtin_refs,"script_reference_occurrences":len(script_rows),
 "unresolved_script_reference_occurrences":unresolved_scripts,
 "prefabs_analyzed":len(prefab_summaries),"prefab_gameobjects":len(prefab_hierarchy),
 "prefab_component_rows":len(prefab_components),"prefab_script_components":len(prefab_script_rows),\n "scene_script_components":len(scene_script_rows),"script_class_identifiers":sum(bool(r["editor_class_identifier"]) for r in all_class_rows),"ui_prefab_candidates":len(ui_rows),
 "most_referenced_assets":[{"path":p,"references":n} for p,n in asset_edge_counts.most_common(100)],
 "most_referenced_scripts":[{"guid":g,"path":meta_guid.get(g,""),"references":n} for g,n in script_counts.most_common(100)],
 "limitations":[
  "This is a static serialized-asset crosswalk, not a Unity Editor import or runtime test.",
  "Prefab hierarchy reconstruction is based on serialized Transform and RectTransform references; malformed or missing data can reduce completeness.",
  "A script GUID can resolve to an exported script asset or stub; that does not mean original executable C# source was recovered.",
  "The supplied Windows IL2CPP player must be analyzed separately to recover method/type metadata.",
  "Filename and component-name matches are leads, not proof of original round rules or gameplay."
 ]
}
(out/"whole-project-asset-graph.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
lines=["# Whole-project Unity asset graph","",f"- Status: **{summary['status']}**",
 f"- Asset files: **{len(files)}**",f"- Serialized files scanned: **{len(serialized)}**",
 f"- Unique asset GUIDs: **{len(meta_guid)}**",f"- GUID dependency references: **{len(dependency_rows)}**",
 f"- Unresolved non-built-in dependency references: **{unresolved}**",f"- Unity built-in dependency references: **{builtin_refs}**",f"- Script references: **{len(script_rows)}**",
 f"- Unresolved script references: **{unresolved_scripts}**",f"- Prefabs deeply analyzed: **{len(prefab_summaries)}**",
 f"- Prefab GameObjects indexed: **{len(prefab_hierarchy)}**",f"- Prefab component rows: **{len(prefab_components)}**",
 f"- UI prefab candidates: **{len(ui_rows)}**","",
 "## Most referenced script GUIDs",""]
for x in summary["most_referenced_scripts"][:40]:
    lines.append(f"- {x['guid']} — {x['path'] or 'no exported meta path'} ({x['references']} references)")
lines += ["","## Most referenced assets",""]
for x in summary["most_referenced_assets"][:40]:
    lines.append(f"- {x['path']} ({x['references']} references)")
lines += ["","## Interpretation",""]
lines += [f"- {x}" for x in summary["limitations"]]
(out/"WHOLE-PROJECT-ASSET-GRAPH.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
print("\n".join(lines[:100]))
