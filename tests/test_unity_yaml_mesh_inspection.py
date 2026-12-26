import tempfile
import unittest
from pathlib import Path
from tools.inspect_unity_yaml_meshes import main
import json, sys

class UnityYamlMeshInspectionTests(unittest.TestCase):
    def test_finds_only_files_with_vertex_and_index_buffers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"Assets"
            root.mkdir()
            (root/"mesh.asset").write_text("--- !u!43 &1\nMesh:\n  m_VertexData:\n    m_DataSize: 4\n  m_IndexBuffer: 0000\n")
            (root/"other.asset").write_text("--- !u!114 &2\nMonoBehaviour:\n  m_Name: no mesh\n")
            output=Path(tmp)/"report.json"
            old=sys.argv
            try:
                sys.argv=["inspect","--assets-root",str(root),"--output",str(output)]
                self.assertEqual(main(),0)
            finally:
                sys.argv=old
            data=json.loads(output.read_text())
            self.assertEqual(data["mesh_candidate_count"],1)
            self.assertEqual(data["status"],"MESH_YAML_CANDIDATES_FOUND")

if __name__=="__main__":
    unittest.main()
