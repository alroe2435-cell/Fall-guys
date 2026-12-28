#!/usr/bin/env python3
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "build_godot_round_catalog.py"
SPEC = importlib.util.spec_from_file_location("round_catalog", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class GodotRoundCatalogTest(unittest.TestCase):
    def test_all_25_rounds_keep_confirmed_candidate_and_unknown_states_distinct(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            inventory = root / "inventory.json"
            graphs = root / "graphs.json"
            inventory.write_text(json.dumps({
                "confirmed_round_scene_matches": {"See Saw": ["FallGuy_SeeSaw_100.unity"]},
                "candidate_round_scene_matches_not_yet_verified": {"Egg Scramble": ["EggGrab.unity"]},
            }), encoding="utf-8")
            graphs.write_text(json.dumps({
                "scene_count": 2,
                "scenes": [
                    {"scene_name": "FallGuy_SeeSaw_100.unity", "graph_path": "SeeSaw.json", "game_object_count": 684, "component_count": 900},
                    {"scene_name": "EggGrab.unity", "graph_path": "EggGrab.json", "game_object_count": 10, "component_count": 20},
                ],
            }), encoding="utf-8")
            result = MODULE.build(inventory, graphs)
            by_name = {row["official_round_name"]: row for row in result["rounds"]}
            self.assertEqual(result["round_count"], 25)
            self.assertEqual(by_name["See Saw"]["mapping_status"], "confirmed_scene_name_match")
            self.assertEqual(by_name["Egg Scramble"]["mapping_status"], "candidate_scene_name_match_not_verified")
            self.assertEqual(by_name["Dizzy Heights"]["mapping_status"], "no_scene_name_match")
            self.assertEqual(by_name["See Saw"]["source_scenes"][0]["graph_path"], "SeeSaw.json")
            self.assertEqual(by_name["See Saw"]["runtime_status"], "structural_preview_only_not_a_playable_round")




    def test_kudo_evidence_source_is_pinned_and_covers_exact_launch_roster(self):
        evidence_path = Path(__file__).resolve().parents[1] / "evidence" / "kudo" / "kudo-season1-round-evidence.json"
        evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
        self.assertEqual(len(evidence["season1_rounds"]), 25)
        self.assertEqual(
            {row["official_round_name"] for row in evidence["season1_rounds"]},
            set(MODULE.ROUNDS),
        )
        self.assertEqual(len(evidence["additional_rounds"]), 2)
        self.assertEqual(evidence["source"]["archive_sha256"], "cc5e8d81a22b280f7147f8daad747e4521527277c7441fc98e2fc489ac1782ba")
        self.assertFalse(evidence["interpretation"]["original_source_confirmation"])


    def test_all_kudo_season1_scene_names_crosscheck_to_original_unity_scene_names(self):
        original_scene_names = [
            "Block_Party", "Gauntlet_02_01", "DoorDash", "FallMountain_Hub_Complete",
            "DodgeFall", "ChompChomp", "Gauntlet_01", "FloorFall", "JumpClub",
            "JumpShowdown", "MatchFall", "Tunnel", "Arena_01", "SeeSaw_variant2",
            "Lava_02", "TailTag", "TipToe", "Gauntlet_03", "BallHogs",
            "ConveyorArena", "EggGrab", "FallBall", "Hoops", "TeamInfected", "RocknRoll",
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            inventory = root / "inventory.json"
            graphs = root / "graphs.json"
            evidence_path = Path(__file__).resolve().parents[1] / "evidence" / "kudo" / "kudo-season1-round-evidence.json"
            inventory.write_text(json.dumps({
                "confirmed_round_scene_matches": {},
                "candidate_round_scene_matches_not_yet_verified": {},
            }), encoding="utf-8")
            graphs.write_text(json.dumps({
                "scene_count": len(original_scene_names),
                "scenes": [
                    {"scene_name": name + ".unity", "graph_path": name + ".json", "game_object_count": 1, "component_count": 1}
                    for name in original_scene_names
                ],
            }), encoding="utf-8")
            result = MODULE.build(inventory, graphs, evidence_path)
            self.assertEqual(result["kudo_evidence_round_count"], 25)
            self.assertEqual(result["kudo_original_scene_crosscheck_count"], 25)
            self.assertTrue(all(row["kudo_evidence"]["scene_graph_match_in_original_inventory"] for row in result["rounds"]))
            self.assertTrue(all(row["mapping_status"] == "no_scene_name_match" for row in result["rounds"]))

    def test_kudo_evidence_attaches_scene_candidate_without_promoting_mapping(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            inventory = root / "inventory.json"
            graphs = root / "graphs.json"
            kudo = root / "kudo.json"
            inventory.write_text(json.dumps({
                "confirmed_round_scene_matches": {},
                "candidate_round_scene_matches_not_yet_verified": {},
            }), encoding="utf-8")
            graphs.write_text(json.dumps({
                "scene_count": 1,
                "scenes": [
                    {"scene_name": "FallGuy_Gauntlet_02_01.unity", "graph_path": "Gauntlet02.json", "game_object_count": 40, "component_count": 80},
                ],
            }), encoding="utf-8")
            kudo.write_text(json.dumps({
                "source": {
                    "archive": "ProjectKudo.zip",
                    "archive_sha256": "cc5e8d81a22b280f7147f8daad747e4521527277c7441fc98e2fc489ac1782ba",
                    "text_asset": "KudoContent",
                },
                "season1_rounds": [
                    {
                        "official_round_name": "Dizzy Heights",
                        "kudo_round_id": "knockout_dizzyheights_opener",
                        "display_name_key": "localised_strings.level_name_gauntlet_02",
                        "scene_name": "FallGuy_Gauntlet_02_01",
                        "archetype": "Race",
                        "loading_screen_name": "Splash_Rotatonator",
                        "level_badge_name": "Rotatonator",
                    },
                ],
                "archetypes": [
                    {"name": "Race", "soundbank": "BNK_Music_Gameplay_Race", "soundevent": "MUS_InGame_Round_Race", "tag_colour": "#00EC6A"},
                ],
            }), encoding="utf-8")
            result = MODULE.build(inventory, graphs, kudo)
            by_name = {row["official_round_name"]: row for row in result["rounds"]}
            dizzy = by_name["Dizzy Heights"]
            self.assertEqual(dizzy["mapping_status"], "no_scene_name_match")
            self.assertEqual(dizzy["kudo_evidence"]["evidence_status"], "kudo_config_candidate_not_original_source_confirmation")
            self.assertEqual(dizzy["kudo_evidence"]["scene_name"], "FallGuy_Gauntlet_02_01")
            self.assertTrue(dizzy["kudo_evidence"]["scene_graph_match_in_original_inventory"])
            self.assertEqual(dizzy["kudo_evidence"]["cross_build_mapping_status"], "kudo_config_crosschecked_to_original_scene_asset")
            self.assertEqual(dizzy["kudo_evidence"]["original_graph_path"], "Gauntlet02.json")
            self.assertEqual(dizzy["kudo_evidence"]["archetype_audio"]["soundbank"], "BNK_Music_Gameplay_Race")
            self.assertEqual(dizzy["kudo_evidence"]["archetype_audio"]["soundevent"], "MUS_InGame_Round_Race")
            self.assertEqual(result["kudo_evidence_round_count"], 1)

if __name__ == "__main__":
    unittest.main()
