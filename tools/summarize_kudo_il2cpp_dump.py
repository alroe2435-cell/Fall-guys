#!/usr/bin/env python3
"""Create a sanitized symbol-only dossier from an Il2CppDumper dump.cs."""
from __future__ import annotations
import argparse
import json
import pathlib
import re

TARGETS = {
    "Show", "KudoBackend", "KudoNetSession", "KudoServerLobby", "KudoShowFlow",
    "KudoRewards", "KudoGraphics", "KudoPlayerBoot", "KudoUI", "KudoTouch",
    "KudoNetBean", "KudoNetThing", "KudoNetPuppetDriver", "KudoLevel",
    "KudoRound", "KudoProgress", "Bots", "BotNames",
}
CLASS_RE = re.compile(r"^\s*(?P<decl>.+?\bclass\s+(?P<name>[A-Za-z_][A-Za-z0-9_.<>]*).+// TypeDefIndex:\s*(?P<index>\d+))\s*$")
RVA_RE = re.compile(r"RVA:\s*(0x[0-9A-Fa-f]+)\s+Offset:\s*(0x[0-9A-Fa-f]+)")
METHOD_RE = re.compile(r"^\s*(?P<signature>(?:public|private|protected|internal)\s+.+\([^)]*\)\s*(?:\{\s*\}|;))\s*$")
FIELD_RE = re.compile(r"^\s*(?:public|private|protected|internal)\s+(?:(?:static|readonly|const|volatile|new)\s+)*(?P<type>[^;=]+?)\s+(?P<name>[A-Za-z_<][A-Za-z0-9_<>,.\[\]]*)(?:\s*=.*)?;\s*(?://.*)?$")

def sanitize_signature(value: str) -> str:
    value = re.sub(r'"(?:\\\\.|[^"\\\\])*"', '"[REDACTED]"', value)
    value = re.sub(r"'(?:\\\\.|[^'\\\\])*'", "'[REDACTED]'", value)
    return value

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--dump", required=True)
    p.add_argument("--output", required=True)
    args = p.parse_args()
    lines = pathlib.Path(args.dump).read_text(encoding="utf-8", errors="replace").splitlines()
    classes = []
    namespace = ""
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("// Namespace:"):
            namespace = line.split(":", 1)[1].strip()
        match = CLASS_RE.match(line)
        if not match:
            i += 1
            continue
        name = match.group("name").split(".")[-1]
        if name not in TARGETS and not namespace.startswith("Kudo"):
            i += 1
            continue
        record = {
            "namespace": namespace,
            "name": name,
            "type_def_index": int(match.group("index")),
            "declaration": re.sub(r"\s*// TypeDefIndex:.*$", "", match.group("decl")).strip(),
            "fields": [],
            "methods": [],
        }
        j = i + 1
        pending_rva = None
        while j < len(lines):
            current = lines[j]
            if current == "}":
                break
            if current.startswith("// Namespace:") or CLASS_RE.match(current):
                break
            rva_match = RVA_RE.search(current)
            if rva_match:
                pending_rva = {"rva": rva_match.group(1), "offset": rva_match.group(2)}
                j += 1
                continue
            method = METHOD_RE.match(current)
            if method:
                record["methods"].append({
                    "signature": sanitize_signature(method.group("signature").strip()),
                    **(pending_rva or {}),
                })
                pending_rva = None
            else:
                field = FIELD_RE.match(current)
                if field:
                    record["fields"].append({"type": field.group("type").strip(), "name": field.group("name")})
            j += 1
        classes.append(record)
        i = j + 1
    classes.sort(key=lambda x: (x["namespace"], x["name"], x["type_def_index"]))
    out = pathlib.Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    payload = {
        "source": "Il2CppDumper dump.cs; symbol metadata only",
        "raw_string_literals_included": False,
        "method_bodies_included": False,
        "class_count": len(classes),
        "classes": classes,
    }
    (out / "kudo-il2cpp-symbols.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    md = [
        "# Kudo IL2CPP symbol dossier",
        "",
        f'- Target classes found: {len(classes)}',
        "- Contains class/field/method identifiers and native offsets only.",
        "- Does not contain method bodies, string literal values, URLs, tokens, or credentials.",
    ]
    for cls in classes:
        md += ["", f'## {cls["namespace"]}.{cls["name"]} (TypeDefIndex {cls["type_def_index"]})',
               f'- Fields: {len(cls["fields"])}',
               f'- Methods: {len(cls["methods"])}']
        md += [f'  - {m["signature"]}' + (f' — RVA {m["rva"]}, offset {m["offset"]}' if "rva" in m else "") for m in cls["methods"]]
    (out / "kudo-il2cpp-symbols.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(json.dumps({"class_count": len(classes), "classes": [{"namespace": x["namespace"], "name": x["name"], "fields": len(x["fields"]), "methods": len(x["methods"])} for x in classes]}, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
