#!/usr/bin/env python3
"""Extract original Unity UNet game-message and replication evidence from IL2CPP ISIL."""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

TARGETS = [
    "GameMessageBase", "GameMessageFactory", "ClientNetworkMessageProcessor",
    "UnityNetworkMessageHandler", "NetworkAwareSerialisation",
    "GameMessageClientDisconnectPlayer", "GameMessageClientConnectClient",
    "GameMessageClientMotorTasks", "GameMessageClientObjectTransform",
    "GameMessageClientRequestSpawnPlayer", "GameMessageClientSetReady",
    "GameMessagePing", "GameMessagePong", "GameMessageServerBroadcast",
    "GameMessageServerConnectedClient", "GameMessageServerDebugInstruction",
    "GameMessageServerEndRound", "GameMessageServerGameDataOptions",
    "GameMessageServerGetReadyForGame", "GameMessageServerMinesweeperUpdate",
    "GameMessageServerMotorAgentState", "GameMessageServerMotorTasks",
    "GameMessageServerObjectTransform", "GameMessageServerObjectTransformCompact",
    "GameMessageServerPlayerProgress", "GameMessageServerQualificationProgressUpdated",
    "GameMessageServerRoundResults", "GameMessageServerScheduleExplosion",
    "GameMessageServerSpawnObject", "GameMessageServerStartGame",
    "GameMessageServerTagPlayer", "GameMessageServerUnspawnObject",
    "GameMessageServerUntagPlayer", "GameMessageServerEnableTagAccessory",
    "NetObjectSpawnData", "MPGNetObject", "MPGNetObjectManager",
    "MPGNetTransform", "MPGNetTransformSnapshot", "MPGNetMotorAgentState",
    "MPGNetMotorAgentStateReceiver", "NetworkTimeManager", "GameSession",
    "UnityNetworkingGameConnection", "INetworkMessageProcessor",
    "INetworkMessageTransmitter", "NetworkMessageStats", "FG_NetworkManager",
    "FG_NetworkID",
]
NETWORK_METHOD = re.compile(
    r"(seriali[sz]|deseriali[sz]|readmessage|createfrommessagereader|processmessage|processdueinboundmessages|processdue|"
    r"peekandhandle|handleandfree|send|receive|broadcast|ping|pong|spawn|"
    r"unspawn|register|unregister|transform|snapshot|replicat|timestamp|"
    r"connection|disconnect|ready|startgame|endround|qualification|"
    r"playerprogress|motoragent|gameover|roundresults|netid)", re.I
)


def parse_methods(text: str):
    hits = list(re.finditer(r"^Method: (.+)$", text, re.M))
    for i, match in enumerate(hits):
        end = hits[i + 1].start() if i + 1 < len(hits) else len(text)
        yield match.group(1).strip(), text[match.end():end].strip()


def method_name(signature: str) -> str:
    before = signature.split("(", 1)[0].strip()
    return before.split()[-1] if before else ""


def is_relevant_method(signature: str, type_name: str) -> bool:
    if type_name.startswith("GameMessage"):
        return True
    return bool(NETWORK_METHOD.search(signature))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--isil-root", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--max-methods", type=int, default=700)
    args = parser.parse_args()
    if not args.isil_root.is_dir():
        raise SystemExit(f"ISIL root missing: {args.isil_root}")
    args.out.mkdir(parents=True, exist_ok=True)

    files = list(args.isil_root.rglob("*.txt"))
    by_stem = {}
    for path in files:
        by_stem.setdefault(path.stem, []).append(path)

    catalog = []
    selected = []
    missing = []
    total_methods = 0
    for type_name in TARGETS:
        matches = by_stem.get(type_name, [])
        if not matches:
            missing.append(type_name)
            continue
        for path in matches:
            raw = path.read_text(encoding="utf-8", errors="replace")
            methods = list(parse_methods(raw))
            total_methods += len(methods)
            rows = []
            for signature, body in methods:
                rows.append({
                    "signature": signature,
                    "name": method_name(signature),
                    "has_disassembly": "Disassembly:" in body,
                    "has_isil": "ISIL:" in body,
                    "body_characters": len(body),
                })
                if is_relevant_method(signature, type_name) and len(selected) < args.max_methods:
                    selected.append({
                        "type": type_name,
                        "source_file": path.relative_to(args.isil_root).as_posix(),
                        "signature": signature,
                        "body": body,
                    })
            catalog.append({
                "type": type_name,
                "source_file": path.relative_to(args.isil_root).as_posix(),
                "method_count": len(methods),
                "methods": rows,
            })

    (args.out / "unet-game-message-catalog.json").write_text(
        json.dumps(catalog, indent=2), encoding="utf-8"
    )
    report = [
        "# Original Fall Guys Unity UNet game-server evidence", "",
        "**Evidence extraction only. This is not a dedicated server, server executable, or multiplayer build.**", "",
        f"- ISIL text files scanned: {len(files)}",
        f"- Priority game/network types found: {len(catalog)} of {len(TARGETS)}",
        f"- Methods catalogued: {total_methods}",
        f"- Relevant method bodies preserved: {len(selected)}",
        f"- Missing priority types: {len(missing)}", "",
        "## Protocol boundary", "",
        "The Catapult protobuf gateway/player-service layer is separate from the Unity UNet game-session transport. GameMessageBase, GameMessageFactory and UnityNetworkMessageHandler are the client-side message framing/dispatch path. Individual GameMessage classes provide typed payloads and Serialize/Deserialize methods. Network object, transform and motor-state classes provide spawn and simulation replication.",
        "A compatible game server must implement the exact message framing, message IDs, payload serialization, connection lifecycle, authority rules, snapshots and round-state messages for the archived client version. A Catapult protobuf service alone cannot host an actual round.", "",
        "## Priority type inventory", "",
    ]
    for row in catalog:
        report.append(f"- {row['type']}: {row['method_count']} methods ({row['source_file']})")
    if missing:
        report += ["", "## Missing priority type files", ""] + ["- " + x for x in missing]
    report += ["", "## Native method dossiers", ""]
    for item in selected:
        report += [
            f"### {item['type']}.{item['signature']}",
            f"Source: {item['source_file']}", "",
            item["body"], "",
        ]
    report += [
        "## Hard limitations", "",
        "- Native disassembly/ISIL comes from the supplied Windows x64 client; it is not original C# source.",
        "- The archive contains no dedicated game-server executable or server-side source.",
        "- Message signatures alone do not establish all payload fields, message IDs, authority rules or server behavior.",
        "- No Unity UNet server, live connection, multiplayer match, Unity Editor build or APK is produced or tested.",
    ]
    (args.out / "UNET-GAME-SERVER-EVIDENCE.md").write_text(
        "\n".join(report), encoding="utf-8"
    )
    summary = {
        "status": "UNET_GAME_SERVER_EVIDENCE_EXTRACTED_NOT_SERVER_IMPLEMENTED",
        "isil_text_files_scanned": len(files),
        "priority_types_requested": len(TARGETS),
        "priority_types_found": len(catalog),
        "methods_catalogued": total_methods,
        "relevant_method_bodies": len(selected),
        "missing_priority_types": missing,
        "limitations": [
            "Windows x64 client native disassembly/ISIL only",
            "No dedicated server executable or server-side source in the archive",
            "No complete payload, authority, message-ID or round-server implementation is inferred",
            "No Unity UNet server build or online multiplayer test is performed",
        ],
    }
    (args.out / "unet-game-server-evidence-summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
