# Original Fall Guys Unity UNet game-server protocol

**Status:** client-side UNet message IDs, metadata fields and serialization evidence are extracted; no dedicated server is implemented.

## Why this is a separate requirement

The Catapult protobuf protocol covers the gateway/player-service layer, but the public protocol repository explicitly excludes the Unity UNet-based game servers themselves. The original client also contains a separate game-session networking stack in TheMultiplayerGuys.FGCommon.

The recovered client inventory identifies:
- GameMessageBase: typed message base with GetMessageType, Serialize, Deserialize and reader/writer sanity checks;
- GameMessageFactory: CreateFromMessageReader and ReadMessage dispatch plus pooled message allocation;
- UnityNetworkMessageHandler: inbound queue processing, message dispatch and envelope cleanup;
- ClientNetworkMessageProcessor: connection/disconnection and message processing;
- GameMessagePing/GameMessagePong: round-trip timing;
- client messages for connect, disconnect, ready state, spawn requests, motor tasks and object transforms;
- server messages for start/end round, spawn/unspawn, player progress, qualification, round results, motor-agent state/tasks, object transforms, tag state and game-data options;
- NetObjectSpawnData and MPGNetObjectManager: network object identity, spawn payloads, prefab hashes, transform setup, ownership and lifecycle;
- MPGNetTransform and snapshot types: transform replication and interpolation;
- NetworkAwareSerialisation: per-component serialization of rigidbodies, renderers, joints, animators, animations and game-specific network-aware components;
- NetworkTimeManager and GameSession: synchronized simulation time and round/session state.

## Evidence and exact wire identifiers

The metadata dump contains the complete EnumGameMessageType values, and the constructor ISIL contains the numeric message ID passed to GameMessageBase or its shared motor-message base. The extractor joins these two independent evidence sources, including inherited motor-task message IDs. It also extracts declared payload fields from the IL2CPP metadata and preserves the native Serialize/Deserialize bodies from ISIL. The GMT_NUM_TYPES value is a sentinel, not a wire message.

The base message reader reads the leading message-type byte and checks the value against the 33-entry enum range. The base serializer writes the message type before derived payload serialization. The factory creates the concrete pooled message and invokes its Deserialize method.

The latest verified workflow [#51978051553](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51978051553) produced artifact [fall-guys-unet-game-server-evidence](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51978051553/artifacts/17923473763). It scanned 11,157 ISIL files, found all 53 requested message/network types, catalogued 642 methods and preserved 420 relevant method bodies. All 33 wire message IDs (0–32) are mapped to client classes; no priority types or wire IDs are missing.

| ID | Original enum name | Client message class |
|---:|---|---|
| 0 | GMT_CLIENT_REQUEST_GENERIC | GameMessageClientRequestGeneric |
| 1 | GMT_CLIENT_CONNECT_CLIENT | GameMessageClientConnectClient |
| 2 | GMT_CLIENT_SET_READY | GameMessageClientSetReady |
| 3 | GMT_CLIENT_REQUEST_SPAWN_PLAYER | GameMessageClientRequestSpawnPlayer |
| 4 | GMT_CLIENT_DISCONNECT_PLAYER | GameMessageClientDisconnectPlayer |
| 5 | GMT_CLIENT_OBJECT_TRANSFORM | GameMessageClientObjectTransform |
| 6 | GMT_CLIENT_MOTORTASKS | GameMessageClientMotorTasks |
| 7 | GMT_SERVER_EVENT_GENERIC | GameMessageServerEventGeneric |
| 8 | GMT_SERVER_CONNECTED_CLIENT | GameMessageServerConnectedClient |
| 9 | GMT_SERVER_GAME_DATA_OPTIONS | GameMessageServerGameDataOptions |
| 10 | GMT_SERVER_GET_READY_FOR_GAME | GameMessageServerGetReadyForGame |
| 11 | GMT_SERVER_SPAWN_OBJECT | GameMessageServerSpawnObject |
| 12 | GMT_SERVER_UNSPAWN_OBJECT | GameMessageServerUnspawnObject |
| 13 | GMT_SERVER_OBJECT_TRANSFORM | GameMessageServerObjectTransform |
| 14 | GMT_SERVER_OBJECT_TRANSFORM_COMPACT | GameMessageServerObjectTransformCompact |
| 15 | GMT_SERVER_START_GAME | GameMessageServerStartGame |
| 16 | GMT_SERVER_END_ROUND | GameMessageServerEndRound |
| 17 | GMT_SERVER_PLAYER_PROGRESS | GameMessageServerPlayerProgress |
| 18 | GMT_SERVER_ROUND_RESULTS | GameMessageServerRoundResults |
| 19 | GMT_SERVER_QUALIFICATION_PROGRESS_UPDATED | GameMessageServerQualificationProgressUpdated |
| 20 | GMT_SERVER_TAG_PLAYER | GameMessageServerTagPlayer |
| 21 | GMT_SERVER_UNTAG_PLAYER | GameMessageServerUntagPlayer |
| 22 | GMT_SERVER_ENABLE_TAG_ACCESSORY | GameMessageServerEnableTagAccessory |
| 23 | GMT_SERVER_EXECUTE_RPC | GameMessageServerExecuteRPC |
| 24 | GMT_SERVER_MINESWEEPER_UPDATE | GameMessageServerMinesweeperUpdate |
| 25 | GMT_SERVER_SCHEDULE_EXPLOSION | GameMessageServerScheduleExplosion |
| 26 | GMT_SERVER_DEBUG_INSTRUCTION | GameMessageServerDebugInstruction |
| 27 | GMT_SERVER_MOTORTASKS | GameMessageServerMotorTasks |
| 28 | GMT_SERVER_MOTORAGENT_STATE | GameMessageServerMotorAgentState |
| 29 | GMT_SERVER_BROADCAST | GameMessageServerBroadcast |
| 30 | GMT_PING | GameMessagePing |
| 31 | GMT_PONG | GameMessagePong |
| 32 | GMT_SET_DEBUG_OPTIONS | GameMessageSetDebugOptions |

GMT_NUM_TYPES = 33 is the sentinel marking the count, not a 34th message.

### Important payload metadata

- GameMessageClientConnectClient: protocol version constant 196663; maximum player-name length 32, commit-hash length 40 and entry-token length 580. Fields include client type, network ID, entry token, player name, spectator flag, round-admission ticket, local-player count and commit hash.
- GameMessageServerStartGame: countdown, game-time remaining, team count, initial player count, initial team scores and team assignments.
- GameMessageServerSpawnObject: NetObjectSpawnData plus the authority flag.
- GameMessageServerEndRound: episode progress, player progress state, optional round-admission ticket and reconnect flag.
- GameMessageServerRoundResults: final-round flag, more-results flag and the round-result list.
- GameMessagePing/GameMessagePong: sequence/timing data and dummy payload fields used by the original timing path.

These are metadata field declarations, not a substitute for the exact per-method wire order. The Cpp2IL recovered C# serializers contain decompiler issue markers in several important message types; use the native/ISIL method bodies and verify each serializer before implementing the server.

Declared metadata field order is not treated as wire order. The Serialize/Deserialize method bodies must be followed to recover the exact field order and encoding.

## Required server implementation

A compatible private game server would need to:
1. reproduce the exact Unity UNet connection and message framing expected by the client;
2. register and serialize every required GameMessage type with the correct message IDs and field order;
3. implement handshake, ready state, disconnect, ping/pong, reconnect and connection ownership;
4. allocate network IDs and spawn/unspawn objects with matching prefab hashes and spawn payloads;
5. send authoritative player motor states, transforms and time snapshots;
6. implement server-driven round start/end, qualification, player progress, results, team/tag objectives and obstacle events;
7. enforce authoritative physics/gameplay and validate client input instead of trusting client-reported outcomes.

Do not invent message IDs, payload layouts, timing constants or authority rules from class names. Recover each relevant Serialize/Deserialize implementation and compare it to the exact client version before writing a server.

## Evidence workflow

Workflow: .github/workflows/unet-game-server-evidence.yml

The workflow produces:
- UNET-GAME-SERVER-EVIDENCE.md
- unet-game-message-catalog.json
- unet-game-server-evidence-summary.json

The output is client-side evidence only. It is not a server binary, backend source, online test or APK.
