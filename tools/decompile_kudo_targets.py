#!/usr/bin/env python3
"""Extract method-level evidence from selected Kudo IL2CPP types without publishing source."""
from __future__ import annotations
import argparse
import json
import math
import pathlib
import re
import struct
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
    "Kudo.KudoShop",
    "Kudo.KudoRound",
    "Kudo.KudoLevel",
    "Kudo.KudoUI",
    "Kudo.KudoTouch",
    "Kudo.KudoGraphics",
    "Kudo.KudoProgress",
    "Kudo.KudoInput",
    "Kudo.KudoFrontEnd",
    "KudoServer.Show",
    "KudoServer.Bots",
    "KudoServer.SeeSaw",
    "KudoServer.Hex",
    "KudoServer.Hoops",
    "KudoServer.PerfectMatchInfo",
    "KudoServer.TipToeInfo",
    "KudoServer.RnrBraceProbe",
    "KudoServer.Round",
    "KudoServer.LevelPrep",
    "KudoServer.Directors",
    "KudoServer.Players",
    "KudoServer.Teams",
    "KudoServer.Balls",
    "KudoServer.Tails",
    "KudoServer.StartPositions",
    "KudoServer.BotGrabConfirmPatch",
    "KudoServer.BotGrabReachPatch",
    "KudoServer.BotGrabsPlayerPatch",
    "KudoServer.MirrorGrabHoldPatch",
    "KudoServer.MirrorGrabTargetPatch",
    "KudoServer.MirrorGrabsAirborneBotPatch",
]
CANDIDATE_ASSEMBLIES = [
    "Kudo.Net.dll",
    "TheMultiplayerGuys.FGCommon.dll",
    "Assembly-CSharp.dll",
    "MT.FGClient.dll",
]
BOT_METHOD_KEYWORDS = (
    "BlockParty", "DoorDash", "SeeSaw", "Seesaw", "Hex", "Hoop", "Match",
    "TipToe", "Rock", "Roll", "Tail", "Egg", "Jinx", "Jump", "FallBall",
    "FallMountain", "Slime", "Fruit", "Gate", "Whirly", "Race", "Grab",
    "Carry", "Throw", "Team", "Final", "OnRound", "FixedUpdate", "Reset",
    "PreRound", "NewRound", "Think", "Flee", "Plan", "Start", "Finish",
)
CS_KEYWORDS = {
    "if", "for", "foreach", "while", "switch", "catch", "using", "lock",
    "return", "new", "typeof", "sizeof", "nameof", "checked", "unchecked",
}

def redact_literals(source: str) -> str:
    source = re.sub(r'(?s)""".*?"""', '"[REDACTED_STRING]"', source)
    source = re.sub(r'(?:\$@|@\$|\$|@)?"(?:[^"]|"")*"', '"[REDACTED_STRING]"', source)
    source = re.sub(r'\$?"(?:\\.|[^"\\])*"', '"[REDACTED_STRING]"', source)
    source = re.sub(r'new\s+(?:u?byte|sbyte)\s*\[\s*\]\s*\{[^}]*\}', 'new byte[] { /* REDACTED */ }', source, flags=re.S)
    source = re.sub(r'(?i)\bBearer\s+[A-Za-z0-9._~+/=-]+', 'Bearer [REDACTED]', source)
    source = re.sub(r'(?i)(api[_-]?key|access[_-]?token|secret|password|credential)\s*[:=]\s*[^,;\r\n]+', r'\1=[REDACTED]', source)
    source = re.sub(r'https?://[^\s"<>]+', '[REDACTED_URL]', source, flags=re.I)
    return source

def _strip_comments(line: str) -> str:
    return re.sub(r'//.*$', '', line)

def _method_name(signature: str) -> str:
    matches = re.findall(r'([A-Za-z_]\w*|\.cctor)\s*\(', signature)
    return matches[-1] if matches else "unknown"

def _method_blocks(source: str) -> list[tuple[str, str]]:
    lines = source.splitlines()
    methods = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if not re.match(r'^\s*(?:public|private|protected|internal)\s+', line) or "(" not in line:
            i += 1
            continue
        signature_lines = [line.strip()]
        j = i
        while j + 1 < len(lines) and not any(x in signature_lines[-1] for x in ("{", "=>", ";")):
            j += 1
            signature_lines.append(lines[j].strip())
        signature = " ".join(signature_lines)
        if "=>" not in signature and "{" not in signature:
            i = j + 1
            continue
        if "=>" in signature and "{" not in signature:
            methods.append((signature, signature.split("=>", 1)[1].strip().rstrip(";")))
            i = j + 1
            continue
        body_lines = []
        depth = 0
        started = False
        k = i
        while k < len(lines):
            clean = _strip_comments(lines[k])
            body_lines.append(clean)
            depth += clean.count("{") - clean.count("}")
            if "{" in clean:
                started = True
            if started and depth <= 0:
                break
            k += 1
        if started:
            methods.append((signature, "\n".join(body_lines)))
            i = k + 1
        else:
            i = j + 1
    return methods

def decode_float_constants(values: list[str]) -> list[dict]:
    decoded = []
    seen = set()
    for raw in values:
        normalized = raw.rstrip("fFdD")
        if normalized.endswith(".0"):
            normalized = normalized[:-2]
        if not re.fullmatch(r"\d+", normalized):
            continue
        value = int(normalized)
        candidates = []
        if 0 <= value <= 0xFFFFFFFF:
            candidates.append(("float32_bits", struct.unpack("<f", struct.pack("<I", value))[0]))
        if 0 <= value <= 0xFFFFFFFFFFFFFFFF:
            candidates.append(("float64_bits", struct.unpack("<d", struct.pack("<Q", value))[0]))
        for encoding, number in candidates:
            if not math.isfinite(number) or abs(number) < 0.001 or abs(number) > 100000:
                continue
            key = (raw, encoding, round(number, 8))
            if key in seen:
                continue
            seen.add(key)
            decoded.append({"raw_bits": raw, "encoding": encoding, "possible_value": round(number, 8)})
    return decoded

def summarize_assignments(body: str) -> list[dict]:
    assignments = []
    pattern = re.compile(r"(?P<target>(?:this\\.)?[A-Za-z_]\\w*(?:\\.[A-Za-z_]\\w*)*)\\s*(?P<operator>\\+=|-=|\\*=|/=|(?<![=!<>])=(?!=))\\s*(?P<rhs>[^;\\n]+);")
    for match in pattern.finditer(body):
        rhs = match.group("rhs")
        numbers = re.findall(r'(?<![A-Za-z_])(?:0x[0-9A-Fa-f]+|\\d+(?:\\.\\d+)?(?:f|F|d|D)?)', rhs)
        identifiers = sorted({
            value for value in re.findall(r"\\b[A-Za-z_]\\w*\\b", rhs)
            if value not in CS_KEYWORDS
        })
        member_refs = sorted({
            f"{left}.{right}"
            for left, right in re.findall(r"\\b([A-Za-z_]\\w*)\\.([A-Za-z_]\\w*)\\b", rhs)
        })
        calls = sorted({
            value for value in re.findall(r"\\b([A-Za-z_]\\w*)\\s*\\(", rhs)
            if value not in CS_KEYWORDS
        })
        assignments.append({
            "target": match.group("target"),
            "operator": match.group("operator"),
            "rhs_identifiers": identifiers[:50],
            "rhs_member_references": member_refs[:50],
            "rhs_call_names": calls[:50],
            "rhs_numeric_constants": list(dict.fromkeys(numbers))[:30],
            "rhs_decoded_float_constants": decode_float_constants(numbers)[:30],
            "rhs_character_count": len(rhs),
        })
    return assignments[:100]

def summarize_type_source(type_name: str, source: str) -> dict:
    # Decode candidate IEEE-754 bit patterns only as hypotheses; never treat them as verified physics constants.
    redacted = redact_literals(source)
    methods = []
    for signature, body in _method_blocks(redacted):
        name = _method_name(signature)
        if type_name == "KudoServer.Bots" and not any(key in name for key in BOT_METHOD_KEYWORDS):
            continue
        calls = sorted({
            value for value in re.findall(r'\b([A-Za-z_]\w*)\s*\(', body)
            if value not in CS_KEYWORDS and value != name
        })
        member_refs = sorted({
            f"{left}.{right}"
            for left, right in re.findall(r'\b([A-Za-z_]\w*)\.([A-Za-z_]\w*)\b', body)
        })
        numbers = re.findall(r'(?<![A-Za-z_])(?:0x[0-9A-Fa-f]+|\d+(?:\.\d+)?(?:f|F|d|D)?)', body)
        decoded_floats = decode_float_constants(numbers)
        assignments = summarize_assignments(body)
        shape = {
            "if": len(re.findall(r'\bif\s*\(', body)),
            "switch": len(re.findall(r'\bswitch\s*\(', body)),
            "for": len(re.findall(r'\bfor\s*\(', body)),
            "foreach": len(re.findall(r'\bforeach\s*\(', body)),
            "while": len(re.findall(r'\bwhile\s*\(', body)),
            "try": len(re.findall(r'\btry\b', body)),
            "catch": len(re.findall(r'\bcatch\b', body)),
            "return": len(re.findall(r'\breturn\b', body)),
            "throw": len(re.findall(r'\bthrow\b', body)),
            "await": len(re.findall(r'\bawait\b', body)),
            "yield": len(re.findall(r'\byield\b', body)),
        }
        methods.append({
            "name": name,
            "signature": signature,
            "call_names": calls[:100],
            "member_references": member_refs[:120],
            "numeric_constants": list(dict.fromkeys(numbers))[:100],
            "decoded_float_constants": decoded_floats[:100],
            "assignments": assignments,
            "control_flow_shape": shape,
            "body_character_count": len(body),
        })
    return {
        "type": type_name,
        "method_count_included": len(methods),
        "methods": methods,
    }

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
        result = {"type": target, "status": "not_found", "assembly": None, "method_count_included": 0, "methods": []}
        for assembly in assemblies:
            try:
                if ilspy.lower().endswith((".cmd", ".bat")):
                    command = f'"{ilspy}" --type "{target}" "{assembly}"'
                    proc = subprocess.run(command, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300, check=False)
                else:
                    proc = subprocess.run([ilspy, "--type", target, str(assembly)], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300, check=False)
            except Exception as exc:
                result["status"] = f"tool_error:{type(exc).__name__}"
                continue
            source = proc.stdout or ""
            type_leaf = re.escape(target.split(".")[-1])
            if proc.returncode != 0 or not source.strip() or not re.search(r"\b(?:class|struct|interface|enum)\s+" + type_leaf + r"\b", source):
                continue
            summary = summarize_type_source(target, source)
            result.update({
                "status": "method_evidence_extracted",
                "assembly": assembly.name,
                "method_count_included": summary["method_count_included"],
                "methods": summary["methods"],
            })
            break
        results.append(result)

    summary = {
        "tool": "ILSpy ilspycmd",
        "raw_decompilation_uploaded": False,
        "decompiled_source_uploaded": False,
        "method_body_text_uploaded": False,
        "string_literals_redacted_before_analysis": True,
        "byte_array_initializers_redacted_before_analysis": True,
        "url_and_credential_values_redacted_before_analysis": True,
        "targets": results,
        "decompiled_type_count": sum(x["status"] == "method_evidence_extracted" for x in results),
        "method_evidence_count": sum(x["method_count_included"] for x in results),
    }
    (out / "method-evidence.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    lines = [
        "# Kudo method-level evidence (no decompiled source)",
        "",
        f'- Types with extracted method evidence: {summary["decompiled_type_count"]}/{len(TARGETS)}',
        f'- Method summaries included: {summary["method_evidence_count"]}',
        "- Decompiled source and method-body text are not included.",
        "- String literals, URLs, bearer values, credential-like assignments, and byte-array initializers are redacted before analysis.",
        "- Each method summary contains only its signature, call/member identifiers, numeric constants, and control-flow shape.",
        "",
    ]
    for item in results:
        method_names = ", ".join(x["name"] for x in item["methods"][:28])
        if len(item["methods"]) > 28:
            method_names += ", ..."
        lines.append(f'- **{item["type"]}** — {item["status"]}; assembly: {item["assembly"] or "not found"}; methods summarized: {item["method_count_included"]}; selected methods: {method_names or "none"}')
    (out / "METHOD-EVIDENCE.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({
        "decompiled_type_count": summary["decompiled_type_count"],
        "method_evidence_count": summary["method_evidence_count"],
        "targets": [
            {"type": x["type"], "status": x["status"], "assembly": x["assembly"], "method_count_included": x["method_count_included"]}
            for x in results
        ],
    }, indent=2))
    return 0 if summary["decompiled_type_count"] else 2

if __name__ == "__main__":
    raise SystemExit(main())
