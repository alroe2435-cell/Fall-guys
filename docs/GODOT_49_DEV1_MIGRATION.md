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

## Verified source-conversion checkpoint (2026-12-27)

The successful Godot 4.9-dev1 asset integration run `52083559203` produced and tested these concrete results:

- Original See Saw scene: 684 GameObjects, 259 mesh instances, 64 colliders, 22 rigidbodies, 22 hinge joints, 7 lights, and 0 unresolved mesh references in the converted scene graph. The runtime builder still reports 320 original MonoBehaviour components as unimplemented; those scripts are not silently simulated.
- Original Fall Guy prefab: 132 GameObjects, 36 Skeleton3D bones, one skinned Body mesh with 2,360 weighted vertices, 7 colliders, 4 rigidbodies, 3 joints, and 0 skin-import errors. This is a real skeleton/skin import test, not yet animation parity.
- Animation extraction: 86 AnimationClips, one AnimatorController, 73 states, 16 state machines, 135 AnimatorStateTransitions, 33 AnimatorTransitions, and 5 BlendTrees were recovered as serialized source data. These curves/state graphs are not yet converted into a tested Godot AnimationLibrary/AnimationTree.
- The initial loose-asset exporter incorrectly reported zero Texture2D/AudioClip/Font UnityPy objects because AssetRipper's export is primarily loose files. A follow-up fix now copies existing PNG/JPG textures, OTF/TTF fonts, and FMOD `.bank` source files directly with provenance hashes. `.bank` preservation is not the same as native Godot audio playback; FMOD event/sample extraction and playback integration remain open.
- Decompiled source bundle: run `51795829595`, artifact `fall-guys-decompiled-csharp-source`. It contains 9,425 C# files. Cpp2IL reported 49,781/49,784 recovered methods in the associated workspace. These are decompiled approximations with documented placeholder/quality issues, not original editable C# source. Port game-specific behavior selectively from C#, IL and ISIL; do not dump all third-party library code into Godot or mechanically translate placeholder bodies.

These checks validate a first original stage and the base character rig only. They do not certify all 25 rounds, the complete character animation/ragdoll state machine, menus, audio playback, online multiplayer, or an installable playable APK.

## Full original presentation, settings, store and cosmetics scope

The complete Season 1 reconstruction must also preserve the original presentation and non-round game systems. These are release-blocking fidelity requirements, not optional polish:

- **Boot and studio/developer presentation:** reproduce the original startup sequence and monochrome studio/developer middleware logos (including Mediatonic and FMOD where those exact source assets are present), their original aspect ratio, timing, background, fade/transition behavior and order. Use the recovered logo artwork; do not redraw text with substitute fonts or replace the sequence with a generic splash.
- **Main menu and navigation:** original menu hierarchy, lobby, panels, buttons, focus/selection states, transitions, background presentation, player identity and navigation behavior.
- **Settings:** enumerate every original settings field from the recovered UI/prefab/code evidence, including graphics/display, audio, controls/input, accessibility, language and gameplay/network options where present. Preserve original defaults, ranges, labels, persistence, reset behavior and platform-specific availability. Do not invent settings that are not in evidence.
- **Store:** original primary/secondary sections, featured bundles, item slots, prices, currencies, ownership checks, availability/expiry countdowns, refresh rules, purchase confirmation/error/loading states and server-time semantics. Do not substitute a random local shop or claim a purchase succeeded without an authoritative service response.
- **Cosmetics and inventory:** reconstruct the complete recovered costume/cosmetic catalogue and item definitions, upper/lower/monolithic costume relationships, rarity/availability metadata, preview rendering, owned/locked states, outfit selection/equip flow, loadout persistence and player appearance in lobby and gameplay.
- **Progression and rewards:** preserve recovered player progression, reward grants, currencies, unlock/ownership state, results and persistence. Server-authoritative grants/purchases require a compatible backend; local UI alone is not an online implementation.
- **Brand/source fidelity:** use original extracted logos, fonts, textures, icons, UI sprites, sounds and serialized layout data with provenance hashes wherever available. Never approximate a missing source asset without marking the gap.

### Store and cosmetics evidence already recovered

The evidence dossier at `docs/STORE_COSMETICS_RECONSTRUCTION.md` maps `StoreRemoteService`, `StoreManagerViewModel`, `StorePurchaseUIViewModel`, `StoreItemSlot`, `StoreRemainingTimeViewModel`, `GamefuelContentService`, `PlayerCosmeticsService`, `OutfitMenuViewModel`, CMS store bundle schemas, currencies and cosmetic item handlers. This is evidence of the original client architecture, not a completed Godot implementation or a live store backend.

### Logo and settings asset audit still required

Before implementing the startup sequence and settings UI, inventory the actual AssetRipper export for studio/developer/middleware logos, font files, splash images, settings prefabs, localization tables, option identifiers and serialized default values. Confirm Mediatonic/FMOD artwork by image/content evidence and hashes; filenames alone are insufficient. Record missing assets and exact unknowns instead of fabricating them.

