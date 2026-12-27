#!/usr/bin/env python3
import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "extract_ui_menu_evidence.py"
SPEC = importlib.util.spec_from_file_location("ui_evidence", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class UiMenuEvidenceTest(unittest.TestCase):
    def test_indexes_menu_types_methods_and_unity_assets(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            csharp = root / "csharp"
            assets = root / "Assets"
            out = root / "out"
            (csharp / "UI").mkdir(parents=True)
            (assets / "UI" / "MainMenu").mkdir(parents=True)
            (csharp / "UI" / "MainMenuViewModel.cs").write_text(
                "public class MainMenuViewModel { public void OpenSettings() {} public void StartGame() {} }",
                encoding="utf-8",
            )
            (assets / "UI" / "MainMenu" / "MainMenu.prefab").write_text("prefab", encoding="utf-8")
            result = MODULE.extract(csharp, assets, out)
            self.assertEqual(result["candidate_source_files"], 1)
            self.assertEqual(result["candidate_ui_types"], 1)
            self.assertEqual(result["candidate_unity_ui_assets"], 1)
            self.assertTrue((out / "UI-MENU-EVIDENCE.md").is_file())


if __name__ == "__main__":
    unittest.main()
