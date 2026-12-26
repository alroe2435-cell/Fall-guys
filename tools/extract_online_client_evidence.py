#!/usr/bin/env python3
"""Extract networking, matchmaking, session and service evidence from Fall Guys IL2CPP ISIL."""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

TYPE_HINT = re.compile(
    r"(network|matchmaking|gateway|login|auth|party|session|store|time|content|"
    r"protocol|lobby|remote.?service|client.?game.?manager|game.?manager)", re.I
)
METHOD_HINT = re.compile(
    r"(connect|disconnect|login|auth|matchmak|queue|search|cancel|join|leave|"
    r"create|session|server|gateway|lobby|party|reconnect|handshake|heartbeat|"
    r"ping|time|snapshot|serializ|deserializ|send|receive|message|round|"
    r"start.?game|end.?round|result|content|store|purchase|refresh|query|"
    r"spawn|qualif|eliminat)", re.I
)
PRIORITY_TYPES = [
    "MatchmakingService", "StateMatchmaking", "FG_NetworkManager",
    "FG_NetworkGame", "UnityNetworkMessageHandler", "NetworkTimeManager",
    "ClientGameManager", "GameSession", "GamefuelContentService",
    "StoreRemoteService", "StoreService", "PlayerCosmeticsService",
]
MAX_TYPES = 300
MAX_METHODS = 900


def parse_methods(text: str):
    hits = list(re.finditer(r"^Method: (.+)$", text, re.M))
    for i, match in enumerate(hits):
        end = hits[i + 1].start() if i + 1 < len(hits) else len(text)
        yield match.group(1).strip(), text[match.end():end].strip()


def method_name(signature: str) -> str:
    before = signature.split("(", 1)[0].strip()
    return before.split()[-1] if before else ""


def relevant_type(name: str) -> bool:
    return bool(TYPE_HINT.search(name))


def relevant_method(signature: str) -> bool:
    return bool(METHOD_HINT.search(signature))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--isil-root", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--max-types", type=int, default=MAX_TYPES)
    parser.add_argument("--max-methods", type=int, default=MAX_METHODS)
    args = parser.parse_args()
    if not args.isil_root.is_dir():
        raise SystemExit(f"ISIL root missing: {args.isil_root}")
    args.out.mkdir(parents=True, exist_ok=True)

    files = sorted(args.isil_root.rglob("*.txt"))
    by_stem = {}
    for path in files:
        by_stem.setdefault(path.stem, []).append(path)
    priority = [name for name in PRIORITY_TYPES if name in by_stem]
    candidates = [p for p in files if relevant_type(p.stem) and p.stem not in priority]
    selected_files = []
    for name in priority:
        selected_files.extend(by_stem[name])
    selected_files.extend(candidates)
    selected_files = selected_files[: max(0, args.max_types)]

    type_catalog = []
    selected_methods = []
    total_methods = 0
    for path in selected_files:
        raw = path.read_text(encoding="utf-8", errors="replace")
        methods = list(parse_methods(raw))
        total_methods += len(methods)
        method_rows = []
        for signature, body in methods:
            name = method_name(signature)
            method_rows.append({
                "signature": signature, "name": name,
                "has_disassembly": "Disassembly:" in body,
                "has_isil": "ISIL:" in body, "body_characters": len(body),
            })
            if relevant_method(signature) and len(selected_methods) < args.max_methods:
                selected_methods.append({
                    "type": path.stem,
                    "source_file": path.relative_to(args.isil_root).as_posix(),
                    "signature": signature, "body": body,
                })
        type_catalog.append({
            "type": path.stem,
            "source_file": path.relative_to(args.isil_root).as_posix(),
            "method_count": len(methods),
            "relevant_method_count": sum(relevant_method(x[0]) for x in methods),
            "methods": method_rows,
        })

    known_missing = [name for name in PRIORITY_TYPES if name not in by_stem]
    (args.out / "online-client-type-method-catalog.json").write_text(
        json.dumps(type_catalog, indent=2), encoding="utf-8"
    )
    report = [
        "# Original Fall Guys online-client evidence dossier", "",
        "**Evidence extraction only. This is not a server implementation, authenticated service, or playable online build.**", "",
        f"- ISIL text files scanned: {len(files)}",
        f"- Candidate client/service types selected: {len(type_catalog)}",
        f"- Methods catalogued: {total_methods}",
        f"- Relevant native method bodies preserved: {len(selected_methods)}",
        f"- Missing priority type files: {len(known_missing)}", "",
        "## Interpretation guardrails", "",
        "- Native disassembly and ISIL are evidence from the supplied Windows x64 client, not original C# source.",
        "- A client method name does not prove that a remote endpoint is still available or that a compatible server exists.",
        "- Do not invent endpoints, authentication tokens, account data, match results, shop inventory or purchase success.",
        "- Online play requires compatible, authorized login/gateway/matchmaking services and a game-session server; the client archive does not include those server implementations.", "",
        "## Priority type inventory", "",
    ]
    for row in type_catalog:
        report.append(
            f"- **{row['type']}** — {row['method_count']} methods; "
            f"{row['relevant_method_count']} network/service-relevant signatures "
            f"({row['source_file']})."
        )
    if known_missing:
        report += ["", "## Priority types without a matching ISIL file", ""]
        report += ["- " + name for name in known_missing]
    report += ["", "## Relevant native method dossiers", ""]
    for item in selected_methods:
        report += [
            f"### {item['type']}.{item['signature']}",
            f"Source: {item['source_file']}", "",
            item["body"], "",
        ]
    (args.out / "ONLINE-CLIENT-EVIDENCE.md").write_text(
        "\n".join(report), encoding="utf-8"
    )
    summary = {
        "status": "ONLINE_CLIENT_EVIDENCE_EXTRACTED_NOT_BACKEND_IMPLEMENTED",
        "isil_text_files_scanned": len(files),
        "candidate_types_selected": len(type_catalog),
        "methods_catalogued": total_methods,
        "relevant_method_bodies": len(selected_methods),
        "missing_priority_types": known_missing,
        "limitations": [
            "Windows x64 client disassembly/ISIL only; not original C# source",
            "No login, gateway, matchmaking or dedicated game-server implementation is included",
            "No service credentials or account tokens are present or requested",
            "No live endpoint availability, authentication, matchmaking, multiplayer session or APK is tested",
        ],
    }
    (args.out / "online-client-evidence-summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
