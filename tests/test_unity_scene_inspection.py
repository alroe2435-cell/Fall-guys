import tempfile
import unittest
from pathlib import Path
from tools.inspect_unity_scene_for_godot import inspect_scene


class UnitySceneInspectionTests(unittest.TestCase):
    def test_preserves_mono_behaviour_script_reference_and_serialized_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "Assets"
            scripts = root / "Scripts"
            scripts.mkdir(parents=True)
            (scripts / "SeeSawBehaviour.cs").write_text("// reconstructed type reference\\n")
            script_guid = "abcdef0123456789abcdef0123456789"
            (scripts / "SeeSawBehaviour.cs.meta").write_text(
                "fileFormatVersion: 2\\nguid: " + script_guid + "\\n"
            )
            scene = root / "FallGuy_SeeSaw_100.unity"
            scene.write_text(
                "--- !u!1 &1\\nGameObject:\\n  m_Name: MovingPlatform\\n"
                "  m_IsActive: 1\\n  m_Component:\\n  - component: {fileID: 4}\\n"
                "  - component: {fileID: 114}\\n"
                "--- !u!4 &4\\nTransform:\\n  m_GameObject: {fileID: 1}\\n"
                "  m_LocalPosition: {x: 0, y: 0, z: 0}\\n  m_Father: {fileID: 0}\\n"
                "--- !u!114 &114\\nMonoBehaviour:\\n  m_GameObject: {fileID: 1}\\n"
                "  m_Enabled: 1\\n  m_Script: {fileID: 11500000, guid: " + script_guid + ", type: 3}\\n"
                "  movementSpeed: 2.5\\n  initialOffset: {x: 1, y: 0, z: 0}\\n"
            )
            report = inspect_scene(scene, root)
            behaviour = report["objects"][0]["mono_behaviours"][0]
            self.assertEqual(behaviour["component_file_id"], 114)
            self.assertEqual(behaviour["script"]["resolved_asset_path"], "Scripts/SeeSawBehaviour.cs")
            self.assertEqual(behaviour["serialized_fields"]["movementSpeed"], 2.5)
            self.assertEqual(behaviour["serialized_fields"]["initialOffset"], {"x": 1, "y": 0, "z": 0})

    def test_extracts_transform_mesh_skinning_animator_colliders_and_joint(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "Assets"
            (root / "Mesh").mkdir(parents=True)
            (root / "Mesh" / "Floor.asset").write_text(
                "--- !u!43 &4300000\nMesh:\n  m_Name: Floor\n"
            )
            (root / "Mesh" / "Floor.asset.meta").write_text(
                "fileFormatVersion: 2\nguid: 0123456789abcdef0123456789abcdef\n"
            )
            scene = root / "FallGuy_SeeSaw_100.unity"
            scene.write_text(
                "--- !u!1 &1\nGameObject:\n  m_Name: FloorObject\n  m_IsActive: 1\n"
                "  m_Component:\n"
                "  - component: {fileID: 4}\n"
                "  - component: {fileID: 33}\n"
                "  - component: {fileID: 137}\n"
                "  - component: {fileID: 95}\n"
                "  - component: {fileID: 64}\n"
                "  - component: {fileID: 59}\n"
                "--- !u!4 &4\nTransform:\n  m_GameObject: {fileID: 1}\n"
                "  m_LocalPosition: {x: 1, y: 2, z: 3}\n"
                "  m_LocalRotation: {x: 0, y: 0, z: 0, w: 1}\n"
                "  m_LocalScale: {x: 1, y: 1, z: 1}\n  m_Father: {fileID: 0}\n"
                "--- !u!33 &33\nMeshFilter:\n"
                "  m_Mesh: {fileID: 4300000, guid: 0123456789abcdef0123456789abcdef, type: 2}\n"
                "--- !u!137 &137\nSkinnedMeshRenderer:\n"
                "  m_Mesh: {fileID: 4300000, guid: 0123456789abcdef0123456789abcdef, type: 2}\n"
                "  m_RootBone: {fileID: 4}\n  m_Bones:\n  - {fileID: 4}\n  m_Quality: 2\n"
                "--- !u!95 &95\nAnimator:\n"
                "  m_Avatar: {fileID: 9000000, guid: 11111111111111111111111111111111, type: 2}\n"
                "  m_Controller: {fileID: 9100000, guid: 22222222222222222222222222222222, type: 2}\n"
                "  m_ApplyRootMotion: 1\n"
                "--- !u!64 &64\nMeshCollider:\n  m_Enabled: 1\n  m_IsTrigger: 0\n"
                "  m_Convex: 0\n"
                "  m_Mesh: {fileID: 4300000, guid: 0123456789abcdef0123456789abcdef, type: 2}\n"
                "--- !u!59 &59\nHingeJoint:\n  m_ConnectedBody: {fileID: 54}\n"
                "  m_Anchor: {x: 0, y: 0, z: 0}\n  m_Axis: {x: 0, y: 0, z: 1}\n"
                "  m_UseSpring: 1\n  m_Spring: {spring: 10, damper: 2, targetPosition: 0}\n"
            )
            report = inspect_scene(scene, root)
            self.assertEqual(report["game_object_count"], 1)
            self.assertEqual(report["transform_count"], 1)
            self.assertEqual(report["objects"][0]["name"], "FloorObject")
            self.assertEqual(report["objects"][0]["transform_file_id"], 4)
            self.assertEqual(report["objects"][0]["position"], {"x": 1, "y": 2, "z": 3})
            mesh = report["objects"][0]["mesh_references"][0]["mesh"]
            self.assertEqual(mesh["resolved_asset_path"], "Mesh/Floor.asset")
            self.assertEqual(report["unresolved_mesh_guids"], [])
            self.assertEqual(report["objects"][0]["skinned_renderers"][0]["root_bone_transform_file_id"], 4)
            self.assertEqual(report["objects"][0]["skinned_renderers"][0]["bone_transform_file_ids"], [4])
            self.assertEqual(report["objects"][0]["animators"][0]["apply_root_motion"], 1)
            self.assertEqual(report["objects"][0]["colliders"][0]["type"], "MeshCollider")
            self.assertEqual(report["objects"][0]["joints"][0]["use_spring"], 1)


if __name__ == "__main__":
    unittest.main()
