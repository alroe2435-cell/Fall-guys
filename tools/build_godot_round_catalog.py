#!/usr/bin/env python3
"""Build a Godot scene-preview catalog without treating filenames as playable rounds."""
from __future__ import annotations
import argparse
import json
from pathlib import Path

KUDO_SCENE_ALIASES = {
    "ChompChomp_01": "ChompChomp",
    "JumpClub_01": "JumpClub",
    "JumpShowdown_01": "JumpShowdown",
    "Tunnel_01": "Tunnel",
    "TailTag_2": "TailTag",
    "BallHogs_01": "BallHogs",
    "ConveyorArena_01": "ConveyorArena",
    "FallBall_5": "FallBall",
    "Hoops_01": "Hoops",
    "ChickenChase_01": "ChickenChase",
}

ROUNDS = [
    "Dizzy Heights", "Door Dash", "Fruit Chute", "Gate Crash", "Hit Parade",
    "See Saw", "Slime Climb", "The Whirlygig", "Tip Toe", "Block Party",
    "Jump Club", "Roll Out", "Perfect Match", "Tail Tag", "Team Tail Tag",
    "Royal Fumble", "Egg Scramble", "Fall Ball", "Hoarders", "Jinxed",
    "Rock 'N' Roll", "Hoopsie Daisy", "Jump Showdown", "Hex-A-Gone", "Fall Mountain",
]


def kudo_scene_candidates(scene_name: str) -> list[tuple[str, str]]:
    raw = Path(scene_name).stem
    candidates = [(raw, "exact_kudo_scene_name")]
    if raw.startswith("FallGuy_"):
        stripped = raw[len("FallGuy_"):]
        candidates.append((stripped, "fallguy_prefix_stripped"))
        alias = KUDO_SCENE_ALIASES.get(stripped)
        if alias:
            candidates.append((alias, "explicit_original_scene_alias"))
    return candidates


def build(inventory_path: Path, graph_index_path: Path, kudo_evidence_path: Path | None = None) -> dict:
    inventory = json.loads(inventory_path.read_text(encoding="utf-8"))
    graph_index = json.loads(graph_index_path.read_text(encoding="utf-8"))
    graph_by_scene = {row["scene_name"]: row for row in graph_index.get("scenes", [])}
    graph_by_stem = {Path(row["scene_name"]).stem.casefold(): row for row in graph_index.get("scenes", [])}
    kudo_evidence = json.loads(kudo_evidence_path.read_text(encoding="utf-8")) if kudo_evidence_path else None
    kudo_by_round = {
        row["official_round_name"]: row
        for row in (kudo_evidence or {}).get("season1_rounds", [])
    }
    kudo_source = (kudo_evidence or {}).get("source", {})
    kudo_archetypes = {
        row.get("name"): row
        for row in (kudo_evidence or {}).get("archetypes", [])
    }
    confirmed = inventory.get("confirmed_round_scene_matches", {})
    candidates = inventory.get("candidate_round_scene_matches_not_yet_verified", {})
    rows = []
    for index, name in enumerate(ROUNDS, 1):
        if name in confirmed:
            names = confirmed[name]
            mapping = "confirmed_scene_name_match"
        elif name in candidates:
            names = candidates[name]
            mapping = "candidate_scene_name_match_not_verified"
        else:
            names = []
            mapping = "no_scene_name_match"
        sources = []
        for scene_name in names:
            graph = graph_by_scene.get(scene_name) or graph_by_stem.get(Path(scene_name).stem.casefold())
            sources.append({
                "scene_name": scene_name,
                "graph_path": graph.get("graph_path") if graph else None,
                "graph_available": graph is not None,
                "game_object_count": graph.get("game_object_count", 0) if graph else 0,
                "component_count": graph.get("component_count", 0) if graph else 0,
            })
        if sources and not any(row["graph_available"] for row in sources):
            mapping = mapping + "_graph_missing"

        kudo_row = kudo_by_round.get(name)
        kudo_attachment = None
        if kudo_row:
            kudo_scene_name = kudo_row.get("scene_name")
            kudo_graph = None
            kudo_match_method = None
            for candidate_stem, match_method in kudo_scene_candidates(kudo_scene_name or ""):
                kudo_graph = graph_by_scene.get(candidate_stem) or graph_by_stem.get(candidate_stem.casefold())
                if kudo_graph:
                    kudo_match_method = match_method
                    break
            archetype_audio = kudo_archetypes.get(kudo_row.get("archetype"), {})
            kudo_attachment = {
                "evidence_status": "kudo_config_candidate_not_original_source_confirmation",
                "source_archive": kudo_source.get("archive"),
                "source_archive_sha256": kudo_source.get("archive_sha256"),
                "source_text_asset": kudo_source.get("text_asset"),
                "kudo_round_id": kudo_row.get("kudo_round_id"),
                "display_name_key": kudo_row.get("display_name_key"),
                "scene_name": kudo_scene_name,
                "archetype": kudo_row.get("archetype"),
                "archetype_audio": {
                    "soundbank": archetype_audio.get("soundbank"),
                    "soundevent": archetype_audio.get("soundevent"),
                    "tag_colour": archetype_audio.get("tag_colour"),
                } if archetype_audio else None,
                "loading_screen_name": kudo_row.get("loading_screen_name"),
                "level_badge_name": kudo_row.get("level_badge_name"),
                "scene_graph_match_in_original_inventory": kudo_graph is not None,
                "cross_build_mapping_status": "kudo_config_crosschecked_to_original_scene_asset" if kudo_graph else "kudo_config_scene_not_found_in_original_inventory",
                "scene_name_match_method": kudo_match_method,
                "matched_original_scene_name": kudo_graph.get("scene_name") if kudo_graph else None,
                "original_graph_path": kudo_graph.get("graph_path") if kudo_graph else None,
            }
        row = {
            "season": 1,
            "roster_index": index,
            "official_round_name": name,
            "mapping_status": mapping,
            "source_scenes": sources,
            "runtime_status": "structural_preview_only_not_a_playable_round",
        }
        if kudo_attachment:
            row["kudo_evidence"] = kudo_attachment
        rows.append(row)
    return {
        "schema": "fall-guys-season1-godot-round-catalog/v1",
        "status": "SOURCE_SCENE_CATALOG_NOT_PLAYABLE_GAME",
        "round_count": len(rows),
        "source_scene_count": graph_index.get("scene_count", 0),
        "kudo_evidence_round_count": sum(1 for row in rows if "kudo_evidence" in row),
        "kudo_original_scene_crosscheck_count": sum(1 for row in rows if row.get("kudo_evidence", {}).get("scene_graph_match_in_original_inventory")),
        "rounds": rows,
        "limitations": [
            "Confirmed means only that the original source scene filename matched an existing confirmed alias; it does not prove full round behavior.",
            "Candidate mappings remain unverified and are not promoted automatically.",
            "Kudo APK round metadata is a separate evidence source and never promotes an original-source mapping by itself.",
            "A Kudo scene-graph match means only that a similarly named scene is present in the recovered original inventory; it does not prove behavior equivalence.",
            "The Godot preview builder recreates serialized scene structure, transforms, mesh references and supported physics components only.",
            "Round rules, scripts, triggers, animations, materials, audio and network authority require separate implementation and runtime verification.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--inventory", type=Path, required=True)
    parser.add_argument("--scene-graph-index", type=Path, required=True)
    parser.add_argument("--kudo-evidence", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = build(args.inventory, args.scene_graph_index, args.kudo_evidence)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": result["status"],
        "round_count": result["round_count"],
        "source_scene_count": result["source_scene_count"],
        "kudo_evidence_round_count": result["kudo_evidence_round_count"],
        "kudo_original_scene_crosscheck_count": result["kudo_original_scene_crosscheck_count"],
        "confirmed_scene_matches": sum(x["mapping_status"] == "confirmed_scene_name_match" for x in result["rounds"]),
        "candidate_scene_matches": sum(x["mapping_status"] == "candidate_scene_name_match_not_verified" for x in result["rounds"]),
    }, indent=2))


if __name__ == "__main__":
    main()
