# Original Fall Guys online backend reconstruction

**Status:** client-side protocol evidence is indexed; no compatible backend or live multiplayer is implemented.

## What the original client requires

The recovered client metadata identifies:
- MatchmakingService and StateMatchmaking for queue/matchmaking flow;
- FG_NetworkManager, FG_NetworkGame and UnityNetworkMessageHandler for network session/message handling;
- NetworkTimeManager and network motor snapshot types for synchronized simulation;
- ClientGameManager for server-driven round start/end/results, player spawn, qualification and elimination;
- gateway/player protocol client assemblies and generated protocol types;
- separate content/store services for CMS, remote time and purchases.

These are client-side systems. Their presence does not supply the service implementation that accepts login, allocates sessions, simulates authoritative rounds, persists inventory or returns store data. The online architecture has at least two distinct network layers: Catapult gateway/player-service requests and the Unity UNet game-session transport.

## Latest verified online-client evidence

GitHub Actions run [#51977152197](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51977152197) completed successfully and produced artifact [fall-guys-online-client-evidence](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51977152197/artifacts/17923625917).

The extractor scanned 11,157 ISIL files, selected 300 candidate types, catalogued 2,288 methods, and preserved 900 relevant native method bodies. All 12 priority client/service type files were found.

The method evidence establishes these client-side flows:
- MatchmakingService.JoinMatchmakingSolo constructs a JoinMatchmakingCommand carrying QoS results and the matchmaking-entry code, then sends it through the Catapult RemoteServiceBase request path with a RequestSenderWithErrorHandling policy.
- MatchmakingService.GetMatchmakingIdentity sends a GetMatchmakingIdentityQuery and returns a MatchmakingIdentityTokenDto result.
- MatchmakingService.CreateGameEntryToken constructs a command containing the game-server IP and port.
- StateMatchmaking has separate QoS, solo, party, cancellation, success and failure paths.
- FG_NetworkManager maintains connection state and message queues, dispatches inbound messages, broadcasts/sends game messages and schedules ping messages.
- NetworkTimeManager tracks remote timestamps and round-trip time, and smooths/extrapolates remote simulation time.
- ClientGameManager handles server messages for round start/end, spawn/unspawn, qualification progress, player progress, transform snapshots, motor-agent state and game-time synchronization.
- GamefuelContentService and StoreRemoteService remain separate content/store request paths; the latter queries stores, refreshes cached store data and sends purchase requests.

These are client method findings from Windows x64 native disassembly/ISIL. They do not establish a live endpoint, valid credentials, an available server, or complete server-side semantics.

## Public protocol research and limits

The public [FallGuys.Protocol repository](https://github.com/klukule/FallGuys.Protocol) describes protobuf structures used by client/server communication, but its README explicitly says it contains protocol structures only—not server or proxy code.

The public [CatapultServer.Proxy repository](https://github.com/klukule/CatapultServer.Proxy) describes a traffic-inspection/proxy tool and explicitly says it is not a custom server.

The public [Fall Guys Server Changer repository](https://github.com/repinek/fallguys-server-changer) describes endpoint redirection, but explicitly says it is not a ready-to-go private server. Its README lists support beginning with particular later legacy/modern builds; it does not establish compatibility with this project's exact archived client build. The archive filename FG_070820.zip and Unity version 2019.3.14f1 do not, by themselves, prove an exact game version number. That version must be verified independently before selecting any server protocol.

The protocol repository contains matching fully qualified message types visible in the recovered client evidence. Its source defines JoinMatchmakingCommand with protobuf fields CompanionIdentities (tag 1), QosResults (tag 2) and EntryCode (tag 3); CreateGameEntryTokenCommand with ServerIp (1), ServerPort (2), CompanionIdentities (3) and QosResults (4); and MatchFoundResponse with server address/IP/port and entry-token fields. This confirms a useful client/protocol contract overlap, but it does not prove the whole archived build uses this exact protocol revision. The repository is MIT-licensed; any reused code must retain its copyright and license notice.

Crucially, the protocol repository README says its protobuf structures cover most client/server communication except the Unity UNet-based game servers themselves. Therefore, a complete private backend would need both the Catapult-style gateway/service layer and a compatible Unity UNet game-session server.

These projects are useful technical references, not an available production backend and not proof of compatibility with the supplied build.

## Required server-side components

A faithful online implementation needs compatible, authorized server-side components for:
1. login/session identity and secure token validation;
2. gateway/login services and protobuf request/response contracts, version-matched to the client;
3. matchmaking queues, region selection, party/lobby lifecycle and cancellation;
4. game-session allocation plus a compatible Unity UNet game-server transport and authoritative match state;
5. synchronized player movement, snapshots, time and reconnect handling;
6. round selection, start/end/results, qualification and elimination;
7. player inventory, cosmetics, currency and progression persistence;
8. CMS/store catalog, remote server time, expiry/rotation and purchase validation.

The game client must never be trusted to award currency, mark purchases complete, choose authoritative winners or validate inventory ownership.

## Engineering rules

- Extract the exact client method signatures and native/ISIL bodies before implementing protocol behavior.
- Match server contracts to the exact archived client version; do not assume a later build's protocol is compatible.
- Keep the original movement/physics simulation deterministic and authoritative where the recovered protocol requires it.
- Do not hardcode production credentials, spoof official accounts, bypass anti-cheat, or redirect users to an unofficial endpoint without explicit authorization.
- Do not fabricate login success, player counts, matchmaking results, daily inventory, countdowns or purchases.
- If no authorized compatible legacy server is available, a separately operated private server would need to be designed, implemented, hosted and tested. It would be a new backend, not Epic/Mediatonic's original service.

## Current blockers

- The supplied archive is a Windows x64 IL2CPP client, not the server source.
- The extracted Unity project has no original editable C# gameplay source.
- Public protocol definitions do not include the game server.
- No authorized backend deployment, credentials, live inventory or match service is present in the repository.
- No Unity Editor compilation, online login, multiplayer session or Android APK has passed.

## Evidence workflow

Workflow: .github/workflows/online-client-evidence.yml

The workflow downloads the existing ISIL artifact and produces:
- ONLINE-CLIENT-EVIDENCE.md
- online-client-type-method-catalog.json
- online-client-evidence-summary.json

These outputs document client evidence only. They are not a backend, an online test, or a playable build.

## Separate Kudo Android networking evidence (2026-12-28)

The user-provided ProjectKudo.zip contains a Unity IL2CPP Android client with Fall Guys/Catapult protocol assemblies and an additional Kudo-specific networking layer. The ARM64 Il2CppDumper symbol dump exposes declarations for:

- Kudo.Net.KudoBackend: account resolution, login state, account identity, retry state, and server state.
- Kudo.Net.KudoNetSession: Connect, Matchmake, BackendLogin, MatchmakeBackend, StartRunner, round/player synchronization, round reporting, and elimination methods.
- KudoServerLobby: lobby publication, show start, and restart.
- KudoShowFlow: client first-level loading, after-round/next-round flow, victory, show-over, rewards, and scene loading.
- KudoServer.Show: round selection and planning, scene selection, scoring/qualification, timer/round-end checks, and a UseLevelFiles hook.

The managed assembly list includes Photon Fusion components, Photon3Unity3D, Unity.Networking.Transport, Catapult, and Fall Guys protocol client assemblies. The method declarations and type references indicate a Kudo-specific Fusion-based gameplay networking architecture layered alongside Fall Guys/Catapult client protocol code.

This is a separate architecture from the original official client evidence already documented in this file. It does not prove that Kudo's backend is an official Fall Guys backend, that it remains online, or that it is compatible with the official service. It also does not supply the server implementation or method bodies yet.

Godot cannot directly reuse Unity's Photon Fusion runtime as-is. The Kudo architecture can guide protocol and system research, but any Godot implementation would require a compatible server/client transport and verified message/state semantics. Do not contact Kudo endpoints, reuse key-like TextAssets, or copy account credentials. The key-like TextAsset found in the APK is redacted and not used.

### Kudo player and object replication symbols

The IL2CPP declarations also expose two important Fusion NetworkBehaviour types:

- KudoNetBean carries integer fields `_NetPosX/Y/Z`, `_NetRot`, `_NetVel`, and `_NetAnim`, plus a `_MotorSig`, emote, team, tail, grab target, carried-object state, spawn state, cosmetic look, and elimination flags. Its methods include FixedUpdateNetwork, RPC_Pose, SendMyPose, Render, ServerPuppetGrab, ServerPuppetCarry, ServerCarry, ServerDrop, ServerThrowKicked, and remote puppet creation/destruction.
- KudoNetThing carries replicated object identity/level/spawn type, integer position `_NetPosX/Y/Z`, rotation `_NetRotA/B`, velocity `_NetVelX/Y/Z`, spin `_NetSpinX/Y/Z`, velocity/spin scales, object scale, active/kinematic flags, and possession state. Its methods include FixedUpdateNetwork, Render, Write, FollowScripted, interpolation between snapshots, scene-object takeover, and replica creation/destruction.
- KudoNetPuppetDriver exposes Place, Shove, WithShove, and FixedUpdate methods for remote character presentation.

KudoNetSession also exposes interest/relevance and replication scheduling symbols such as BeanUpdateStep, NearestViewerSqr, FindViewers, SyncRoundBeans, SyncSpawnedObjects, and TuneReliableData. These names suggest Kudo used a custom state-replication layer over Fusion, including player and physics-object synchronization. Quantization scales, tick rates, authority ownership, prediction, interpolation, and packet layouts remain unverified until the selected method bodies are inspected.

The KudoBackend symbol set includes account/login operations plus server registration/heartbeat/round-reporting operations. This suggests a split between a custom account/matchmaking service and a Fusion real-time session. The APK does not contain proof that the matching backend or a dedicated server binary is included or currently running.

### Kudo server-side round logic symbols

The expanded Kudo IL2CPP type index reveals a substantial KudoServer gameplay namespace, not just a lobby/network wrapper. It includes:

- See Saw: plank discovery, point-under-plank tests, surface-height calculation, plank-ahead selection, slope/downhill metrics, and a fixed-update loop.
- Hex-A-Gone: layer/tile lookup, touch registration, tile-state updates, alive checks, and tile revival.
- Hoopsie Daisy: hoop preparation/placement, crossing detection, scoring, collision geometry, respawn, and snapshot methods.
- Perfect Match: tile setup, round selection, flashing/target display, and stop/reset methods.
- Tip Toe: board construction, path generation, neighbor traversal, nearest/under-tile lookup.
- Rock 'N' Roll: brace/push sampling, push interception, and force application.
- Generic round authority: finish zones, qualification/elimination, player grabs, deadly-position checks, and shape loading.
- Show/round scheduling: round picks, scene lookup, round selection, progression, qualification percentage, timer policy, and level-file hooks.
- Teams/tails/balls/start positions: team assignment, tail-round planning, ball mass adjustment, and spawn selection.
- Bots: 728 declared methods, including round-specific AI routines for Block Party, Door Dash, Hex, Hoops, Perfect Match, Tip Toe, Roll Out, Tail Tag, Egg Scramble, Fall Ball, Hoarders, Jump Club, and Rock 'N' Roll, plus a large generic race-navigation subsystem for obstacles, conveyors, fans, gates, hammers, gaps, and moving platforms. The large RaceThink method was flagged by Cpp2IL for separate analysis.

These symbols are valuable evidence for rebuilding original Season 1 mechanics in Godot, especially rounds whose original scene names were previously unclear. They are still Kudo-build behavior, not automatic proof of exact original Windows behavior. Each mechanic must be cross-checked against the original scene hierarchy, components, physics data, and known Season 1 rules before implementation is treated as faithful.

