#!/usr/bin/env python3
"""Build one evidence-backed Season 1 reconstruction report from the unified workspace."""
from __future__ import annotations
import csv, json, re
from collections import Counter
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
            "TipToe_Platform","TipToe_RowController","JumpShowdown_PlatformsController","RolloutManager")
ROUND_TERMS=("SeeSaw","DoorDash","TipToe","BlockParty","JumpClub","TailTag","FallBall",
             "Jinxed","RocknRoll","JumpShowdown","EggGrab","Hoops","Rollout","FallMountain",
             "FruitChute","Hex","RoyalFumble","Hoarders","PerfectMatch","SlimeClimb",
             "Whirlygig","GateCrash","DizzyHeights","HitParade","TeamTailTag")

def main():
    for p in (UNITY/"Assets", CSHARP):
        if not p.is_dir():
            raise SystemExit(f"Required workspace input missing: {p}")
    OUT.mkdir(parents=True,exist_ok=True)
    cross=OUT/"script-crosswalk"
    import subprocess,sys
    subprocess.run([sys.executable,str(ROOT/"tools/unity_script_crosswalk.py"),
                    "--unity",str(UNITY),"--csharp",str(CSHARP),"--out",str(cross)],check=True)
    rows=list(csv.DictReader((cross/"unity-monobehaviour-script-crosswalk.csv").open(encoding="utf-8")))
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
      "release_gates":{"editable_original_source":"NOT_PRESENT_IN_SUPPLIED_WINDOWS_IL2CPP_ARCHIVE",
                       "decompiled_csharp_compilation":"PREVIOUS_AUDIT_0_OF_9_PROJECTS_COMPILED",
                       "unity_editor_import":"NOT_RUN",
                       "android_build":"NOT_RUN",
                       "ios_web_pc_builds":"NOT_RUN",
                       "online_backend":"NOT_VERIFIED"},
      "limitations":["Type-name and path matches are candidates, not proof of exact MonoScript identity or runtime behavior.",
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
      "- The component CSV is a candidate map; assembly matches are not exact MonoScript type resolutions.",
      "- The supplied Windows IL2CPP archive does not contain original editable C# source.",
      "- The prior decompiled-source compile audit compiled 0/9 selected projects.",
      "- Unity Editor import and Android packaging/runtime have not been validated.",
      "- Online backend compatibility is not established.","",
      "## Outputs",
      "- script-crosswalk/: complete serialized MonoBehaviour evidence join.",
      "- critical-component-candidates.csv: player, movement, physics, game-flow and round-related component leads.",
      "- recovered-source-audit.csv: critical source files, method counts and decompiler issue markers.",
      "- unified-reconstruction-summary.json: machine-readable gate status.","",
      "No replacement physics or round rules are invented. Preserve original gameplay and use lower lighting/shadow quality only if a measured platform constraint requires it."]
    (OUT/"UNIFIED-RECONSTRUCTION-REPORT.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(json.dumps({k:result[k] for k in ("status","workspace_inputs","critical_component_candidates","source_audit","release_gates")},indent=2))
if __name__=="__main__": main()
