# Shared multi-platform roadmap — original Fall Guys Season 1 Legacy

## Fixed project target

Reproduce the original 2020 Fall Guys: Ultimate Knockout Season 1 with one shared gameplay/source baseline for **Android, iOS, Web/browser, and PC**. Develop the four platform targets together wherever technically feasible. Platform-specific adapters and packaging are allowed; divergent gameplay implementations are not.

One-to-one fidelity is the acceptance criterion: menus/settings, avatar presentation, movement, physics, animations, camera, course geometry, obstacles, round rules, audio, results, and online behavior must match the verified original reference. A clone or simplified substitute does not satisfy the project.

## Visual fidelity and lighting fallback policy

Preserve the original lighting, baked lightmaps, light probes, materials, shaders, shadows, color grading and visual presentation wherever the target platform supports them. If exact lighting causes a demonstrated compatibility or performance problem on a specific target, a limited lighting/shadow fallback is allowed (for example, lower shadow quality or a simpler real-time shadow path). This is the only fidelity category with an approved fallback. Do not use a lighting workaround to justify changes to gameplay, physics, course geometry/layout, obstacle behavior, UI, character models, movement, animation, audio, round rules or timing. Record every platform-specific lighting deviation and validate that the scene still matches the original art direction.

## Source gate — current hard blocker

The supplied `FG_070820.zip` is a Windows Unity IL2CPP player archive, not an editable Unity project. The archive contains Windows player components and Unity serialized resources, but no:
- editable `Assets/`, `ProjectSettings/`, or `Packages/` project tree;
- original C# source;
- Android, iOS, or Web player/native payloads;
- server/backend implementation or authorized integration materials.

The Windows `GameAssembly.dll`, `UnityPlayer.dll`, and IL2CPP metadata cannot be renamed or repackaged into native Android/iOS/Web binaries. The archive is useful as original-build evidence and a resource inventory, but it cannot alone produce the requested one-to-one multiplatform build.

## Shared implementation architecture required

Once an authorized editable project or equivalent development package is available, the project must establish:

1. **Shared gameplay core:** player controller, physics parameters, animation state, camera behavior, collision rules, round state machine, qualification/elimination, scoring, and match progression.
2. **Shared content identity:** one versioned manifest for models, textures, materials, audio, UI, scenes/courses, and localization. Platform compression/import variants must retain stable source IDs and content revision.
3. **Platform adapters:** Android touch/controller and lifecycle; iOS touch/controller and lifecycle; browser input, loading, graphics and memory constraints; PC keyboard/controller and display settings.
4. **Online layer:** a separately validated client/server contract, authoritative match state, matchmaking, parties, reconnect and cross-platform identity. Do not invent endpoints or claim original-server compatibility without verified authorized materials.
5. **Build matrix:** Android ARM64 and ARMv7, iOS device build, Web browser build, and PC build all generated from the same source revision. Each artifact records source commit, content-manifest hash, engine version, build configuration and artifact hash.
6. **Parity tests:** shared deterministic tests for movement/physics, round-state transitions, scoring, and gameplay rules; platform smoke tests for boot, input, scene loading, lifecycle and performance.

## Cross-platform acceptance gate

A release is not accepted merely because it compiles. The same source/content revision must pass:

- install/launch and menu/settings navigation on Android, iOS and PC; browser launch and reload on supported Web targets;
- input parity for touch, keyboard and controller where supported;
- original movement, jump/dive/grab behavior only where verified, camera, collisions, animations and timing;
- every confirmed original Season 1 course, distinct obstacle behavior, qualification/elimination, finals and results;
- pause/background/resume, device rotation where supported, browser tab suspension, process recreation and repeated scene transitions;
- network interruption/reconnect and cross-platform match tests when the authorized online service is available;
- memory, frame pacing, thermal/performance and crash testing per platform;
- build provenance: source revision, engine version, dependency lock, content manifest, logs and artifact SHA-256.

No platform may be called complete while it is running a different gameplay/content revision from the others.

## Verified archive evidence (2026-12-25)

The release archive is `FG_070820.zip`, tag `Fun`, SHA-256:
`8b7a12344d002f921152d06f2d4a9f67a61630139695464ef515d5896586f874`

The read-only catalog recorded 262 files:
- 128 Unity asset/resource records;
- 50 audio-bank files;
- 10 binary files, including Windows executable and Windows x86_64 plug-ins;
- 10 configuration files and one image/texture candidate.

Numbered paths resembling `level0`–`level45` are not proof of 46 playable rounds and have not been mapped to the original 25-round roster.

The [resource catalog run](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51779359319) and [Android source preflight run](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51783160435) completed their analysis jobs successfully. Their findings do **not** mean a game build succeeded:
- ZIP integrity passed; 262 files inspected.
- editable Unity project markers absent;
- C# source files: 0;
- Android native libraries: 0;
- ARM64 and ARMv7 payloads absent;
- Windows IL2CPP player detected.

## Project Kudo comparison

Project Kudo publicly announced OG Fall Guys targets for PC, iOS, Android and browser, with a shared server goal. That proves the project is pursuing multi-platform availability; it does not reveal, from the public technical evidence found so far, whether it uses an original compatible client, a newly authored Unity client, or another architecture. Its implementation must not be guessed or represented as a direct conversion of this archive.

See [Project Kudo evidence and comparison](PROJECT_KUDO_COMPARISON.md).

## Verified extraction milestone (2026-12-25)

AssetRipper 2.0.0 successfully reconstructed a Unity 2019.3.14f1 asset project from the exact release archive. The exported project passed structural checks and contains 14,705 Assets files, 46 scenes, 652 prefabs, 3,376 mesh asset records, 1,464 texture exports/Texture2D objects, 50 audio banks, 231 animation/controller files, 685 materials, 116 shaders, and 52 assembly DLLs. The 1.71 GB reconstructed project is available as the Actions artifact linked in [the extraction report](EXTRACTED_UNITY_PROJECT.md).

The extraction recovered **zero editable C# source files**. IL2CPP gameplay logic was not decompiled; exported assemblies are not original editable source. AssetRipper also logged MonoBehaviour layout mismatches for CinemachineShot and an invalid PS4PluginManager script ID, so some component data is incomplete.

## Current status

**No playable build exists in this repository yet.** Asset reconstruction has succeeded, but the project still lacks editable gameplay source and the backend/server implementation. No Android, iOS, Web, or PC runtime build has been tested. The scene/prefab integrity audit is now complete: all 46 scene YAML files pass structural checks, all 7,327 asset GUIDs resolve after excluding Unity built-ins, and all 37,487 script-reference occurrences resolve. The deep audit now also inventories all 652 prefabs, identifies UI-related prefab candidates, and extracts Unity project/render/lighting settings into machine-readable evidence. The Season 1 map distinguishes scene-name matches from asset-only and CMS/localization-only leads; none of these filename-level hits proves playable round logic. The next engineering gate is to correlate CMS round IDs, scene/prefab dependency graphs and objective configuration, then determine what gameplay behavior can be reconstructed lawfully and validated at runtime. See [the scene integrity report](EXTRACTED_UNITY_PROJECT.md) and [the Season 1 mapping](SEASON_1_ASSET_MAPPING.md). Preserve the exact original archive and hashes; do not substitute a clone or mark a platform ready based on successful extraction alone.


## Expanded reconstruction pipelines (added 2026-12-25)

Two additional cloud workflows have been added on main:

- [Whole-project prefab/dependency graph](.github/workflows/whole-project-asset-graph.yml): scans all serialized project assets, builds GUID dependency edges, maps MonoBehaviour script GUIDs, reconstructs prefab GameObject/Transform parent links and component inventories, and creates a dedicated UI-prefab index. The first run is pending validation.
- [IL2CPP metadata reconstruction](.github/workflows/extract-il2cpp-metadata.yml): reopens the SHA-256-verified original Windows archive and runs pinned Il2CppDumper v6.7.46 against GameAssembly.dll and global-metadata.dat. It aims to produce dump.cs, DummyDll metadata shells, native offsets, string literals and a gameplay-type index. Its first run is pending validation.

These pipelines are intended to provide the broadest safe static reconstruction available from the supplied archive. They do not restore the original editable C# source or prove recovered method behavior. Any output must be checked against the actual artifact and logs before it is treated as a successful recovery.


## Verified IL2CPP metadata milestone (2026-12-25)

The new IL2CPP metadata workflow completed successfully: [run #51794109469](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51794109469). It produced 103 DummyDll metadata shells, approximately 13,778 type declarations, 129,907 method RVA/offset markers and 18,190 string-literal entries. Manual assembly-range inspection found 878 types in MT.FGClient.dll and 129 in Assembly-CSharp.dll, including concrete game-client systems for game-state events, player utilities, qualification/game overlays, menus, matchmaking and content services. These declarations provide a much better starting point for reconstructing the original client than filenames alone, but do not constitute original C# source or recovered method bodies. See [the IL2CPP report](IL2CPP_METADATA_RECONSTRUCTION.md) and [the game-client type/method index](GAME_CLIENT_IL2CPP_INDEX.md).

A separate Cpp2IL workflow has been added to attempt approximate method-body recovery from the native binary. Its run is pending/retrying and no recovered method bodies are claimed yet. See [the method recovery notes](IL2CPP_METHOD_RECOVERY.md).


## Original client architecture discovered (2026-12-25)

The IL2CPP type/method index has identified the original client assembly MT.FGClient.dll and core gameplay classes. ClientGameManager has 130 method declarations (127 native RVAs), including method names for round start/end/results, player spawn/unspawn, gameplay cameras, controller input/grabbing, team scores, physics pause/step and qualification. ClientGameOverlayViewModel has 141 methods covering objectives, countdowns, team scores, spectator state and in-game menus. Main menu, matchmaking, lobby and round-reveal UI systems are also identified. This provides concrete targets for native method recovery and prefab/script correlation, but no original method body is claimed until Cpp2IL/disassembly output is validated. See [the game-client index](GAME_CLIENT_IL2CPP_INDEX.md).


## Major code recovery milestone (2026-12-25)

The Cpp2IL method-recovery pipeline has now completed successfully. From the verified original Windows IL2CPP build it produced 102 managed assemblies and reported 49,781/49,784 methods successfully decompiled (about 99.994%). This is a major step beyond metadata-only stubs: the output assemblies now contain approximate recovered IL method bodies. The output is not original C# source, and the three skipped methods plus warnings still require review. See [the method recovery report](IL2CPP_METHOD_RECOVERY.md) and [the recovered C# workflow](.github/workflows/decompile-recovered-csharp.yml).


## Full prefab/script dependency graph discovered (2026-12-25)

The full project graph completed: 14,705 assets, 5,752 serialized Unity files, 7,327 GUIDs, 167,835 dependency references, 37,489 script references, 652 prefabs, 23,431 prefab GameObjects and 52,898 prefab component records. All 37,489 MonoBehaviour script GUID references resolve to exported assets. The 3,238 apparent unresolved GUID references were traced to two known Unity built-in GUIDs, and the analyzer now classifies them separately.

The highest script-reference counts identify TheMultiplayerGuys.FGCommon.dll and MT.FGClient.dll as the main game-specific code targets. The graph also identifies original menus, settings, lobby, character customizer, in-game HUD, shared overlay and round-result prefabs. See [the full graph report](WHOLE_PROJECT_ASSET_GRAPH.md). A corrected scan is queued to report built-in references separately from genuine missing dependencies and remove false-positive UI-prefab matches.


## Full C# reconstruction milestone (2026-12-25)

ILSpy successfully decompiled all 102 Cpp2IL recovered assemblies into 9,425 C# files, 2,428,611 lines and 78.5 MB of C# text. This includes the original game-client assembly MT.FGClient and the major TheMultiplayerGuys.FGCommon assembly containing character controllers, movement/jump/dive/grab/ragdoll motor functions, physics simulation, GameManager and GameSession. The recovered source is approximate and contains explicit Cpp2IL decompiler-issue placeholders in some critical methods. The next work is to audit and repair the gameplay-critical methods, correlate them with prefab script references, and validate behavior before building. See [the C# artifact and limits](DECOMPILED_CSHARP_SOURCE.md) and [the core gameplay map](CORE_GAMEPLAY_CODE_MAP.md).


## Decompiled code quality audit and ISIL follow-up (2026-12-25)

A quality audit of the 9,425 C# files found 3,325 files with decompiler markers, 167,224 NoteDecompilerIssue markers and 285,555 IL conversion comments. The main hotspots are ClientGameManager.cs, FallGuysCharacterController.cs, ClientGameOverlayViewModel.cs, MotorAgent.cs and MotorFunctionMovement.cs. These are not all failed methods, but they identify the code that must be reviewed before building. A Cpp2IL ISIL dump pipeline is now running to inspect lower-level method instructions for the critical movement/physics/game-flow paths. See [the quality audit](DECOMPILED_CODE_QUALITY.md) and [the core code map](CORE_GAMEPLAY_CODE_MAP.md).


## Unity-compatible C# output refinement (2026-12-25)

The ILSpy pipeline now targets C# 7.3, matching the original Unity 2019.3 language level, rather than emitting latest-language syntax. A successful run produced the same 9,425 C# files across 102 assemblies. The next artifact also bundles recovered reference DLLs and fixes generated project-relative reference paths, so the code package can be inspected as a coherent workspace. This still does not guarantee that all projects compile in Unity; Cpp2IL placeholders and missing Unity/editor/backend dependencies remain.


## Low-level method instruction dump completed (2026-12-25)

Cpp2IL's ISIL output completed successfully, producing 11,166 text files (76 MB compressed, 457 MB expanded) containing native x64 disassembly and intermediate instructions for individual methods. This provides a lower-level source for resolving the C# placeholders in ClientGameManager, FallGuysCharacterController and motor/physics systems. The ISIL method index is being generated separately. See [the ISIL dump report](CPP2IL_ISIL_METHOD_DUMP.md).


## Season 1 round-specific code mapping

The recovered C# source contains original round/mechanic classes for See Saw, Tip Toe, Jump Showdown, hoops, Roll Out, Tail Tag, Block Party, door mechanics, Wall Guys, team-objective scoring and shared obstacles. These are being cross-referenced against scene/prefab MonoBehaviour identifiers; ambiguous round assignments remain marked as leads. See [the round code evidence map](SEASON_1_CODE_EVIDENCE.md).


## Method-level round logic and instruction index completed (2026-12-25)

The ISIL index now covers 98,492 method blocks, with 95,145 native disassemblies and 11.7 million intermediate instruction rows. It identified 12,039 gameplay candidates and 250 round-specific method candidates. Specific code now exists for hoop scoring/entry/exit, fake-door generation and serialization, egg retrieval/nest behavior, tail-tag chasing/fleeing and Block Party movement/jump/dive behavior. The next step is joining these methods to scene/prefab script identifiers so each of the 25 Season 1 rounds is mapped accurately. See [the ISIL index](ISIL_METHOD_INDEX.md) and [Season 1 code evidence](SEASON_1_CODE_EVIDENCE.md).


## Compile audit result: source is not build-ready (2026-12-25)

The second compile audit retargeted the recovered projects to .NET Framework 4.8 and added reference assemblies/Unsafe/ValueTuple packages. All 9 projects restored, but 0/9 compiled. Errors include Cpp2IL-generated invalid pointer/ref conversions, unresolved backing-field patterns and IL2CPP-specific expressions. This confirms that the 9,425 C# files are valuable decompilation evidence but cannot yet be dropped into Unity as-is. The recovered IL DLLs and ISIL instructions must be used to repair the critical code, and Unity Editor import/build/runtime tests are still required. See [the compile audit](RECOVERED_CSHARP_BUILD_AUDIT.md).
