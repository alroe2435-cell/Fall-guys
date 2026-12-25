# Unified reconstruction workspace

This workflow downloads the verified outputs from the AssetRipper, IL2CPP, Cpp2IL, ILSpy, ISIL, prefab graph and quality-audit workflows into one structured artifact. It is intended as a single handoff workspace for the next Unity integration and build phase.

The artifact is not a playable build. It preserves the distinction between reconstructed Unity assets, metadata shells, recovered IL, decompiled C# and low-level ISIL evidence. The public repository means this combined artifact is also publicly downloadable; redistribution should be limited to material the project owner is authorized to share.
