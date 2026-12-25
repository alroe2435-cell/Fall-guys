# Game-client IL2CPP metadata index

The verified IL2CPP dump contains assembly-level metadata for the original Windows build. This analyzer separates the game-client assemblies from Unity/.NET framework assemblies and builds focused type/method maps.

Priority assemblies include:
- MT.FGClient.dll
- Assembly-CSharp.dll
- Assembly-CSharp-firstpass.dll
- FallGuys.Player.Protocol.Client.dll
- FallGuys.Gateway.Protocol.Client.dll
- FallGuys.GeneratedProtocol.dll

Outputs:
- assembly-type-inventory.csv
- assembly-method-rva-index.csv
- game-client-type-index.csv
- game-client-method-rva-index.csv
- game-client-index-summary.json
- GAME-CLIENT-IL2CPP-INDEX.md

The type/method inventory is metadata evidence. Native RVAs point into GameAssembly.dll and can guide a later disassembly or Cpp2IL analysis; they are not original C# bodies.


## Core gameplay systems identified in MT.FGClient.dll

The assembly-aware index locates these original client systems and their method/RVA declarations:

| Type | Methods | Native RVA entries | Relevance |
|---|---:|---:|---|
| ClientGameManager | 130 | 127 | Main client match/game manager; round progression, player spawn/unspawn, networked messages, team scores, gameplay cameras, controller input, grabbing, physics pause/step and qualification/results flow. |
| ClientGameOverlayViewModel | 141 | 141 | In-game HUD state: objectives, countdown, remaining time, team scores, spectator state, menus and alerts. |
| ClientQualificationOverlayViewModel | 14 | 14 | Qualification overlay, show-names toggle and quit prompt. |
| StateMainMenu | 14 | 14 | Main-menu game state. |
| StateMatchmaking | 26 | 26 | Matchmaking game state. |
| MainMenuManager | 28 | 28 | Main menu controller. |
| Prefab_UI_Lobby | 25 | 25 | Lobby UI, connection status, cancellation and character rotation. |
| Prefab_UI_Round_Reveal_Carousel | 5 | 5 | Round reveal/level tile carousel. |
| MatchmakingService | 9 | 9 | Client matchmaking service contract/implementation. |
| GamefuelContentService | 14 | 14 | Client content download/service path. |

The ClientGameManager method index includes declarations such as HandleServerStartGame, HandleServerEndRound, HandleServerRoundResults, HandlePlayerBeingSpawned, ProcessSpawnQueue, SetupGameplayCameras, SwitchPlayerControllerInputsOn/Off, SetPlayerControllerGrabbingState, SetPhysicsPaused and StepPhysics. These names and RVAs identify where the original behavior is located in the native binary; they are not themselves method bodies.

This is the most important code-discovery milestone so far: the original client architecture is not just an asset collection. It has a large, identifiable game-client assembly with concrete gameplay and UI systems. The next task is to recover and validate method behavior, then correlate those types to the serialized scene/prefab script references.
