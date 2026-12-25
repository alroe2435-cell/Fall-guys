# Core gameplay code map

This map is based on the verified Cpp2IL + ILSpy output artifact, not on guessed class names.

## Main game/client flow

Assembly: MT.FGClient

- FGClient/ClientGameManager.cs — client-side game manager and server message handlers. Contains round start/end/results, player spawn, spawn queue, player finish/qualification, gameplay camera setup, input/grab toggles, and physics pause/step methods.
- FGClient/ClientGameOverlayViewModel.cs — in-game HUD, objectives, timer/countdown, qualification progress, team score, spectator state and menu alerts.
- GameStateEvents.cs — game-state event definitions.
- MainMenuManager.cs / StateMainMenu.cs / StateMatchmaking.cs — menu and matchmaking states.
- FGClient/PlayerUtils.cs — player helper methods.
- Prefab_UI_Lobby and Prefab_UI_Round_Reveal_Carousel types — lobby and round reveal UI controllers.

## Player movement, animation and physics

Assembly: TheMultiplayerGuys.FGCommon

- FallGuysCharacterController.cs — primary Fall Guys character controller.
- FallGuysCharacterControllerInput.cs — player input mapping.
- FG/Common/Character/MotorSystem/MotorAgent.cs — character motor state/task orchestration.
- MotorFunctionMovement.cs, MotorFunctionJump.cs, MotorFunctionDive.cs, MotorFunctionGrab.cs, MotorFunctionRagdoll.cs, MotorFunctionMantle.cs — individual movement and action systems.
- PhysicsManager.cs and PhysicsSimulator.cs — physics coordination/simulation.
- FG/Common/GameManager.cs and FG/Common/GameSession.cs — common game lifecycle/session and physics stepping.
- FG/Common/Character/CharacterControllerData.cs — controller configuration/data.

## Multiplayer and synchronized simulation

Assembly: TheMultiplayerGuys.FGCommon plus protocol/client assemblies

- FG_NetworkManager.cs, FG_NetworkGame.cs, UnityNetworkMessageHandler.cs;
- MPGNetMotorAgent.cs, MPGNetMotorAgentStateReceiver.cs, NetMotorAgentStateSnapshot.cs;
- NetworkTimeManager.cs, NetworkAwareSerialisation.cs, NetworkAwareCompoundObject.cs;
- FallGuys.Player.Protocol.Client and FallGuys.Gateway.Protocol.Client contain client protocol DTOs/messages and service contracts.

## Original serialized UI prefabs

The whole-project prefab graph identifies:
- Assets/Resources/MainMenuCanvas.prefab
- Assets/Resources/PB_UI_InGameMenu.prefab
- Assets/Resources/Prefab_UI_Client_Game_Overlay.prefab
- Assets/Resources/PB_UI_Playing.prefab
- Assets/Resources/PB_UI_SharedOverlay.prefab
- Assets/Resources/Prefab_UI_Menu_Options.prefab
- Assets/Resources/Prefab_UI_Character_Customiser.prefab
- Assets/Resources/mainmenuscreens/Menu_Screen_Lobby.prefab
- Assets/Resources/mainmenuscreens/Menu_Screen__Main.prefab
- Assets/Resources/mainmenuscreens/Menu_Screen__Settings.prefab

## Decompiler quality: critical caveat

Cpp2IL recovered IL for 49,781 of 49,784 methods, but its generated C# includes placeholders for certain unsupported/unmanaged IL patterns. Counts below are occurrences of Cpp2ILHelpers.NoteDecompilerIssue and IL_ instruction comments in the current output, not counts of failed methods:

| File | NoteDecompilerIssue | IL comments |
|---|---:|---:|
| ClientGameManager.cs | 556 | 1,133 |
| FallGuysCharacterController.cs | 281 | 588 |
| ClientGameOverlayViewModel.cs | 205 | 319 |
| MotorAgent.cs | 107 | 194 |
| MotorFunctionMovement.cs | 68 | 178 |
| GameManager.cs | 69 | 149 |
| FallGuysCharacterControllerInput.cs | 47 | 101 |
| GameSession.cs | 37 | 47 |
| MotorFunctionGrab.cs | 18 | 28 |
| PhysicsSimulator.cs | 15 | 21 |
| MotorFunctionJump.cs | 4 | 21 |
| MotorFunctionRagdoll.cs | 5 | 11 |
| PhysicsManager.cs | 5 | 12 |
| MotorFunctionDive.cs | 0 | 0 |

Some simple methods, such as ClientGameManager.SetPhysicsPaused and StepPhysics, decompile cleanly. Other important methods still contain placeholders, so no claim of fully reconstructed gameplay behavior is made.

## Next engineering pass

1. Correlate each prefab MonoBehaviour script reference with the matching decompiled assembly/type and identify the scripts attached to core player, UI, obstacles and round prefabs.
2. Audit the methods with the most decompiler placeholders; use Cpp2IL ISIL/native disassembly for the remaining critical methods.
3. Recover the exact round-specific objective, obstacle and win/elimination flows from the original types and serialized assets.
4. Only then assemble the reconstructed Unity project and run editor/build/runtime validation. Keep the original movement, physics, levels, UI and round rules; only lighting/shadow quality may be reduced if platform compatibility demands it.


## Lower-level instruction evidence

The full [ISIL dump](CPP2IL_ISIL_METHOD_DUMP.md) now contains native disassembly and intermediate instructions for the core methods. It confirms the ClientGameManager method blocks and shows StepPhysics forwarding to ClientGameSession.StepPhysicsDuration and StepPhysics. ProcessSpawnQueue includes separate player/NPC/compound network-object creation paths. This gives us a concrete way to reconstruct the methods that contain Cpp2IL C# placeholders rather than guessing their behavior.
