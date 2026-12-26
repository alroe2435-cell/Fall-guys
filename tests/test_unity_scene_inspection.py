import json
import tempfile
import unittest
from pathlib import Path
from tools.inspect_unity_scene_for_godot import inspect_scene


class UnitySceneInspectionTests(unittest.TestCase):
    def test_extracts_gameobject_transform_mesh_and_guid_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"Assets"
            root.mkdir()
            (root/"Mesh").mkdir()
            (root/"Mesh"/"Floor.asset").write_text("--- !u!43 &4300000\nMesh:\n  m_Name: Floor\n")
            (root/"Mesh"/"Floor.asset.meta").write_text("fileFormatVersion: 2\nguid: 0123456789abcdef0123456789abcdef\n")
            scene=root/"FallGuy_SeeSaw_100.unity"
            scene.write_text(
                "--- !u!1 &1\nGameObject:\n  m_Name: FloorObject\n  m_IsActive: 1\n"
                "  m_Component:\n  - component: {fileID: 4}\n  - component: {fileID: 33}\n"
                "--- !u!4 &4\nTransform:\n  m_GameObject: {fileID: 1}\n"
                "  m_LocalPosition: {x: 1, y: 2, z: 3}\n  m_LocalRotation: {x: 0, y: 0, z: 0, w: 1}\n"
                "  m_LocalScale: {x: 1, y: 1, z: 1}\n  m_Father: {fileID: 0}\n"
                "--- !u!33 &33\nMeshFilter:\n  m_Mesh: {fileID: 4300000, guid: 0123456789abcdef0123456789abcdef, type: 2}\n"
            )
            report=inspect_scene(scene,root)
            self.assertEqual(report["game_object_count"],1)
            self.assertEqual(report["transform_count"],1)
            self.assertEqual(report["objects"][0]["name"],"FloorObject")
            self.assertEqual(report["objects"][0]["transform_file_id"],4)
            self.assertEqual(report["objects"][0]["position"],{"x":1,"y":2,"z":3})
            mesh=report["objects"][0]["mesh_references"][0]["mesh"]
            self.assertEqual(mesh["resolved_asset_path"],"Mesh/Floor.asset")
            self.assertEqual(report["unresolved_mesh_guids"],[])
            self.assertEqual(report["objects"][0]["skinned_renderers"][0]["root_bone_transform_file_id"],4)
            self.assertEqual(report["objects"][0]["skinned_renderers"][0]["bone_transform_file_ids"],[4])
            self.assertEqual(report["objects"][0]["animators"][0]["apply_root_motion"],1)
            self.assertEqual(report["objects"][0]["colliders"][0]["type"],"MeshCollider")
            self.assertEqual(report["objects"][0]["joints"][0]["use_spring"],1)


if __name__=="__main__":
    unittest.main()
