#!/usr/bin/env python3
"""Extract source-grounded player-physics evidence from AssetRipper and Cpp2IL ISIL.

This is an evidence collector, not a decompiler and not a physics implementation.
It preserves source paths and short excerpts so later Godot code is based on the
original controller/configuration rather than guessed constants.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

TERMS = (
    "FallGuysCharacterController",
    "CharacterControllerData",
    "MotorFunctionMovement",
    "MotorFunctionJump",
    "MotorFunctionDive",
    "MotorFunctionGrab",
    "MotorFunctionRagdoll",
    "MotorAgent",
    "PhysicsSimulator",
    "PhysicsManager",
)
METHOD_TERMS = (
    "UpdateMovement", "FixedUpdate", "Move", "Accelerat", "Decelerat",
    "Jump", "Dive", "Grab", "Ragdoll", "Ground", "Velocity",
    "Rotation", "Gravity", "Friction", "Drag", "StepPhysics",
)
MAX_EXCERPTS_PER_FILE = 24
MAX_LINE_CHARS = 900


def extract_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--unity-root", type=Path, required=True)
    parser.add_argument("--isil-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    unity_hits = []
    for path in args.unity_root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in {".asset", ".prefab", ".unity", ".yaml", ".txt", ".cs"}:
            continue
        text = extract_text(path)
        if not text:
            continue
        found = [term for term in TERMS if term.lower() in text.lower()]
        if not found:
            continue
        lines = text.splitlines()
        excerpts = []
        for index, line in enumerate(lines):
            if any(term.lower() in line.lower() for term in found):
                start, end = max(0, index - 2), min(len(lines), index + 4)
                excerpts.append({"line": index + 1, "text": "\n".join(lines[start:end])[:MAX_LINE_CHARS]})
                if len(excerpts) >= MAX_EXCERPTS_PER_FILE:
                    break
        unity_hits.append({
            "path": path.relative_to(args.unity_root).as_posix(),
            "matched_terms": found,
            "excerpts": excerpts,
        })

    isil_hits = []
    for path in args.isil_root.rglob("*"):
        if not path.is_file():
            continue
        text = extract_text(path)
        if not text:
            continue
        lower = text.lower()
        matched = [term for term in TERMS if term.lower() in lower]
        if not matched:
            continue
        lines = text.splitlines()
        selected = []
        for index, line in enumerate(lines):
            if any(term.lower() in line.lower() for term in TERMS) or any(term.lower() in line.lower() for term in METHOD_TERMS):
                start, end = max(0, index - 2), min(len(lines), index + 5)
                selected.append({"line": index + 1, "text": "\n".join(lines[start:end])[:MAX_LINE_CHARS]})
                if len(selected) >= MAX_EXCERPTS_PER_FILE:
                    break
        isil_hits.append({
            "path": path.relative_to(args.isil_root).as_posix(),
            "matched_types": matched,
            "excerpts": selected,
        })

    # Preserve complete, bounded method evidence for the player motor. ISIL is
    # a recovered representation, not original C# source.
    selected_methods = {
        "MotorFunctionMovement": (
            "GetTargetVelocity", "ApplyNormalMovement", "ApplyMovementDirect",
            "UpdateVelocityDirect", "DetermineNewVelocity", "UpdateVelocity",
            "SlowToStop", "get_TurnSpeed", "get_MaxSpeed", "GetVelocityScaleCurve",
        ),
        "MotorFunctionJump": ("CanJump", "get_JumpForce", "CalculateSlopeAdjustedVertical"),
        "MotorFunctionDive": ("CanDive",),
        "MotorFunctionGrab": (
            "get_CanPerformGrabAction", "StartGrabCooldown", "OnUpdate",
            "CheckValidGrabTarget", "IsValidTarget",
        ),
        "MotorFunctionRagdoll": ("SetRagdollPhysicsMaterial", "RestoreDefaultPhysicsMaterial"),
        "FallGuysCharacterController": (
            "FixedUpdate", "UpdateGravity", "ApplyExternalForce", "ApplyPushingVelocity",
            "CalculateMovingObjectInheritedVelocity", "WasCollisionLandingFromJump",
        ),
    }
    method_evidence = []
    for path in args.isil_root.rglob("*.txt"):
        type_name = path.stem
        wanted = selected_methods.get(type_name)
        if not wanted:
            continue
        text = extract_text(path)
        starts = list(re.finditer(r"^Method: ", text, re.MULTILINE))
        for index, match in enumerate(starts):
            end = starts[index + 1].start() if index + 1 < len(starts) else len(text)
            block = text[match.start():end]
            header = block.splitlines()[0].strip()
            if not any(term in header for term in wanted):
                continue
            pieces = block.split("ISIL:", 1)
            disassembly = pieces[0].split("Disassembly:", 1)[-1].strip()
            isil = pieces[1].strip() if len(pieces) > 1 else ""
            method_evidence.append({
                "source_path": path.relative_to(args.isil_root).as_posix(),
                "method": header.removeprefix("Method: ").strip(),
                "disassembly": disassembly[:18000],
                "isil": isil[:24000],
            })

    serialized_controller_data = []
    for path in args.unity_root.rglob("CharacterControllerData.asset"):
        serialized_controller_data.append({
            "source_path": path.relative_to(args.unity_root).as_posix(),
            "serialized_text": extract_text(path)[:50000],
        })

    report = {
        "schema": "fall-guys-player-physics-evidence/v2",
        "status": "EVIDENCE_ONLY_NOT_RECONSTRUCTED_PHYSICS",
        "policy": "Do not invent numerical movement constants or claim fidelity from class names alone.",
        "unity_files_scanned": sum(1 for p in args.unity_root.rglob("*") if p.is_file()),
        "isil_files_scanned": sum(1 for p in args.isil_root.rglob("*") if p.is_file()),
        "unity_hits": unity_hits,
        "isil_hits": isil_hits,
        "selected_method_evidence": method_evidence,
        "serialized_character_controller_data": serialized_controller_data,
        "follow_up": [
            "Resolve CharacterControllerData serialized fields and referenced GUIDs.",
            "Extract complete method bodies for movement, jump, dive, grab and ragdoll.",
            "Cross-check ISIL/native operations and call graph before implementing Godot behavior.",
            "Calibrate against original runtime recordings before calling physics faithful.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "unity_files_scanned": report["unity_files_scanned"],
        "unity_hits": len(unity_hits),
        "isil_files_scanned": report["isil_files_scanned"],
        "isil_hits": len(isil_hits),
        "status": report["status"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
