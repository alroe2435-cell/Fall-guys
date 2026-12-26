#!/usr/bin/env python3
import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/"tools"/"build_unified_reconstruction.py"
spec=importlib.util.spec_from_file_location("build_unified_reconstruction",SCRIPT)
builder=importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)

class UnitySceneAuditTest(unittest.TestCase):
    def test_extracts_custom_fields_from_exact_monobehaviour_block(self):
        with tempfile.TemporaryDirectory() as tmp:
            scene=Path(tmp)/"sample.unity"
            scene.write_text(
                "--- !u!114 &123\n"
                "MonoBehaviour:\n"
                "  m_ObjectHideFlags: 0\n"
                "  m_GameObject: {fileID: 1}\n"
                "  m_Script: {fileID: 11500000, guid: 0123456789abcdef0123456789abcdef, type: 3}\n"
                "  m_Enabled: 1\n"
                "  roundMode: 2\n"
                "  m_CustomRule: 7\n"
                "  nested:\n"
                "    value: 9\n"
                "--- !u!1 &1\n"
                "GameObject:\n"
                "  m_Name: Other\n",
                encoding="utf-8")
            fields=builder.read_serialized_component_fields(scene,"123")
            self.assertEqual(fields,{"roundMode":"2","m_CustomRule":"7","nested":""})

    def test_missing_component_returns_empty_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            scene=Path(tmp)/"sample.unity"
            scene.write_text("--- !u!1 &1\nGameObject:\n  m_Name: Other\n",encoding="utf-8")
            self.assertEqual(builder.read_serialized_component_fields(scene,"123"),{})

if __name__=="__main__":
    unittest.main()
