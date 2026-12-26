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

## Implementation strategy: complete game reconstruction, single release gate

The user explicitly requires the **entire game in one delivery**, not a sequence of partial playable releases. Do not deliver or label a single-map, single-character, menu-only, greybox, prototype or vertical-slice APK as the requested game. Internal engineering may be organized into parallel workstreams and validated incrementally, but those are not user-facing partial releases and must not replace the complete scope.

The final Unity project and APK must integrate the full Season 1 scope together: original boot/intro/title and Press to Start flow; main menus and UI; all evidenced Season 1 rounds/maps and their rules/obstacles; characters, costumes, rigs, skinning and animation; movement, jump, dive, grab, ragdoll, collision and camera; original materials, textures, shaders, lighting, VFX, music and sound; progression, inventory, currency and store behavior; and a private compatible online service for matchmaking, lobbies/rooms and synchronized matches. Store stock/expiry must follow recovered server-time and AvailableTo semantics, not fabricated timers or random inventory. The private backend must not be represented as Epic/Mediatonic's official service.

## Implementation sequence (internal workstreams only; no partial game releases)

1. Assemble the source-of-truth reconstruction workspace from exact archived artifacts and verify provenance.
2. Import and validate the reconstructed project in Unity 2019.3.14f1; inventory package, shader, missing-script, serialization and platform issues.
3. Recover all content and behavior across the complete game in parallel workstreams: all round scenes/prefabs; character rigs/skin/animation; title/UI; materials/shaders/VFX/audio; gameplay physics and rules; store/progression; and protocol/backend. Use IL2CPP metadata, native/ISIL method bodies and serialized component fields; do not paste the decompiler's 9,425 C# files wholesale.
4. Integrate the workstreams into one complete Unity project with asset GUID/hash provenance, consistent data contracts and regression coverage. Clearly flag unknowns; do not invent unverified original behavior.
5. Run whole-project validation: every intended round, character/animation set, UI flow, store state, audio path, physics behavior, network message and platform dependency must be accounted for. Verify original visuals and behavior against the archived evidence/reference build.
6. Only after the complete scope is integrated, build the Android APK using an authorized Unity Editor/CI environment and verify install, launch, screenshots, full gameplay, controls, performance and real private online sessions. A successful compile/export alone is not a release gate.

No user-facing partial APKs or prototype releases are to be presented as completion. If an internal test artifact is ever necessary for diagnosis, keep it explicitly internal and do not ask the user to treat it as the requested game.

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
