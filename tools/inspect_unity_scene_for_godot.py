#!/usr/bin/env python3
"""Extract a Unity YAML scene graph and external asset references for Godot."""
from __future__ import annotations
import argparse
import json
import re
from collections import Counter
from pathlib import Path
import yaml


def parse_documents(path: Path):
    text=path.read_text(encoding="utf-8",errors="replace")
    matches=list(re.finditer(r"^--- !u!(\d+) &(-?\d+)\s*$",text,re.MULTILINE))
    docs=[]
    for index,match in enumerate(matches):
        end=matches[index+1].start() if index+1<len(matches) else len(text)
        body=text[match.end():end]
        try:
            parsed=yaml.safe_load(body)
        except yaml.YAMLError:
            continue
        if isinstance(parsed,dict) and parsed:
            type_name, payload=next(iter(parsed.items()))
            if isinstance(payload,dict):
                docs.append({
                    "class_id":int(match.group(1)),
                    "file_id":int(match.group(2)),
                    "type":type_name,
                    "data":payload,
                })
    return docs


def build_guid_index(assets_root: Path):
    result={}
    for meta in assets_root.rglob("*.meta"):
        try:
            text=meta.read_text(encoding="utf-8",errors="replace")
        except OSError:
            continue
        match=re.search(r"^guid:\s*([0-9a-fA-F]{32})\s*$",text,re.MULTILINE)
        if match:
            source=Path(str(meta)[:-5])
            result[match.group(1).lower()]=source.relative_to(assets_root).as_posix()
    return result


def ref_info(value, guid_index):
    if not isinstance(value,dict):
        return None
    guid=value.get("guid")
    result={"file_id":value.get("fileID")}
    if guid:
        result["guid"]=str(guid).lower()
        result["resolved_asset_path"]=guid_index.get(str(guid).lower())
    return result


def inspect_scene(scene_path: Path, assets_root: Path, guid_index: dict | None = None) -> dict:
    docs=parse_documents(scene_path)
    by_id={doc["file_id"]:doc for doc in docs}
    game_objects={}
    transforms={}
    components={}
    for doc in docs:
        payload=doc["data"]
        if doc["class_id"]==1:
            game_objects[doc["file_id"]]=payload
        elif doc["class_id"] in (4,224):
            transforms[doc["file_id"]]=payload
            components[doc["file_id"]]=doc
        else:
            components[doc["file_id"]]=doc

    if guid_index is None:
        guid_index=build_guid_index(assets_root)
    objects=[]
    for go_id,go in game_objects.items():
        comp_refs=[]
        for item in go.get("m_Component") or []:
            ref=(item or {}).get("component") or {}
            cid=ref.get("fileID")
            if cid in components:
                comp_refs.append(components[cid])
        transform_ref=next((c for c in comp_refs if c["class_id"] in (4,224)),None)
        transform=transform_ref["data"] if transform_ref else {}
        transform_id=transform_ref["file_id"] if transform_ref else None
        parent=(transform.get("m_Father") or {}).get("fileID",0)
        mesh_refs=[]
        skinned_renderers=[]
        animators=[]
        colliders=[]
        rigidbodies=[]
        joints=[]
        lights=[]
        audio_sources=[]
        renderers=[]
        mono_behaviours=[]
        for comp in comp_refs:
            payload=comp["data"]
            if comp["class_id"] in (33,137):
                mesh_ref=ref_info(payload.get("m_Mesh"),guid_index)
                if mesh_ref:
                    mesh_refs.append({"component_type":comp["type"],"component_file_id":comp["file_id"],"mesh":mesh_ref})
                if comp["class_id"]==137:
                    skinned_renderers.append({
                        "mesh":mesh_ref,
                        "root_bone_transform_file_id":(payload.get("m_RootBone") or {}).get("fileID"),
                        "bone_transform_file_ids":[(x or {}).get("fileID") for x in (payload.get("m_Bones") or [])],
                        "quality":payload.get("m_Quality"),
                        "update_when_offscreen":payload.get("m_UpdateWhenOffscreen"),
                        "skinned_motion_vectors":payload.get("m_SkinnedMotionVectors"),
                        "local_aabb":payload.get("m_LocalAABB"),
                        "blend_shape_weights":payload.get("m_BlendShapeWeights"),
                    })
            elif comp["class_id"]==95:
                animators.append({
                    "component_file_id":comp["file_id"],
                    "avatar":ref_info(payload.get("m_Avatar"),guid_index),
                    "controller":ref_info(payload.get("m_Controller"),guid_index),
                    "apply_root_motion":payload.get("m_ApplyRootMotion"),
                    "enabled":payload.get("m_Enabled"),
                    "culling_mode":payload.get("m_CullingMode"),
                    "update_mode":payload.get("m_UpdateMode"),
                })
            elif comp["class_id"] in (23,25):
                renderers.append({
                    "type":comp["type"],
                    "component_file_id":comp["file_id"],
                    "materials":[ref_info(x,guid_index) for x in (payload.get("m_Materials") or [])],
                })
            elif comp["class_id"] in (64,65,135,136):
                colliders.append({
                    "type":comp["type"],
                    "component_file_id":comp["file_id"],
                    "enabled":payload.get("m_Enabled",1),
                    "is_trigger":payload.get("m_IsTrigger",0),
                    "center":payload.get("m_Center"),
                    "size":payload.get("m_Size"),
                    "radius":payload.get("m_Radius"),
                    "height":payload.get("m_Height"),
                    "direction":payload.get("m_Direction"),
                    "mesh":ref_info(payload.get("m_Mesh"),guid_index) if comp["class_id"]==64 else None,
                    "convex":payload.get("m_Convex") if comp["class_id"]==64 else None,
                })
            elif comp["class_id"] in (59,153):
                joints.append({
                    "type":comp["type"],
                    "component_file_id":comp["file_id"],
                    "connected_body_file_id":(payload.get("m_ConnectedBody") or {}).get("fileID"),
                    "anchor":payload.get("m_Anchor"),
                    "axis":payload.get("m_Axis"),
                    "secondary_axis":payload.get("m_SecondaryAxis"),
                    "use_spring":payload.get("m_UseSpring"),
                    "spring":payload.get("m_Spring"),
                    "use_motor":payload.get("m_UseMotor"),
                    "motor":payload.get("m_Motor"),
                    "use_limits":payload.get("m_UseLimits"),
                    "limits":payload.get("m_Limits"),
                    "x_motion":payload.get("m_XMotion"),
                    "y_motion":payload.get("m_YMotion"),
                    "z_motion":payload.get("m_ZMotion"),
                    "angular_x_motion":payload.get("m_AngularXMotion"),
                    "angular_y_motion":payload.get("m_AngularYMotion"),
                    "angular_z_motion":payload.get("m_AngularZMotion"),
                    "linear_limit":payload.get("m_LinearLimit"),
                    "linear_limit_spring":payload.get("m_LinearLimitSpring"),
                    "angular_x_limit_spring":payload.get("m_AngularXLimitSpring"),
                    "angular_yz_limit_spring":payload.get("m_AngularYZLimitSpring"),
                    "low_angular_x_limit":payload.get("m_LowAngularXLimit"),
                    "high_angular_x_limit":payload.get("m_HighAngularXLimit"),
                    "angular_y_limit":payload.get("m_AngularYLimit"),
                    "angular_z_limit":payload.get("m_AngularZLimit"),
                    "slerp_drive":payload.get("m_SlerpDrive"),
                    "projection_mode":payload.get("m_ProjectionMode"),
                    "projection_distance":payload.get("m_ProjectionDistance"),
                    "projection_angle":payload.get("m_ProjectionAngle"),
                    "configured_in_world_space":payload.get("m_ConfiguredInWorldSpace"),
                    "swap_bodies":payload.get("m_SwapBodies"),
                    "break_force":payload.get("m_BreakForce"),
                    "break_torque":payload.get("m_BreakTorque"),
                    "enable_collision":payload.get("m_EnableCollision"),
                })
            elif comp["class_id"]==108:
                lights.append({
                    "type":payload.get("m_Type"),
                    "color":payload.get("m_Color"),
                    "intensity":payload.get("m_Intensity"),
                    "range":payload.get("m_Range"),
                    "spot_angle":payload.get("m_SpotAngle"),
                    "enabled":payload.get("m_Enabled",1),
                    "shadow_type":payload.get("m_Shadows",{}),
                })
            elif comp["class_id"]==82:
                audio_sources.append({
                    "clip":ref_info(payload.get("m_audioClip") or payload.get("m_Clip"),guid_index),
                    "volume":payload.get("m_Volume"),
                    "pitch":payload.get("m_Pitch"),
                    "loop":payload.get("Loop"),
                    "play_on_awake":payload.get("m_PlayOnAwake"),
                    "spatial_blend":payload.get("SpatialBlend"),
                    "mute":payload.get("Mute"),
                })
            elif comp["class_id"]==114:
                script_ref=ref_info(payload.get("m_Script"),guid_index)
                mono_behaviours.append({
                    "component_file_id":comp["file_id"],
                    "script":script_ref,
                    "enabled":payload.get("m_Enabled",1),
                    "serialized_fields":payload,
                })
            elif comp["class_id"]==54:
                rigidbodies.append({
                    "component_file_id":comp["file_id"],
                    "mass":payload.get("m_Mass"),
                    "drag":payload.get("m_Drag"),
                    "angular_drag":payload.get("m_AngularDrag"),
                    "use_gravity":payload.get("m_UseGravity"),
                    "is_kinematic":payload.get("m_IsKinematic"),
                    "constraints":payload.get("m_Constraints"),
                })
        objects.append({
            "file_id":go_id,
            "name":go.get("m_Name",""),
            "active":go.get("m_IsActive",1),
            "transform_file_id":transform_id,
            "parent_transform_file_id":parent,
            "position":transform.get("m_LocalPosition"),
            "rotation":transform.get("m_LocalRotation"),
            "scale":transform.get("m_LocalScale"),
            "mesh_references":mesh_refs,
            "skinned_renderers":skinned_renderers,
            "animators":animators,
            "renderers":renderers,
            "colliders":colliders,
            "rigidbodies":rigidbodies,
            "joints":joints,
            "lights":lights,
            "audio_sources":audio_sources,
            "mono_behaviours":mono_behaviours,
            "component_types":[c["type"] for c in comp_refs],
        })
    counts=Counter(doc["type"] for doc in docs)
    return {
        "schema":"unity-yaml-scene-graph/v1",
        "source_scene":scene_path.relative_to(assets_root).as_posix(),
        "document_count":len(docs),
        "class_counts":dict(counts),
        "game_object_count":len(game_objects),
        "transform_count":len(transforms),
        "component_count":len(components),
        "objects":objects,
        "unresolved_mesh_guids":[
            m["mesh"]["guid"]
            for obj in objects for m in obj["mesh_references"]
            if m["mesh"].get("guid") and not m["mesh"].get("resolved_asset_path")
        ],
        "prefab_instance_count":counts.get("PrefabInstance",0),
        "limitations":[
            "This is a structural extraction, not a complete Unity-to-Godot scene conversion.",
            "Prefab inheritance/overrides, materials, shaders, animation, lights and scripts need semantic handling.",
            "Unity local transforms and handedness require coordinate conversion and visual validation.",
        ],
    }


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--assets-root",type=Path,required=True)
    parser.add_argument("--scene-name",default="FallGuy_SeeSaw_100.unity")
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    matches=list(args.assets_root.rglob(args.scene_name))
    if not matches:
        raise SystemExit(f"Scene not found: {args.scene_name}")
    scene=matches[0]
    report=inspect_scene(scene,args.assets_root)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({
        "source_scene":report["source_scene"],
        "game_objects":report["game_object_count"],
        "transforms":report["transform_count"],
        "mesh_refs":sum(len(o["mesh_references"]) for o in report["objects"]),
        "colliders":sum(len(o["colliders"]) for o in report["objects"]),
        "unresolved_mesh_guids":len(report["unresolved_mesh_guids"]),
    },indent=2))


if __name__=="__main__":
    main()
