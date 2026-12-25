# Android platform adapter specification

Status: preparation only. This document defines Android's responsibilities inside the shared Android/iOS/Web/PC project; it does not claim that an Android build exists.

## Shared-source gate

Android must be built from the same authorized editable game source and content baseline as iOS, Web, and PC. Do not create an Android-only gameplay fork. The currently cataloged Windows IL2CPP player archive is not an editable source package. Do not relabel or repackage its Windows executables/native libraries as Android binaries.

Before any platform build, record:
- authorized source revision and SHA-256;
- exact Unity editor version and installed platform modules;
- dependency/plugin versions and licenses;
- shared content-manifest revision/hash;
- server/client protocol and backend materials available for authorized online integration.

## Android build configuration

Use the Unity version required by the actual project; do not upgrade blindly. The Android adapter must produce:
- signed Android release APK/AAB;
- IL2CPP scripting backend when required by the shared project;
- ARM64 (`arm64-v8a`) and ARMv7 (`armeabi-v7a`) outputs where all project plugins support them;
- verified native libraries for every enabled ABI;
- package ID, version code/name, min/target SDK, signing certificate fingerprint, source revision and artifact hashes.

Unity 2019.3 supports Android ARMv7 and ARM64 in principle, but that does not prove the supplied game archive or its plugins are compatible. Validate against the real project.

## Device adaptation without gameplay drift

- Preserve shared movement, physics, collision, timing, animation, camera, obstacle simulation, round rules and course layout.
- Map touch controls to the same gameplay actions as keyboard/controller; input adaptation must not change acceleration, jump force, timing or collision behavior.
- Preserve controller support where supported by the shared input layer.
- Apply safe-area and aspect-ratio handling without covering gameplay or changing course geometry.
- Handle pause/resume, app backgrounding, activity recreation, process death, audio focus loss and graphics-surface recreation without corrupting match state.
- Request only permissions required by implemented features.

## Rendering, memory and performance

- Establish a faithful baseline before changing quality settings.
- Profile CPU, GPU, memory, thermal behavior, loading and frame pacing on physical Android devices.
- Validate actual graphics APIs, shaders, texture formats, compression, render textures, post-processing, particles and video/audio codecs on target GPUs.
- Use measured adaptive quality and safe memory budgets; avoid arbitrary global quality reductions that change the original presentation.
- Test long sessions, repeated round transitions, scene unloading, and asset/audio cleanup.

## Android acceptance and cross-platform parity

Android is accepted only as one member of a release built from the same source/content revision as iOS, Web and PC. Verify:
1. reproducible signed builds for each supported Android ABI;
2. APK/AAB structure, package metadata and native library folders;
3. install and cold launch on compatible 64-bit and 32-bit ARM environments;
4. main menu, settings, input, loading, all confirmed Season 1 rounds, elimination, final, results and return-to-menu;
5. touch/controller behavior against shared input-action tests;
6. pause/resume, backgrounding, process recreation, audio focus and network interruption/reconnect;
7. extended play, memory, frame pacing, thermal and crash behavior;
8. identical source commit and shared content-manifest hash across Android/iOS/Web/PC release artifacts.

A successful CI job or APK compilation alone is not acceptance. Android cannot be marked complete while the other platform builds are based on a different gameplay/content revision.
