# Original Fall Guys Unity UNet game-server protocol

**Status:** client-side UNet message and replication evidence is being extracted; no dedicated server is implemented.

## Why this is a separate requirement

The Catapult protobuf protocol covers the gateway/player-service layer, but the public protocol repository explicitly excludes the Unity UNet-based game servers themselves. The original client also contains a separate game-session networking stack in TheMultiplayerGuys.FGCommon.

The recovered ISIL inventory identifies:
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
