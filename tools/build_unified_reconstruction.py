#!/usr/bin/env python3
"""Build one evidence-backed Season 1 reconstruction report from the unified workspace."""
from __future__ import annotations
import csv, json, re
from collections import Counter, defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
WORK=Path("workspace")
UNITY=WORK/"UnityProject"
CSHARP=WORK/"RecoveredCSharp"
OUT=Path("report/unified-reconstruction")
CORE_TERMS=("FallGuysCharacterController","MotorAgent","MotorFunctionMovement","MotorFunctionJump",
            "MotorFunctionDive","MotorFunctionGrab","MotorFunctionRagdoll","ClientGameManager",
            "ClientGameOverlayViewModel","GameRules","PhysicsManager","PhysicsSimulator",
            "MainMenuManager","TailTagManager","BlockPartyTrigger","COMMON_Hoop",
            "TipToe_Platform","TipToe_RowController","JumpShowdown_PlatformsController","RolloutManager",
            "ChickenChaseController","ChickenAI","ChickenController","FloorFall_FallingPlatform",
            "FloorFall_FloorController","MatchFallManager","MatchFallTile","MusicalSquaresManager",
            "MusicalSquaresTile","Lava_LavaController","TreasureHuntManager","WallGuysSegmentGenerator",
            "WallGuyCogsRotator","InfectedManager","HoopSlot","TeamQualificationObjectsScoreTracker",
            "COMMON_TeamQualificationObject","COMMON_FakeDoorRandomiser","FakeDoorController",
            "COMMON_SeeSaw","FallBall_ScoreAudio","CarryObject","ScoreValue","TeamZone",
            "ExclusiveScoreAwarder","UITrackedObjectiveTransform","COMMON_GravityModifier",
            "COMMON_ConveyorBelt","COMMON_Pendulum","COMMON_PendulumBumper",
            "COMMON_ScrollingSceneRandomiser","COMMON_PrefabSpawner","COMMON_TeleportVolume",
            "COMMON_TeleportTarget","COMMON_ObjectiveReachEndZone","CheckpointManager",
            "CheckpointZonePositions","CheckpointZoneRadius","CannonAudio")
ROUND_TERMS=("SeeSaw","DoorDash","TipToe","BlockParty","JumpClub","TailTag","FallBall",
             "Jinxed","RocknRoll","JumpShowdown","EggGrab","Hoops","Rollout","FallMountain",
             "FruitChute","Hex","RoyalFumble","Hoarders","PerfectMatch","SlimeClimb",
             "Whirlygig","GateCrash","DizzyHeights","HitParade","TeamTailTag")
UNITY_HEADER=re.compile(r"^--- !u!(\\d+) &(\\-?\\d+)",re.M)
UNITY_BUILTIN_FIELDS={"m_ObjectHideFlags","m_CorrespondingSourceObject","m_PrefabInstance",
                      "m_PrefabAsset","m_GameObject","m_Enabled","m_EditorHideFlags",
                      "m_Script","m_Name","m_EditorClassIdentifier"}

def read_serialized_component_fields(scene_file, component_file_id):
    try:
        text=scene_file.read_text(encoding="utf-8",errors="replace")
    except OSError:
        return {}
    hits=list(UNITY_HEADER.finditer(text))
    for i,h in enumerate(hits):
        if h.group(1)!="114" or h.group(2)!=str(component_file_id):
            continue
        block=text[h.start():hits[i+1].start() if i+1<len(hits) else len(text)]
        fields={}
        for line in block.splitlines():
            m=re.match(r"^  ([A-Za-z_][A-Za-z0-9_]*):\\s*(.*)$",line)
            if m and m.group(1) not in UNITY_BUILTIN_FIELDS:
                fields[m.group(1)]=m.group(2).strip()
        return fields
    return {}

def main():
    for p in (UNITY/"Assets", CSHARP):
        if not p.is_dir():
            raise SystemExit(f"Required workspace input missing: {p}")
    OUT.mkdir(parents=True,exist_ok=True)
    cross=OUT/"script-crosswalk"
    import subprocess,sys
    subprocess.run([sys.executable,str(ROOT/"tools/unity_script_crosswalk.py"),
                    "--unity",str(UNITY),"--csharp",str(CSHARP),"--out",str(cross)],check=True)
    with (cross/"unity-monobehaviour-script-crosswalk.csv").open(newline="",encoding="utf-8") as f:
        rows=list(csv.DictReader(f))
    core=[]
    for r in rows:
        hay=" ".join((r.get("container",""),r.get("game_object",""),r.get("candidate_type_names",""),
                      r.get("candidate_namespaces",""),r.get("assembly_name",""))).lower()
        hits=[t for t in CORE_TERMS if t.lower() in hay]
        if hits:
            x=dict(r); x["priority_terms"]=";".join(hits); core.append(x)
    with (OUT/"critical-component-candidates.csv").open("w",newline="",encoding="utf-8") as f:
        fields=list(core[0]) if core else ["container","game_object","priority_terms"]
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(core)

    scene_core=[r for r in core if r.get("container","").endswith(".unity")]
    scene_component_rows=[{"scene":r["container"],"game_object":r.get("game_object",""),
                           "priority_terms":r.get("priority_terms",""),
                           "script_type":r.get("candidate_type_names",""),
                           "script_file_id":r.get("script_file_id",""),
                           "script_guid":r.get("script_guid",""),
                           "source_file":r.get("candidate_source_files","")}
                          for r in scene_core]
    with (OUT/"scene-critical-components.csv").open("w",newline="",encoding="utf-8") as f:
        fields=["scene","game_object","priority_terms","script_type","script_file_id","script_guid","source_file"]
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(scene_component_rows)

    game_rules=[]
    for r in rows:
        if not r.get("container","").endswith(".unity"):
            continue
        if "GameRules" not in (r.get("candidate_type_names","").split(";")):
            continue
        go=r.get("game_object","")
        if not go.startswith("PB_GameRules_"):
            continue
        component_file_id=r.get("component_file_id","")
        scene_file=UNITY/r["container"]
        serialized_fields=read_serialized_component_fields(scene_file,component_file_id)
        game_rules.append({"scene":r["container"],"internal_round_id":go[len("PB_GameRules_"):],
                           "game_object":go,"component_file_id":component_file_id,
                           "script_file_id":r.get("script_file_id",""),
                           "script_guid":r.get("script_guid",""),
                           "match_status":r.get("match_status",""),
                           "serialized_field_names":";".join(sorted(serialized_fields)),
                           "serialized_fields":serialized_fields,
                           "serialized_fields_json":json.dumps(serialized_fields,sort_keys=True),
                           "source_file":r.get("candidate_source_files","")})
    game_rules.sort(key=lambda r:(r["scene"],r["internal_round_id"]))
    with (OUT/"scene-game-rules.csv").open("w",newline="",encoding="utf-8") as f:
        fields=["scene","internal_round_id","game_object","component_file_id","script_file_id","script_guid","match_status","serialized_field_names","serialized_fields_json","source_file"]
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
        w.writerows({k:v for k,v in item.items() if k!="serialized_fields"} for item in game_rules)

    components_by_scene=defaultdict(lambda:{"critical_component_count":0,"priority_terms":set(),"script_types":set()})
    for r in scene_component_rows:
        item=components_by_scene[r["scene"]]
        item["critical_component_count"]+=1
        item["priority_terms"].update(x for x in r["priority_terms"].split(";") if x)
        item["script_types"].update(x for x in r["script_type"].split(";") if x)
    scene_component_summary={scene:{"critical_component_count":v["critical_component_count"],
                                    "priority_terms":sorted(v["priority_terms"]),
                                    "script_types":sorted(v["script_types"])}
                             for scene,v in sorted(components_by_scene.items())}

    source_rows=[]; source_count=0; issue_total=0; il_comments=0
    method_re=re.compile(r"\b(?:public|private|protected|internal)\s+(?:(?:static|virtual|override|async|new|sealed|extern)\s+)*(?:[\w.<>,\[\]?]+)\s+(\w+)\s*\(")
    for p in CSHARP.rglob("*.cs"):
        source_count+=1
        try: s=p.read_text(encoding="utf-8",errors="replace")
        except OSError: continue
        issues=s.count("Cpp2ILHelpers.NoteDecompilerIssue")
        ils=len(re.findall(r"//\s*IL_",s))
        issue_total+=issues; il_comments+=ils
        rel=p.relative_to(CSHARP).as_posix()
        hits=[t for t in CORE_TERMS if t.lower() in p.stem.lower()]
        if hits or issues or ils:
            methods=method_re.findall(s)
            source_rows.append({"source":rel,"type_file":p.stem,"priority_terms":";".join(hits),
                                "method_declarations":len(methods),"decompiler_issue_markers":issues,
                                "IL_instruction_comments":ils})
    with (OUT/"recovered-source-audit.csv").open("w",newline="",encoding="utf-8") as f:
        fields=["source","type_file","priority_terms","method_declarations","decompiler_issue_markers","IL_instruction_comments"]
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(source_rows)

    scenes=sorted(p.relative_to(UNITY/"Assets").as_posix() for p in (UNITY/"Assets").rglob("*.unity"))
    prefabs=sorted(p.relative_to(UNITY/"Assets").as_posix() for p in (UNITY/"Assets").rglob("*.prefab"))
    round_hits={t:{"scene_candidates":[x for x in scenes if t.lower() in x.lower()],
                   "prefab_candidates":[x for x in prefabs if t.lower() in x.lower()]}
                for t in ROUND_TERMS}
    summary=json.loads((cross/"script-crosswalk-summary.json").read_text(encoding="utf-8"))
    result={
      "status":"EVIDENCE_BUNDLE_COMPLETE_NOT_A_PLAYABLE_BUILD",
      "workspace_inputs":{"unity_project_present":True,"recovered_csharp_present":True,
                          "unity_scene_files":len(scenes),"prefab_files":len(prefabs),
                          "recovered_csharp_files":source_count},
      "crosswalk":summary,
      "critical_component_candidates":len(core),
      "source_audit":{"files_with_priority_or_decompiler_markers":len(source_rows),
                      "decompiler_issue_markers":issue_total,"IL_instruction_comments":il_comments},
      "round_asset_candidates":round_hits,
      "scene_game_rules_count":len(game_rules),
      "scene_game_rules":game_rules,
      "scene_critical_component_inventory":scene_component_summary,
      "release_gates":{"editable_original_source":"NOT_PRESENT_IN_SUPPLIED_WINDOWS_IL2CPP_ARCHIVE",
                       "decompiled_csharp_compilation":"PREVIOUS_AUDIT_0_OF_9_PROJECTS_COMPILED",
                       "unity_editor_import":"NOT_RUN",
                       "android_build":"NOT_RUN",
                       "ios_web_pc_builds":"NOT_RUN",
                       "online_backend":"NOT_VERIFIED"},
      "limitations":["Exact DLL fileID matches identify serialized MonoScript type identity, not runtime behavior or decompiled method correctness.",
                     "GameRules object names are internal identifiers; equivalence to official Season 1 round names requires additional evidence.",
                     "Decompiled C# is approximate and contains unresolved IL2CPP/decompiler patterns.",
                     "This workflow performs evidence correlation and source triage; it does not fabricate replacement gameplay or claim an APK."]
    }
    (OUT/"unified-reconstruction-summary.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    lines=["# Unified Fall Guys Season 1 reconstruction pass","",
      "**Result: evidence bundle generated; not a playable build.**","",
      "## Workspace inventory",
      f"- Unity scenes: {len(scenes)}",
      f"- Prefabs: {len(prefabs)}",
      f"- Recovered C# files scanned: {source_count}",
      f"- Critical component candidates: {len(core)}",
      f"- Cpp2IL decompiler issue markers: {issue_total}",
      f"- IL instruction comments: {il_comments}","",
      "## Required gameplay reconstruction order",
      "1. Player controller, motor state machine, movement, jump, dive, grab, ragdoll and collision.",
      "2. Camera, animation events and timing.",
      "3. Round lifecycle, spawn, qualification, elimination and results.",
      "4. Round-specific obstacle and objective systems.",
      "5. Lobby, menus, HUD, customization, audio and settings.",
      "6. Android/iOS/Web/PC platform adapters and parity tests.","",
      "## Accuracy and build gates",
      "- Managed-DLL MonoScript references are resolved by deterministic Unity fileID matching where recovered type metadata is available.",
      "- scene-game-rules.csv lists internal serialized round identifiers; these are not automatically equated with official round names.",
      "- The supplied Windows IL2CPP archive does not contain original editable C# source.",
      "- The prior decompiled-source compile audit compiled 0/9 selected projects.",
      "- Unity Editor import and Android packaging/runtime have not been validated.",
      "- Online backend compatibility is not established.","",
      "## Scene GameRules identifiers",""]
    for item in game_rules:
        lines.append(f"- {item['scene']} -> {item['internal_round_id']} (serialized object: {item['game_object']})")
    lines.extend(["",
      "These are internal serialized identifiers. The CSV also preserves top-level serialized GameRules field values for follow-up mapping; identifiers are not automatic proof of equivalence to an official Season 1 round name.","",
      "## Outputs",
      "- script-crosswalk/: exact serialized MonoBehaviour-to-type evidence join and unresolved-reference list.",
      "- critical-component-candidates.csv: player, movement, physics, game-flow and round-related component leads.",
      "- scene-game-rules.csv: exact GameRules components and internal identifiers by scene.",
      "- scene-critical-components.csv: important recovered component types by scene.",
      "- recovered-source-audit.csv: critical source files, method counts and decompiler issue markers.",
      "- unified-reconstruction-summary.json: machine-readable gate status and scene-level inventory.","",
      "No replacement physics or round rules are invented. Preserve original gameplay and use lower lighting/shadow quality only if a measured platform constraint requires it."])
    (OUT/"UNIFIED-RECONSTRUCTION-REPORT.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(json.dumps({k:result[k] for k in ("status","workspace_inputs","critical_component_candidates","scene_game_rules_count","source_audit","release_gates")},indent=2))
if __name__=="__main__": main()
