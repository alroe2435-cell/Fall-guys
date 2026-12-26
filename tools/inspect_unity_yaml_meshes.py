#!/usr/bin/env python3
"""Inspect AssetRipper Unity YAML for serialized Mesh binary layouts."""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

def main() -> int:
    parser=argparse.ArgumentParser()
    parser.add_argument("--assets-root",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    files=[]
    samples=[]
    for path in args.assets_root.rglob("*.asset"):
        try:
            text=path.read_text(encoding="utf-8",errors="replace")
        except OSError:
            continue
        if "m_VertexData:" not in text or "m_IndexBuffer:" not in text:
            continue
        files.append(path.relative_to(args.assets_root).as_posix())
        relative_path=path.relative_to(args.assets_root).as_posix()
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
        "status":"MESH_YAML_CANDIDATES_FOUND" if files else "NO_MESH_YAML_CANDIDATES",
    }
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"mesh_candidate_count":len(files),"status":report["status"]},indent=2))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
