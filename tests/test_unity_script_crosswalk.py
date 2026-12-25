#!/usr/bin/env python3
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "unity_script_crosswalk.py"

class ScriptCrosswalkTest(unittest.TestCase):
    def test_guid_to_script_type_and_gameobject_join(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            unity = root / "UnityProject"
            assets = unity / "Assets" / "Scripts"
            assets.mkdir(parents=True)
            csharp = root / "RecoveredCSharp"
            source_dir = csharp / "Assembly"
            source_dir.mkdir(parents=True)
            out = root / "report"
            guid = "0123456789abcdef0123456789abcdef"

            (assets / "PlayerController.cs.meta").write_text(
                "fileFormatVersion: 2\nguid: " + guid + "\n", encoding="utf-8")
            scene = unity / "Assets" / "Sample.prefab"
            scene.write_text(
                "--- !u!1 &100\nGameObject:\n  m_Component:\n  - component: {fileID: 200}\n  m_Name: Player\n"
                "--- !u!114 &200\nMonoBehaviour:\n  m_GameObject: {fileID: 100}\n"
                "  m_Script: {fileID: 11500000, guid: " + guid + ", type: 3}\n",
                encoding="utf-8")
            (csharp / "Game.csproj").write_text(
                "<Project><PropertyGroup><AssemblyName>Game.Runtime</AssemblyName></PropertyGroup></Project>",
                encoding="utf-8")
            (source_dir / "PlayerController.cs").write_text(
                "namespace Game.Player;\npublic class PlayerController { }\n", encoding="utf-8")

            result = subprocess.run(
                [sys.executable, str(SCRIPT), "--unity", str(unity),
                 "--csharp", str(csharp), "--out", str(out)],
                check=True, capture_output=True, text=True)
            summary = json.loads((out / "script-crosswalk-summary.json").read_text())
            rows = (out / "unity-monobehaviour-script-crosswalk.csv").read_text()
            self.assertEqual(summary["components_with_script_guid"], 1)
            self.assertEqual(summary["guid_path_and_type_name_match"], 1)
            self.assertIn("guid_path_and_type_name_match", rows)
            self.assertIn("Player", rows)
            self.assertIn("Game.Runtime", rows)
            self.assertIn("EVIDENCE_CROSSWALK_COMPLETE_NOT_UNITY_VALIDATED", result.stdout)

if __name__ == "__main__":
    unittest.main()
