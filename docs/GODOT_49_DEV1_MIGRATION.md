# Godot 4.9-dev1 migration and original-code port

## Engine lock

- Exact engine: Godot 4.9-dev1 (official development snapshot 1, 2026-12-23).
- Release commit: 1d0a6fe97e8e19781f4915dafa6f745f795ce73b.
- Linux x86_64 editor archive SHA-256: 46ed61d4329511c70ffb6650bf76b9f88ced59153422d1b5e77bc152daa5101d.
- Android export-template archive SHA-256: 72d21cdf28aa4f180a9f7094bfd95bf263e2b3c86401f91367b5823e467989e9.
- CI must use the exact dev1 release and verify downloaded binaries against these hashes. Do not silently upgrade to another snapshot.
- This is a pre-release engine. It is the requested development target, not a claim that dev1 is production-stable.

## Original Windows build: what can be carried across

The recovered Windows build is a Unity 2019.3.14f1 IL2CPP build, not a complete editable Unity source project. The reverse-engineering pipeline recovered C# method signatures/decompiled bodies and IL/ISIL evidence, plus serialized Unity assets and component data. These are source evidence, not a drop-in Godot project.

The Godot track ports behavior into GDScript. It does not pretend that Unity C# can be executed unchanged by Godot, and it does not relabel decompiled output as original source code.

| Original evidence | Godot destination | Port status |
|---|---|---|
| `CharacterControllerData.asset` values and curves | `game/core/original_character_controller_data.gd` | Values and Hermite curves copied with source hash |
| `FallGuysCharacterController` / `MotorFunctionMovement` | `game/core/original_player_motor_model.gd` and `game/scripts/original_fallguy_player_controller.gd` | Partial GDScript behavior port; surface modifiers/state transitions need further parity work |
| `MotorFunctionJump` | Original player motor model/controller | Jump force and 0.2s grounded tolerance ported; slope/state parity remains under investigation |
| `MotorFunctionDiveStateDive` | Original player motor model/controller | Dive force delay, aerial/ground force, temporary center-of-mass shift, continuous collision, and >0.2s grounded landing gate represented |
| `MotorFunctionGrab` | Original player controller | Cooldown represented; target selection, arm physics, release/regrab, and animation parity incomplete |
| Unity scene/prefab serialization | `unity_scene_runtime_builder.gd` and converted scene data | Structural conversion; unsupported Unity components are reported, not fabricated |
| Unity meshes/textures/audio | `game/assets/original_*` | Extract/convert with source asset/path ID/hash provenance; rig/material/audio-event fidelity needs validation |
| 25 Season 1 round definitions | Season 1 round manifest and stage reconstruction | Evidence inventory exists; not all 25 playable stages implemented |

## Conversion rules

1. Prefer decompiled method bodies and ISIL evidence over guesses. Preserve the original method/type names in comments and provenance records.
2. Port behavior into GDScript for the shared Android/Web-friendly target. Keep C# only if a Godot .NET requirement is proven; the standard Godot build is currently the CI target.
3. Preserve original serialized values, transforms, mesh data, skeleton hierarchy, animation clips/controllers, colliders, rigidbodies, materials, audio, and event timing wherever recoverable.
4. Convert coordinate systems, quaternion handedness, collider geometry, rigidbody mass/damping, skin weights, skeleton bind transforms, and animation curves explicitly. A successful OBJ import is not proof of rig/animation fidelity.
5. Never replace missing original models, textures, sounds, stages, or mechanics with primitive placeholders and call the result faithful.
6. Every converted system must have a test or evidence record. Mark unknown values as unknown; do not invent them.
7. Keep online networking server-authoritative. The original Windows client protocol is evidence only; an original official backend has not been recovered. A compatible private service is separate work.

## Completion criteria

The integrated deliverable is not complete until the original character, animation and ragdoll, all 25 Season 1 rounds, menus/lobby/results, original rules and physics, sound/effects/lighting, persistence, online rooms/matchmaking/synchronization, and Android runtime have been integrated and tested together. Static audits, import tests, or a boot scene alone do not satisfy this bar.
