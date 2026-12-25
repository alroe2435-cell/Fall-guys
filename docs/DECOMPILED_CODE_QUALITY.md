# Decompiled C# quality audit

This workflow scans the ILSpy output for Cpp2IL placeholder markers, IL conversion comments, unimplemented stubs and other obvious decompilation warning patterns. It prioritizes core game controller, motor, physics, session, network and overlay files.

It does not decide whether a method is correct. Marker counts are a triage tool; every gameplay-critical method still needs source/binary review and runtime validation.
