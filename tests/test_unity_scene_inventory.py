import tempfile
import unittest
from pathlib import Path

from tools.inventory_unity_scenes import inventory_scenes


class UnitySceneInventoryTests(unittest.TestCase):
    def test_inventories_scene_objects_and_keeps_candidates_unconfirmed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "FallGuy_SeeSaw_100.unity").write_text(
                "--- !u!1 &1\nGameObject:\n  m_Name: SeesawRoot\n"
                "--- !u!4 &2\nTransform:\n  m_GameObject: {fileID: 1}\n"
                "--- !u!114 &3\nMonoBehaviour:\n  m_Script: {fileID: 11500000, guid: abcdef0123456789abcdef0123456789, type: 3}\n",
                encoding="utf-8",
            )
            (root / "FallGuy_TailTag_100.unity").write_text(
                "--- !u!1 &4\nGameObject:\n  m_Name: TailTagRoot\n", encoding="utf-8"
            )
            (root / "Tailtag_Teams.unity").write_text(
                "--- !u!1 &5\nGameObject:\n  m_Name: TeamTailTagRoot\n", encoding="utf-8"
            )
            report = inventory_scenes(root)
            self.assertEqual(report["scene_count"], 3)
            self.assertEqual(
                report["confirmed_round_scene_matches"]["See Saw"],
                ["FallGuy_SeeSaw_100.unity"],
            )
            self.assertEqual(report["scenes"][0]["game_object_count"], 1)
            self.assertEqual(report["scenes"][0]["mono_behaviour_count"], 1)
            self.assertEqual(
                report["confirmed_round_scene_matches"]["Tail Tag"],
                ["FallGuy_TailTag_100.unity"],
            )
            self.assertEqual(
                report["candidate_round_scene_matches_not_yet_verified"]["Team Tail Tag"],
                ["Tailtag_Teams.unity"],
            )


if __name__ == "__main__":
    unittest.main()
