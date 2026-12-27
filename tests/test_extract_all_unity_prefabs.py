#!/usr/bin/env python3
import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "extract_all_unity_prefabs_for_godot.py"
SPEC = importlib.util.spec_from_file_location("all_prefabs", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class ExtractAllPrefabsTest(unittest.TestCase):
    def test_extracts_nested_prefabs_and_writes_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            assets = root / "Assets"
            output = root / "out"
            (assets / "Prefabs" / "UI").mkdir(parents=True)
            (assets / "Prefabs" / "Gameplay").mkdir(parents=True)
            (assets / "Prefabs" / "UI" / "MainMenu.prefab").write_text(
                "--- !u!1 &100\nGameObject:\n  m_ObjectHideFlags: 0\n  m_CorrespondingSourceObject: {fileID: 0}\n  m_PrefabInstance: {fileID: 0}\n  m_PrefabAsset: {fileID: 0}\n  serializedVersion: 6\n  m_Component: []\n  m_Layer: 5\n  m_Name: MainMenuRoot\n  m_TagString: Untagged\n  m_Icon: {fileID: 0}\n  m_NavMeshLayer: 0\n  m_StaticEditorFlags: 0\n  m_IsActive: 1\n",
                encoding="utf-8",
            )
            (assets / "Prefabs" / "Gameplay" / "Player.prefab").write_text(
                "--- !u!1 &200\nGameObject:\n  m_ObjectHideFlags: 0\n  m_CorrespondingSourceObject: {fileID: 0}\n  m_PrefabInstance: {fileID: 0}\n  m_PrefabAsset: {fileID: 0}\n  serializedVersion: 6\n  m_Component: []\n  m_Layer: 0\n  m_Name: PlayerRoot\n  m_TagString: Untagged\n  m_Icon: {fileID: 0}\n  m_NavMeshLayer: 0\n  m_StaticEditorFlags: 0\n  m_IsActive: 1\n",
                encoding="utf-8",
            )
            result = MODULE.extract_all_prefabs(assets, output)
            self.assertEqual(result["prefab_count"], 2)
            self.assertTrue((output / "Prefabs/UI/MainMenu.json").is_file())
            self.assertTrue((output / "prefab-graphs-index.json").is_file())


if __name__ == "__main__":
    unittest.main()
