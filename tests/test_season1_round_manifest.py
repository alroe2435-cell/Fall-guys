#!/usr/bin/env python3
import csv, importlib.util, json, tempfile, unittest
from pathlib import Path

SCRIPT=Path(__file__).resolve().parents[1]/"tools"/"build_season1_round_manifest.py"
spec=importlib.util.spec_from_file_location("round_manifest",SCRIPT)
module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)

class Season1RoundManifestTest(unittest.TestCase):
    def test_full_roster_and_explicit_unknowns(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            (d/"unified-reconstruction-summary.json").write_text(json.dumps({
                "round_asset_candidates":{"DoorDash":{"scene_candidates":["Assets/DoorDash.unity"],"prefab_candidates":[]},"EggGrab":{"scene_candidates":["Assets/EggGrab.unity"],"prefab_candidates":[]}}
            }),encoding="utf-8")
            with (d/"scene-game-rules.csv").open("w",newline="",encoding="utf-8") as f:
                w=csv.DictWriter(f,fieldnames=["scene","internal_round_id","game_object","match_status","serialized_fields_json"])
                w.writeheader(); w.writerow({"scene":"Assets/DoorDash.unity","internal_round_id":"DoorDash","game_object":"PB_GameRules_DoorDash","match_status":"dll_fileid_exact_type_match","serialized_fields_json":json.dumps({"IsFinalRound":"0"})})
            with (d/"scene-critical-components.csv").open("w",newline="",encoding="utf-8") as f:
                w=csv.DictWriter(f,fieldnames=["scene","game_object","script_type","priority_terms"]); w.writeheader()
            result=module.build(d); by_name={x["official_round_name"]:x for x in result["rounds"]}
            self.assertEqual(result["round_count"],25)
            self.assertEqual(by_name["Door Dash"]["evidence_status"],"serialized_game_rules_exact_internal_id")
            self.assertEqual(by_name["Egg Scramble"]["mapping_status"],"candidate_alias_not_proven")
            self.assertEqual(by_name["Dizzy Heights"]["evidence_status"],"no_matching_asset_evidence_in_supplied_workspace")
            self.assertEqual(result["coverage"]["rounds_with_serialized_game_rules"],1)

if __name__=="__main__": unittest.main()
