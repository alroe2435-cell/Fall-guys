import json
import tempfile
import unittest
from pathlib import Path

from tools.diagnose_fallguy_skin_source import summarize


class FallGuySkinSourceDiagnosticsTests(unittest.TestCase):
    def test_reports_matching_mesh_and_missing_skin_rows_without_inventing_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            graph = root / "graph.json"
            manifest = root / "manifest.json"
            graph.write_text(json.dumps({
                "objects": [{
                    "name": "Body",
                    "skinned_renderers": [{
                        "component_file_id": 123,
                        "mesh": {"guid": "a" * 32, "file_id": 4300000,
                                 "resolved_asset_path": "Characters/FallGuyBody.asset"},
                        "bone_transform_file_ids": [1, 2, 3],
                        "root_bone_transform_file_id": 1
                    }]
                }]
            }))
            manifest.write_text(json.dumps({
                "meshes": [{
                    "source_path": "Characters/FallGuyBody.asset",
                    "name": "FallGuyBody",
                    "vertices": 1200,
                    "skin_data": {
                        "bind_poses": [{}, {}, {}],
                        "bone_name_hashes": [11, 22, 33],
                        "vertex_bone_weights": [],
                        "vertex_bone_indices": [],
                        "compressed_mesh": {"m_Weights": {"m_NumItems": 4800, "m_Data": "abcd"}},
                        "vertex_channels": [{"stream": 2, "offset": 0, "format": 4, "dimension": 4}]
                    }
                }]
            }))
            report = summarize(graph, manifest)
            renderer = report["renderers"][0]
            self.assertEqual(report["status"], "SOURCE_DIAGNOSTIC_ONLY")
            self.assertTrue(renderer["manifest_match"])
            self.assertEqual(renderer["vertex_count"], 1200)
            self.assertEqual(renderer["bind_pose_count"], 3)
            self.assertEqual(renderer["vertex_weight_rows"], 0)
            self.assertEqual(renderer["compressed_mesh_vector_summaries"]["m_Weights"]["num_items"], 4800)
            self.assertEqual(renderer["bone_transform_count"], 3)
            self.assertIn("No skin weights are synthesized", report["interpretation"])

    def test_reports_unresolved_mesh_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            graph = root / "graph.json"
            manifest = root / "manifest.json"
            graph.write_text(json.dumps({"objects": [{
                "name": "Body",
                "skinned_renderers": [{"mesh": {"resolved_asset_path": "missing.asset"}}]
            }]}))
            manifest.write_text(json.dumps({"meshes": []}))
            report = summarize(graph, manifest)
            self.assertFalse(report["renderers"][0]["manifest_match"])
            self.assertIsNone(report["renderers"][0]["mesh_name"])


if __name__ == "__main__":
    unittest.main()
