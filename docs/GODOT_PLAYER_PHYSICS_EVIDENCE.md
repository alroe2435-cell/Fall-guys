# Godot player-physics reconstruction evidence

The workflow downloads the verified AssetRipper project and Cpp2IL ISIL dump,
then extracts source paths and bounded excerpts for the original character
controller, movement, jump, dive, grab, ragdoll and physics configuration.

This is deliberately an evidence gate. It does not invent numerical constants,
does not treat decompiled C# placeholders as valid source, and does not claim
that a Godot controller is faithful until method behavior, serialized tuning
data and original runtime observations have been reconciled.

Workflow: `.github/workflows/godot-physics-evidence.yml`
Artifact: `fall-guys-player-physics-evidence`
