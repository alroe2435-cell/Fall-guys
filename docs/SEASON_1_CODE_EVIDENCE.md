# Season 1 round code evidence

This map uses class/file names found in the recovered C# assemblies. A named class is evidence of an original mechanic, but it does not prove that the class belongs to a particular round unless scene/prefab references or runtime behavior confirm the connection.

## Strong round/mechanic matches

| Season 1 round or mechanic | Recovered original classes | Evidence strength |
|---|---|---|
| See Saw | COMMON_SeeSaw.cs | Direct name and mechanic match |
| Tip Toe | TipToe_Platform.cs, TipToe_PlatformShakeController.cs, TipToe_RowController.cs | Direct name and mechanic match |
| Jump Showdown | JumpShowdown_Platform.cs, JumpShowdown_PlatformsController.cs | Direct name and mechanic match |
| Hoopsie Daisy / hoop objectives | HoopsManager.cs, HoopSlot.cs, COMMON_Hoop.cs | Direct hoop mechanic; round assignment needs scene confirmation |
| Roll Out | RolloutManager.cs | Direct name and mechanic match |
| Tail Tag / Royal Fumble | TailTagManager.cs, TailTagAccessory.cs, TailTagBotAI.cs | Direct tail-tag mechanic; distinguish team Tail Tag from Royal Fumble using round data |
| Block Party | BlockPartyTrigger.cs, BlockPartyBotAI.cs | Direct name and mechanic match |
| Door / fake-door mechanics | FakeDoorController.cs, FakeDoorFixerUpper.cs, FakeDoorCollisionVFX.cs, RealDoorController.cs, COMMON_FakeDoorRandomiser.cs | Direct door mechanic; map to Door Dash/Gate Crash only after prefab/scene linkage |
| Team-objective scoring | TeamQualificationObjectsScoreTracker.cs, COMMON_TeamQualificationObject.cs, COMMON_TeamQualificationObjectTrigger.cs, PlayerTeamManager.cs, TeamZone.cs | Strong team-round systems; not enough alone to assign Egg Scramble vs Hoarders |
| Wall Guys | WallGuysSegmentGenerator.cs, WallGuyCogsRotator.cs | Direct name/mechanic match |
| Floor fall platforms | FloorFall_FallingPlatform.cs | Direct falling-platform mechanic; round assignment needs scene confirmation |
| Fall Ball | FallBall_ScoreAudio.cs | Round-named audio class only; not proof of complete scoring/goal logic |

## Shared obstacle and physics systems

- COMMON_ConveyorBelt.cs
- COMMON_Pendulum.cs
- COMMON_PendulumBumper.cs
- COMMON_MovingPlatform.cs
- PlatformRotator.cs
- AimSwing.cs
- RealDoorController.cs
- PhysicsManager.cs
- PhysicsSimulator.cs

These are reusable mechanics and may be referenced by multiple rounds. They must be correlated with the actual scene/prefab graph before assigning them to a specific round.

## AI and test support

- EggGrabBotAI.cs
- DoorRushBotAI.cs
- TailTagBotAI.cs
- BlockPartyBotAI.cs

These files show round-specific AI/test support, not necessarily the complete production objective manager.

## Remaining round-specific gaps

The current recovered class-name evidence does not yet prove complete rule/controller mappings for Hit Parade, Dizzy Heights, The Whirlygig, Gate Crash, Fruit Chute, Slime Climb, Perfect Match, Hoarders, Fall Ball scoring, Fall Mountain, Hex-A-Gone or all team variants. Some may be configured through CMS data, shared systems, scene objects or server-side logic rather than a single round-named class.

## Next mapping pass

1. Extract each scene's and prefab's MonoBehaviour class identifier and script GUID.
2. Join those identifiers to MT.FGClient and TheMultiplayerGuys.FGCommon C# types.
3. Use CMS/round configuration assets to connect scene IDs, objectives, round pools and server messages.
4. Validate each round's start, objective, qualification/elimination and end sequence against recovered code and runtime behavior.


## Method-level round logic recovered

The ISIL method index now contains 250 round-specific method candidates. Examples include:
- Hoops: COMMON_Hoop.PlayEnter, PlayExit, ShowTeamVFX, OnEnterSensor and OnExitSensor;
- Door mechanics: COMMON_FakeDoorRandomiser.CreateBreakableDoors, NetSerialise and NetDeserialise;
- Egg Scramble support: EggGrabBotAI.FindEggToTarget, MoveToEgg, MoveToNest and DropEggInNest;
- Tail Tag: TailTagBotAI.ThinkChasing, ThinkFleeing and target-selection methods;
- Block Party: BlockPartyTrigger.FixedUpdate and BlockPartyBotAI.TryJumpDiveOverJump/MoveRandomly.

These methods have native disassembly and ISIL rows available for inspection. The round-to-scene assignment still needs the new prefab/scene class-identifier crosswalk and, ultimately, runtime validation.
