# IL2CPP metadata reconstruction

This workflow performs a static, offline analysis of the verified original Windows player archive.

## Inputs and reproducibility

- Release tag: Fun
- Archive: FG_070820.zip
- Required SHA-256: 8b7a12344d002f921152d06f2d4a9f67a61630139695464ef515d5896586f874
- Unity player: Windows x64 IL2CPP
- Tool: Perfare Il2CppDumper v6.7.46, pinned by release tag
- Output artifact: fall-guys-il2cpp-metadata-reconstruction

## What the workflow attempts to recover

- dump.cs: metadata-level type, method, field, property and native offset information;
- DummyDll/: reconstructed managed assembly shells, useful for browsing namespaces, classes, MonoBehaviours and members;
- il2cpp.h, script.json, stringliteral.json and analysis scripts when emitted by the dumper;
- a searchable report of likely gameplay-related types and the complete output-file inventory.

## Critical accuracy boundary

IL2CPP compilation removes the original editable C# source. Il2CppDumper can restore metadata and dummy DLL structures, but those dummy DLLs do not restore the original executable C# method bodies. dump.cs is a metadata dump, not source code. The native methods remain compiled machine code in GameAssembly.dll. Any method-body recovery must be treated as a separate, approximate static-analysis task and verified against behavior; it cannot be represented as the original source.

This workflow does not inject into a running process, bypass anti-cheat, defeat access controls, or modify the game. It only analyzes the supplied local Windows binaries and metadata.

## Next correlation

Join recovered type names and MonoBehaviour metadata to AssetRipper script GUID references, scene hierarchies, prefab dependencies, and CMS round identifiers. Use this crosswalk to identify which scripts control the original menu, player, physics, round objectives, obstacles, camera, UI and match progression. A type-name match alone is not proof of behavior.


## Verified metadata extraction result (2026-12-25)

The corrected Windows-runner invocation completed successfully on run [#51794109469](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51794109469). Its artifact is [fall-guys-il2cpp-metadata-reconstruction](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51794109469/artifacts/17851822174) (17,189,993 bytes; retained until 2027-01-24).

The generated report recorded:
- 103 reconstructed DummyDll assemblies;
- approximately 13,778 type declarations in dump.cs;
- 129,907 method RVA/offset markers;
- 18,190 string-literal entries;
- a 25.6 MB dump.cs file.

A focused manual inspection of the image table identified MT.FGClient.dll with 878 type definitions and Assembly-CSharp.dll with 129. The MT.FGClient metadata includes game-client types such as GameStateEvents, ClientGameOverlayViewModel, ClientQualificationOverlayViewModel, PlayerUtils, MainMenuViewModel, Prefab_UI_Lobby, Prefab_UI_Round_Reveal_Carousel, MatchmakingService and GamefuelContentService. These are concrete code-navigation leads, not recovered executable method bodies.

The assembly-aware [game-client metadata index](GAME_CLIENT_IL2CPP_INDEX.md) now separates those game assemblies from Unity/.NET framework assemblies and maps method signatures to native RVAs.


## Assembly-aware follow-up index (2026-12-25)

A second analysis of dump.cs successfully generated [fall-guys-game-client-code-index](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51794637295/artifacts/17851844401). It records 102 image/assembly records, 14,038 type declarations and 98,492 method RVA entries. Across the selected client assemblies it indexed 1,238 types, including 852 gameplay-related type candidates and 6,298 associated method entries.

Selected assembly counts: MT.FGClient.dll 629 types; Assembly-CSharp-firstpass.dll 405; Assembly-CSharp.dll 129; FallGuys.Player.Protocol.Client.dll 60; FallGuys.Gateway.Protocol.Client.dll 13; FallGuys.GeneratedProtocol.dll 2.

The most important discovery is MT.FGClient.dll's ClientGameManager (130 method declarations, 127 native RVAs). Its metadata names methods for starting/ending rounds, handling round results, spawning players, setting team scores, setting up gameplay cameras, toggling controller input/grabbing, and pausing/stepping physics. ClientGameOverlayViewModel contains 141 methods and covers in-game HUD state. See [the focused game-client index](GAME_CLIENT_IL2CPP_INDEX.md).

Counts differ from the first raw-dump summary because the assembly-aware parser counts method declarations within method sections, while the first summary counts raw RVA/offset comment markers across the dump. The assembly-aware count is the more useful measure for navigation.
