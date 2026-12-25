# Cpp2IL ISIL method dump

The C# reconstruction contains explicit placeholders for some unsupported low-level IL patterns. This workflow runs the same pinned Cpp2IL revision with its ISIL output format to preserve lower-level method instruction information for targeted review.

The output is a static intermediate-instruction dump, not original C# source and not a playable build. It is intended to help investigate methods in:
- ClientGameManager
- FallGuysCharacterController
- FallGuysCharacterControllerInput
- MotorAgent and MotorFunctionMovement
- GameManager and GameSession
- physics, networking and round flow classes

The tool is pinned to revision 5dceb929917288f7a956618968da4a9a95e9978f and uses the same verified archive SHA-256. The workflow checks that the ISIL output format is available before attempting the dump.
