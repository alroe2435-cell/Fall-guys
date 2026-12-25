# Original Season 1 round-to-scene mapping

This mapping compares the historical 25-round launch roster in [SEASON_1_ROUND_ROSTER.md](SEASON_1_ROUND_ROSTER.md) with the 46 scene assets reconstructed from `FG_070820.zip`.

**Important:** A name-level match is evidence that a candidate scene exists, not proof that its gameplay is identical to the 2020 launch version. The 46 exported scenes include boot/menu/utility content and rounds outside the original 25-round roster.

## Candidate scene matches

| Original Season 1 round | Recovered scene candidate | Evidence status |
|---|---|---|
| See Saw | `FallGuy_SeeSaw_100`, `FallGuy_SeeSaw_variant2` | Direct name match |
| Door Dash | `FallGuy_DoorDash`, `FallGuy_DoorDash_100players` | Direct name match |
| Tip Toe | `FallGuy_TipToe` | Direct name match |
| Block Party | `FallGuy_Block_Party` | Direct name match |
| Jump Club | `FallGuy_JumpClub_01` | Direct name match |
| Tail Tag | `FallGuy_TailTag_2` | Direct name match |
| Fall Ball | `FallGuy_FallBall_5` | Direct name match |
| Jinxed | `FallGuy_Jinxed` | Direct name match |
| Rock 'N' Roll | `FallGuy_RocknRoll` | Direct name match |
| Jump Showdown | `FallGuy_JumpShowdown_01` | Direct name match |
| Egg Scramble | `FallGuy_EggGrab` | Probable internal-name match; verify objective and team rules |
| Hoopsie Daisy | `FallGuy_Hoops_01` | Probable internal-name match; verify objective and team rules |

## Not directly mapped by a scene name

The following launch rounds have no obvious matching scene name in the 46-scene export. This does **not** prove their assets are absent; they may be represented by differently named scenes, prefabs, or shared content and require a deeper asset-reference search.

- Hit Parade
- Dizzy Heights
- The Whirlygig
- Gate Crash
- Fruit Chute
- Slime Climb
- Roll Out
- Perfect Match
- Hoarders
- Team Tail Tag
- Fall Mountain
- Royal Fumble
- Hex-A-Gone

`FallGuy_FallMountain_Hub_Complete` exists, but its name alone is insufficient to classify it as the original Fall Mountain final course.

## Content outside the launch roster

The same export contains scene names such as `FallGuy_WallGuys`, `FallGuy_HighTide_01`, `FallGuy_ChickenChase_01`, `FallGuy_FloorFall`, `FallGuy_Musical_Squares`, `FallGuy_Lava_01`, `FallGuy_Lava_02`, `FallGuy_Treasure_Hunt`, and `FallGuy_DodgeFall`. These do not appear in the verified 25-round original Season 1 launch roster.

Therefore the supplied archive is **not a clean Season 1-only scene package**. It contains a broader content set. The exact game build lineage and which assets correspond to the requested 2020 Season 1 target still need to be established.

## Next verification

For each candidate, inspect the scene hierarchy, referenced prefabs, objective/round configuration assets, and script/component links. Compare geometry, obstacle placement, rules, round timing and finish/elimination behavior against the 2020 reference. Do not mark a round complete based only on a filename.
