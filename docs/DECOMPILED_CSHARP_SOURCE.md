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
