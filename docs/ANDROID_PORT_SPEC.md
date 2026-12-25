# Android port implementation specification

Status: preparation only. This document does not claim that an Android game build exists.

## Source gate

Do not start a game build until the repository contains an authorized, editable Unity project (or equivalent authorized source package) and the required rights to modify and build it. The currently cataloged Windows IL2CPP player archive is not that source package. Do not decompile, patch, relabel, or redistribute its Windows executables or native libraries as an Android port.

When source is supplied, record:
- source archive/revision and SHA-256;
- exact Unity editor version and installed Android Build Support modules;
- all third-party package/plugin versions and their licenses;
- whether the source includes the original backend/client protocol materials needed for online play.

## Android player configuration

Use the Unity version required by the recovered project first; do not upgrade the project blindly. Validate an editor upgrade separately on a branch.

Required player outputs:
- Android package, signed release artifact;
- IL2CPP scripting backend;
- ARM64 (arm64-v8a) and ARMv7 (armeabi-v7a) native outputs;
- verify every native plugin has a matching binary for each enabled ABI;
- record package ID, version code/name, min/target SDK, signing certificate fingerprint, APK/AAB hashes.

The Unity 2019.3 generation supports Android ARMv7 and ARM64, but that does not prove this particular game or its plugins are compatible. Check the actual project and plugin payloads before enabling either ABI.

## Device adaptation

- Preserve the original game camera, movement, collision, timing, animation, round rules, UI identity, and level layouts. Platform adaptation must not silently alter gameplay.
- Use the original aspect-ratio behavior where possible; add tested safe-area handling for cutouts and gesture navigation.
- Map touch controls to the original input actions. Keep touch targets usable at phone sizes and avoid covering critical gameplay areas.
- Preserve controller support where the original input layer supports it; test touch/controller coexistence and focus changes.
- Handle pause, resume, activity recreation, app backgrounding, process death, audio focus loss, and surface recreation without corrupting match state.
- Request only permissions required by verified features. Do not add broad storage permissions for game assets stored in app-private/packaged locations.
- Test network loss, reconnect, matchmaking cancellation, and return-to-menu using authorized service endpoints. Do not invent backend endpoints or claim cross-play without protocol/service validation.

## Rendering, memory, and performance

- First establish a visually faithful baseline on a representative Android device.
- Profile CPU, GPU, memory, thermal behavior, loading time, and frame pacing before changing quality settings.
- Test the project's actual graphics APIs and shaders on target GPUs. Keep a conservative fallback path; do not assume Vulkan or a particular GLES version works on every device.
- Validate texture formats, compression, shader variants, render textures, post-processing, particles, and video/audio codecs on device.
- Prefer measured adaptive quality and safe memory budgets over arbitrary global quality reductions.
- Verify long sessions, repeated round transitions, scene unloads, and asset/audio cleanup.

## Acceptance sequence

1. Source and rights gate passes.
2. Clean reproducible Android build passes for both ABIs.
3. APK/AAB structure inspection confirms package metadata and native library ABI folders.
4. Install and cold launch pass on 64-bit hardware; 32-bit ABI is verified on a compatible 32-bit device/environment.
5. Main menu, settings, input, matchmaking, loading, every included Season 1 round, elimination, final, results, and return-to-menu are tested.
6. Lifecycle and network interruption/reconnect tests pass.
7. Extended play and memory/performance tests pass.
8. Attach logs, device/OS/GPU details, build revision, artifact SHA-256, and test evidence to the release.

A successful CI job or APK compilation alone is not acceptance.