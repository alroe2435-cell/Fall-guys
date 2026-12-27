# Player controller reconstruction evidence

This document records behavior that can be tied to the recovered Windows x64 IL2CPP client. It is an implementation reference for the integrated Unity reconstruction, not replacement gameplay code and not a claim that these methods have been runtime-validated.

## Provenance

- Source archive: `FG_070820.zip`, SHA-256 `8b7a12344d002f921152d06f2d4a9f67a61630139695464ef515d5896586f874`.
- Decompiled source artifact: workflow run `51795829595`, artifact `fall-guys-decompiled-csharp-source`.
- Native/ISIL method dossier: workflow run `51997932212`, artifact `fall-guys-core-gameplay-method-dossiers`.
- Relevant recovered types:
  - `FG.Common.FallGuysCharacterController`
  - `FG.Common.Character.MotorFunctionMovement`
  - `FG.Common.Character.MotorFunctionJump`
  - `FG.Common.Character.MotorFunctionDiveStateDive`
  - `FG.Common.Character.MotorFunctionGrab`
  - `FG.Common.Character.MotorSystem.MotorAgent`

## Verified method-level behavior

### Movement state and velocity

- `MotorFunctionMovement.CanMove()` delegates to `CanGoToState(_moveActiveStateID)`; it is a state/resource permission check, not simply an input-enabled boolean.
- `MaxSpeed` and `TurnSpeed` use the character data's `normalMaxSpeed` and `normalTurnSpeed` when no applicable override is selected. The decompiled property contains unresolved collection access for the override path; that path must be recovered from native evidence before implementation.
- `GetTargetVelocity(direction, speed, maintainOriginalYVelocity)` branches on grounded state. The grounded branch projects desired movement onto the current surface plane using the surface normal; the airborne branch handles horizontal movement separately. When requested, the original rigidbody Y velocity is preserved.
- `ApplyNormalMovement` derives speed from `MaxSpeed * inputMagnitude`, gets a target velocity, obtains an input-dependent velocity scale curve, and routes through `UpdateVelocity`.
- `UpdateVelocity` and `DetermineNewVelocity` incorporate surface velocity and acceleration modifiers and a velocity scale curve. Do not replace this with a generic constant-speed controller.

### Jump

- `MotorFunctionJump.CanJump()` first checks whether the jump lift-off state can be entered.
- The grounded jump window uses `CharacterControllerData.groundedJumpTimeTolerance` against `FallGuysCharacterController.TimeSinceGrounded`; `TemporarilyDisableJumpBuffer` can suppress the buffered jump path.
- The final slope gate compares the angle against `MaxSlopeIncline`, using the last surface normal.
- `JumpForce` selects `CharacterControllerData.jumpForce` normally and `grabbedJumpForce` when the character is in the being-grabbed motor state. These are serialized/runtime data values; do not invent constants.

### Dive

- `MotorFunctionDiveStateDive.Begin` triggers the dive animation, disables movement surface modifiers, clears the dive task request, and sets the ragdoll custom center-of-mass Y to `0.65`.
- For a locally controlled character, dive entry changes rigidbody collision detection to `ContinuousDynamic`.
- The dive force phase begins only after `CharacterControllerData.diveApplyForceAfterTime`.
- Dive steering reads `diveCurveTurnSpeed` and `diveRotationCurve`; the method also uses movement task direction and rigidbody state.
- The dive state enters its landing state only when touching ground and active for more than `0.2` seconds.
- `End` resets the dive animation and re-enables surface modifiers. If the next state is not the dive-land state, it also triggers the land animation and resets the custom center-of-mass Y to zero.

### Grab

- `MotorFunctionGrab.CanPerformGrabAction` is false while a grab action is already active; otherwise it is available only when the grab cooldown timer is no longer positive.
- Changing `IsPerformingGrabAction` sets the cooldown timer from `CharacterControllerData.grabCooldown`.
- `OnUpdate` decreases the cooldown by `Time.deltaTime`.
- Target validity also depends on the game-state view, grab target and target validator; the decompiled implementation contains unresolved calls, so target-selection details remain open.

## Reconstruction constraints

- These methods operate inside the original motor-function/state/resource architecture. A replacement that moves a Rigidbody directly while bypassing `MotorAgent`, state arbitration, animation and network snapshots is not equivalent.
- Cpp2IL output includes unresolved IL patterns and invalid decompiler reconstructions. Treat the statements above as narrow method facts, not proof that the entire decompiled class compiles.
- Values such as jump force, grab cooldown, dive delay, dive curves, surface modifiers and speed curves must be recovered from the original serialized `CharacterControllerData` and related assets.
- Native disassembly/ISIL must be consulted wherever decompiled control flow is marked unresolved.
- No replacement controller is considered complete until it is integrated with the original character rig, animation controller, camera, collision setup, network state replication and full round lifecycle, then validated in Unity runtime.
