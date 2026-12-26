#!/usr/bin/env python3
"""Inspect AssetRipper Unity YAML for serialized Mesh binary layouts."""
from __future__ import annotations
import argparse
import json
import re
from itertools import permutations
from pathlib import Path
try:
    from tools.export_unity_yaml_meshes import load_mesh_yaml, decode_component, FORMAT_SIZE
except ImportError:
    from export_unity_yaml_meshes import load_mesh_yaml, decode_component, FORMAT_SIZE

def main() -> int:
    parser=argparse.ArgumentParser()
    parser.add_argument("--assets-root",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    files=[]
    samples=[]
    body_stream_diagnostics=None
    for path in args.assets_root.rglob("*.asset"):
        try:
            text=path.read_text(encoding="utf-8",errors="replace")
        except OSError:
            continue
        if "m_VertexData:" not in text or "m_IndexBuffer:" not in text:
            continue
        files.append(path.relative_to(args.assets_root).as_posix())
        relative_path=path.relative_to(args.assets_root).as_posix()
        if path.name=="Body.asset":
            mesh=load_mesh_yaml(path)
            vertex_data=mesh.get("m_VertexData",{}) if mesh else {}
            raw=bytes.fromhex(vertex_data.get("_typelessdata","") or "")
            channels=vertex_data.get("m_Channels",[]) or []
            vertex_count=int(vertex_data.get("m_VertexCount") or 0)
            strides={}
            for channel in channels:
                if not isinstance(channel,dict):
                    continue
                stream=int(channel.get("stream") or 0)
                dimension=int(channel.get("dimension") or 0)
                fmt=int(channel.get("format") or 0)
                if dimension<=0 or dimension>4 or fmt not in FORMAT_SIZE:
                    continue
                strides[stream]=max(strides.get(stream,0),int(channel.get("offset") or 0)+FORMAT_SIZE[fmt]*dimension)
            candidates=[]
            stream_ids=sorted(strides)
            for order in permutations(stream_ids):
                offsets={}
                cursor=0
                for stream in order:
                    offsets[stream]=cursor
                    cursor+=strides[stream]*vertex_count
                    cursor=(cursor+15)&~15
                samples_for_order={}
                for channel_index,label in ((12,"weights"),(13,"indices")):
                    if channel_index>=len(channels):
                        continue
                    channel=channels[channel_index]
                    stream=int(channel.get("stream") or 0)
                    offset=offsets.get(stream,0)+int(channel.get("offset") or 0)
                    values=decode_component(raw,offset,int(channel.get("format") or 0),int(channel.get("dimension") or 0))
                    samples_for_order[label]=list(values)
                weights=samples_for_order.get("weights",[])
                indices=samples_for_order.get("indices",[])
                candidates.append({
                    "stream_order":list(order),
                    "stream_offsets":offsets,
                    "sample_weights_vertex0":weights,
                    "sample_indices_vertex0":indices,
                    "weight_sum":sum(weights),
                    "indices_within_34_bones":bool(indices) and all(0<=int(v)<34 for v in indices),
                })
            body_stream_diagnostics={
                "vertex_count":vertex_count,
                "m_data_size":int(vertex_data.get("m_DataSize") or 0),
                "raw_byte_count":len(raw),
                "stream_strides":strides,
                "stream_order_candidates":candidates,
            }
        if len(samples)<5 or path.name=="Body.asset":
            lines=text.splitlines()
            starts=[i for i,line in enumerate(lines) if line.startswith("--- !u!43 ")]
            for start in starts[:1]:
                end=min(len(lines),start+240)
                if path.name=="Body.asset":
                    vertex_start=next((i for i in range(start,len(lines)) if lines[i].lstrip().startswith("m_VertexData:")),start)
                    vertex_end=next((i+1 for i in range(vertex_start,len(lines)) if "_typelessdata:" in lines[i]),min(len(lines),vertex_start+160))
                    start,end=vertex_start,vertex_end
                samples.append({
                    "path":relative_path,
                    "text":"\n".join(lines[start:end])[:18000]
                })
    report={
        "schema":"unity-yaml-mesh-layout-inspection/v1",
        "assets_root":str(args.assets_root),
        "mesh_candidate_count":len(files),
        "mesh_candidate_paths":files[:2000],
        "samples":samples,
        "body_stream_diagnostics":body_stream_diagnostics,
        "status":"MESH_YAML_CANDIDATES_FOUND" if files else "NO_MESH_YAML_CANDIDATES",
    }
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"mesh_candidate_count":len(files),"status":report["status"]},indent=2))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
