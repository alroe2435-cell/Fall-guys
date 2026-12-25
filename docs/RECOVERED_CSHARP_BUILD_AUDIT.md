# Recovered C# compile audit

This workflow tests whether the highest-priority decompiled assemblies can compile as managed libraries against the recovered IL2CPP reference assemblies. It retargets the generated ILSpy projects from executable to library output and adds the .NET Framework 4.0 reference-assemblies package required by the original Unity 2019 project.

It tests the main game-common, client, Assembly-CSharp and protocol assemblies. It uploads logs and result tables only, not additional compiled game binaries.

A successful .NET compile is only a source consistency check. It does not prove Unity Editor import, original runtime behavior, Android/iOS/Web builds, or backend availability.


## Verified compile audit (2026-12-25)

The net48 compile check completed and uploaded [fall-guys-recovered-csharp-build-audit](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51796471924/artifacts/17852018641). All 9 selected projects restored successfully, but **0 of 9 compiled successfully**.

The main blockers are not simply missing framework packages. The recovered C# includes invalid pointer/reference conversions and decompiler-generated expressions such as invalid `ref` terms; some backing fields/constructors were not reconstructed correctly, and several projects contain IL2CPP-specific pointer patterns. The log identifies errors in TheMultiplayerGuys.FGCommon (including third-party FinalIK/Decal code and MotorFunctionPlayerGrab) and MT.FGClient/Assembly-CSharp.

This confirms that the decompiled C# source is an analysis/reconstruction input, not a ready-to-build Unity project. The recovered IL DLLs and ISIL dump remain the more complete sources of method behavior; critical C# files must be repaired or replaced by verified implementations before a Unity build.
