# Recovered C# compile audit

This workflow tests whether the highest-priority decompiled assemblies can compile as managed libraries against the recovered IL2CPP reference assemblies. It retargets the generated ILSpy projects from executable to library output and adds the .NET Framework 4.0 reference-assemblies package required by the original Unity 2019 project.

It tests the main game-common, client, Assembly-CSharp and protocol assemblies. It uploads logs and result tables only, not additional compiled game binaries.

A successful .NET compile is only a source consistency check. It does not prove Unity Editor import, original runtime behavior, Android/iOS/Web builds, or backend availability.
