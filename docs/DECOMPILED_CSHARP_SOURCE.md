# Decompiled C# source extraction

This workflow takes the Cpp2IL DLLs produced with the dll_il_recovery output format and runs ILSpy 11.3.0.10298 against every recovered assembly.

It emits:
- one decompiled C# project per recovered assembly;
- nested per-type C# files;
- a per-assembly success/failure report;
- a source-file/line/type inventory;
- logs for every assembly.

The source is reconstructed C# generated from recovered IL, not original developer-authored source. Cpp2IL reported 49,781 of 49,784 methods decompiled in the source run, but this does not guarantee semantic equivalence. ILSpy can also emit partial results or error comments. These files are for analysis and porting, not a guaranteed drop-in build.

The workflow decompiles all recovered assemblies from the supplied verified archive. The GitHub repository is public, so the resulting Actions artifact is also publicly downloadable. Only retain or redistribute the decompiled output if you have the rights to do so.


## Workflow status

The C# conversion workflow is now configured to process every recovered DLL using pinned ILSpy 11.3.0.10298 on an Ubuntu runner and to publish a source inventory alongside the decompiled projects. Because the repository is public, its Actions artifact is also publicly downloadable; redistribute the recovered source only if you have the necessary rights.


## Verified C# output (2026-12-25)

The all-assembly ILSpy run completed successfully: [run #51794968399](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51794968399), artifact [fall-guys-decompiled-csharp-source](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51794968399/artifacts/17852391113) (14,463,227 bytes; retained until 2027-01-24).

Inventory results:
- 102 of 102 recovered assemblies processed;
- 9,425 C# source files;
- 2,428,611 source lines;
- 78,507,944 bytes of C# text;
- approximately 13,666 type declarations.

Priority game-code assemblies:
- TheMultiplayerGuys.FGCommon: 1,313 C# files;
- MT.FGClient: 373 C# files;
- Assembly-CSharp-firstpass: 371 C# files;
- Assembly-CSharp: 48 C# files;
- FallGuys.Player.Protocol.Client: 61 C# files;
- FallGuys.Gateway.Protocol.Client: 14 C# files.

The output includes concrete player/physics code such as FallGuysCharacterController, FallGuysCharacterControllerInput, MotorAgent, MotorFunctionMovement, MotorFunctionJump, MotorFunctionDive, MotorFunctionGrab, MotorFunctionRagdoll, PhysicsManager, PhysicsSimulator, GameManager and GameSession. See [the core gameplay code map](CORE_GAMEPLAY_CODE_MAP.md).


## Unity 2019 language compatibility and project references

A second successful run used ILSpy's CSharp7_3 language target, matching the C# language level of the original Unity 2019.3 project. It again produced 9,425 C# files across 102 assemblies, 2,424,205 lines and 80,673,575 bytes. The output projects target net40 and set LangVersion 7.3.

A follow-up workflow update now bundles the 102 recovered reference DLLs alongside the decompiled projects and rewrites each generated project reference path so the source bundle is self-contained. That portable bundle run is pending; the earlier C# 7.3 artifact remains available at [run #51795552983](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51795552983/artifacts/17852496400).
