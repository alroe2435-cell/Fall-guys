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

These are client-side systems. Their presence does not supply the service implementation that accepts login, allocates sessions, simulates authoritative rounds, persists inventory or returns store data.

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

These projects are useful technical references, not an available production backend and not proof of compatibility with the supplied build.

## Required server-side components

A faithful online implementation needs compatible, authorized server-side components for:
1. login/session identity and secure token validation;
2. gateway and protobuf request/response contracts;
3. matchmaking queues, region selection, party/lobby lifecycle and cancellation;
4. game-session allocation and authoritative match state;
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
