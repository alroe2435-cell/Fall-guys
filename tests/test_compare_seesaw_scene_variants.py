import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import compare_seesaw_scene_variants as module


class SeeSawVariantComparisonTests(unittest.TestCase):
    def test_compares_scene_structure_without_promoting_either_variant(self):
        scene_a = ROOT / "godot" / "tests" / "fixtures" / "seesaw-scene-graph.json"
        scene_b_data = {
            "objects": [
                {
                    "name": "SeesawBodyA",
                    "component_types": ["Transform", "MeshFilter", "BoxCollider", "Rigidbody", "HingeJoint"],
                    "mesh_references": [{"mesh": {"guid": "0000000000000000e000000000000000", "file_id": 10202}}],
                    "colliders": [{"type": "BoxCollider"}],
                    "rigidbodies": [{"mass": 10}],
                    "joints": [{"type": "HingeJoint"}],
                    "lights": [],
                },
                {
                    "name": "VariantOnlyObject",
                    "component_types": ["Transform", "MeshRenderer", "SphereCollider"],
                    "mesh_references": [],
                    "colliders": [{"type": "SphereCollider"}],
                    "rigidbodies": [],
                    "joints": [],
                    "lights": [{"type": "Point"}],
                },
            ]
        }
        with tempfile.TemporaryDirectory() as tmp:
            scene_b = Path(tmp) / "variant2.json"
            scene_b.write_text(json.dumps(scene_b_data), encoding="utf-8")
            result = module.compare(scene_a, scene_b)
        self.assertEqual(result["scene_a"]["object_count"], 2)
        self.assertEqual(result["scene_b"]["object_count"], 2)
        self.assertEqual(result["comparison"]["object_name_overlap_count"], 1)
        self.assertEqual(result["comparison"]["count_deltas_b_minus_a"]["light_count"], 1)
        self.assertIn("Structural comparison only", result["interpretation"])

    def test_rejects_invalid_scene_graph_shape(self):
        with tempfile.TemporaryDirectory() as tmp:
            invalid = Path(tmp) / "invalid.json"
            invalid.write_text(json.dumps({"nodes": []}), encoding="utf-8")
            with self.assertRaises(ValueError):
                module.summarize(invalid)


if __name__ == "__main__":
    unittest.main()
