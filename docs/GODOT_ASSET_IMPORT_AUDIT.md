# Godot asset conversion audit

This pipeline consumes the already verified AssetRipper artifact from run
[51787492231](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51787492231).
It inventories only the source assets that Godot may be able to import directly
(FBX/OBJ/glTF, image textures and common audio formats), while separately
marking Unity scenes, prefabs, materials, shaders and animation controllers as
requiring semantic reconstruction.

Every candidate includes its original relative path, byte size, SHA-256 and
neighboring Unity GUID when available. Source files are read-only. The report
does not claim that importing a file reproduces its original materials,
skeleton, animation, collision, shader, lighting or gameplay.

Workflow: `.github/workflows/godot-asset-audit.yml`
Artifact: `fall-guys-godot-asset-import-audit`
