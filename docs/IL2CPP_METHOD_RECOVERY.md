# IL2CPP method-body recovery attempt

This pipeline builds Cpp2IL from a pinned development commit and asks its IL-recovery output format to reconstruct approximate managed IL from the verified Windows x64 IL2CPP player.

- Pinned Cpp2IL revision: 5dceb929917288f7a956618968da4a9a95e9978f
- Target: Unity 2019.3.14f1 Windows x64 IL2CPP
- Output format requested: dll_il_recovery
- Artifact: fall-guys-cpp2il-method-recovery

The tool's own documentation describes the decompiled CIL as work-in-progress and messy, although method behavior is often inspectable. Therefore, any output is an approximation for reverse-engineering and must be checked against the native binary, metadata, scene/prefab references and original gameplay. It is not the original C# source and is not automatically safe to compile into a faithful replacement.

The workflow verifies that the selected build advertises dll_il_recovery before running. It also records the exact tool revision, binary hashes, output inventory, logs and exit status. No process injection or protection bypass is used.
