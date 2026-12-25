# Original Season 1 round-to-scene and asset evidence

This mapping combines the 46 reconstructed Unity scenes with the deep asset-path and serialized-text scan of the exact `FG_070820.zip` release artifact.

**Evidence rule:** filenames, medal icons, splash screens, intro animations and CMS strings are discovery leads only. They do not prove that a complete playable course or its original rules are present. A round is only confirmed after its scene hierarchy, geometry, objectives, obstacle logic and runtime behavior are validated against the 2020 reference.

## Scene-level candidates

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

## Asset-only leads (no confirmed matching scene path)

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

The serialized-text scan found the names The Whirlygig, Gate Crash, Slime Climb and Perfect Match in CMS/localization resources, but did not find matching scene or asset paths for those aliases. This is evidence that the strings exist in the exported content, not evidence that the corresponding playable levels are included. Dizzy Heights currently has no matching path or serialized-text hit in this scan.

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
