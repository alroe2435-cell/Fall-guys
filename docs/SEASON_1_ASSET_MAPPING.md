# Original Season 1 round-to-scene and asset evidence

This mapping combines the 46 reconstructed Unity scenes with the deep asset-path and serialized-text scan of the exact `FG_070820.zip` release artifact.

**Evidence rule:** filenames, medal icons, splash screens, intro animations and CMS strings are discovery leads only. They do not prove that a complete playable course or its original rules are present. A round is only confirmed after its scene hierarchy, geometry, objectives, obstacle logic and runtime behavior are validated against the 2020 reference.

## Scene-level candidates

**Update 2026-12-28:** The original Windows-only filename scan below still has 13 direct scene-name candidates. A separate Kudo Android round-config cross-reference now links all 25 launch rounds to scene assets in the original 46-scene inventory after removing the Kudo prefix and applying explicit variant aliases. That is a cross-build scene-asset link, not confirmation of complete original round behavior; see the Kudo cross-reference section below.

| Original Season 1 round | Recovered scene candidate | Current confidence |
|---|---|---|
| See Saw | `FallGuy_SeeSaw_100`, `FallGuy_SeeSaw_variant2` | Strong scene-name match |
| Door Dash | `FallGuy_DoorDash`, `FallGuy_DoorDash_100players` | Strong scene-name match |
| Tip Toe | `FallGuy_TipToe` | Strong scene-name match |
| Block Party | `FallGuy_Block_Party` | Strong scene-name match |
| Jump Club | `FallGuy_JumpClub_01` | Strong scene-name match |
| Tail Tag | `FallGuy_TailTag_2` | Strong scene-name match |
| Fall Ball | `FallGuy_FallBall_5` | Strong scene-name match |
| Jinxed | `FallGuy_Jinxed` | Strong scene-name match |
| Rock 'N' Roll | `FallGuy_RocknRoll` | Strong scene-name match |
| Jump Showdown | `FallGuy_JumpShowdown_01` | Strong scene-name match |
| Egg Scramble | `FallGuy_EggGrab` | Probable; verify objective and team rules |
| Hoopsie Daisy | `FallGuy_Hoops/FallGuy_Hoops_01` | Probable; verify objective and team rules |
| Fall Mountain | `FallGuy_FallMountain_Hub_Complete` | Unverified; hub name does not prove final-course geometry |

The deep scan therefore found 13 scene-name candidates, but only ten were previously classified as direct matches; Egg Scramble and Hoopsie Daisy remain probable, and Fall Mountain is explicitly uncertain.

## Asset-only leads from the original Windows-only scan (no direct round-name path)

| Round | Discovered assets / text evidence | What remains unproven |
|---|---|---|
| Hit Parade | `Sprite/UI_Medal_Icon_HitParade` | Course geometry and obstacles |
| Fruit Chute | Fruit Chute wheel animation, splash/medal sprites and fruit textures | Full course scene, fruit launcher and rules |
| Roll Out | Roll Out splash and medal sprites | Rotating-cylinder course and logic |
| Royal Fumble | Royal Fumble conveyor meshes and medal sprite | Final arena, tail objective and scoring |
| Hex-A-Gone | `ENV_FloorFall_Hexagons_*` materials and `PB_Tile_DY_FloorFall_*` prefabs | Whether this is the original Hex-A-Gone layout/rules; alias `hexagon` is broad and can cause false positives |
| Hoarders | Hoarders intro camera assets and colored ball prefabs | Full team objective, scoring and course |
| Team Tail Tag | Team Tail Tag splash and medal sprites | Team-tail logic, scene and scoring |

## CMS/localization-only leads

The serialized-text scan found the names The Whirlygig, Gate Crash, Slime Climb and Perfect Match in CMS/localization resources, but did not find matching scene or asset paths for those aliases. This is evidence that the strings exist in the exported content, not evidence that the corresponding playable levels are included. Dizzy Heights had no direct matching path or serialized-text hit in this original Windows-only alias scan; the separate Kudo cross-reference now points to the original `Gauntlet_02_01` scene asset.

## Other recovered content

The export also contains scenes such as `FallGuy_WallGuys`, `FallGuy_HighTide_01`, `FallGuy_ChickenChase_01`, `FallGuy_FloorFall`, `FallGuy_Musical_Squares`, `FallGuy_Lava_01`, `FallGuy_Lava_02`, `FallGuy_Treasure_Hunt` and `FallGuy_DodgeFall`. This confirms the reconstructed project is a broader content set, not a clean Season 1-only scene package.

## Next validation gate

For each of the 25 launch rounds, correlate:
1. CMS round identifiers and localization keys;
2. scene and prefab dependency graphs;
3. objective/round configuration assets and component references;
4. geometry, obstacle prefabs, physics materials and animation controllers;
5. original reference footage/gameplay for timing, scoring, qualification and elimination;
6. runtime execution in a compatible Unity project.

Do not invent replacement round rules where original IL2CPP gameplay logic is unavailable. Preserve the source archive and all original asset IDs/hashes.

## Recovered round-specific code evidence

The IL2CPP/Cpp2IL extraction has now exposed original class names for several Season 1 mechanics, including COMMON_SeeSaw, TipToe_Platform/TipToe_RowController, JumpShowdown_PlatformsController, HoopsManager/COMMON_Hoop, RolloutManager, TailTagManager, BlockPartyTrigger, FakeDoorController/RealDoorController and WallGuysSegmentGenerator. Shared team-objective, moving-platform, conveyor and pendulum systems are also present. This evidence narrows the missing round mappings, but a class name alone does not prove which scene uses it. See [Season 1 code evidence](SEASON_1_CODE_EVIDENCE.md).

## Kudo Android round-config cross-reference to the original Windows scene inventory

The extracted Kudo Android KudoContent TextAsset contains 27 round records with explicit round IDs, scene_name values, archetypes, loading-screen names and badge names. Twenty-five records correspond by identity/metadata to the original Season 1 launch roster; two additional records are Wall Guys and Penguin Pursuit.

The following table records Kudo's configured scene name and the matching scene asset name in the verified original Windows AssetRipper inventory. Matching is by removing the Kudo `FallGuy_` prefix and, where required, using explicit variant aliases (for example `ChompChomp_01` → `ChompChomp`). This establishes a cross-build scene-asset match, not proof that Kudo's runtime behavior or round scheduler is identical to the original game.

| Original Season 1 round | Kudo round ID | Kudo scene_name | Original Windows scene asset | Kudo archetype |
|---|---|---|---|
| Block Party | knockout_blockparty | FallGuy_Block_Party | Block_Party | Survival |
| Dizzy Heights | knockout_dizzyheights_opener | FallGuy_Gauntlet_02_01 | Gauntlet_02_01 | Race |
| Door Dash | knockout_door_dash | FallGuy_DoorDash | DoorDash | Race |
| Fall Mountain | knockout_fallmountain_final | FallGuy_FallMountain_Hub_Complete | FallMountain_Hub_Complete | Final |
| Fruit Chute | knockout_fruitchute | FallGuy_DodgeFall | DodgeFall | Race |
| Gate Crash | knockout_gatecrash | FallGuy_ChompChomp_01 | ChompChomp | Race |
| Hit Parade | knockout_gauntlet_01 | FallGuy_Gauntlet_01 | Gauntlet_01 | Race |
| Hex-A-Gone | knockout_hex-a-gone_large | FallGuy_FloorFall | FloorFall | Final |
| Jump Club | knockout_jump_club | FallGuy_JumpClub_01 | JumpClub | Survival |
| Jump Showdown | knockout_jump_showdown | FallGuy_JumpShowdown_01 | JumpShowdown | Final |
| Perfect Match | knockout_perfectmatch | FallGuy_MatchFall | MatchFall | Logic |
| Roll Out | knockout_roll_out | FallGuy_Tunnel_01 | Tunnel | Survival |
| Royal Fumble | knockout_royal_fumble | FallGuy_Arena_01 | Arena_01 | Final |
| See Saw | knockout_seesaw_opener | FallGuy_SeeSaw_variant2 | SeeSaw_variant2 | Race |
| Slime Climb | knockout_slimbclimb | FallGuy_Lava_02 | Lava_02 | Race |
| Tail Tag | knockout_tail_tag | FallGuy_TailTag_2 | TailTag | Hunt |
| Tip Toe | knockout_tip_toe | FallGuy_TipToe | TipToe | Race |
| The Whirlygig | knockout_whirlygig_opener | FallGuy_Gauntlet_03 | Gauntlet_03 | Race |
| Hoarders | round_ballhogs_40_pl_vault | FallGuy_BallHogs_01 | BallHogs | Team |
| Team Tail Tag | round_conveyor_arena | FallGuy_ConveyorArena_01 | ConveyorArena | Team |
| Egg Scramble | round_egg_grab | FallGuy_EggGrab | EggGrab | Team |
| Fall Ball | round_fall_ball_40_pl_vault | FallGuy_FallBall_5 | FallBall | Team |
| Hoopsie Daisy | round_hoops | FallGuy_Hoops_01 | Hoops | Team |
| Jinxed | round_jinxed | FallGuy_TeamInfected | TeamInfected | Team |
| Rock 'N' Roll | round_rocknroll | FallGuy_RocknRoll | RocknRoll | Team |

Additional Kudo records outside the original 25-round launch roster:

| Later round | Kudo round ID | Kudo scene_name | Original Windows scene asset | Kudo archetype |
|---|---|---|---|
| Wall Guys | knockout_wallguys | FallGuy_WallGuys | WallGuys | Race |
| Penguin Pursuit | round_chicken_chase | FallGuy_ChickenChase_01 | ChickenChase | Team |

### How this evidence changes the mapping work

- All 25 Season 1 Kudo round records now cross-reference to one of the 46 original Windows scene assets by exact stem after the Kudo prefix is removed and known variant aliases are applied. This closes the previous filename-only gap for the 13 launch rounds that had no obvious direct match.
- It provides additional Kudo-side corroboration for previously probable matches such as Egg Scramble and Hoopsie Daisy.
- The Kudo scene names now cross-check to original Windows scene assets. Scene graph hierarchy, prefab dependencies, script behavior, and runtime round rules still require validation before a scene is treated as a complete original playable round.
- Fall Mountain remains especially cautious: the Kudo scene name contains "Hub_Complete", so the name alone does not prove the full crown-course scene is represented.
- The Kudo round records use generic-looking values for several gameplay fields, and some final-round booleans do not align with the Final archetype. Do not copy duration, participant limits, qualification values, or final flags as original Season 1 rules without separate verification.
- Kudo's Show class exposes a separate round scheduler and a UseLevelFiles hook. This is evidence of Kudo's implementation strategy, not the original Fall Guys round scheduler.

The original 25-round roster remains unchanged. Kudo round configuration plus the original Windows scene inventory now provides a scene-asset cross-reference for all 25 launch rounds; this does not automatically promote any round to a complete, behavior-verified playable scene.

The Godot structural-preview loader now accepts these Kudo cross-build scene references as a separate evidence path. It labels them `kudo_crossbuild_scene_reference_only`, preserves the original mapping status, and still reports `STRUCTURAL_PREVIEW_BUILT_NOT_PLAYABLE_ROUND`. This allows the original scene geometry for the previously unmatched rounds to be inspected without treating a scene-name cross-reference as a completed playable round.

### See Saw variant comparison result

The latest source-asset conversion compared the original Windows `SeeSaw_100` graph with the Kudo-crosschecked `FallGuy_SeeSaw_variant2` graph. The original graph contains 684 GameObjects, 259 mesh instances, 64 colliders, 22 rigidbodies, 22 hinge joints and 7 lights, with zero unresolved mesh references. The Kudo-crosschecked variant contains 914 GameObjects, 233 mesh instances, 116 colliders, 19 rigidbodies, 19 hinge joints and 5 lights, but currently has 6 unresolved mesh references. The two scenes are structurally different; neither is silently substituted for the other. The conversion pipeline now records the exact missing GUID/file-ID/path for each unresolved reference so the asset export can be repaired instead of weakening the test.

