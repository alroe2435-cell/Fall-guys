#!/usr/bin/env python3
"""Normalize recovered Unity transform animation curves for a Godot runtime importer.

This deliberately converts only transform channels whose semantics are explicit.
Float/property and object-reference curves remain unsupported evidence. BlendTree
definitions are preserved structurally; Godot AnimationTree/BlendSpace conversion
still requires explicit implementation and runtime verification.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


CHANNELS = {
    "m_PositionCurves": "position",
    "m_RotationCurves": "rotation",
    "m_ScaleCurves": "scale",
}


def _number(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _vector(value: Any, channel: str) -> list[float] | None:
    if not isinstance(value, dict):
        return None
    if channel == "rotation":
        # Reflect Unity's left-handed Z axis into Godot's right-handed space.
        return [
            -_number(value.get("x")),
            -_number(value.get("y")),
            _number(value.get("z")),
            _number(value.get("w"), 1.0),
        ]
    z = _number(value.get("z"))
    if channel == "position":
        z = -z
    return [_number(value.get("x")), _number(value.get("y")), z]


def _curve_keys(curve_data: Any, channel: str) -> list[dict[str, Any]]:
    if not isinstance(curve_data, dict):
        return []
    curve = curve_data.get("curve", {})
    if not isinstance(curve, dict):
        return []
    raw_keys = curve.get("m_Curve", [])
    if not isinstance(raw_keys, list):
        return []
    result = []
    for key in raw_keys:
        if not isinstance(key, dict):
            continue
        value = _vector(key.get("value"), channel)
        if value is None:
            continue
        result.append({
            "time": max(0.0, _number(key.get("time"))),
            "value": value,
            "in_slope": key.get("inSlope"),
            "out_slope": key.get("outSlope"),
            "weighted_mode": key.get("weightedMode", 0),
            "in_weight": key.get("inWeight"),
            "out_weight": key.get("outWeight"),
            "tangent_mode": key.get("tangentMode"),
        })
    result.sort(key=lambda item: item["time"])
    return result


def normalize_report(report: dict[str, Any]) -> dict[str, Any]:
    normalized_clips = []
    unsupported = []
    for clip in report.get("clips", []):
        if not isinstance(clip, dict):
            continue
        clip_name = str(clip.get("name") or Path(str(clip.get("source_path", "unnamed"))).stem)
        tracks = []
        curves = clip.get("curves", {})
        if not isinstance(curves, dict):
            curves = {}
        for source_field, channel in CHANNELS.items():
            entries = curves.get(source_field, [])
            if not isinstance(entries, list):
                continue
            for entry in entries:
                if not isinstance(entry, dict):
                    continue
                path = str(entry.get("path", "")).strip("/")
                keys = _curve_keys(entry, channel)
                if not path or not keys:
                    continue
                tracks.append({
                    "channel": channel,
                    "unity_path": path,
                    "keys": keys,
                    "pre_infinity": (entry.get("curve") or {}).get("m_PreInfinity", 2),
                    "post_infinity": (entry.get("curve") or {}).get("m_PostInfinity", 2),
                })
        float_curves = curves.get("m_FloatCurves", [])
        if isinstance(float_curves, list):
            for entry in float_curves:
                if isinstance(entry, dict):
                    unsupported.append({
                        "clip": clip_name,
                        "kind": "float_property_curve",
                        "path": entry.get("path"),
                        "attribute": entry.get("attribute"),
                        "class_id": entry.get("classID"),
                        "reason": "Requires verified Unity component/property mapping.",
                    })
        object_curves = curves.get("m_PPtrCurves", [])
        if isinstance(object_curves, list):
            for entry in object_curves:
                if isinstance(entry, dict):
                    unsupported.append({
                        "clip": clip_name,
                        "kind": "object_reference_curve",
                        "path": entry.get("path"),
                        "attribute": entry.get("attribute"),
                        "reason": "Object-reference animation requires a typed resource binding.",
                    })
        duration = _number((clip.get("clip_settings") or {}).get("m_StopTime"))
        if not duration:
            duration = max((key["time"] for track in tracks for key in track["keys"]), default=0.0)
        normalized_clips.append({
            "name": clip_name,
            "source_path": clip.get("source_path"),
            "sample_rate": _number(clip.get("sample_rate"), 60.0),
            "duration": duration,
            "loop_time": bool((clip.get("clip_settings") or {}).get("m_LoopTime", False)),
            "tracks": tracks,
            "source_curve_counts": clip.get("curve_counts", {}),
        })
    return {
        "schema": "unity-animation-godot-normalized/v1",
        "source_schema": report.get("schema"),
        "controller": report.get("controller", {}),
        "clips": normalized_clips,
        "unsupported_curves": unsupported,
        "limitations": [
            "Transform values are coordinate-converted; tangent interpolation is retained as evidence but not yet reproduced.",
            "Unity float/property and object-reference curves are reported, not guessed.",
            "BlendTree definitions are preserved in controller metadata, but Godot AnimationTree/BlendSpace conversion is not yet implemented.",
            "Humanoid Avatar retargeting, nested state-machine semantics and root motion require explicit runtime conversion and validation.",
            "Animation tracks are normalized data; this file alone does not prove playback parity.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source = json.loads(args.input.read_text(encoding="utf-8"))
    result = normalize_report(source)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "clips": len(result["clips"]),
        "transform_tracks": sum(len(clip["tracks"]) for clip in result["clips"]),
        "unsupported_curves": len(result["unsupported_curves"]),
        "blend_trees": len((result.get("controller") or {}).get("blend_trees", [])),
        "status": "TRANSFORM_CURVES_NORMALIZED_WITH_EXPLICIT_LIMITATIONS",
    }, indent=2))


if __name__ == "__main__":
    main()
