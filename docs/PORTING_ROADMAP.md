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

## Current automation scope

GitHub Actions currently inventories the supplied archive and creates a read-only resource catalog. Those workflows are analysis jobs, not game builds or runtime tests. Android build/test workflows can be added once the authorized Unity project and required dependencies are available.

## Later platform gate

Only after the Android acceptance gate passes should the project move to:
- iOS device build and lifecycle validation.
- Web build, browser compatibility, and performance validation.
- PC build and regression validation.
- Cross-platform account, matchmaking, party, and gameplay interoperability tests.
