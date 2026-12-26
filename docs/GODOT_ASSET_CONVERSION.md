# Unity asset conversion for Godot

This workflow runs the pinned UnityPy converter over the verified AssetRipper
Unity project. It attempts to export serialized Mesh objects as OBJ, textures
and sprites as PNG, AudioClip samples as WAV, and fonts as TTF/OTF. Every output
is indexed with source asset name, Unity path ID, byte count and SHA-256.

This is a format conversion stage only. OBJ does not preserve Unity skinning,
bones, rig hierarchy or animation. Prefabs/scenes, materials/shaders, collision
settings, transforms, animation controllers and gameplay behavior still require
semantic reconstruction and runtime validation.

Workflow: `.github/workflows/godot-asset-conversion.yml`
Artifact: `fall-guys-godot-converted-assets`
