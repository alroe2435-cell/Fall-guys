#!/usr/bin/env python3
"""Extract Unity AnimatorController state graphs and AnimationClip curves."""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path
import yaml


def parse_documents(path: Path):
    text=path.read_text(encoding="utf-8",errors="replace")
    matches=list(re.finditer(r"^--- !u!(\d+) &(-?\d+)\s*$",text,re.MULTILINE))
    docs=[]
    for i,match in enumerate(matches):
        end=matches[i+1].start() if i+1<len(matches) else len(text)
        try:
            parsed=yaml.safe_load(text[match.end():end])
        except yaml.YAMLError:
            continue
        if isinstance(parsed,dict) and parsed:
            type_name,payload=next(iter(parsed.items()))
            if isinstance(payload,dict):
                docs.append({"class_id":int(match.group(1)),"file_id":int(match.group(2)),"type":type_name,"data":payload})
    return docs


def guid_index(root: Path):
    result={}
    for meta in root.rglob("*.meta"):
        try:
            text=meta.read_text(encoding="utf-8",errors="replace")
        except OSError:
            continue
        match=re.search(r"^guid:\s*([0-9a-fA-F]{32})\s*$",text,re.MULTILINE)
        if match:
            result[match.group(1).lower()]=Path(str(meta)[:-5]).relative_to(root).as_posix()
    return result


def ref(value, guids):
    if not isinstance(value,dict):
        return None
    guid=value.get("guid")
    return {
        "file_id":value.get("fileID"),
        "guid":str(guid).lower() if guid else None,
        "resolved_path":guids.get(str(guid).lower()) if guid else None,
    }


def extract_controller(path: Path, guids: dict):
    docs = parse_documents(path)
    by_id = {d["file_id"]: d for d in docs}
    states = []
    state_machines = []
    transitions = []
    controllers = []
    blend_trees = []
    for d in docs:
        p = d["data"]
        if d["type"] == "AnimatorState":
            motion = ref(p.get("m_Motion"), guids)
            motion_doc = by_id.get((motion or {}).get("file_id"))
            motion_type = motion_doc["type"] if motion_doc else ("AnimationClip" if (motion or {}).get("resolved_path") else "unresolved")
            motion_name = (motion_doc["data"].get("m_Name") if motion_doc else None)
            states.append({
                "file_id": d["file_id"],
                "name": p.get("m_Name"),
                "motion": motion,
                "motion_type": motion_type,
                "motion_name": motion_name,
                "blend_tree_id": motion_doc["file_id"] if motion_doc and motion_doc["type"] == "BlendTree" else None,
                "speed": p.get("m_Speed"),
                "cycle_offset": p.get("m_CycleOffset"),
                "mirror": p.get("m_Mirror"),
                "write_default_values": p.get("m_WriteDefaultValues"),
                "transitions": [(x or {}).get("fileID") for x in (p.get("m_Transitions") or [])],
            })
        elif d["type"] == "BlendTree":
            children = []
            for child in p.get("m_Childs") or []:
                if not isinstance(child, dict):
                    continue
                motion_ref = ref(child.get("m_Motion"), guids)
                motion_doc = by_id.get((motion_ref or {}).get("file_id"))
                motion_type = motion_doc["type"] if motion_doc else ("AnimationClip" if (motion_ref or {}).get("resolved_path") else "unresolved")
                motion_name = motion_doc["data"].get("m_Name") if motion_doc else None
                if not motion_name and (motion_ref or {}).get("resolved_path"):
                    motion_name = Path(motion_ref["resolved_path"]).stem
                children.append({
                    "motion": motion_ref,
                    "motion_type": motion_type,
                    "motion_name": motion_name,
                    "threshold": child.get("m_Threshold"),
                    "position": child.get("m_Position"),
                    "time_scale": child.get("m_TimeScale"),
                    "cycle_offset": child.get("m_CycleOffset"),
                    "direct_blend_parameter": child.get("m_DirectBlendParameter"),
                    "mirror": child.get("m_Mirror"),
                })
            blend_trees.append({
                "file_id": d["file_id"],
                "name": p.get("m_Name"),
                "blend_type": p.get("m_BlendType"),
                "blend_parameter": p.get("m_BlendParameter"),
                "blend_parameter_y": p.get("m_BlendParameterY"),
                "min_threshold": p.get("m_MinThreshold"),
                "max_threshold": p.get("m_MaxThreshold"),
                "use_automatic_thresholds": p.get("m_UseAutomaticThresholds"),
                "normalized_blend_values": p.get("m_NormalizedBlendValues"),
                "children": children,
            })
        elif d["type"] == "AnimatorStateMachine":
            state_machines.append({
                "file_id": d["file_id"],
                "name": p.get("m_Name"),
                "default_state": (p.get("m_DefaultState") or {}).get("fileID"),
                "child_states": [(x or {}).get("state", {}).get("fileID") for x in (p.get("m_ChildStates") or [])],
                "child_state_machines": [(x or {}).get("stateMachine", {}).get("fileID") for x in (p.get("m_ChildStateMachines") or [])],
                "any_state_transitions": [(x or {}).get("fileID") for x in (p.get("m_AnyStateTransitions") or [])],
                "entry_transitions": [(x or {}).get("fileID") for x in (p.get("m_EntryTransitions") or [])],
            })
        elif d["type"] in ("AnimatorStateTransition", "AnimatorTransition"):
            transitions.append({
                "file_id": d["file_id"],
                "destination_state": (p.get("m_DstState") or {}).get("fileID"),
                "destination_state_machine": (p.get("m_DstStateMachine") or {}).get("fileID"),
                "conditions": p.get("m_Conditions") or [],
                "duration": p.get("m_Duration"),
                "exit_time": p.get("m_ExitTime"),
                "has_exit_time": p.get("m_HasExitTime"),
                "can_transition_to_self": p.get("m_CanTransitionToSelf"),
            })
        elif d["type"] == "AnimatorController":
            controllers.append({
                "file_id": d["file_id"],
                "parameters": p.get("m_AnimatorParameters") or [],
                "layers": p.get("m_AnimatorLayers") or [],
            })
    state_names = {s["file_id"]: s["name"] for s in states}
    machine_names = {m["file_id"]: m["name"] for m in state_machines}
    blend_tree_names = {b["file_id"]: b["name"] for b in blend_trees}
    for machine in state_machines:
        machine["default_state_name"] = state_names.get(machine["default_state"])
        machine["child_state_names"] = [state_names.get(x) for x in machine["child_states"]]
        machine["child_machine_names"] = [machine_names.get(x) for x in machine["child_state_machines"]]
    for state in states:
        state["transition_details"] = [t for t in transitions if t["file_id"] in state["transitions"]]
        if state.get("blend_tree_id") is not None:
            state["blend_tree_name"] = blend_tree_names.get(state["blend_tree_id"])
    return {
        "source": path.as_posix(),
        "document_count": len(docs),
        "class_counts": {name: sum(1 for d in docs if d["type"] == name) for name in sorted({d["type"] for d in docs})},
        "controllers": controllers,
        "state_machines": state_machines,
        "states": states,
        "transitions": transitions,
        "blend_trees": blend_trees,
    }

def extract_clip(path: Path):
    docs=parse_documents(path)
    clip=next((d for d in docs if d["type"]=="AnimationClip"),None)
    if clip is None:
        return None
    p=clip["data"]
    curve_fields=("m_PositionCurves","m_RotationCurves","m_ScaleCurves","m_FloatCurves","m_PPtrCurves","m_EditorCurves")
    curves={}
    for field in curve_fields:
        items=p.get(field) or []
        curves[field]=items
    return {
        "source_path":path.as_posix(),
        "name":p.get("m_Name"),
        "sample_rate":p.get("m_SampleRate"),
        "legacy":p.get("m_Legacy"),
        "compressed":p.get("m_Compressed"),
        "high_quality_curve":p.get("m_UseHighQualityCurve"),
        "clip_settings":p.get("m_AnimationClipSettings"),
        "events":p.get("m_Events") or [],
        "curve_counts":{key:len(value) for key,value in curves.items()},
        "curves":curves,
    }


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--assets-root",type=Path,required=True)
    parser.add_argument("--controller",default="AnimatorController/FallGuy_AC.controller")
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    controller_path=args.assets_root/args.controller
    if not controller_path.exists():
        matches=list(args.assets_root.rglob(Path(args.controller).name))
        if not matches:
            raise SystemExit(f"Animator controller not found: {args.controller}")
        controller_path=matches[0]
    guids=guid_index(args.assets_root)
    controller=extract_controller(controller_path,guids)
    referenced={s["motion"]["resolved_path"] for s in controller["states"] if s.get("motion") and s["motion"].get("resolved_path")}
    for blend_tree in controller.get("blend_trees", []):
        for child in blend_tree.get("children", []):
            motion = child.get("motion") or {}
            if motion.get("resolved_path"):
                referenced.add(motion["resolved_path"])
    clips=[]
    for path in args.assets_root.rglob("*.anim"):
        rel=path.relative_to(args.assets_root).as_posix()
        if rel not in referenced and "FallGuy" not in path.name and "FG_" not in path.name:
            continue
        try:
            clip=extract_clip(path)
            if clip:
                # Store the same root-relative path format used by Animator motion GUID resolution.
                # Absolute runner paths cannot match the controller's resolved asset paths.
                clip["source_path"] = rel
                clips.append(clip)
        except Exception as exc:
            clips.append({"source_path":rel,"error":f"{type(exc).__name__}: {exc}"[:500]})
    report={
        "schema":"unity-animator-controller-and-clips/v1",
        "controller":controller,
        "referenced_clip_paths":sorted(referenced),
        "clip_count":len(clips),
        "blend_tree_count":len(controller.get("blend_trees", [])),
        "clips":clips,
        "limitations":[
            "This is source-structure extraction; it does not yet convert Unity curves into Godot Animation resources.",
            "BlendTree and nested state-machine semantics require explicit conversion.",
            "Humanoid Avatar retargeting and root-motion equivalence require runtime validation.",
        ],
    }
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({
        "controller_states":len(controller["states"]),
        "state_machines":len(controller["state_machines"]),
        "transitions":len(controller["transitions"]),
        "referenced_clips":len(referenced),
        "blend_trees":len(controller.get("blend_trees", [])),
        "clips_extracted":len(clips),
    },indent=2))


if __name__=="__main__":
    main()
