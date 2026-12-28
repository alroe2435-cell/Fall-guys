# Kudo Season 1 mechanic evidence map

Status: research index only. The active game remains Fall Guys Season 1 Legacy in Godot 4.9-dev1.

## Evidence rules

- Kudo's APK is a separate Unity build with custom `Kudo`, `Kudo.Net`, and `KudoServer` systems. It is a reference implementation, not proof that every rule or constant matches the original Windows release.
- Kudo round-to-scene configuration now cross-references all 25 Season 1 rounds to scene assets in the original 46-scene Windows inventory.
- A cross-build scene link is not proof of complete round behavior. Compare original Unity scenes, prefabs, colliders, rigidbodies, joints, animation data, and serialized component references before treating a mechanic as faithful.
- The source-free ILSpy workflow is intended to emit method signatures, call/member identifiers, numeric constants, and control-flow shape only. It does not publish decompiled source or method-body text.
- No APK is considered a full playable game until round objectives, triggers, movement, elimination/qualification, UI, audio, and online behavior are implemented and tested.

## Round-to-mechanic research map

| Season 1 round | Kudo-side evidence to inspect | Original scene cross-reference | Godot verification target |
|---|---|---|---|
| Dizzy Heights | `KudoServer.Bots.RaceThink` and race obstacle helpers | `Gauntlet_02_01` | Original rotating obstacles, collision and course flow |
| Door Dash | `KudoServer.Bots.DoorDashBuild`, `DoorDashThink` | `DoorDash` | Door break/solid selection, collision and finish logic |
| Fruit Chute | `KudoServer.Bots.RaceThink` and projectile/obstacle helpers | `DodgeFall` | Fruit hazard paths, impact and knockback |
| Gate Crash | `KudoServer.Bots.RaceThink` and gate helpers | `ChompChomp` | Gate timing, moving geometry and collision |
| Hit Parade | `KudoServer.Bots.RaceThink` and obstacle helpers | `Gauntlet_01` | Pendulum/log obstacles, conveyor and finish |
| See Saw | `KudoServer.SeeSaw`: `PlankUnder`, `SurfaceY`, `OnPlank`, `PlankAhead`, `DownPlus`, `DownPlusRate`, `FixedUpdate` | `SeeSaw_variant2` (Kudo cross-check); also compare `SeeSaw_100` | Plank tilt/hinges, player mass, surface projection, momentum |
| Slime Climb | `KudoServer.Bots.RaceThink` and race obstacle helpers | `Lava_02` | Slime rise, hazard volumes, route and elimination |
| The Whirlygig | `KudoServer.Bots.RaceThink` and fan/hammer helpers | `Gauntlet_03` | Fan force, rotating bars, launch/landing |
| Tip Toe | `KudoServer.TipToeInfo`: `Build`, `PathFrom`, `Neighbours`, `Nearest`, `Under`; plus `KudoServer.Bots.TipToeThink` | `TipToe` | Hidden path generation, safe-tile reveal and fall |
| Block Party | `KudoServer.Bots.BlockPartyWalls`, `BlockPartyThink` | `Block_Party` | Wall sequence, gaps, survival timer and elimination |
| Jump Club | `KudoServer.Bots.JumpClubThink` | `JumpClub` | Rotating bar speed, jump timing, fall/elimination |
| Roll Out | `KudoServer.Bots.RollOutThink` | `Tunnel` | Cylinder rotation, platform movement, player balance |
| Perfect Match | `KudoServer.PerfectMatchInfo`: `Setup`, `NewRound`, `Flash`, `TargetShown`, `Stop`; `KudoServer.Directors` | `MatchFall` | Tile memory sequence, reveal timing, fall phase |
| Tail Tag | `KudoServer.Tails`, `KudoServer.Players`, `KudoServer.StartPositions`, bot tail routines | `TailTag` | Tail ownership, grab/range checks, timer and scoring |
| Team Tail Tag | `KudoServer.Tails.PlanPerTeam`, `KudoServer.Teams` | `ConveyorArena` | Team assignment, tail counts and team qualification |
| Royal Fumble | `KudoServer.Tails`, `KudoServer.Round`, bot tail routines | `Arena_01` | Single-tail possession, final timer and winner |
| Egg Scramble | `KudoServer.Teams`, `KudoServer.Balls`, bot egg routines | `EggGrab` | Egg pickup/carry/throw, nest scoring and team totals |
| Fall Ball | `KudoServer.Teams`, `KudoServer.Balls`, bot ball routines | `FallBall` | Ball mass/force, goals, team score and round end |
| Hoarders | `KudoServer.Teams`, `KudoServer.Balls`, bot Hoarders routines | `BallHogs` | Ball ownership zones, team scoring and overtime |
| Jinxed | `KudoServer.Tails`, `KudoServer.Teams`, bot jinx routines | `TeamInfected` | Infection transfer, team state and round elimination |
| Rock 'N' Roll | `KudoServer.RnrBraceProbe`: `Count`, `PushPrefix`, `BeginPostfix`, `Apply`; `KudoServer.Balls`, `KudoServer.Teams` | `RocknRoll` | Group push force, ball movement, obstacle collision and finish |
| Hoopsie Daisy | `KudoServer.Hoops`: `Prepare`, `Place`, `OnThrough`, `Score`, `Watch`, `Respawn`, `Geometry` | `Hoops` | Hoop spawn/score triggers, team totals and respawn |
| Fall Mountain | `KudoServer.Bots.RaceThink`, `KudoServer.Round` | `FallMountain_Hub_Complete` | Crown objective, route hazards and final qualification |
| Hex-A-Gone | `KudoServer.Hex`: `Touched`, `TouchedTile`, `UpdateStates`, `Alive`, `Revive`, `LayerAt`, `TileAt` | `FloorFall` | Tile touch/sink timing, layer transitions and elimination |
| Jump Showdown | `KudoServer.Bots.JumpShowdownThink` and shared jump-bar helpers | `JumpShowdown` | Rotating bars, falling platforms, speed progression and final timer |

## Shared Kudo-side authority systems

- `KudoServer.Round`: finish zones, qualification/elimination, grab handling, deadly checks, and shape loading.
- `KudoServer.Show`: round selection, progression, qualification percentage, timer policy, final-round selection, and level-file hooks.
- `KudoServer.LevelPrep`: round-specific preparation such as Roll Out.
- `KudoServer.StartPositions`: round/team spawn collection and assignment.
- `KudoServer.Teams`, `Tails`, `Balls`, and `Players`: team state, tail possession, ball mass/state, and player queries.
- `KudoServer.Bots`: 728 declared methods, including round-specific AI and a generic race-navigation subsystem.

## Implementation order

1. Complete the original-scene graph comparison for all Kudo-crosschecked Season 1 rounds.
2. Extract source-free Kudo method evidence and identify numeric constants/call relationships.
3. Compare each Kudo mechanic against the original Windows scene graph, prefab components, and source-derived physics.
4. Implement one round at a time in Godot with explicit tests for objective, hazards, scoring, qualification, and elimination.
5. Integrate rounds into the Season 1 show flow only after their individual tests pass.
6. Keep online networking separate until a compatible, tested authority/session implementation exists.
