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
HEADER = re.compile(r"^--- !u!(\\d+) &(\\-?\\d+)", re.M)
NAME = re.compile(r"^  m_Name:\\s*(.*)$", re.M)
GUID = re.compile(r"\\bguid:\\s*([0-9a-fA-F]{32})")
SCRIPT = re.compile(r"m_Script:\\s*\\{[^}]*guid:\\s*([0-9a-fA-F]{32})")
FILEID = re.compile(r"fileID:\\s*(-?\\d+)")
def norm(s): return re.sub(r"[^a-z0-9]+", "", s.lower())
def rel(p): return p.relative_to(ROOT).as_posix()
files = sorted(p for p in ASSETS.rglob("*") if p.is_file())
if not files: raise SystemExit("No Assets files found")
meta_guid = {}
for p in files:
 if p.suffix == ".meta":
  m = re.search(r"^guid:\\s*([0-9a-fA-F]{32})\\s*$", p.read_text(errors="ignore"), re.M)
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

inventory = Counter(p.suffix.lower() or "[no extension]" for p in files)
summary = {
 "status":"DEEP_ASSET_AUDIT_COMPLETE_NOT_RUNTIME_VALIDATED",
 "asset_file_count":len(files),"unique_meta_guids":len(meta_guid),
 "text_assets_scanned":len(text_cache),"scene_count":len(scene_rows),
 "prefab_count":sum(p.suffix==".prefab" for p in files),
 "extension_counts":dict(inventory.most_common()),
 "round_candidates":round_results,
 "scene_metrics":scene_rows,
 "scene_guid_dependency_count":len(reference_rows),
 "scene_unresolved_guid_dependency_count":sum(not x["target_path"] for x in reference_rows),
 "limitations":[
  "This audit scans exported asset paths and serialized text; it does not execute Unity scenes.",
  "A round name match is not proof of original Season 1 gameplay, geometry, rules, or timing.",
  "The export contains no editable original C# source; IL2CPP gameplay logic remains unavailable.",
  "Unity YAML component serialization can be incomplete where AssetRipper reported layout mismatches.",
  "No Android, iOS, Web, or PC build or runtime test is performed by this audit."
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
lines += ["","## Scene inventory",""]
for r in scene_rows:
 lines.append(f"- **{Path(r['scene']).stem}** — {r['game_objects']} GameObjects, {r['mono_behaviours']} MonoBehaviours, {r['animators']} Animators, {r['rigidbodies']} Rigidbodies, {r['box_colliders']+r['sphere_colliders']+r['capsule_colliders']} primary 3D colliders.")
lines += ["","## Evidence interpretation","",
 "Path and serialized-text hits are discovery leads, not round-completion claims. Scene candidates require hierarchy, prefab, objective configuration, and original-reference comparison.",
 "","## Limitations",*[f"- {x}" for x in summary["limitations"]]]
(OUT/"DEEP-RECONSTRUCTION-INDEX.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
print("\n".join(lines[:45]))
