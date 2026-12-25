#!/usr/bin/env python3
"""Evidence-first deep audit of an AssetRipper-exported Fall Guys Unity project."""
from __future__ import annotations
import csv, json, re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("extracted")
ASSETS = ROOT / "Assets"
OUT = Path("report")
OUT.mkdir(exist_ok=True)
TEXT_SUFFIXES = {".unity", ".prefab", ".asset", ".meta", ".anim", ".controller",
                 ".overridecontroller", ".mat", ".shader", ".compute", ".cginc",
                 ".json", ".txt", ".yaml", ".yml"}
ROUND_ALIASES = {
 "Hit Parade": ["hitparade", "hit_parade", "hit-parade"],
 "Dizzy Heights": ["dizzyheights", "dizzy_heights", "dizzy-heights"],
 "The Whirlygig": ["whirlygig", "whirly_gig", "whirly-gig"],
 "Gate Crash": ["gatecrash", "gate_crash", "gate-crash"],
 "Door Dash": ["doordash", "door_dash", "door-dash"],
 "Fruit Chute": ["fruitchute", "fruit_chute", "fruit-chute"],
 "Slime Climb": ["slimeclimb", "slime_climb", "slime-climb"],
 "See Saw": ["seesaw", "see_saw", "see-saw"],
 "The Whirlygig": ["whirlygig", "whirly_gig", "whirly-gig"],
 "Roll Out": ["rollout", "roll_out", "roll-out"],
 "Perfect Match": ["perfectmatch", "perfect_match", "perfect-match"],
 "Block Party": ["blockparty", "block_party", "block-party"],
 "Jump Club": ["jumpclub", "jump_club", "jump-club"],
 "Tip Toe": ["tiptoe", "tip_toe", "tip-toe"],
 "Tail Tag": ["tailtag", "tail_tag", "tail-tag"],
 "Royal Fumble": ["royalfumble", "royal_fumble", "royal-fumble"],
 "Fall Mountain": ["fallmountain", "fall_mountain", "fall-mountain"],
 "Hex-A-Gone": ["hexagone", "hex_a_gone", "hex-a-gone", "hexagon"],
 "Jump Showdown": ["jumpshowdown", "jump_showdown", "jump-showdown"],
 "Hoarders": ["hoarders"],
 "Egg Scramble": ["eggscramble", "egg_scramble", "egg-scramble", "egggrab", "egg_grab"],
 "Team Tail Tag": ["teamtailtag", "team_tail_tag", "team-tail-tag"],
 "Fall Ball": ["fallball", "fall_ball", "fall-ball"],
 "Jinxed": ["jinxed"],
 "Rock 'N' Roll": ["rocknroll", "rock_n_roll", "rock-n-roll"],
 "Hoopsie Daisy": ["hoopsiedaisy", "hoopsie_daisy", "hoopsie-daisy", "hoops"],
}
CLASS_NAMES = {1:"GameObject",4:"Transform",20:"Camera",23:"MeshRenderer",33:"MeshFilter",
 54:"Rigidbody",65:"BoxCollider",82:"AudioSource",95:"Animator",108:"Light",
 114:"MonoBehaviour",135:"SphereCollider",136:"CapsuleCollider",137:"SkinnedMeshRenderer",
 224:"RectTransform",198:"ParticleSystem",199:"ParticleSystemRenderer",50:"Rigidbody2D",
 61:"BoxCollider2D",212:"SpriteRenderer",222:"CanvasRenderer",223:"Canvas",225:"CanvasGroup"}
HEADER = re.compile(r"^--- !u!(\d+) &(\-?\d+)", re.M)
NAME = re.compile(r"^  m_Name:\s*(.*)$", re.M)
GUID = re.compile(r"\bguid:\s*([0-9a-fA-F]{32})")
SCRIPT = re.compile(r"m_Script:\s*\{[^}]*guid:\s*([0-9a-fA-F]{32})")
FILEID = re.compile(r"fileID:\s*(-?\d+)")
def norm(s): return re.sub(r"[^a-z0-9]+", "", s.lower())
def rel(p): return p.relative_to(ROOT).as_posix()
files = sorted(p for p in ASSETS.rglob("*") if p.is_file())
if not files: raise SystemExit("No Assets files found")
meta_guid = {}
for p in files:
 if p.suffix == ".meta":
  m = re.search(r"^guid:\s*([0-9a-fA-F]{32})\s*$", p.read_text(errors="ignore"), re.M)
  if m: meta_guid[m.group(1).lower()] = rel(p.with_suffix(""))
asset_paths = {norm(p.stem):p for p in files if p.suffix != ".meta"}
text_cache = {}
for p in files:
 if p.suffix.lower() in TEXT_SUFFIXES:
  try: text_cache[p] = p.read_text(encoding="utf-8", errors="replace")
  except OSError: pass

# Round candidate evidence: path hits, asset-name hits, and serialized-text hits are separate.
round_results = {}
for round_name, aliases in ROUND_ALIASES.items():
 tokens = sorted({norm(a) for a in aliases if norm(a)})
 path_hits, text_hits = [], []
 for p in files:
  if p.suffix == ".meta": continue
  pn = norm(p.as_posix())
  matched = [a for a in tokens if a and a in pn]
  if matched:
   path_hits.append({"path":rel(p),"matched_aliases":matched,"kind":"scene" if p.suffix==".unity" else "asset_path"})
 for p, content in text_cache.items():
  if p.suffix == ".meta": continue
  cn = norm(content)
  matched = [a for a in tokens if a and a in cn]
  if matched and p not in [ASSETS / x["path"].removeprefix("Assets/") for x in path_hits]:
   text_hits.append({"path":rel(p),"matched_aliases":matched})
 scene_hits = [x for x in path_hits if x["kind"]=="scene"]
 round_results[round_name] = {
  "scene_path_matches":scene_hits,
  "asset_path_matches":path_hits,
  "serialized_text_matches":text_hits[:250],
  "counts":{"scene_path_matches":len(scene_hits),"asset_path_matches":len(path_hits),"serialized_text_files":len(text_hits)},
  "evidence_note":"Name/content matches are leads only; gameplay identity and rules require manual/reference validation."
 }

# Scene object/component inventory and cross-asset references.
scene_rows, hierarchy_rows, reference_rows = [], [], []
for p in sorted(ASSETS.rglob("*.unity")):
 content = text_cache.get(p, p.read_text(errors="replace"))
 docs = list(HEADER.finditer(content))
 class_counts = Counter()
 objects = []
 for i, h in enumerate(docs):
  end = docs[i+1].start() if i+1 < len(docs) else len(content)
  chunk = content[h.start():end]
  cid, fid = int(h.group(1)), h.group(2)
  class_counts[cid] += 1
  nm = NAME.search(chunk)
  name = nm.group(1).strip() if nm else ""
  if cid == 1: objects.append({"file_id":fid,"name":name})
  for g in GUID.findall(chunk):
   reference_rows.append({"source":rel(p),"target_guid":g.lower(),"target_path":meta_guid.get(g.lower(),""),"component_class":CLASS_NAMES.get(cid,str(cid))})
 scene_rows.append({
  "scene":rel(p),"serialized_objects":len(docs),"game_objects":class_counts[1],
  "transforms":class_counts[4],"rect_transforms":class_counts[224],
  "mono_behaviours":class_counts[114],"animators":class_counts[95],
  "mesh_renderers":class_counts[23],"skinned_mesh_renderers":class_counts[137],
  "rigidbodies":class_counts[54],"box_colliders":class_counts[65],
  "sphere_colliders":class_counts[135],"capsule_colliders":class_counts[136],
  "audio_sources":class_counts[82],"cameras":class_counts[20],
  "particle_systems":class_counts[198],"game_object_names":" | ".join(x["name"] for x in objects[:250])
 })
 for o in objects:
  hierarchy_rows.append({"scene":rel(p),"game_object_file_id":o["file_id"],"game_object_name":o["name"]})

def write_csv(path, rows):
 if not rows: return
 with path.open("w",newline="",encoding="utf-8") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
write_csv(OUT/"scene-deep-metrics.csv",scene_rows)
write_csv(OUT/"scene-gameobjects.csv",hierarchy_rows)
write_csv(OUT/"scene-guid-dependencies.csv",reference_rows)


# Prefab-level component census and UI/content discovery.
prefab_rows = []
ui_candidates = []
for p in sorted(ASSETS.rglob("*.prefab")):
 content = text_cache.get(p, p.read_text(errors="replace"))
 docs = list(HEADER.finditer(content))
 counts = Counter(int(h.group(1)) for h in docs)
 names = NAME.findall(content)
 row = {"prefab":rel(p),"serialized_objects":len(docs),"game_objects":counts[1],
        "mono_behaviours":counts[114],"animators":counts[95],
        "mesh_renderers":counts[23],"skinned_mesh_renderers":counts[137],
        "rigidbodies":counts[54],"colliders":counts[65]+counts[135]+counts[136],
        "audio_sources":counts[82],"lights":counts[108],
        "game_object_names":" | ".join(names[:120])}
 prefab_rows.append(row)
 pn = norm(p.as_posix())
 if any(t in pn for t in ("ui","menu","setting","custom","lobby","store","hud","result","profile")):
  ui_candidates.append({"prefab":rel(p),"game_objects":counts[1],"mono_behaviours":counts[114],
                        "animators":counts[95],"names":" | ".join(names[:100])})

# Project-level startup, package and render/lighting configuration.
project_settings = ROOT / "ProjectSettings"
settings_report = {"project_version":None,"build_scenes":[],"render_pipeline":"not_identified",
                   "graphics_settings":{},"quality_settings":{},"player_settings":{},
                   "packages_manifest":{},"lighting_evidence":[]}
version_file = project_settings / "ProjectVersion.txt"
if version_file.exists():
 settings_report["project_version"] = version_file.read_text(errors="replace").strip()
build_file = project_settings / "EditorBuildSettings.asset"
if build_file.exists():
 bc = build_file.read_text(errors="replace")
 for guid in re.findall(r"guid:\s*([0-9a-fA-F]{32})", bc):
  settings_report["build_scenes"].append({"guid":guid.lower(),"path":meta_guid.get(guid.lower(),"")})
graphics_file = project_settings / "GraphicsSettings.asset"
if graphics_file.exists():
 gc = graphics_file.read_text(errors="replace")
 for key in ("m_CustomRenderPipeline","m_TransparencySortMode","m_LightmapStripping","m_FogStripping",
             "m_InstancingStripping","m_BrgStripping"):
  m = re.search(r"^\s*"+re.escape(key)+r":\s*(.*)$",gc,re.M)
  if m: settings_report["graphics_settings"][key]=m.group(1).strip()
 pipeline_value = settings_report["graphics_settings"].get("m_CustomRenderPipeline","")
 if pipeline_value and "fileID: 0" not in pipeline_value:
  settings_report["render_pipeline"]="custom SRP asset referenced (inspect asset GUID)"
 else:
  settings_report["render_pipeline"]="Built-in pipeline reference in GraphicsSettings (verify package/assets)"
quality_file = project_settings / "QualitySettings.asset"
if quality_file.exists():
 qc = quality_file.read_text(errors="replace")
 for key in ("m_Name","pixelLightCount","shadows","shadowResolution","shadowProjection",
             "shadowCascades","shadowDistance","shadowNearPlaneOffset","shadowCascade2Split",
             "shadowCascade4Split","softParticles","realtimeReflectionProbes","billboardsFaceCameraPosition",
             "antiAliasing","vSyncCount","lodBias","maximumLODLevel","streamingMipmapsActive",
             "streamingMipmapsMemoryBudget"):
  matches = re.findall(r"^\s*"+re.escape(key)+r":\s*(.*)$",qc,re.M)
  if matches: settings_report["quality_settings"][key]=matches
player_file = project_settings / "ProjectSettings.asset"
if player_file.exists():
 pc = player_file.read_text(errors="replace")
 for key in ("companyName","productName","defaultScreenWidth","defaultScreenHeight",
             "runInBackground","scriptingBackend","AndroidTargetArchitectures",
             "graphicsJobs","colorSpace","useHDRDisplay"):
  m = re.search(r"^\s*"+re.escape(key)+r":\s*(.*)$",pc,re.M)
  if m: settings_report["player_settings"][key]=m.group(1).strip()
manifest = ROOT / "Packages" / "manifest.json"
if manifest.exists():
 try: settings_report["packages_manifest"]=json.loads(manifest.read_text(errors="replace"))
 except Exception as e: settings_report["packages_manifest"]={"parse_error":str(e)}
for p in sorted(ASSETS.rglob("*.unity")):
 c = text_cache.get(p,"")
 for h in HEADER.finditer(c):
  cid = int(h.group(1))
  if cid not in (104,108): continue
  end = c.find("--- !u!",h.end())
  chunk = c[h.start():end if end >= 0 else len(c)]
  if cid == 108:
   def field(k):
    m = re.search(r"^\s*"+re.escape(k)+r":\s*(.*)$",chunk,re.M)
    return m.group(1).strip() if m else ""
   settings_report["lighting_evidence"].append({
    "scene":rel(p),"component":"Light","type":field("m_Type"),
    "enabled":field("m_Enabled"),"intensity":field("m_Intensity"),
    "range":field("m_Range"),"shadows":field("m_Shadows"),
    "color":field("m_Color"),"name":(NAME.search(chunk).group(1).strip() if NAME.search(chunk) else "")
   })
  else:
   settings_report["lighting_evidence"].append({
    "scene":rel(p),"component":"RenderSettings",
    "ambient_mode":re.findall(r"m_AmbientMode:\s*(.*)",chunk),
    "ambient_intensity":re.findall(r"m_AmbientIntensity:\s*(.*)",chunk),
    "fog":re.findall(r"m_Fog:\s*(.*)",chunk),
    "fog_color":re.findall(r"m_FogColor:\s*(.*)",chunk),
    "halo_strength":re.findall(r"m_HaloStrength:\s*(.*)",chunk)
   })
write_csv(OUT/"prefab-component-metrics.csv",prefab_rows)
write_csv(OUT/"ui-prefab-candidates.csv",ui_candidates)
(OUT/"project-render-settings.json").write_text(json.dumps(settings_report,indent=2),encoding="utf-8")

inventory = Counter(p.suffix.lower() or "[no extension]" for p in files)
summary = {
 "status":"DEEP_ASSET_AUDIT_COMPLETE_NOT_RUNTIME_VALIDATED",
 "asset_file_count":len(files),"unique_meta_guids":len(meta_guid),
 "text_assets_scanned":len(text_cache),"scene_count":len(scene_rows),
 "prefab_count":sum(p.suffix==".prefab" for p in files),
 "extension_counts":dict(inventory.most_common()),
 "round_candidates":round_results,
 "scene_metrics":scene_rows,
 "prefab_metrics":prefab_rows,
 "ui_prefab_candidates":ui_candidates,
 "project_render_settings":settings_report,
 "scene_guid_dependency_count":len(reference_rows),
 "prefab_count_analyzed":len(prefab_rows),
 "ui_prefab_candidate_count":len(ui_candidates),
 "light_and_render_settings_records":len(settings_report["lighting_evidence"]),
 "scene_unresolved_guid_dependency_count":sum(not x["target_path"] for x in reference_rows),
 "limitations":[
  "This audit scans exported asset paths and serialized text; it does not execute Unity scenes.",
  "A round name match is not proof of original Season 1 gameplay, geometry, rules, or timing.",
  "The export contains no editable original C# source; IL2CPP gameplay logic remains unavailable.",
  "Unity YAML component serialization can be incomplete where AssetRipper reported layout mismatches.",
  "No Android, iOS, Web, or PC build or runtime test is performed by this audit.",
  "Lighting settings are extracted as evidence; no rendering-quality change is applied or validated."
 ]
}
(OUT/"deep-reconstruction-index.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
lines=["# Deep reconstruction asset index","",
 f"- Status: **{summary['status']}**",f"- Asset files scanned: **{len(files)}**",
 f"- Text/serialized files scanned: **{len(text_cache)}**",f"- Scenes analyzed: **{len(scene_rows)}**",
 f"- Prefabs inventoried: **{summary['prefab_count']}**","",
 "## Season 1 round candidate evidence","",
 "| Round | Scene path hits | Asset path hits | Serialized-text files |",
 "|---|---:|---:|---:|"]
for n,d in round_results.items():
 c=d["counts"]; lines.append(f"| {n} | {c['scene_path_matches']} | {c['asset_path_matches']} | {c['serialized_text_files']} |")
lines += ["","## Project, rendering and lighting configuration","",
 f"- Unity version: **{settings_report['project_version']}**",
 f"- Render pipeline: **{settings_report['render_pipeline']}**",
 f"- Build-settings scene GUID entries: **{len(settings_report['build_scenes'])}**",
 f"- Light/RenderSettings records: **{len(settings_report['lighting_evidence'])}**",
 f"- UI-related prefab candidates: **{len(ui_candidates)}**",
 "- Full project/render settings and prefab inventories are in the JSON/CSV reports.",
 "", "## Scene inventory",""]
for r in scene_rows:
 lines.append(f"- **{Path(r['scene']).stem}** — {r['game_objects']} GameObjects, {r['mono_behaviours']} MonoBehaviours, {r['animators']} Animators, {r['rigidbodies']} Rigidbodies, {r['box_colliders']+r['sphere_colliders']+r['capsule_colliders']} primary 3D colliders.")
lines += ["","## Evidence interpretation","",
 "Path and serialized-text hits are discovery leads, not round-completion claims. Scene candidates require hierarchy, prefab, objective configuration, and original-reference comparison.",
 "","## Limitations",*[f"- {x}" for x in summary["limitations"]]]
(OUT/"DEEP-RECONSTRUCTION-INDEX.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
print("\n".join(lines[:45]))
