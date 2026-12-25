# Porting roadmap — Android first, then the other platforms

## Agreed platform order

1. **Android first.** Do not begin iOS, Web, or PC port builds until the Android version has passed the acceptance checks below.
2. Android release builds must include both Unity Android ABIs:
   - `arm64-v8a` (64-bit ARM)
   - `armeabi-v7a` (32-bit ARM)
3. After Android is proven to install, launch, enter gameplay, complete a round, reconnect, and resume reliably, begin the iOS, Web, and PC platform work from the same authorized source baseline.
4. Shared multiplayer/cross-play and server work must be designed against the original game's protocol and authorized backend materials; do not claim compatibility until tested.

## Android acceptance gate

An Android milestone is complete only when all of these are evidenced:

- A reproducible release build is produced from the authorized Unity project/source.
- The APK contains native libraries for both `arm64-v8a` and `armeabi-v7a`.
- Install and cold-launch tests pass on a 64-bit ARM device.
- Install and cold-launch tests pass on a 32-bit ARM device or a validated 32-bit ARM test environment.
- Main menu, settings, matchmaking, loading, gameplay, results, and return-to-menu are exercised.
- Pause/resume, app backgrounding, network interruption, and reconnect are tested.
- Logs show no fatal native crash, missing asset, or unsupported ABI error.
- The tested APK's SHA-256 is recorded with the test report.

A build that merely compiles is not a passing Android milestone.

## Required source and rights

The currently audited input is a Windows Unity IL2CPP player archive, not an editable Unity project. The repository audit found no `Assets/`, `ProjectSettings/`, `Packages/`, original C# source, Android native player libraries, or backend implementation in that archive.

The Windows `GameAssembly.dll`, `UnityPlayer.dll`, and IL2CPP metadata cannot be relabeled into Android libraries. The actual Android port requires the authorized Unity project/source and platform dependencies, or equivalent authorized development materials from the rights holder. Do not fabricate missing source, server code, or platform binaries.

## Latest verified archive inventory (2026-12-25)

The successful read-only catalog run is [GitHub Actions run #2](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51779359319). It validated the ZIP and cataloged 262 files. The catalog reports:

- 128 Unity asset/resource files (`.assets` and `.ress`).
- 50 audio-bank files.
- 10 binary files, including the Windows executable and Windows x86_64 plug-ins.
- 10 configuration files and 1 image/texture candidate.
- Paths contain numbered `level0` through `level45`-style entries, but path names alone do not establish which playable rounds they represent or prove that all Season 1 rounds are present.
- The archive hash remains `8b7a12344d002f921152d06f2d4a9f67a61630139695464ef515d5896586f874`.

This improves the inventory, not the platform readiness: the archive still has no Android `.so` libraries, no `arm64-v8a` or `armeabi-v7a` payload, no editable Unity project/source tree, and no backend implementation. The catalog artifact is named `fall-guys-resource-catalog` and is attached to run #2.

## Current automation scope

GitHub Actions currently inventories the supplied archive and creates a read-only resource catalog. Those workflows are analysis jobs, not game builds or runtime tests. Android build/test workflows can be added once the authorized Unity project and required dependencies are available.

## Later platform gate

Only after the Android acceptance gate passes should the project move to:
- iOS device build and lifecycle validation.
- Web build, browser compatibility, and performance validation.
- PC build and regression validation.
- Cross-platform account, matchmaking, party, and gameplay interoperability tests.

## Android source preflight — latest result (2026-12-25)

The automatic [Android Source Preflight run #1](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51782785762) completed successfully and uploaded the `android-source-preflight` report. The workflow itself passed, but the Android source-readiness gate correctly returned **BLOCKED**:

- ZIP integrity: PASS; 262 files inspected.
- Editable Unity project markers: all absent (`Assets/`, `ProjectSettings/`, and `Packages/manifest.json`).
- C# source files: 0.
- Android native libraries: 0.
- Required Android ABIs: both absent (`arm64-v8a` and `armeabi-v7a`).
- Windows IL2CPP player: detected.

The exact archive hash matched the earlier inventory: `8b7a12344d002f921152d06f2d4a9f67a61630139695464ef515d5896586f874`. The report artifact is [available from run #1](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51782785762).

**Next dependency:** an authorized editable Unity project with its source and Android build support for both ABIs. Until that input exists, producing an APK from this Windows-only IL2CPP archive would be misleading. This preflight is read-only; it does not execute, decompile, or modify protected binaries, and a successful workflow run is not a game build or runtime acceptance.

## Android implementation specification

The concrete Android configuration, device adaptation, rendering/performance work, and acceptance sequence are recorded in [docs/ANDROID_PORT_SPEC.md](ANDROID_PORT_SPEC.md). It is a preparation specification, not evidence of an Android build. Unity 2019.3 supports ARMv7 and ARM64 in principle, but each game's plugins and assets still require validation against the actual authorized project.

## Legacy asset reconstruction map

The archive's confirmed asset groups, named Wwise audio banks, system-to-evidence matrix, implementation work breakdown, and completion definition are recorded in [docs/LEGACY_ASSET_MAP.md](LEGACY_ASSET_MAP.md). This is an evidence-based reconstruction blueprint; it does not claim a playable build or bypass the missing-source gate.

## Original Season 1 round roster

The verified launch-era 2020 roster contains 25 rounds: 9 Race, 5 Survival, 7 Team, and 4 Final. The round-by-round implementation checklist and source distinction from the later 2022 Free for All Season 1 are in [docs/SEASON_1_ROUND_ROSTER.md](SEASON_1_ROUND_ROSTER.md).
