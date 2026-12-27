#!/usr/bin/env python3
"""Inventory every recovered Unity scene and map only evidence-backed Season 1 names."""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path

import yaml


CONFIRMED_ROUND_SCENES = {
    "See Saw": ["FallGuy_SeeSaw_100"],
    "Door Dash": ["DoorDash"],
    "Tip Toe": ["TipToe"],
    "Block Party": ["BlockParty"],
    "Jump Club": ["JumpClub"],
    "Tail Tag": ["TailTag"],
    "Fall Ball": ["FallBall"],
    "Jinxed": ["Jinxed"],
    "Rock 'N' Roll": ["RockNRoll"],
    "Jump Showdown": ["JumpShowdown"],
}

CANDIDATE_ROUND_SCENES = {
    "Egg Scramble": ["EggGrab"],
    "Hoopsie Daisy": ["Hoops"],
    "The Whirlygig": ["Whirlygig"],
    "Hoarders": ["BallHogs"],
    "Team Tail Tag": ["Tailtag_Teams"],
}

SEASON_ONE_ROUNDS = [
    "Dizzy Heights", "Door Dash", "Fruit Chute", "Gate Crash", "Hit Parade",
    "See Saw", "Slime Climb", "The Whirlygig", "Tip Toe", "Block Party",
    "Jump Club", "Roll Out", "Perfect Match", "Tail Tag", "Team Tail Tag",
    "Royal Fumble", "Egg Scramble", "Fall Ball", "Hoarders", "Jinxed",
    "Rock 'N' Roll", "Hoopsie Daisy", "Jump Showdown", "Hex-A-Gone", "Fall Mountain",
]


def parse_scene(path: Path) -> dict:
    text = path.read_text(encoding="utf-8", errors="replace")
    matches = list(re.finditer(r"^--- !u!(\d+) &(-?\d+)\s*$", text, re.MULTILINE))
    counts: Counter[str] = Counter()
    names: list[str] = []
    scripts: Counter[str] = Counter()
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        try:
            parsed = yaml.safe_load(text[match.end():end])
        except yaml.YAMLError:
            continue
        if not isinstance(parsed, dict) or not parsed:
            continue
        type_name, payload = next(iter(parsed.items()))
        if not isinstance(payload, dict):
            continue
        counts[type_name] += 1
        if int(match.group(1)) == 1:
            names.append(str(payload.get("m_Name", "")))
        if int(match.group(1)) == 114:
            script = payload.get("m_Script", {})
            if isinstance(script, dict) and script.get("guid"):
                scripts[str(script["guid"]).lower()] += 1
    return {
        "source_path": path.as_posix(),
        "scene_name": path.name,
        "document_count": len(matches),
        "game_object_count": counts.get("GameObject", 0),
        "transform_count": counts.get("Transform", 0) + counts.get("RectTransform", 0),
        "mono_behaviour_count": counts.get("MonoBehaviour", 0),
        "class_counts": dict(sorted(counts.items())),
        "game_object_names_sample": names[:80],
        "mono_behaviour_script_guids": dict(scripts.most_common(40)),
    }


def _normalized(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.casefold())


def _match_scene_alias(scene_key: str, alias: str) -> bool:
    normalized_key = _normalized(scene_key)
    normalized_alias = _normalized(alias)
    index = normalized_key.find(normalized_alias)
    if index < 0:
        return False
    remainder = normalized_key[index + len(normalized_alias):]
    return remainder == "" or remainder.isdigit()


def inventory_scenes(assets_root: Path) -> dict:
    scene_paths = sorted(assets_root.rglob("*.unity"))
    scenes = [parse_scene(path) for path in scene_paths]
    # Match against the filename stem: the extension is metadata, not part of
    # Unity's scene alias. This also permits numeric scene suffixes (e.g. _100).
    by_name = {_normalized(Path(scene["scene_name"]).stem): scene for scene in scenes}
    confirmed = {}
    for round_name, aliases in CONFIRMED_ROUND_SCENES.items():
        found = []
        for alias in aliases:
            match = next((scene for key, scene in by_name.items() if _match_scene_alias(key, alias)), None)
            if match:
                found.append(match["scene_name"])
        if found:
            confirmed[round_name] = found
    candidates = {}
    for round_name, aliases in CANDIDATE_ROUND_SCENES.items():
        found = []
        for alias in aliases:
            match = next((scene for key, scene in by_name.items() if _normalized(alias) in key), None)
            if match:
                found.append(match["scene_name"])
        if found:
            candidates[round_name] = found
    mapped = set(confirmed) | set(candidates)
    return {
        "schema": "unity-scene-inventory/v1",
        "scene_count": len(scenes),
        "season_one_round_count": len(SEASON_ONE_ROUNDS),
        "confirmed_round_scene_matches": confirmed,
        "candidate_round_scene_matches_not_yet_verified": candidates,
        "rounds_without_scene_match": [name for name in SEASON_ONE_ROUNDS if name not in mapped],
        "scenes": scenes,
        "limitations": [
            "A scene filename or asset-name match is discovery evidence, not proof that the scene implements a round.",
            "Prefab inheritance, runtime-loaded scenes, addressables and mode-specific composition may hide round content.",
            "Only exact source inspection and runtime behavior tests can promote candidate matches to confirmed mappings.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--assets-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = inventory_scenes(args.assets_root)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "scene_count": report["scene_count"],
        "confirmed_round_matches": len(report["confirmed_round_scene_matches"]),
        "candidate_round_matches": len(report["candidate_round_scene_matches_not_yet_verified"]),
        "unmatched_rounds": len(report["rounds_without_scene_match"]),
    }, indent=2))


if __name__ == "__main__":
    main()
