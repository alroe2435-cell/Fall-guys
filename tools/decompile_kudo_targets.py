#!/usr/bin/env python3
"""Decompile selected Kudo types from Cpp2IL assemblies and redact literals."""
from __future__ import annotations
import argparse
import json
import pathlib
import re
import subprocess

TARGETS = [
    "Kudo.Net.KudoBackend",
    "Kudo.Net.KudoNetSession",
    "Kudo.Net.KudoNetBean",
    "Kudo.Net.KudoNetThing",
    "Kudo.Net.KudoNetPuppetDriver",
    "Kudo.KudoShowFlow",
    "Kudo.KudoServerLobby",
    "Kudo.KudoRewards",
    "Kudo.KudoRound",
    "Kudo.KudoLevel",
    "Kudo.KudoUI",
    "Kudo.KudoTouch",
    "Kudo.KudoGraphics",
    "Kudo.KudoProgress",
    "KudoServer.Show",
    "KudoServer.Bots",
]
CANDIDATE_ASSEMBLIES = [
    "Kudo.Net.dll",
    "TheMultiplayerGuys.FGCommon.dll",
    "Assembly-CSharp.dll",
    "MT.FGClient.dll",
]

def sanitize_source(source: str) -> str:
    # Redact raw, verbatim, interpolated, and ordinary C# string literals.
    source = re.sub(r'(?s)""".*?"""', '"[REDACTED_STRING]"', source)
    source = re.sub(r'(?:\$@|@\$|\$|@)?"(?:[^"]|"")*"', '"[REDACTED_STRING]"', source)
    source = re.sub(r'\$?"(?:\\.|[^"\\])*"', '"[REDACTED_STRING]"', source)
    # Avoid publishing embedded binary keys or opaque byte material.
    source = re.sub(r'new\s+(?:u?byte|sbyte)\s*\[\s*\]\s*\{[^}]*\}', 'new byte[] { /* REDACTED */ }', source, flags=re.S)
    source = re.sub(r'(?i)\bBearer\s+[A-Za-z0-9._~+/=-]+', 'Bearer [REDACTED]', source)
    source = re.sub(r'(?i)(api[_-]?key|access[_-]?token|secret|password|credential)\s*[:=]\s*[^,;\r\n]+', r'\1=[REDACTED]', source)
    source = re.sub(r'https?://[^\s"<>]+', '[REDACTED_URL]', source, flags=re.I)
    return source

def safe_name(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", value)

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--ilspy", required=True)
    p.add_argument("--assemblies-dir", required=True)
    p.add_argument("--output", required=True)
    args = p.parse_args()
    ilspy = str(pathlib.Path(args.ilspy))
    assemblies_dir = pathlib.Path(args.assemblies_dir)
    out = pathlib.Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    assemblies = [assemblies_dir / name for name in CANDIDATE_ASSEMBLIES if (assemblies_dir / name).is_file()]
    results = []
    for target in TARGETS:
        result = {"type": target, "status": "not_found", "assembly": None, "methods": 0, "output": None}
        for assembly in assemblies:
            try:
                command = f'"{ilspy}" --type "{target}" "{assembly}"' if ilspy.lower().endswith((".cmd", ".bat")) else [ilspy, "--type", target, str(assembly)]
                proc = subprocess.run(
                    command,
                    shell=ilspy.lower().endswith((".cmd", ".bat")),
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=120,
                    check=False,
                )
            except Exception as exc:
                result["status"] = f"tool_error:{type(exc).__name__}"
                continue
            source = proc.stdout or ""
            if proc.returncode != 0 or not source.strip() or target.split(".")[-1] not in source:
                continue
            sanitized = sanitize_source(source)
            name = safe_name(target) + ".cs"
            target_path = out / name
            target_path.write_text(sanitized, encoding="utf-8")
            result.update({
                "status": "decompiled_sanitized",
                "assembly": assembly.name,
                "methods": len(re.findall(r"^\s*(?:public|private|protected|internal)\s+[^;{}=]+\([^;{}]*\)\s*(?:\{|=>)", sanitized, flags=re.M)),
                "output": name,
                "output_bytes": target_path.stat().st_size,
            })
            break
        results.append(result)
    summary = {
        "tool": "ILSpy ilspycmd",
        "raw_decompilation_uploaded": False,
        "string_literals_redacted": True,
        "byte_array_initializers_redacted": True,
        "url_values_redacted": True,
        "targets": results,
        "decompiled_type_count": sum(x["status"] == "decompiled_sanitized" for x in results),
    }
    (out / "decompilation-summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    lines = [
        "# Selected Kudo method decompilation (sanitized)",
        "",
        f'- Types successfully decompiled: {summary["decompiled_type_count"]}/{len(TARGETS)}',
        "- String literals, URLs, bearer values, and byte-array initializers are redacted.",
        "- Raw decompilation, string-literal tables, and credentials are not included.",
        "",
    ]
    for item in results:
        lines.append(f'- **{item["type"]}** — {item["status"]}; assembly: {item["assembly"] or "not found"}; methods: {item["methods"]}; output: {item["output"] or "none"}')
    (out / "DECOMPILATION-STATUS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"decompiled_type_count": summary["decompiled_type_count"], "targets": results}, indent=2))
    return 0 if summary["decompiled_type_count"] else 2

if __name__ == "__main__":
    raise SystemExit(main())
