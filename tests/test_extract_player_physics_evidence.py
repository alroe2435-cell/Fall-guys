import json
import tempfile
import unittest
from pathlib import Path
from tools.extract_player_physics_evidence import main


class PhysicsEvidenceTests(unittest.TestCase):
    def test_evidence_extractor_records_source_paths_and_complete_motor_method(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            unity = root / "unity"
            isil = root / "isil" / "FG" / "Common" / "Character"
            unity.mkdir()
            isil.mkdir(parents=True)
            (unity / "CharacterControllerData.asset").write_text(
                "m_Name: CharacterControllerData\nnormalMaxSpeed: 9.5\n"
            )
            (isil / "MotorFunctionJump.txt").write_text(
                "Type: MotorFunctionJump\n\n"
                "Method: System.Boolean CanJump()\n\n"
                "Disassembly:\n  call CanGoToState\n\n"
                "ISIL:\n  0 Call MotorFunction.CanGoToState\n  1 Return returnVal1\n"
            )
            output = root / "out" / "evidence.json"
            import sys
            old_argv = sys.argv
            try:
                sys.argv = [
                    "extract", "--unity-root", str(unity),
                    "--isil-root", str(root / "isil"),
                    "--output", str(output),
                ]
                self.assertEqual(main(), 0)
            finally:
                sys.argv = old_argv
            data = json.loads(output.read_text())
            self.assertEqual(data["status"], "EVIDENCE_ONLY_NOT_RECONSTRUCTED_PHYSICS")
            self.assertEqual(data["unity_hits"][0]["path"], "CharacterControllerData.asset")
            self.assertEqual(len(data["serialized_character_controller_data"]), 1)
            self.assertIn("normalMaxSpeed: 9.5", data["serialized_character_controller_data"][0]["serialized_text"])
            self.assertEqual(len(data["selected_method_evidence"]), 1)
            self.assertIn("CanJump", data["selected_method_evidence"][0]["method"])
            self.assertIn("CanGoToState", data["selected_method_evidence"][0]["isil"])


if __name__ == "__main__":
    unittest.main()
