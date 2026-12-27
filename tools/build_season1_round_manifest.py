#!/usr/bin/env python3
"""Build a traceable 25-round Season 1 manifest from recovered Unity evidence."""
from __future__ import annotations
import csv, json, sys
from pathlib import Path

ROUNDS = [
    "Dizzy Heights", "Door Dash", "Fruit Chute", "Gate Crash", "Hit Parade",
    "See Saw", "Slime Climb", "The Whirlygig", "Tip Toe", "Block Party",
    "Perfect Match", "Roll Out", "Jump Club", "Tail Tag", "Team Tail Tag",
    "Hoarders", "Egg Scramble", "Fall Ball", "Rock 'N' Roll", "Jinxed",
    "Hoopsie Daisy", "Fall Mountain", "Hex-A-Gone", "Royal Fumble", "Jump Showdown",
]
KEYS = {
    "Dizzy Heights":"DizzyHeights", "Door Dash":"DoorDash", "Fruit Chute":"FruitChute",
    "Gate Crash":"GateCrash", "Hit Parade":"HitParade", "See Saw":"SeeSaw",
    "Slime Climb":"SlimeClimb", "The Whirlygig":"Whirlygig", "Tip Toe":"TipToe",
    "Block Party":"BlockParty", "Perfect Match":"PerfectMatch", "Roll Out":"Rollout",
    "Jump Club":"JumpClub", "Tail Tag":"TailTag", "Team Tail Tag":"TeamTailTag",
    "Hoarders":"Hoarders", "Egg Scramble":"EggGrab", "Fall Ball":"FallBall",
    "Rock 'N' Roll":"RocknRoll", "Jinxed":"Jinxed", "Hoopsie Daisy":"Hoops",
    "Fall Mountain":"FallMountain", "Hex-A-Gone":"Hex", "Royal Fumble":"RoyalFumble",
    "Jump Showdown":"JumpShowdown",
}
ALIASES = {"The Whirlygig", "Egg Scramble", "Hoopsie Daisy"}

def rows(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def build(report_dir: Path):
    summary = json.loads((report_dir/"unified-reconstruction-summary.json").read_text(encoding="utf-8"))
    rules = rows(report_dir/"scene-game-rules.csv")
    components = rows(report_dir/"scene-critical-components.csv")
    result=[]
    for index,name in enumerate(ROUNDS,1):
        key=KEYS[name]
        assets=summary.get("round_asset_candidates",{}).get(key,{})
        scenes=assets.get("scene_candidates",[])
        prefabs=assets.get("prefab_candidates",[])
        matched=[r for r in rules if r.get("internal_round_id","").lower()==key.lower()]
        component_hits=[r for r in components if key.lower() in (r.get("priority_terms","")+";"+r.get("game_object","")).lower()]
        if matched: status="serialized_game_rules_exact_internal_id"
        elif scenes: status="scene_name_candidate_only"
        elif prefabs: status="prefab_name_candidate_only"
        else: status="no_matching_asset_evidence_in_supplied_workspace"
        result.append({
            "season":1,"roster_index":index,"official_round_name":name,
            "internal_asset_search_key":key,"mapping_status":"candidate_alias_not_proven" if name in ALIASES and (matched or scenes or prefabs) else status,
            "evidence_status":status,"scene_candidates":scenes,"prefab_candidates":prefabs,
            "serialized_game_rules":[{"scene":r["scene"],"internal_round_id":r["internal_round_id"],
                "game_object":r["game_object"],"match_status":r["match_status"],
                "serialized_fields":json.loads(r.get("serialized_fields_json") or "{}")} for r in matched],
            "critical_component_evidence":[{"scene":r["scene"],"game_object":r["game_object"],
                "script_type":r.get("script_type",""),"priority_terms":r.get("priority_terms","")}
                for r in component_hits[:100]],
            "runtime_implementation_status":"not_implemented_or_runtime_verified"
        })
    return {
        "schema_version":1,"title":"Fall Guys Season 1 launch-round reconstruction manifest",
        "status":"evidence_mapped_not_playable","round_count":len(result),
        "evidence_source":"AssetRipper Unity scenes/prefabs, serialized GameRules, MonoScript crosswalk and recovered component inventory",
        "rules":[
            "Official round names are roster labels; internal asset keys are search aliases, not proof of identity.",
            "Serialized GameRules are included only for exact internal identifier matches.",
            "Scene and prefab filename matches are candidates, not proof of gameplay equivalence.",
            "Missing evidence is explicit; no physics, timers, scoring or qualification rules are fabricated."
        ],
        "rounds":result,
        "coverage":{
            "rounds_with_serialized_game_rules":sum(bool(x["serialized_game_rules"]) for x in result),
            "rounds_with_scene_candidates":sum(bool(x["scene_candidates"]) for x in result),
            "rounds_with_prefab_candidates":sum(bool(x["prefab_candidates"]) for x in result),
            "rounds_without_asset_candidates":sum(not x["scene_candidates"] and not x["prefab_candidates"] for x in result)
        }
    }

def main():
    if len(sys.argv)!=2: raise SystemExit("usage: build_season1_round_manifest.py REPORT_DIR")
    directory=Path(sys.argv[1]); manifest=build(directory)
    (directory/"season1-round-runtime-manifest.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({"status":manifest["status"],"round_count":manifest["round_count"],"coverage":manifest["coverage"]},indent=2))

if __name__=="__main__": main()
