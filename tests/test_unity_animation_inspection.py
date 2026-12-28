import tempfile
import unittest
from pathlib import Path
from tools.inspect_unity_animation_assets import parse_documents, extract_controller


class UnityAnimationInspectionTests(unittest.TestCase):
    def test_extracts_animator_state_machine_and_clip_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            controller=root/"FallGuy_AC.controller"
            controller.write_text(
                "--- !u!91 &1\nAnimatorController:\n  m_AnimatorParameters:\n  - m_Name: Speed\n"
                "  m_AnimatorLayers:\n  - m_Name: Base Layer\n    m_StateMachine: {fileID: 2}\n"
                "--- !u!1107 &2\nAnimatorStateMachine:\n  m_Name: Base Layer\n"
                "  m_DefaultState: {fileID: 3}\n  m_ChildStates:\n  - state: {fileID: 3}\n"
                "--- !u!1102 &3\nAnimatorState:\n  m_Name: Idle\n"
                "  m_Motion: {fileID: 4}\n"
                "  m_Transitions: []\n"
                "--- !u!206 &4\nBlendTree:\n  m_Name: Locomotion\n  m_BlendType: 0\n"
                "  m_BlendParameter: Speed\n  m_BlendParameterY: Direction\n"
                "  m_Childs:\n  - m_Motion: {fileID: 7400000, guid: 0123456789abcdef0123456789abcdef, type: 2}\n"
                "    m_Threshold: 0\n    m_Position: {x: 0, y: 0}\n    m_TimeScale: 1\n"
                "  - m_Motion: {fileID: 7400000, guid: fedcba9876543210fedcba9876543210, type: 2}\n"
                "    m_Threshold: 1\n    m_Position: {x: 1, y: 0}\n    m_TimeScale: 1\n"
            )
            report=extract_controller(controller,{
                "0123456789abcdef0123456789abcdef":"Animation/Idle.anim",
                "fedcba9876543210fedcba9876543210":"Animation/Run.anim",
            })
            self.assertEqual(report["states"][0]["name"],"Idle")
            self.assertEqual(report["states"][0]["motion_type"],"BlendTree")
            self.assertEqual(report["states"][0]["blend_tree_name"],"Locomotion")
            self.assertEqual(report["state_machines"][0]["default_state_name"],"Idle")
            self.assertEqual(len(report["blend_trees"]),1)
            self.assertEqual(report["blend_trees"][0]["blend_type"],0)
            self.assertEqual(report["blend_trees"][0]["children"][0]["motion"]["resolved_path"],"Animation/Idle.anim")
            self.assertEqual(report["blend_trees"][0]["children"][1]["motion"]["resolved_path"],"Animation/Run.anim")


if __name__=="__main__":
    unittest.main()
