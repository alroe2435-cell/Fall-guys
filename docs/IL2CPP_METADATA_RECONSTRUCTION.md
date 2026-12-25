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
