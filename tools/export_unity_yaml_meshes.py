#!/usr/bin/env python3
"""Convert AssetRipper Unity YAML Mesh documents into OBJ with provenance.

Only meshes whose vertex/index buffers can be decoded unambiguously are exported.
Unity skinning/bind poses/blend shapes are detected and explicitly flagged;
OBJ cannot preserve them, so such exports remain geometry-only evidence.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import struct
from pathlib import Path
import yaml


FORMAT_SIZE = {0: 4, 1: 2, 2: 1, 3: 1, 4: 2, 5: 2, 6: 1, 7: 1, 8: 2, 9: 2, 10: 4, 11: 4}


def safe_name(value: str) -> str:
    value = re.sub(r"[^A-Za-z0-9._-]+", "_", value.strip())
    return value.strip("._")[:100] or "mesh"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_mesh_yaml(path: Path) -> dict | None:
    text = path.read_text(encoding="utf-8", errors="replace")
    if not re.search(r"^--- !u!43 ", text, re.MULTILINE):
        return None
    text = re.sub(r"^%.*\n", "", text, flags=re.MULTILINE)
    text = re.sub(r"^--- !u!43 &\d+", "---", text, flags=re.MULTILINE)
    # Unity writes raw index bytes as an unquoted hexadecimal scalar. PyYAML
    # interprets all-digit buffers as decimal integers, so preserve them as text.
    for raw_field in ("m_IndexBuffer", "_typelessdata", "m_Data"):
        text = re.sub(
            rf"^([ \\t]*{raw_field}:[ \\t]*)([0-9a-fA-F]+)[ \\t]*$",
            r'\1"\2"',
            text,
            flags=re.MULTILINE,
        )
    doc = yaml.safe_load(text)
    if not isinstance(doc, dict) or not isinstance(doc.get("Mesh"), dict):
        return None
    return doc["Mesh"]


def decode_component(data: bytes, offset: int, fmt: int, dimension: int) -> tuple[float, ...]:
    formats = {
        0: ("f", 1.0, 0.0),
        1: ("e", 1.0, 0.0),
        2: ("B", 1.0 / 255.0, 0.0),
        3: ("b", 1.0 / 127.0, 0.0),
        4: ("H", 1.0 / 65535.0, 0.0),
        5: ("h", 1.0 / 32767.0, 0.0),
        6: ("B", 1.0, 0.0),
        7: ("b", 1.0, 0.0),
        8: ("H", 1.0, 0.0),
        9: ("h", 1.0, 0.0),
        10: ("I", 1.0, 0.0),
        11: ("i", 1.0, 0.0),
    }
    if fmt not in formats:
        raise ValueError(f"Unsupported vertex channel format {fmt}")
    code, scale, bias = formats[fmt]
    values = struct.unpack_from("<" + code * dimension, data, offset)
    if fmt in (3, 5):
        return tuple(max(-1.0, float(value) * scale) for value in values)
    return tuple(float(value) * scale + bias for value in values)


def _packed_vector_bytes(value) -> bytes:
    if isinstance(value, bytes):
        return value
    if isinstance(value, bytearray):
        return bytes(value)
    if isinstance(value, str):
        return bytes.fromhex(value)
    if isinstance(value, list):
        return bytes(int(item) & 0xFF for item in value)
    raise ValueError("Unsupported PackedBitVector m_Data representation")


def unpack_packed_int_vector(packed: dict) -> list[int]:
    bit_size = int(packed.get("m_BitSize") or 0)
    item_count = int(packed.get("m_NumItems") or 0)
    if item_count <= 0:
        return []
    if bit_size < 0 or bit_size > 32:
        raise ValueError(f"Unsupported PackedBitVector bit size: {bit_size}")
    if bit_size == 0:
        return [0] * item_count
    data = _packed_vector_bytes(packed.get("m_Data", ""))
    result: list[int] = []
    bit_position = 0
    for _ in range(item_count):
        value = 0
        bits_read = 0
        while bits_read < bit_size:
            byte_index = bit_position // 8
            bit_offset = bit_position % 8
            if byte_index >= len(data):
                raise ValueError("PackedBitVector data ended before m_NumItems")
            take = min(bit_size - bits_read, 8 - bit_offset)
            value |= ((data[byte_index] >> bit_offset) & ((1 << take) - 1)) << bits_read
            bit_position += take
            bits_read += take
        result.append(value & ((1 << bit_size) - 1))
    return result


def decode_compressed_skin(compressed_mesh: dict, vertex_count: int) -> tuple[list[list[float]], list[list[int]]]:
    packed_weights = compressed_mesh.get("m_Weights") or {}
    packed_indices = compressed_mesh.get("m_BoneIndices") or {}
    weight_values = unpack_packed_int_vector(packed_weights)
    bone_indices = unpack_packed_int_vector(packed_indices)
    if not weight_values or not bone_indices:
        return [], []
    weights_by_vertex: list[list[float]] = []
    indices_by_vertex: list[list[int]] = []
    weight_cursor = 0
    index_cursor = 0
    for _vertex in range(vertex_count):
        row_weights = [0.0, 0.0, 0.0, 0.0]
        row_indices = [0, 0, 0, 0]
        influence = 0
        weight_sum = 0
        while weight_cursor < len(weight_values) and influence < 4:
            if index_cursor >= len(bone_indices):
                return [], []
            quantized_weight = weight_values[weight_cursor]
            row_weights[influence] = float(quantized_weight) / 31.0
            row_indices[influence] = int(bone_indices[index_cursor])
            weight_cursor += 1
            index_cursor += 1
            influence += 1
            weight_sum += quantized_weight
            if weight_sum >= 31:
                break
        if weight_sum > 31 or influence == 0:
            return [], []
        if weight_sum < 31:
            if influence != 3 or index_cursor >= len(bone_indices):
                return [], []
            row_weights[3] = float(31 - weight_sum) / 31.0
            row_indices[3] = int(bone_indices[index_cursor])
            index_cursor += 1
        weights_by_vertex.append(row_weights)
        indices_by_vertex.append(row_indices)
    if weight_cursor != len(weight_values) or index_cursor != len(bone_indices):
        return [], []
    return weights_by_vertex, indices_by_vertex


def export_mesh(mesh: dict, source_path: Path, assets_root: Path, output_root: Path) -> dict | None:
    vertex_data = mesh.get("m_VertexData") or {}
    raw_hex = vertex_data.get("_typelessdata") or ""
    index_hex = mesh.get("m_IndexBuffer") or ""
    vertex_count = int(vertex_data.get("m_VertexCount") or 0)
    if not raw_hex or not index_hex or vertex_count <= 0:
        return None
    raw = bytes.fromhex(raw_hex)
    index_raw = bytes.fromhex(index_hex)
    channels = vertex_data.get("m_Channels") or []
    streams = vertex_data.get("m_Streams") or []

    stream_strides = {}
    stream_offsets = {}
    for stream_index, stream in enumerate(streams):
        if isinstance(stream, dict):
            stream_strides[stream_index] = int(stream.get("stride") or 0)
            stream_offsets[stream_index] = int(stream.get("offset") or 0)
    # AssetRipper may omit m_Streams entirely. Each channel still identifies
    # its own stream, byte offset and format. Infer a separate stride per stream;
    # m_DataSize / vertex_count is NOT a valid single-stream stride when a mesh
    # stores positions, UVs and skinning in separate streams.
    for channel in channels:
        if not isinstance(channel, dict):
            continue
        stream_index = int(channel.get("stream") or 0)
        dimension = int(channel.get("dimension") or 0)
        fmt = int(channel.get("format") or 0)
        if dimension <= 0 or dimension > 4 or fmt not in FORMAT_SIZE:
            continue
        end = int(channel.get("offset") or 0) + FORMAT_SIZE[fmt] * dimension
        if not streams or stream_strides.get(stream_index, 0) <= 0:
            stream_strides[stream_index] = max(stream_strides.get(stream_index, 0), end)
    if not streams:
        cursor = 0
        for stream_index in sorted(stream_strides):
            stream_offsets[stream_index] = cursor
            cursor += stream_strides[stream_index] * vertex_count
            cursor = (cursor + 15) & ~15
    data_size = int(vertex_data.get("m_DataSize") or len(raw))
    if data_size > 0 and not streams and sum(stream_strides.values()) * vertex_count > data_size:
        raise ValueError("Inferred Unity vertex streams exceed m_DataSize")

    position_channel = channels[0] if len(channels) > 0 else None
    normal_channel = channels[1] if len(channels) > 1 else None
    uv_channel = channels[4] if len(channels) > 4 else None
    if not isinstance(position_channel, dict) or int(position_channel.get("dimension") or 0) < 3:
        return None

    def read_channel(channel: dict | None, vertex_index: int):
        if not isinstance(channel, dict):
            return None
        dimension = int(channel.get("dimension") or 0)
        fmt = int(channel.get("format") or 0)
        stream_index = int(channel.get("stream") or 0)
        stride = stream_strides.get(stream_index, 0)
        if dimension <= 0 or dimension > 4 or stride <= 0 or fmt not in FORMAT_SIZE:
            return None
        stream_offset = int(stream_offsets.get(stream_index, 0))
        offset = stream_offset + vertex_index * stride + int(channel.get("offset") or 0)
        component_bytes = FORMAT_SIZE[fmt] * dimension
        if offset < 0 or offset + component_bytes > len(raw):
            return None
        return decode_component(raw, offset, fmt, dimension)

    positions = []
    normals = []
    uvs = []
    for index in range(vertex_count):
        pos = read_channel(position_channel, index)
        if pos is None or len(pos) < 3:
            raise ValueError("Position channel could not be decoded")
        positions.append((pos[0], pos[1], -pos[2]))
        normal = read_channel(normal_channel, index)
        if normal is not None and len(normal) >= 3:
            normals.append((normal[0], normal[1], -normal[2]))
        uv = read_channel(uv_channel, index)
        if uv is not None and len(uv) >= 2:
            uvs.append((uv[0], 1.0 - uv[1]))

    index_format = int(mesh.get("m_IndexFormat") or 0)
    index_width = 2 if index_format == 0 else 4 if index_format == 1 else 0
    if index_width == 0 or len(index_raw) % index_width:
        raise ValueError(f"Unsupported index format {index_format}")
    indices = list(struct.unpack("<" + ("H" if index_width == 2 else "I") * (len(index_raw) // index_width), index_raw))

    name = safe_name(str(mesh.get("m_Name") or source_path.stem))
    meta_path = source_path.with_suffix(source_path.suffix + ".meta")
    guid = None
    if meta_path.exists():
        match = re.search(r"^guid:\s*([0-9a-fA-F]{32})\s*$", meta_path.read_text(encoding="utf-8", errors="replace"), re.MULTILINE)
        if match:
            guid = match.group(1).lower()
    rel = source_path.relative_to(assets_root).as_posix()
    stem = f"{name}_{sha256(source_path)[:10]}"
    out = output_root / "meshes" / f"{stem}.obj"
    out.parent.mkdir(parents=True, exist_ok=True)
    lines = [f"# Source Unity asset: {rel}", f"# Unity Mesh: {name}", f"# GUID: {guid or 'unavailable'}"]
    def fmt(value: float) -> str:
        return "0" if abs(value) < 1e-12 else f"{value:.9g}"

    for x, y, z in positions:
        lines.append(f"v {fmt(x)} {fmt(y)} {fmt(z)}")
    for u, v in uvs:
        lines.append(f"vt {fmt(u)} {fmt(v)}")
    for x, y, z in normals:
        lines.append(f"vn {fmt(x)} {fmt(y)} {fmt(z)}")

    triangle_count = 0
    for sub_index, sub in enumerate(mesh.get("m_SubMeshes") or []):
        if int(sub.get("topology") or 0) != 0:
            continue
        first_byte = int(sub.get("firstByte") or 0)
        index_count = int(sub.get("indexCount") or 0)
        base_vertex = int(sub.get("baseVertex") or 0)
        start = first_byte // index_width
        face_indices = indices[start:start + index_count]
        if len(face_indices) != index_count:
            raise ValueError("Submesh index range exceeds the index buffer")
        lines.append(f"g submesh_{sub_index}")
        for i in range(0, len(face_indices) - 2, 3):
            tri = [int(face_indices[i + k]) + base_vertex for k in range(3)]
            if any(v < 0 or v >= vertex_count for v in tri):
                raise ValueError("Submesh references a vertex outside the vertex buffer")
            # Z reflection changes handedness; reverse winding.
            tri = [tri[0], tri[2], tri[1]]
            refs = []
            for v in tri:
                one = v + 1
                if len(uvs) == vertex_count and len(normals) == vertex_count:
                    refs.append(f"{one}/{one}/{one}")
                elif len(uvs) == vertex_count:
                    refs.append(f"{one}/{one}")
                elif len(normals) == vertex_count:
                    refs.append(f"{one}//{one}")
                else:
                    refs.append(str(one))
            lines.append("f " + " ".join(refs))
            triangle_count += 1

    if triangle_count == 0:
        return None
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    bindposes = mesh.get("m_BindPose") or []
    blend_shapes = (mesh.get("m_Shapes") or {}).get("shapes") or []
    skin_data = None
    if bindposes or mesh.get("m_BoneNameHashes") or mesh.get("m_BoneWeights") or mesh.get("m_CompressedMesh"):
        skin_data = {
            "bind_poses": bindposes,
            "bone_name_hashes": mesh.get("m_BoneNameHashes") or [],
            "root_bone_name_hash": mesh.get("m_RootBoneNameHash"),
            "legacy_bone_weights": mesh.get("m_BoneWeights") or [],
            "variable_bone_count_weights": mesh.get("m_VariableBoneCountWeights") or {},
            "compressed_mesh": mesh.get("m_CompressedMesh") or {},
            "vertex_channels": [
                {
                    "stream": int(ch.get("stream") or 0),
                    "offset": int(ch.get("offset") or 0),
                    "format": int(ch.get("format") or 0),
                    "dimension": int(ch.get("dimension") or 0),
                }
                for ch in channels if isinstance(ch, dict)
            ],
        }
        weight_channel = channels[12] if len(channels) > 12 else None
        index_channel = channels[13] if len(channels) > 13 else None
        valid_weight_channel = isinstance(weight_channel, dict) and 0 < int(weight_channel.get("dimension") or 0) <= 4 and int(weight_channel.get("format") or 0) in (0, 1, 2, 3, 4, 5)
        valid_index_channel = isinstance(index_channel, dict) and 0 < int(index_channel.get("dimension") or 0) <= 4 and int(index_channel.get("format") or 0) in (6, 7, 8, 9, 10, 11)
        vertex_weights = []
        vertex_indices = []
        if valid_weight_channel and valid_index_channel:
            for vertex_index in range(vertex_count):
                weights = read_channel(weight_channel, vertex_index)
                indices_for_vertex = read_channel(index_channel, vertex_index)
                if weights is not None and indices_for_vertex is not None:
                    vertex_weights.append(list(weights))
                    vertex_indices.append([int(round(value)) for value in indices_for_vertex])
        if len(vertex_weights) == vertex_count and len(vertex_indices) == vertex_count:
            skin_data["vertex_bone_weights"] = vertex_weights
            skin_data["vertex_bone_indices"] = vertex_indices
        else:
            compressed_weights, compressed_indices = decode_compressed_skin(
                skin_data.get("compressed_mesh", {}), vertex_count
            )
            skin_data["vertex_bone_weights"] = compressed_weights
            skin_data["vertex_bone_indices"] = compressed_indices
    return {
        "name": name,
        "source_path": rel,
        "source_guid": guid,
        "vertices": vertex_count,
        "triangles": triangle_count,
        "submeshes": len(mesh.get("m_SubMeshes") or []),
        "has_normals": len(normals) == vertex_count,
        "has_uv0": len(uvs) == vertex_count,
        "has_skin_bindposes": bool(bindposes),
        "has_blend_shapes": bool(blend_shapes),
        "skin_data": skin_data,
        "output": out.relative_to(output_root).as_posix(),
        "output_bytes": out.stat().st_size,
        "output_sha256": sha256(out),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--assets-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    exported = []
    skipped = 0
    errors = []
    for path in args.assets_root.rglob("*.asset"):
        try:
            mesh = load_mesh_yaml(path)
            if mesh is None:
                continue
            record = export_mesh(mesh, path, args.assets_root, args.output)
            if record:
                exported.append(record)
            else:
                skipped += 1
        except Exception as exc:
            diagnostic = {}
            if "mesh" in locals() and isinstance(mesh, dict):
                vertex_data = mesh.get("m_VertexData") or {}
                stream_data = mesh.get("m_StreamData") or vertex_data.get("m_StreamData") or {}
                raw_vertex_data = vertex_data.get("_typelessdata") or ""
                raw_index_data = mesh.get("m_IndexBuffer") or ""
                diagnostic = {
                    "vertex_count": vertex_data.get("m_VertexCount"),
                    "vertex_data_size": vertex_data.get("m_DataSize"),
                    "vertex_typelessdata_hex_chars": len(str(raw_vertex_data)),
                    "index_buffer_hex_chars": len(str(raw_index_data)),
                    "index_format": mesh.get("m_IndexFormat"),
                    "channels": vertex_data.get("m_Channels"),
                    "streams": vertex_data.get("m_Streams"),
                    "stream_data": stream_data,
                }
            errors.append({
                "source_path":path.relative_to(args.assets_root).as_posix(),
                "error":f"{type(exc).__name__}: {exc}"[:500],
                "diagnostic":diagnostic,
            })
    report = {
        "schema":"fall-guys-unity-yaml-mesh-export/v1",
        "status":"GEOMETRY_EXPORTED_WITH_RIG_LIMITATIONS" if exported else "NO_GEOMETRY_EXPORTED",
        "source_assets_root":str(args.assets_root),
        "exported_mesh_count":len(exported),
        "skipped_mesh_count":skipped,
        "error_count":len(errors),
        "meshes":exported,
        "errors":errors[:500],
        "limitations":[
            "OBJ exports geometry only; bind poses, bone weights, skinning, blend shapes and animation are not preserved.",
            "Submesh material slots are represented as groups, not reconstructed Unity materials.",
            "Unity scene transforms, prefabs, colliders and round logic remain to be reconstructed.",
            "Coordinate conversion reflects Z and reverses triangle winding; visual validation is still required.",
        ],
    }
    (args.output/"unity-yaml-mesh-export-report.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"exported_mesh_count":len(exported),"skipped_mesh_count":skipped,"error_count":len(errors),"status":report["status"]},indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
