import unittest

from tools.convert_unity_animation_for_godot import normalize_report


class UnityAnimationConversionTests(unittest.TestCase):
    def test_converts_position_rotation_scale_and_keeps_unsupported_curves(self):
        report = {
            "schema": "unity-animator-controller-and-clips/v1",
            "controller": {
                "states": [{"name": "Idle", "motion_type": "BlendTree", "blend_tree_id": 7}],
                "blend_trees": [{"file_id": 7, "name": "Locomotion", "blend_type": 0, "children": []}],
            },
            "clips": [{
                "name": "Run",
                "source_path": "Animation/Run.anim",
                "sample_rate": 30,
                "clip_settings": {"m_StopTime": 1.0, "m_LoopTime": 1},
                "curve_counts": {"m_PositionCurves": 1},
                "curves": {
                    "m_PositionCurves": [{
                        "path": "Root/Hips",
                        "curve": {"m_Curve": [
                            {"time": 1.0, "value": {"x": 1, "y": 2, "z": 3}},
                            {"time": 0.0, "value": {"x": 0, "y": 0, "z": 0}},
                        ]},
                    }],
                    "m_RotationCurves": [{
                        "path": "Root/Hips",
                        "curve": {"m_Curve": [
                            {"time": 0.0, "value": {"x": 0, "y": 0, "z": 0, "w": 1}}
                        ]},
                    }],
                    "m_ScaleCurves": [{
                        "path": "Root/Hips",
                        "curve": {"m_Curve": [
                            {"time": 0.0, "value": {"x": 1, "y": 1, "z": 1}}
                        ]},
                    }],
                    "m_FloatCurves": [{"path": "Root", "attribute": "m_IsActive", "classID": 1}],
                    "m_PPtrCurves": [{"path": "Root", "attribute": "m_Sprite"}],
                },
            }],
        }
        converted = normalize_report(report)
        clip = converted["clips"][0]
        self.assertEqual(clip["name"], "Run")
        self.assertTrue(clip["loop_time"])
        self.assertEqual(len(clip["tracks"]), 3)
        position = next(track for track in clip["tracks"] if track["channel"] == "position")
        self.assertEqual(position["keys"][0]["time"], 0.0)
        self.assertEqual(position["keys"][1]["value"], [1.0, 2.0, -3.0])
        rotation = next(track for track in clip["tracks"] if track["channel"] == "rotation")
        self.assertEqual(rotation["keys"][0]["value"], [0.0, 0.0, 0.0, 1.0])
        self.assertEqual(len(converted["unsupported_curves"]), 2)
        self.assertEqual(converted["controller"]["states"][0]["name"], "Idle")
        self.assertEqual(converted["controller"]["blend_trees"][0]["name"], "Locomotion")

    def test_ignores_malformed_or_empty_tracks_without_inventing_keys(self):
        converted = normalize_report({"clips": [{
            "name": "Empty",
            "curves": {"m_PositionCurves": [{"path": "Root", "curve": {"m_Curve": []}}]},
        }]})
        self.assertEqual(converted["clips"][0]["tracks"], [])
        self.assertEqual(converted["clips"][0]["duration"], 0.0)


if __name__ == "__main__":
    unittest.main()
