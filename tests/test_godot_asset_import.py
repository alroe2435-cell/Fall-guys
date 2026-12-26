import importlib.util
import tempfile
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).parents[1] / "tools" / "audit_godot_asset_import.py"
SPEC = importlib.util.spec_from_file_location("asset_audit", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class GodotAssetAuditTests(unittest.TestCase):
    def test_classifies_direct_import_and_unity_only_assets(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "Models").mkdir()
            (root / "Textures").mkdir()
            (root / "Scenes").mkdir()
            (root / "Models" / "bean.fbx").write_bytes(b"fbx-fixture")
            (root / "Textures" / "bean.png").write_bytes(b"png-fixture")
            (root / "Scenes" / "round.unity").write_text("%YAML 1.1")
            (root / "Models" / "bean.fbx.meta").write_text("fileFormatVersion: 2\nguid: 0123456789abcdef0123456789abcdef\n")
            report = MODULE.audit(root)
            self.assertEqual(report["source_files_audited"], 3)
            self.assertEqual(report["category_counts"]["model"], 1)
            self.assertEqual(report["category_counts"]["texture"], 1)
            self.assertEqual(report["category_counts"]["unity_scene_or_prefab"], 1)
            model = next(x for x in report["assets"] if x["path"].endswith(".fbx"))
            self.assertEqual(model["unity_guid"], "0123456789abcdef0123456789abcdef")
            self.assertEqual(len(model["sha256"]), 64)

    def test_ignores_unrecognized_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "script.dll").write_bytes(b"not-a-godot-import")
            report = MODULE.audit(root)
            self.assertEqual(report["source_files_audited"], 0)
            self.assertEqual(report["category_counts"], {})

    def test_missing_root_fails_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                MODULE.audit(Path(temp) / "missing")


if __name__ == "__main__":
    unittest.main()
