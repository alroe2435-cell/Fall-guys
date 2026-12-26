# Original Fall Guys online backend reconstruction

**Status:** client-side protocol evidence is being indexed; no compatible backend or live multiplayer is implemented.

## What the original client requires

The recovered client metadata identifies:
- MatchmakingService and StateMatchmaking for queue/matchmaking flow;
- FG_NetworkManager, FG_NetworkGame and UnityNetworkMessageHandler for network session/message handling;
- NetworkTimeManager and network motor snapshot types for synchronized simulation;
- ClientGameManager for server-driven round start/end/results, player spawn, qualification and elimination;
- gateway/player protocol client assemblies and generated protocol types;
- separate content/store services for CMS, remote time and purchases.

These are client-side systems. Their presence does not supply the service implementation that accepts login, allocates sessions, simulates authoritative rounds, persists inventory or returns store data.

## Public protocol research and limits

The public [FallGuys.Protocol repository](https://github.com/klukule/FallGuys.Protocol) describes protobuf structures used by client/server communication, but its README explicitly says it contains protocol structures only—not server or proxy code.

The public [CatapultServer.Proxy repository](https://github.com/klukule/CatapultServer.Proxy) describes a traffic-inspection/proxy tool and explicitly says it is not a custom server.

The public [Fall Guys Server Changer repository](https://github.com/repinek/fallguys-server-changer) describes endpoint redirection, but explicitly says it is not a ready-to-go private server. Its README lists support beginning with particular later legacy/modern builds; it does not establish compatibility with this project's exact August 2020 v1.00 client.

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
