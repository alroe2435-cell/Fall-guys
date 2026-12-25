# IL2CPP method-body recovery attempt

This pipeline builds Cpp2IL from a pinned development commit and asks its IL-recovery output format to reconstruct approximate managed IL from the verified Windows x64 IL2CPP player.

- Pinned Cpp2IL revision: 5dceb929917288f7a956618968da4a9a95e9978f
- Target: Unity 2019.3.14f1 Windows x64 IL2CPP
- Output format requested: dll_il_recovery
- Artifact: fall-guys-cpp2il-method-recovery

The tool's own documentation describes the decompiled CIL as work-in-progress and messy, although method behavior is often inspectable. Therefore, any output is an approximation for reverse-engineering and must be checked against the native binary, metadata, scene/prefab references and original gameplay. It is not the original C# source and is not automatically safe to compile into a faithful replacement.

The workflow verifies that the selected build advertises dll_il_recovery before running. It also records the exact tool revision, binary hashes, output inventory, logs and exit status. No process injection or protection bypass is used.


## Verified method-recovery result (2026-12-25)

The corrected Cpp2IL workflow completed successfully: [run #51794269323](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51794269323). Artifact: [fall-guys-cpp2il-method-recovery](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51794269323/artifacts/17851948948) (9,317,213 bytes; retained until 2027-01-24).

Cpp2IL built from pinned revision 5dceb929917288f7a956618968da4a9a95e9978f, selected the dll_il_recovery output format, and returned exit code 0. Its log reports **49,781 of 49,784 methods successfully decompiled** (about 99.994%). It emitted 102 recovered managed DLLs, including MT.FGClient.dll, Assembly-CSharp.dll, Assembly-CSharp-firstpass.dll, FallGuys protocol assemblies and supporting libraries.

Three methods were not decompiled, and several large or difficult methods were skipped or warned about. This is approximate IL recovery, not original source. The resulting DLLs now contain recovered method bodies and can be passed to a managed-code decompiler for C# reconstruction.
