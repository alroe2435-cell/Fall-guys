# Fall Guys — Season 1 Legacy, shared multi-platform project

## Target and fidelity rule

The target is the **original 2020 Fall Guys: Ultimate Knockout Season 1**, not the later 2022 free-to-play relaunch that reused the Season 1 label.

The required targets are developed together from one shared gameplay/source baseline wherever technically possible:
- Android
- iOS
- Web / browser
- PC

Each platform may have its own build configuration, rendering/input adaptation, and packaging layer, but gameplay rules, movement, physics, round flow, UI state, assets, and online behavior must remain aligned. Platform-specific builds must identify the same source revision and game-content revision. Do not make Android the only active implementation and postpone the other targets.

**One-to-one fidelity is the acceptance target.** A visually similar clone, partial prototype, or replacement game is not an acceptable completion.

**Lighting-only fallback:** preserve original baked and real-time lighting, shadows, materials and visual style wherever possible. If a specific platform demonstrably cannot sustain the original lighting, only a limited lighting/shadow downgrade is permitted. Gameplay, physics, course layout, UI, characters, movement, animation, audio and round rules are not negotiable fallback categories.

## Current verified input

- Archive: `FG_070820.zip` from release tag `Fun`
- ZIP integrity: passed
- Files inventoried: 262
- Unity version string found: `2019.3.14f1`
- Build layout: Windows PC Unity IL2CPP
- Identified Windows components include `FallGuys_client.exe`, `GameAssembly.dll`, and `UnityPlayer.dll`
- Archive SHA-256: `8b7a12344d002f921152d06f2d4a9f67a61630139695464ef515d5896586f874`

## Current source limitation

The audited ZIP does not contain an editable Unity project (`Assets/`, `ProjectSettings/`, `Packages/`), original C# source, Android/iOS/Web player payloads, or server/backend implementation.

A Windows IL2CPP executable and its metadata are not interchangeable with Android, iOS, or Web binaries. Renaming or repackaging them cannot create native builds for those platforms. The archive is valuable original-build evidence and content inventory, but it is not a ready-to-build multi-platform project.

## Shared-source and release requirements

1. Establish one authorized editable source baseline and record its exact revision, Unity version, dependencies, and content hashes.
2. Build Android, iOS, Web, and PC from that shared baseline; isolate only platform-specific adapters and packaging.
3. Add automated parity checks so all platform artifacts report the same game revision and shared content manifest.
4. Verify the original Season 1 round roster, menu/settings flow, movement, physics, animations, obstacles, camera, audio, results, and online match flow against reliable references.
5. Test each target on its real runtime: Android devices, iOS devices, supported browsers, and PC.
6. Do not claim multiplayer/cross-play until the authorized server/client integration is implemented and tested.

## Current repository state

The GitHub Actions workflows now perform archive audits, a successful AssetRipper export, and a scene/prefab integrity audit. The recovered project has 14,705 Assets files, 46 structurally valid scenes, 652 prefabs, 3,376 mesh records, 1,464 texture objects/exports, 50 audio banks, 231 animation/controller files, 685 materials, 116 shaders, and 52 assemblies. All 7,327 asset GUIDs and all 37,487 script-reference occurrences resolve after excluding Unity built-in references. The 1.71 GB project is available as a 30-day Actions artifact. This still does not restore original C# gameplay source or produce a playable build.

See:
- [Porting roadmap](docs/PORTING_ROADMAP.md)
- [Legacy asset evidence map](docs/LEGACY_ASSET_MAP.md)
- [Original 2020 Season 1 round roster](docs/SEASON_1_ROUND_ROSTER.md)
- [Android implementation requirements](docs/ANDROID_PORT_SPEC.md)
- [Project Kudo public-evidence comparison](docs/PROJECT_KUDO_COMPARISON.md)
- [Verified Unity extraction results](docs/EXTRACTED_UNITY_PROJECT.md)
- [Original Season 1 round-to-scene mapping](docs/SEASON_1_ASSET_MAPPING.md)

## Next blocking dependency

The immediate technical dependency is an authorized editable game source/project or equivalent authorized platform development package. Until that exists, the current Windows-only archive cannot honestly produce the requested one-to-one multi-platform game. No approximate clone will be substituted and labeled as the original.


## Expanded reconstruction analysis

The repository now contains dedicated workflows for [whole-project prefab/dependency reconstruction](.github/workflows/whole-project-asset-graph.yml) and [IL2CPP metadata reconstruction](.github/workflows/extract-il2cpp-metadata.yml). These are analysis pipelines, not proof of source recovery or a playable build. See [IL2CPP limitations](docs/IL2CPP_METADATA_RECONSTRUCTION.md) and [the asset graph](docs/WHOLE_PROJECT_ASSET_GRAPH.md).


## Verified code-metadata milestone

The IL2CPP metadata extraction now succeeds and has produced 103 DummyDll metadata shells, about 13,778 type declarations, 129,907 method RVA/offset markers and 18,190 string literals. See [the extraction report](docs/IL2CPP_METADATA_RECONSTRUCTION.md), [the game-client index](docs/GAME_CLIENT_IL2CPP_INDEX.md), and [the approximate method-recovery pipeline](.github/workflows/recover-il2cpp-methods.yml). These are reverse-engineering inputs, not the original editable C# source or a playable build.


## Major IL2CPP method recovery milestone

Cpp2IL successfully recovered approximate IL bodies for 49,781 of 49,784 methods and emitted 102 managed assemblies. See [the verified method-recovery artifact](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51794269323/artifacts/17851948948), [the recovery notes](docs/IL2CPP_METHOD_RECOVERY.md), and the [ILSpy C# decompilation workflow](.github/workflows/decompile-recovered-csharp.yml). This is reconstructed IL/C# output, not the original developer-authored source.


## Full prefab and script graph milestone

The whole-project scan has indexed 652 prefabs, 23,431 prefab GameObjects, 52,898 component references and 37,489 MonoBehaviour script references, with every script GUID resolving. It identified the original main-menu, settings, lobby, character-customizer and in-game HUD prefabs, plus the main code assemblies TheMultiplayerGuys.FGCommon.dll and MT.FGClient.dll. See [the asset graph report](docs/WHOLE_PROJECT_ASSET_GRAPH.md).


## Decompiled source milestone

The verified pipeline generated 9,425 C# files across all 102 recovered assemblies (2.4 million lines). The core game assemblies include MT.FGClient and TheMultiplayerGuys.FGCommon, with recovered character-controller, movement, physics, network and game-session classes. [Download the decompiled C# artifact](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51794968399/artifacts/17852391113) and review [the accuracy notes](docs/DECOMPILED_CSHARP_SOURCE.md) and [core gameplay map](docs/CORE_GAMEPLAY_CODE_MAP.md). This is approximate decompiled code, not the original source project.


## Decompiled-code quality and critical-method follow-up

The static quality audit found 3,325 of 9,425 C# files contain decompiler markers; this is why the recovered source is not yet treated as build-ready. The highest-risk files include ClientGameManager, FallGuysCharacterController, MotorAgent and MotorFunctionMovement. See [the quality audit](docs/DECOMPILED_CODE_QUALITY.md) and [the core gameplay code map](docs/CORE_GAMEPLAY_CODE_MAP.md).


## Unity 2019-compatible source output

The second ILSpy run successfully generated C# 7.3 output matching the original Unity 2019.3 language level. The current pipeline is being refined to bundle the recovered reference DLLs with the C# projects so their generated references remain resolvable. See [the source extraction notes](docs/DECOMPILED_CSHARP_SOURCE.md).


## Low-level gameplay method dump

A full Cpp2IL ISIL dump has been generated with native disassembly and intermediate instructions for 11,166 method/type text files. It is being indexed for the gameplay-critical methods so remaining decompiler placeholders can be resolved from instruction-level evidence. See [the ISIL report](docs/CPP2IL_ISIL_METHOD_DUMP.md).


## Season 1 round code evidence

Recovered original classes now identify See Saw, Tip Toe, Jump Showdown, hoops, Roll Out, Tail Tag, Block Party, door mechanics, Wall Guys and shared obstacle systems. See [the Season 1 code evidence map](docs/SEASON_1_CODE_EVIDENCE.md) for confirmed names and unresolved round assignments.


## Round-specific method recovery

The ISIL index now includes 98,492 method blocks, 95,145 native disassemblies and 250 round-specific method candidates. Recovered methods include hoop entry/scoring, fake-door generation, egg collection/nest behavior, tail-tag chase/flee and Block Party movement. See [the method index](docs/ISIL_METHOD_INDEX.md) and [Season 1 code evidence](docs/SEASON_1_CODE_EVIDENCE.md).


## Build-readiness status

The first managed compile audit restored all 9 core projects but 0/9 compiled; the decompiled C# still contains IL2CPP pointer/ref patterns and incomplete constructs. It is not yet a build-ready Unity project. See [the compile audit](docs/RECOVERED_CSHARP_BUILD_AUDIT.md).
