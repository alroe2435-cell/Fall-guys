import tempfile
import unittest
from pathlib import Path
from tools.export_unity_yaml_meshes import load_mesh_yaml, export_mesh, decode_component


class UnityYamlMeshExportTests(unittest.TestCase):
    def test_decodes_simple_triangle_mesh_and_writes_obj(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"Assets"
            root.mkdir()
            mesh_path=root/"triangle.asset"
            # Three float3 positions, 36-byte vertex stream and three uint16 indices.
            import struct
            vertices=b"".join([
                struct.pack("<3f",0,0,0),
                struct.pack("<3f",1,0,0),
                struct.pack("<3f",0,1,0),
            ])
            text=(
                "--- !u!43 &4300000\nMesh:\n"
                "  m_Name: Triangle\n"
                "  m_BindPose:\n  - {e00: 1.0, e01: 0.0, e02: 0.0, e03: 0.0}\n"
                "  m_BoneNameHashes: [123456]\n"
                "  m_IndexFormat: 0\n"
                "  m_SubMeshes:\n  - firstByte: 0\n    indexCount: 3\n    topology: 0\n    baseVertex: 0\n"
                "  m_IndexBuffer: 000001000200\n"
                "  m_VertexData:\n    m_VertexCount: 3\n    m_Streams:\n    - offset: 0\n      stride: 12\n"
                "    m_Channels:\n    - stream: 0\n      offset: 0\n      format: 0\n      dimension: 3\n"
                "    - stream: 0\n      offset: 0\n      format: 0\n      dimension: 0\n"
                "    m_DataSize: 36\n    _typelessdata: "+vertices.hex()+"\n"
            )
            mesh_path.write_text(text)
            mesh=load_mesh_yaml(mesh_path)
            self.assertIsNotNone(mesh)
            output=Path(tmp)/"out"
            record=export_mesh(mesh,mesh_path,root,output)
            self.assertEqual(record["vertices"],3)
            self.assertEqual(record["triangles"],1)
            self.assertEqual(record["skin_data"]["bone_name_hashes"],[123456])
            self.assertEqual(record["skin_data"]["bind_poses"][0]["e00"],1.0)
            obj=(output/record["output"]).read_text()
            self.assertIn("v 0 0 0",obj)
            self.assertIn("f 1 3 2",obj)

    def test_infers_interleaved_stride_when_asset_ripper_omits_streams(self):
        import struct
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"Assets"
            root.mkdir()
            mesh_path=root/"interleaved.asset"
            vertex_bytes=b"".join([
                struct.pack("<3f",0,0,0)+bytes(28),
                struct.pack("<3f",1,0,0)+bytes(28),
                struct.pack("<3f",0,1,0)+bytes(28),
            ])
            text=(
                "--- !u!43 &4300000\nMesh:\n"
                "  m_Name: Interleaved\n  m_IndexFormat: 0\n"
                "  m_SubMeshes:\n  - firstByte: 0\n    indexCount: 3\n    topology: 0\n    baseVertex: 0\n"
                "  m_IndexBuffer: 000001000200\n"
                "  m_VertexData:\n    m_VertexCount: 3\n    m_DataSize: 120\n"
                "    m_Channels:\n"
                "    - {stream: 0, offset: 0, format: 0, dimension: 3}\n"
                "    - {stream: 0, offset: 12, format: 1, dimension: 52}\n"
                "    - {stream: 0, offset: 20, format: 1, dimension: 4}\n"
                "    - {stream: 0, offset: 0, format: 0, dimension: 0}\n"
                "    - {stream: 0, offset: 28, format: 1, dimension: 2}\n"
                "    _typelessdata: "+vertex_bytes.hex()+"\n"
            )
            mesh_path.write_text(text)
            mesh=load_mesh_yaml(mesh_path)
            record=export_mesh(mesh,mesh_path,root,Path(tmp)/"out")
            self.assertEqual(record["vertices"],3)
            self.assertFalse(record["has_normals"])
            obj=(Path(tmp)/"out"/record["output"]).read_text()
            self.assertIn("f 1/1 3/3 2/2",obj)

    def test_infers_offsets_for_separate_vertex_streams(self):
        import struct
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"Assets"
            root.mkdir()
            mesh_path=root/"separate_streams.asset"
            positions=b"".join([
                struct.pack("<3f",0,0,0),
                struct.pack("<3f",1,0,0),
                struct.pack("<3f",0,1,0),
            ])
            uvs=b"".join([
                struct.pack("<2f",0,0),
                struct.pack("<2f",1,0),
                struct.pack("<2f",0,1),
            ])
            vertex_bytes=positions+bytes(12)+uvs
            text=(
                "--- !u!43 &4300000\nMesh:\n"
                "  m_Name: SeparateStreams\n  m_IndexFormat: 0\n"
                "  m_SubMeshes:\n  - firstByte: 0\n    indexCount: 3\n    topology: 0\n    baseVertex: 0\n"
                "  m_IndexBuffer: 000001000200\n"
                "  m_VertexData:\n    m_VertexCount: 3\n    m_DataSize: 60\n"
                "    m_Channels:\n"
                "    - {stream: 0, offset: 0, format: 0, dimension: 3}\n"
                "    - {stream: 0, offset: 0, format: 0, dimension: 0}\n"
                "    - {stream: 0, offset: 0, format: 0, dimension: 0}\n"
                "    - {stream: 0, offset: 0, format: 0, dimension: 0}\n"
                "    - {stream: 1, offset: 0, format: 0, dimension: 2}\n"
                "    _typelessdata: "+vertex_bytes.hex()+"\n"
            )
            mesh_path.write_text(text)
            mesh=load_mesh_yaml(mesh_path)
            record=export_mesh(mesh,mesh_path,root,Path(tmp)/"out")
            self.assertEqual(record["vertices"],3)
            self.assertTrue(record["has_uv0"])
            obj=(Path(tmp)/"out"/record["output"]).read_text()
            self.assertIn("vt 0 1",obj)

    def test_infers_multistream_skin_weight_and_bone_index_offsets(self):
        import struct
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"Assets"
            root.mkdir()
            mesh_path=root/"skin_streams.asset"
            stream0=b"".join(
                struct.pack("<3f",float(i),0.0,0.0)
                +struct.pack("<3f",0.0,1.0,0.0)
                +struct.pack("<4f",1.0,0.0,0.0,1.0)
                for i in range(4)
            )
            stream1=b"".join(struct.pack("<2f",float(i)/3.0,0.5) for i in range(4))
            stream2=b"".join(
                struct.pack("<4f",0.4,0.3,0.2,0.1)
                +struct.pack("<4I",0,1,2,3)
                for _ in range(4)
            )
            vertex_bytes=stream0+stream1+stream2
            channels=[
                "{stream: 0, offset: 0, format: 0, dimension: 3}",
                "{stream: 0, offset: 12, format: 0, dimension: 3}",
                "{stream: 0, offset: 24, format: 0, dimension: 4}",
                "{stream: 0, offset: 0, format: 0, dimension: 0}",
                "{stream: 1, offset: 0, format: 0, dimension: 2}",
            ]+["{stream: 0, offset: 0, format: 0, dimension: 0}"]*7+[
                "{stream: 2, offset: 0, format: 0, dimension: 4}",
                "{stream: 2, offset: 16, format: 10, dimension: 4}",
            ]
            text=(
                "--- !u!43 &4300000\nMesh:\n"
                "  m_Name: SkinStreams\n  m_IndexFormat: 0\n"
                "  m_SubMeshes:\n  - firstByte: 0\n    indexCount: 3\n    topology: 0\n    baseVertex: 0\n"
                "  m_IndexBuffer: 000001000200\n"
                "  m_BindPose:\n  - {e00: 1}\n"
                "  m_VertexData:\n    m_VertexCount: 4\n    m_DataSize: 320\n"
                "    m_Channels:\n"+ "".join("    - "+channel+"\n" for channel in channels)
                +"    _typelessdata: "+vertex_bytes.hex()+"\n"
            )
            mesh_path.write_text(text)
            mesh=load_mesh_yaml(mesh_path)
            record=export_mesh(mesh,mesh_path,root,Path(tmp)/"out")
            skin=record["skin_data"]
            self.assertEqual(len(skin["vertex_bone_weights"]),4)
            self.assertEqual(len(skin["vertex_bone_indices"]),4)
            for weights,indices in zip(skin["vertex_bone_weights"],skin["vertex_bone_indices"]):
                self.assertAlmostEqual(sum(weights),1.0,places=5)
                self.assertTrue(all(0.0 <= weight <= 1.0 for weight in weights))
                self.assertEqual(indices,[0,1,2,3])

    def test_preserves_compressed_skin_data_even_without_legacy_bone_arrays(self):
        import struct
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"Assets"
            root.mkdir()
            mesh_path=root/"compressed_skin.asset"
            vertices=b"".join([
                struct.pack("<3f",0,0,0),
                struct.pack("<3f",1,0,0),
                struct.pack("<3f",0,1,0),
            ])
            text=(
                "--- !u!43 &4300000\\nMesh:\\n"
                "  m_Name: CompressedSkin\\n  m_IndexFormat: 0\\n"
                "  m_SubMeshes:\\n  - firstByte: 0\\n    indexCount: 3\\n    topology: 0\\n    baseVertex: 0\\n"
                "  m_IndexBuffer: 000001000200\\n"
                "  m_CompressedMesh:\\n    m_Weights: {m_NumItems: 12, m_Range: 1.0, m_Start: 0.0, m_Data: 01020304}\\n"
                "  m_VertexData:\\n    m_VertexCount: 3\\n    m_Streams:\\n    - {offset: 0, stride: 12}\\n"
                "    m_Channels:\\n    - {stream: 0, offset: 0, format: 0, dimension: 3}\\n"
                "    m_DataSize: 36\\n    _typelessdata: "+vertices.hex()+"\\n"
            )
            mesh_path.write_text(text)
            mesh=load_mesh_yaml(mesh_path)
            record=export_mesh(mesh,mesh_path,root,Path(tmp)/"out")
            self.assertIsNotNone(record["skin_data"])
            self.assertEqual(record["skin_data"]["compressed_mesh"]["m_Weights"]["m_NumItems"],12)
            self.assertEqual(record["skin_data"]["vertex_bone_weights"],[])

    def test_decodes_compressed_mesh_skin_weights_and_bone_indices(self):
        import struct
        def pack(values, bits):
            output = bytearray((len(values) * bits + 7) // 8)
            cursor = 0
            for value in values:
                for bit in range(bits):
                    if (value >> bit) & 1:
                        output[cursor // 8] |= 1 << (cursor % 8)
                    cursor += 1
            return output.hex()

        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"Assets"
            root.mkdir()
            mesh_path=root/"compressed_skin.asset"
            vertices=b"".join([
                struct.pack("<3f",0,0,0),
                struct.pack("<3f",1,0,0),
                struct.pack("<3f",0,1,0),
            ])
            weight_data=pack([15,16,31,31],5)
            index_data=pack([0,1,2,3],2)
            text=(
                "--- !u!43 &4300000\\nMesh:\\n"
                "  m_Name: CompressedSkin\\n  m_IndexFormat: 0\\n"
                "  m_BindPose:\\n  - {e00: 1.0}\\n"
                "  m_SubMeshes:\\n  - firstByte: 0\\n    indexCount: 3\\n    topology: 0\\n    baseVertex: 0\\n"
                "  m_IndexBuffer: 000001000200\\n"
                "  m_CompressedMesh:\\n"
                "    m_Weights: {m_NumItems: 4, m_BitSize: 5, m_Range: 31.0, m_Start: 0.0, m_Data: "+weight_data+"}\\n"
                "    m_BoneIndices: {m_NumItems: 4, m_BitSize: 2, m_Data: "+index_data+"}\\n"
                "  m_VertexData:\\n    m_VertexCount: 3\\n    m_Streams:\\n    - {offset: 0, stride: 12}\\n"
                "    m_Channels:\\n    - {stream: 0, offset: 0, format: 0, dimension: 3}\\n"
                "    m_DataSize: 36\\n    _typelessdata: "+vertices.hex()+"\\n"
            )
            mesh_path.write_text(text)
            mesh=load_mesh_yaml(mesh_path)
            record=export_mesh(mesh,mesh_path,root,Path(tmp)/"out")
            skin=record["skin_data"]
            self.assertEqual(len(skin["vertex_bone_weights"]),3)
            self.assertEqual(len(skin["vertex_bone_indices"]),3)
            self.assertAlmostEqual(skin["vertex_bone_weights"][0][0],15/31)
            self.assertAlmostEqual(skin["vertex_bone_weights"][0][1],16/31)
            self.assertEqual(skin["vertex_bone_indices"][0],[0,1,0,0])
            self.assertEqual(skin["vertex_bone_indices"][1],[2,0,0,0])
            self.assertEqual(skin["vertex_bone_indices"][2],[3,0,0,0])
            for row in skin["vertex_bone_weights"]:
                self.assertAlmostEqual(sum(row),1.0,places=5)

    def test_decodes_normalized_and_integer_vertex_formats(self):
        self.assertEqual(decode_component(bytes([0, 127, 255]), 0, 2, 3), (0.0, 127.0/255.0, 1.0))
        self.assertEqual(decode_component(bytes([0, 2, 255]), 0, 6, 3), (0.0, 2.0, 255.0))


if __name__=="__main__":
    unittest.main()
