# Decompiled C# quality audit

This workflow scans the ILSpy output for Cpp2IL placeholder markers, IL conversion comments, unimplemented stubs and other obvious decompilation warning patterns. It prioritizes core game controller, motor, physics, session, network and overlay files.

It does not decide whether a method is correct. Marker counts are a triage tool; every gameplay-critical method still needs source/binary review and runtime validation.


## Verified quality audit (2026-12-25)

The audit completed successfully: [run #51795431552](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51795431552), artifact [fall-guys-decompiled-code-quality-audit](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51795431552/artifacts/17852516059).

Across 9,425 C# files, 3,325 files contain at least one decompiler marker. The audit counted 167,224 NoteDecompilerIssue markers and 285,555 IL conversion comments. Nineteen high-priority gameplay files have markers. The heaviest hotspots are ClientGameManager.cs (556 issue markers), FallGuysCharacterController.cs (281), ClientGameOverlayViewModel.cs (205), MotorAgent.cs (107), MotorFunctionMovement.cs (68), GameManager.cs (69), and FallGuysCharacterControllerInput.cs (47).

These counts are triage indicators, not direct failure counts. The ISIL dump workflow has been added to inspect lower-level instructions for methods where C# recovery inserted placeholders.
