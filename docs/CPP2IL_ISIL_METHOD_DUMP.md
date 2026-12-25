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


## Verified ISIL dump (2026-12-25)

The ISIL workflow completed successfully: [run #51795376076](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51795376076), artifact [fall-guys-cpp2il-isil-method-dump](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51795376076/artifacts/17852003720) (76,022,490 bytes compressed; 457,374,775 bytes uncompressed; 11,166 text files).

The dump contains native x64 disassembly plus Cpp2IL ISIL for individual methods. For example, ClientGameManager's HandleServerStartGame, HandleServerEndRound, HandleServerRoundResults, ProcessSpawnQueue, SetupGameplayCameras, SetPhysicsPaused and StepPhysics are represented as method blocks. The StepPhysics block directly calls ClientGameSession.StepPhysicsDuration and ClientGameSession.StepPhysics. ProcessSpawnQueue includes the distinct network-object creation paths for player, NPC and compound objects. This lower-level evidence is intended to resolve the remaining C# decompiler placeholders.
