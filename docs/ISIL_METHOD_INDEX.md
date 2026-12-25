# Cpp2IL ISIL method index

This workflow scans the full Cpp2IL ISIL dump and creates searchable method-level indices, including native disassembly and ISIL instruction counts. It prioritizes the main game/client, player/physics and protocol assemblies, with a separate round-specific method index.

The output helps locate original method bodies for manual reconstruction when ILSpy's C# output contains Cpp2ILHelpers.NoteDecompilerIssue placeholders.
