import json
import tempfile
import unittest
from pathlib import Path

from tools.extract_all_unity_scenes_for_godot import extract_all_scenes


class ExtractAllUnityScenesTests(unittest.TestCase):
    def test_extracts_every_scene_and_writes_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "Assets"
            scenes = root / "Scenes"
            scenes.mkdir(parents=True)
            (scenes / "Alpha.unity").write_text(
                "--- !u!1 &1\nGameObject:\n  m_Name: AlphaRoot\n"
                "--- !u!4 &2\nTransform:\n  m_GameObject: {fileID: 1}\n"
                "  m_Father: {fileID: 0}\n",
                encoding="utf-8",
            )
            nested = scenes / "Nested"
            nested.mkdir()
            (nested / "Beta.unity").write_text(
                "--- !u!1 &3\nGameObject:\n  m_Name: BetaRoot\n",
                encoding="utf-8",
            )
            output = Path(tmp) / "all-scene-graphs"
            index = extract_all_scenes(root, output)
            self.assertEqual(index["scene_count"], 2)
            self.assertEqual(index["scenes"][0]["scene_name"], "Alpha.unity")
            self.assertTrue((output / "Scenes" / "Alpha.json").is_file())
            self.assertTrue((output / "Scenes" / "Nested" / "Beta.json").is_file())
            saved_index = json.loads((output / "scene-graphs-index.json").read_text(encoding="utf-8"))
            self.assertEqual(saved_index["scene_count"], 2)
            alpha = json.loads((output / "Scenes" / "Alpha.json").read_text(encoding="utf-8"))
            self.assertEqual(alpha["objects"][0]["name"], "AlphaRoot")


if __name__ == "__main__":
    unittest.main()
