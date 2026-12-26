import tempfile
import unittest
from pathlib import Path
from tools.export_unity_assets_for_godot import safe_name


class UnityAssetExportTests(unittest.TestCase):
    def test_safe_name_removes_path_and_control_characters(self):
        self.assertEqual(safe_name("../Fall Guy: Body"), "Fall_Guy_Body")

    def test_empty_name_gets_stable_fallback(self):
        self.assertEqual(safe_name("..."), "unnamed")


if __name__ == "__main__":
    unittest.main()
