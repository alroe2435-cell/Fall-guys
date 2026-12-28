# Project Kudo — public technical evidence and comparison

Research date: 2026-12-25

## What is publicly supported

Project Kudo's public account announced that OG Fall Guys was intended to become playable on PC, iOS, Android and browser, with the creator working toward all platforms connecting to one server:
- Project Kudo public announcement: https://x.com/kudofg/status/2134999189256049009
- Project Kudo account: https://x.com/kudofg
- Project Kudo closed-beta video: https://www.youtube.com/watch?v=FpN_xjG1FP4

These are evidence of an active OG Fall Guys multi-platform effort and a closed-beta test. They are not a technical disclosure of the client implementation.

## What has not been verified

The public material located for this research does not establish:
- whether Kudo uses an original compatible PC client, a newly authored Unity client, a browser-native client, or a combination;
- whether it reuses any specific original Fall Guys build or source revision;
- how its Android/iOS/browser rendering and input layers are implemented;
- whether the client is byte-for-byte or code-identical to a historical official client;
- whether its server implements the original production service protocol or a separate private-server protocol;
- whether the same client implementation is used across every target.

No public Kudo source repository or implementation documentation was identified in the searches performed. Absence from these searches is not proof that no private or unpublished implementation exists.

## Why Kudo does not prove this archive can be directly converted

The current project archive `FG_070820.zip` is a Windows Unity IL2CPP player build. It contains Windows executable/native components, Unity serialized resources and IL2CPP metadata, but not an editable Unity project, original C# source, Android/iOS/Web player payloads, or backend source.

A multi-platform project can be technically possible while a particular Windows player archive remains insufficient for direct conversion. The missing platform-specific runtime code, build configuration, input/lifecycle integration and online service implementation do not appear simply by renaming Windows binaries.

Kudo's public progress therefore proves that a multi-platform OG Fall Guys effort is being pursued. It does **not** prove that Kudo converted this project's exact archive directly, nor does it disclose a method that can safely or accurately be copied from public evidence.

## What would establish one-to-one fidelity

For this project, a claim of one-to-one fidelity requires verifiable evidence for:
1. original client/build lineage and the exact Season 1 content revision;
2. complete menu/settings and round roster coverage;
3. matching player movement, physics, animation state, camera and collision behavior;
4. matching course geometry, obstacle timing, scoring and round-state transitions;
5. matching audio/UI events and results flow;
6. Android, iOS, Web and PC runtime tests against the same shared source/content revision;
7. documented online behavior, including whether the service is a private server and what compatibility is actually supported.

Screenshots or a successful boot alone cannot establish these properties.

## Project decision

Keep the original 2020 Season 1 target and the one-to-one acceptance bar. Continue treating the Windows archive as immutable evidence. Do not substitute a cheap clone or claim the Kudo implementation details are known. The next engineering dependency remains an authorized editable source/project or equivalent platform development package, plus verifiable reference behavior for the systems that must match.

## Newly available local APK evidence (2026-12-28)

A user-provided extracted Android package, ProjectKudo.zip, is now attached to the Fun release. Its SHA-256 was verified against the release asset metadata. The first-pass inventory confirms a Unity IL2CPP Android build with a large data.unity3d payload, ARM64 and ARMv7 libil2cpp.so binaries, global-metadata.dat, 127 managed assembly names, Fall Guys/Catapult protocol assemblies, Kudo-specific initialization symbols, and 50 FMOD banks.

This changes the evidence position: we now have a concrete Kudo Android binary to analyze, rather than relying only on public posts and videos. It still does not reveal Kudo's complete method by itself. The package is an extracted APK payload, not an editable Unity project or original C# source. Detailed evidence and limitations are recorded in PROJECT_KUDO_ARCHIVE_ANALYSIS.md. Unity serialized-object parsing, IL2CPP metadata recovery, and exact FMOD bank comparison are separate ongoing investigations; no results from those deeper stages should be treated as verified until their artifacts are reviewed.

The project decision remains unchanged: Fall Guys Season 1 Legacy in Godot 4.9-dev1. Kudo's package is an additional research source, not a reason to switch engines or expand season scope.

### Deeper analysis update

The Android data.unity3d payload was parsed into 210,015 Unity serialized objects. Cpp2IL's Android APK handler identified Unity 2021.3.45f2 and produced 108 managed DLL outputs, reporting 59,041/59,041 methods decompiled. Three oversized methods were skipped for analysis, including KudoServer.Bots.RaceThink. A targeted ILSpy pass is extracting only the Kudo level-loading, show-flow, reward, bot, and Photon Fusion networking types with string literals and credentials redacted. The project remains Season 1 in Godot; this evidence is being used to improve reconstruction accuracy, not to change the engine or season scope.

### Kudo gameplay-logic discovery

The expanded IL2CPP symbol inventory exposes KudoServer implementations for See Saw, Hex, Hoops, Perfect Match, Tip Toe, Rock 'N' Roll push probing, generic round qualification/elimination, team/tail planning, spawn positions, and a 728-method bot AI class with round-specific routines for many Season 1 modes. This is a stronger reference than the initial asset-only comparison. The project is adding a source-free ILSpy method-evidence pass (signatures, calls, numeric constants, control-flow shape only) so relevant mechanics can be ported into Godot without publishing decompiled source. Kudo-specific behavior remains a reference to verify against the original Windows assets.

