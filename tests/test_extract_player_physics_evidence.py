import json
import tempfile
import unittest
from pathlib import Path
from tools.extract_player_physics_evidence import main


class PhysicsEvidenceTests(unittest.TestCase):
    def test_evidence_extractor_records_source_paths_and_does_not_claim_reconstruction(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            unity = root / "unity"
            isil = root / "isil"
            unity.mkdir()
            isil.mkdir()
            (unity / "CharacterControllerData.asset").write_text("m_Name: CharacterControllerData\ngravity: 9.8\n")
            (isil / "MotorFunctionJump.txt").write_text("FallGuysCharacterController\nMotorFunctionJump\nJump\n")
            output = root / "out" / "evidence.json"
            import sys
            old_argv = sys.argv
            try:
                sys.argv = ["extract", "--unity-root", str(unity), "--isil-root", str(isil), "--output", str(output)]
                self.assertEqual(main(), 0)
            finally:
                sys.argv = old_argv
            data = json.loads(output.read_text())
            self.assertEqual(data["status"], "EVIDENCE_ONLY_NOT_RECONSTRUCTED_PHYSICS")
            self.assertEqual(data["unity_hits"][0]["path"], "CharacterControllerData.asset")
            self.assertEqual(data["isil_hits"][0]["path"], "MotorFunctionJump.txt")


if __name__ == "__main__":
    unittest.main()
