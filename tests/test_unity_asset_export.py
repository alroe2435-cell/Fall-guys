import tempfile
import unittest
from pathlib import Path
from tools.export_unity_assets_for_godot import copy_loose_asset_files, safe_name


class UnityAssetExportTests(unittest.TestCase):
    def test_safe_name_removes_path_and_control_characters(self):
        self.assertEqual(safe_name("../Fall Guy: Body"), "Fall_Guy_Body")


    def test_copies_original_images_fonts_and_fmod_banks(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "Assets"
            output = Path(temp) / "out"
            (root / "Texture2D").mkdir(parents=True)
            (root / "Font").mkdir()
            (root / "StreamingAssets").mkdir()
            (root / "Texture2D" / "bean.png").write_bytes(b"PNGDATA")
            (root / "Font" / "game.otf").write_bytes(b"OTFDATA")
            (root / "StreamingAssets" / "Master.bank").write_bytes(b"BANKDATA")
            (root / "Texture2D" / "bean.png.meta").write_text("guid: ignored")
            (root / "Texture2D" / "not-an-image.asset").write_text("serialized")
            counts = {"TextureFile": 0, "FontFile": 0, "AudioBank": 0}
            records = []
            copy_loose_asset_files(root, output, records, counts)
            self.assertEqual(counts, {"TextureFile": 1, "FontFile": 1, "AudioBank": 1})
            self.assertEqual((output / "textures" / "Texture2D" / "bean.png").read_bytes(), b"PNGDATA")
            self.assertEqual((output / "fonts" / "Font" / "game.otf").read_bytes(), b"OTFDATA")
            self.assertEqual((output / "audio_banks" / "StreamingAssets" / "Master.bank").read_bytes(), b"BANKDATA")
            bank_record = next(item for item in records if item["type"] == "AudioBank")
            self.assertEqual(bank_record["integration_status"], "PRESERVED_SOURCE_ONLY")


    def test_case_insensitive_path_collisions_are_preserved(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "Assets"
            output = Path(temp) / "out"
            first = root / "Texture2D" / "ENV_spinningHammer_AM.png"
            second = root / "texture2d" / "env_spinninghammer_am.png"
            first.parent.mkdir(parents=True)
            second.parent.mkdir(parents=True)
            first.write_bytes(b"FIRST_TEXTURE")
            second.write_bytes(b"SECOND_TEXTURE")
            counts = {"TextureFile": 0, "FontFile": 0, "AudioBank": 0}
            records = []
            renamed = copy_loose_asset_files(root, output, records, counts)
            self.assertEqual(renamed, 1)
            self.assertEqual(counts["TextureFile"], 2)
            output_paths = [item["output"] for item in records]
            self.assertEqual(len({p.casefold() for p in output_paths}), 2)
            self.assertEqual({(output / p).read_bytes() for p in output_paths}, {b"FIRST_TEXTURE", b"SECOND_TEXTURE"})
            self.assertEqual(sum(bool(item.get("renamed_for_case_collision")) for item in records), 1)

    def test_empty_name_gets_stable_fallback(self):
        self.assertEqual(safe_name("..."), "unnamed")


if __name__ == "__main__":
    unittest.main()
