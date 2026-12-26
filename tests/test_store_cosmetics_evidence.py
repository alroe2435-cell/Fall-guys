#!/usr/bin/env python3
import json, subprocess, sys, tempfile
from pathlib import Path

SCRIPT=Path(__file__).resolve().parents[1]/"tools"/"extract_store_cosmetics_evidence.py"
with tempfile.TemporaryDirectory() as td:
    root=Path(td); cs=root/"csharp"; il=root/"isil"; out=root/"out"
    (cs/"MT.FGClient").mkdir(parents=True)
    (il/"MT.FGClient").mkdir(parents=True)
    (cs/"MT.FGClient"/"StoreRemoteService.cs").write_text(
        "public class StoreRemoteService { public void RefreshStore() { } }",encoding="utf-8")
    (il/"MT.FGClient"/"StoreRemoteService.txt").write_text(
        "Type: StoreRemoteService\nMethod: System.Void StoreRemoteService::RefreshStore()\nDisassembly:\n  mov eax, 1\nISIL:\n  0 nop\n",
        encoding="utf-8")
    result=subprocess.run([sys.executable,str(SCRIPT),"--csharp",str(cs),"--isil",str(il),"--out",str(out)],
                          check=True,capture_output=True,text=True)
    summary=json.loads((out/"store-cosmetics-summary.json").read_text())
    assert summary["decompiled_source_files"]==1
    assert summary["isil_type_files"]==1
    assert summary["native_method_bodies"]==1
    assert "RefreshStore" in (out/"STORE-COSMETICS-EVIDENCE.md").read_text()
    assert (out/"decompiled-source"/"StoreRemoteService.cs").is_file()
print("store/cosmetics evidence extractor tests passed")
