#!/usr/bin/env python3
"""Extract Unity UNet game-message IDs, fields and replication evidence from IL2CPP artifacts."""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

TARGETS = [
    "GameMessageBase", "GameMessageFactory", "ClientNetworkMessageProcessor",
    "UnityNetworkMessageHandler", "NetworkAwareSerialisation",
    "GameMessageClientRequestGeneric", "GameMessageClientDisconnectPlayer",
    "GameMessageClientConnectClient", "GameMessageClientMotorTasks",
    "GameMessageClientObjectTransform", "GameMessageClientRequestSpawnPlayer",
    "GameMessageClientSetReady", "GameMessagePing", "GameMessagePong",
    "GameMessageServerEventGeneric", "GameMessageServerBroadcast",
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
    "GameMessageServerExecuteRPC", "GameMessageSetDebugOptions",
    "NetObjectSpawnData", "MPGNetObject", "MPGNetObjectManager",
    "MPGNetTransform", "MPGNetTransformSnapshot", "MPGNetMotorAgentState",
    "MPGNetMotorAgentStateReceiver", "NetworkTimeManager", "GameSession",
    "UnityNetworkingGameConnection", "INetworkMessageProcessor",
    "INetworkMessageTransmitter", "NetworkMessageStats", "FG_NetworkManager",
    "FG_NetworkID",
]
NETWORK_METHOD = re.compile(
    r"(seriali[sz]|deseriali[sz]|readmessage|createfrommessagereader|"
    r"processmessage|processdueinboundmessages|processdue|peekandhandle|"
    r"handleandfree|send|receive|broadcast|ping|pong|spawn|unspawn|register|"
    r"unregister|transform|snapshot|replicat|timestamp|connection|disconnect|"
    r"ready|startgame|endround|qualification|playerprogress|motoragent|"
    r"gameover|roundresults|netid)", re.I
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


def parse_message_enum(metadata_text: str):
    match = re.search(
        r"public enum EnumGameMessageType\s*(?://[^\n]*)?\s*\{(.*?)\n\}",
        metadata_text, re.S
    )
    if not match:
        raise ValueError("EnumGameMessageType was not found in metadata dump")
    rows = []
    for name, value in re.findall(
        r"public const EnumGameMessageType\s+(\w+)\s*=\s*(\d+)\s*;",
        match.group(1)
    ):
        rows.append({"id": int(value), "enum_name": name})
    return sorted(rows, key=lambda row: row["id"])


def parse_class_fields(metadata_text: str, type_name: str):
    pattern = re.compile(
        r"public\s+class\s+" + re.escape(type_name) +
        r"\s*:[^{]+\{\s*// Fields(.*?)(?=\n\s*// Properties|\n\s*// Methods)",
        re.S
    )
    match = pattern.search(metadata_text)
    if not match:
        return []
    fields = []
    for line in match.group(1).splitlines():
        raw = line.strip()
        field = re.match(
            r"(?:public|private|protected|internal)\s+(.+?)\s+([A-Za-z_]\w*)\s*"
            r"(?:=.*)?;\s*(?://\s*(0x[0-9A-Fa-f]+))?$", raw
        )
        if field:
            fields.append({
                "declaration": raw,
                "type": field.group(1),
                "name": field.group(2),
                "offset": field.group(3),
            })
    return fields


def extract_message_ids(methods):
    values = set()
    for signature, body in methods:
        if method_name(signature) != ".ctor":
            continue
        patterns = [
            r"Move this\._gmt\s+\(FG\.Common\.EnumGameMessageType\),\s*(\d+)",
            r"CallVoid [^\n]*\.\.ctor,\s*this @ rcx\s+\([^)]*\),\s*(\d+)",
        ]
        for pattern in patterns:
            for value in re.findall(pattern, body):
                values.add(int(value))
    return sorted(values)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--isil-root", type=Path, required=True)
    parser.add_argument("--metadata-dump", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--max-methods", type=int, default=800)
    args = parser.parse_args()
    if not args.isil_root.is_dir():
        raise SystemExit(f"ISIL root missing: {args.isil_root}")
    if not args.metadata_dump.is_file():
        raise SystemExit(f"IL2CPP metadata dump missing: {args.metadata_dump}")
    args.out.mkdir(parents=True, exist_ok=True)
    metadata_text = args.metadata_dump.read_text(encoding="utf-8", errors="replace")
    enum_rows = parse_message_enum(metadata_text)

    files = list(args.isil_root.rglob("*.txt"))
    by_stem = {}
    for path in files:
        by_stem.setdefault(path.stem, []).append(path)

    catalog = []
    selected = []
    missing = []
    total_methods = 0
    class_to_ids = {}
    for type_name in TARGETS:
        matches = by_stem.get(type_name, [])
        if not matches:
            missing.append(type_name)
            continue
        for path in matches:
            raw = path.read_text(encoding="utf-8", errors="replace")
            methods = list(parse_methods(raw))
            total_methods += len(methods)
            message_ids = extract_message_ids(methods) if type_name.startswith("GameMessage") else []
            if message_ids:
                class_to_ids[type_name] = message_ids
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
                "message_ids_from_constructor": message_ids,
                "metadata_fields": parse_class_fields(metadata_text, type_name),
                "method_count": len(methods),
                "methods": rows,
            })

    id_to_class = {}
    for type_name, ids in class_to_ids.items():
        for message_id in ids:
            id_to_class.setdefault(message_id, []).append(type_name)
    message_rows = [row for row in enum_rows if row["enum_name"] != "GMT_NUM_TYPES"]
    for row in enum_rows:
        row["class_types_from_constructor"] = (
            [] if row["enum_name"] == "GMT_NUM_TYPES" else id_to_class.get(row["id"], [])
        )

    (args.out / "unet-game-message-catalog.json").write_text(
        json.dumps({"message_enum": enum_rows, "types": catalog}, indent=2),
        encoding="utf-8"
    )
    report = [
        "# Original Fall Guys Unity UNet game-server evidence", "",
        "**Evidence extraction only. This is not a dedicated server, server executable, or multiplayer build.**", "",
        f"- ISIL text files scanned: {len(files)}",
        f"- Priority game/network types found: {len(catalog)} of {len(TARGETS)}",
        f"- Methods catalogued: {total_methods}",
        f"- Relevant method bodies preserved: {len(selected)}",
        f"- Enum constants recovered: {len(enum_rows)}",
        f"- Actual wire message IDs: {len(message_rows)} (sentinel GMT_NUM_TYPES is excluded)",
        f"- Message classes with constructor ID assignments: {len(class_to_ids)}",
        f"- Missing priority types: {len(missing)}", "",
        "## Recovered wire message ID enum", "",
        "The IL2CPP metadata dump defines the complete EnumGameMessageType range. Constructor assignments below are separately recovered from ISIL; a missing class mapping must not be guessed.", "",
    ]
    for row in enum_rows:
        classes = ", ".join(row["class_types_from_constructor"]) or "not mapped from constructor evidence"
        report.append(f"- {row['id']}: {row['enum_name']} — {classes}")
    report += [
        "", "## Protocol boundary", "",
        "The Catapult protobuf gateway/player-service layer is separate from the Unity UNet game-session transport. GameMessageBase, GameMessageFactory and UnityNetworkMessageHandler are the client-side message framing/dispatch path. Individual GameMessage classes provide typed payloads and Serialize/Deserialize methods. Network object, transform and motor-state classes provide spawn and simulation replication.",
        "The GameMessageBase.GetMessageType method reads a byte and checks that its value is below 33. GameMessageBase.Serialize writes the message type before the derived message payload. The factory allocates a concrete pooled message and invokes its Deserialize method.",
        "Metadata field declarations are included in the JSON catalog, but field declaration order is not assumed to equal wire serialization order. The per-message Serialize/Deserialize method bodies are the evidence for actual wire order.",
        "A compatible game server must implement the exact message framing, message IDs, payload serialization, connection lifecycle, authority rules, snapshots and round-state messages for the archived client version. A Catapult protobuf service alone cannot host an actual round.", "",
        "## Priority type inventory", "",
    ]
    for row in catalog:
        ids = ", ".join(str(x) for x in row["message_ids_from_constructor"]) or "not a GameMessage ID"
        report.append(f"- {row['type']}: {row['method_count']} methods; ID {ids}; {row['source_file']}")
        for field in row["metadata_fields"]:
            report.append(f"  - field: {field['declaration']}")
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
        "- Native disassembly/ISIL and field metadata come from the supplied Windows x64 client; they are not original C# source.",
        "- The archive contains no dedicated game-server executable or server-side source.",
        "- Message signatures and field declarations do not by themselves establish every serialization detail, authority rule or server behavior.",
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
        "message_enum_values": len(enum_rows),
        "message_classes_with_constructor_ids": len(class_to_ids),
        "wire_message_ids": len(message_rows),
        "unmapped_message_ids": [row["id"] for row in message_rows if not row["class_types_from_constructor"]],
        "missing_priority_types": missing,
        "limitations": [
            "Windows x64 client native disassembly/ISIL and metadata only",
            "No dedicated server executable or server-side source in the archive",
            "No complete authority or round-server implementation is inferred",
            "No Unity UNet server build or online multiplayer test is performed",
        ],
    }
    (args.out / "unet-game-server-evidence-summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
