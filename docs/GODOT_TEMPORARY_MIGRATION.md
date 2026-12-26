# Temporary Godot reconstruction track

## Decision

The project is temporarily moving its editable reconstruction baseline to Godot, as requested. This does **not** mean the original Windows Unity IL2CPP executable has become a Godot game, and it does not establish one-to-one fidelity yet.

## What is committed

- A Godot 4 project root under `godot/`.
- A minimal boot scene that identifies itself as a reconstruction shell.
- A small round-session state model with guarded transitions.
- Headless regression tests for the state model.
- No replacement character, physics constants, obstacle behavior, round timings, UI artwork, sound, or online responses have been fabricated.

## Source/content constraints

The AssetRipper artifact is a reconstructed Unity asset project, not a Godot-importable game project. Before runtime content can be integrated, the original content needs a provenance-preserving conversion pass (models, textures, animation clips, audio, materials, UI and course geometry) and a validation manifest tying each converted resource to its original asset GUID/hash. Unity scene YAML and serialized MonoBehaviours cannot simply be copied into Godot.

The IL2CPP/ISIL findings remain evidence for reconstructing gameplay behavior. Decompiled C# must not be treated as clean source. Movement, jump, dive, grab, collision, camera, obstacle and round behavior must be reconstructed from native method evidence and validated against original reference behavior before being accepted.

## Online and store

The private online service remains a separate implementation requirement. The extracted 33 UNet message IDs are protocol evidence, not a server. Do not fabricate matchmaking, player counts, inventory, store rotation, currency or purchase success. Server time and bundle expiry must remain authoritative once a compatible private service is implemented.

## Platform plan

Use one Godot gameplay/content baseline for Android, iOS, Web and PC. Keep platform input, lifecycle, rendering and export differences in adapters/configuration. Every release must report the same source revision and content-manifest hash. iOS export still requires macOS/Xcode signing infrastructure; Android, Web and PC can be validated independently in CI when export templates are available.

## Current status

This is a **validated starter scaffold**, not a playable Fall Guys build. The next substantive gate is importing and auditing the extracted original asset artifact, then building the first verified character/course slice without guessed gameplay parameters. No APK should be published until that slice runs and passes tests.
