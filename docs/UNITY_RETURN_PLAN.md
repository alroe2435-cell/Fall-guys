# Return to the original Unity reconstruction track

## Decision

Unity is the active reconstruction target again. The Godot migration was temporary and is not the release baseline. Keep the Godot source and artifacts for evidence/history, but do not use them as the basis for the game APK.

## Target

Reconstruct the archived Fall Guys Season 1 Legacy client as faithfully as the available evidence allows, using Unity **2019.3.14f1**, the version recorded in the original Windows x64 IL2CPP build. The Android APK is the first deliverable. iOS, Web and PC remain later platform targets sharing the reconstructed gameplay foundation where feasible.

## Evidence already available

- Original archive: `FG_070820.zip`, SHA-256 `8b7a12344d002f921152d06f2d4a9f67a61630139695464ef515d5896586f874`.
- AssetRipper reconstructed Unity project artifact from run `51787492231`: original assets, scenes, prefabs, materials, textures, animation/controller assets and project settings. It is reconstructed content, not an original editable Unity project.
- Structural scene audit: 46 scenes, 652 prefabs, 7,327 meta files, with no malformed scene YAML or unresolved project script GUIDs in the audited scope. This is not an Editor import or runtime test.
- Cpp2IL recovered 49,781 of 49,784 methods, but decompiled C# is approximate and not compile-ready; no original editable C# source was present.
- Native/ISIL evidence and the 33-message UNet catalogue are available for reconstructing gameplay and network behavior.

## Implementation sequence

1. Assemble the source-of-truth reconstruction workspace from the exact archived artifacts and verify provenance.
2. Open/import the reconstructed project in the matching Unity Editor version; capture all import, package, shader, missing-script and serialization errors.
3. Audit the original title/intro/press-to-start/menu scene and referenced prefabs, textures, fonts, animation clips, audio and shaders. Restore those original assets and serialized links before writing replacement presentation code.
4. Recover gameplay code selectively from IL2CPP metadata, native/ISIL bodies and serialized component fields. Do not paste the decompiler's 9,425 C# files into the project wholesale.
5. Reconstruct one complete vertical slice in Unity: original boot/title flow, player rig/controller, one original round, camera, physics, animation, sound and UI. Compare against the archived build/reference evidence.
6. Expand to the remaining Season 1 rounds and systems, with regression tests and asset-GUID/hash provenance.
7. Implement a separate private online backend only after the exact client protocol and message serialization have been verified. The private server must not be represented as Epic/Mediatonic's official service.
8. Build Android APK with a licensed/authorized Unity CI environment, then verify install, launch, rendered screenshots, gameplay, controls, performance and online sessions. A successful build alone is not a playable-release gate.

## Fidelity requirements

- No placeholder logo, invented title screen, generic menu, untextured grey scene or fake online status may be presented as the original game.
- Preserve original colors, textures, shaders, UI, characters, animation, audio, round layouts and rules wherever evidence supports them.
- Lighting/shadows may be adjusted only as a limited compatibility/performance compromise; do not silently compromise gameplay, physics, rounds, characters, UI, animation or audio.
- Clearly label any reconstructed/uncertain behavior until validated against the original.
- Never claim one-to-one completion without visual, runtime and gameplay evidence.

## Build and licensing constraints

The archived client is Windows x64 IL2CPP, not an Android build. Existing Windows binaries cannot be reused as Android binaries. Unity Android export requires a compatible Unity Editor installation and valid Unity licensing/CI activation. No license key or secret should be requested in chat; use the authorized GitHub Actions secret/configuration route if needed.

## Current status

The active Android APK workflow for Godot has been changed to manual-only so it will not automatically publish another Godot-based APK. The Unity reconstruction workspace assembly workflow is triggered by changes to this document and will package the existing Unity project and reverse-engineering evidence. This workspace assembly is a preparation step, not yet a Unity Editor import, playable game or APK build.
