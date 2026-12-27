import csv, importlib.util, json, tempfile, unittest
from pathlib import Path

SCRIPT=Path(__file__).resolve().parents[1]/"tools"/"build_season1_round_manifest.py"
spec=importlib.util.spec_from_file_location("round_manifest",SCRIPT)
module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)

class RoundAliasTest(unittest.TestCase):
    def test_aliases_are_candidates_not_asserted_identity(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            (d/"unified-reconstruction-summary.json").write_text(json.dumps({"round_asset_candidates":{}}),encoding="utf-8")
            with (d/"scene-game-rules.csv").open("w",newline="",encoding="utf-8") as f:
                w=csv.DictWriter(f,fieldnames=["scene","internal_round_id","game_object","match_status","serialized_fields_json"])
                w.writeheader()
                for key in ("BallHogs","Tailtag_Teams"):
                    w.writerow({"scene":"Assets/"+key+".unity","internal_round_id":key,"game_object":"PB_GameRules_"+key,"match_status":"dll_fileid_exact_type_match","serialized_fields_json":json.dumps({})})
            with (d/"scene-critical-components.csv").open("w",newline="",encoding="utf-8") as f:
                csv.DictWriter(f,fieldnames=["scene","game_object","script_type","priority_terms"]).writeheader()
            manifest=module.build(d)
            rounds={x["official_round_name"]:x for x in manifest["rounds"]}
            self.assertEqual(rounds["Hoarders"]["mapping_status"],"candidate_alias_not_proven")
            self.assertEqual(rounds["Team Tail Tag"]["mapping_status"],"candidate_alias_not_proven")
            self.assertEqual(rounds["Hoarders"]["serialized_game_rules"][0]["internal_round_id"],"BallHogs")

if __name__=="__main__": unittest.main()
