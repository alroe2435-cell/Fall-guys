# Original Fall Guys Season 1 (2020) — round roster

This roster refers to the **original 2020 Fall Guys: Ultimate Knockout Season 1**, not the later 2022 free-to-play relaunch that reused the Season 1 label.

## Verified 25-round roster

The original Fall Guys channel's August 2020 Season 1 gameplay playlist enumerates the complete launch roster by category. The roster below follows that historical grouping.

### Race — 9
1. Hit Parade
2. See Saw
3. Door Dash
4. Dizzy Heights
5. The Whirlygig
6. Gate Crash
7. Fruit Chute
8. Slime Climb
9. Tip Toe

### Survival — 5
1. Roll Out
2. Block Party
3. Perfect Match
4. Jump Club
5. Tail Tag

### Team — 7
1. Fall Ball
2. Jinxed
3. Hoarders
4. Rock 'N' Roll
5. Egg Scramble
6. Team Tail Tag
7. Hoopsie Daisy

### Final — 4
1. Fall Mountain
2. Royal Fumble
3. Hex-A-Gone
4. Jump Showdown

**Roster total: 25 rounds (9 Race + 5 Survival + 7 Team + 4 Final).**

## Per-round implementation checklist

Each round must eventually have its own verified record containing:
- scene/asset dependency evidence (not inferred from a numbered Unity level filename);
- starting player count and qualification/elimination rules, verified from historical gameplay;
- complete course/object layout or arena bounds;
- movement, collision, obstacle timing and reset behavior;
- scoring or survival conditions;
- camera and spectator behavior;
- UI and audio event references;
- mobile control suitability and safe-area checks;
- a reproducible test proving the round can start, play, resolve and return to the match flow.

## Implementation grouping

| Group | Required gameplay family | Round-specific differences that must not be flattened |
|---|---|---|
| Race | Third-person traversal, finish/qualification, fall/reset | Course geometry, obstacle motion, checkpoints, slime hazards, hidden-path logic and finish conditions. |
| Survival | Timed arena survival or timed objective | Rotating cylinders, moving walls, memory/tile rules, jump beams, and tail ownership are distinct mechanics. |
| Team | Team assignment, scoring/objectives, timer and team elimination | Ball physics, egg carrying, zone scoring, grabbing/tagging and ring scoring must be implemented as separate objective systems. |
| Final | Last-player or crown-win condition | Crown race, tail possession, disappearing hex tiles and rotating-beam/platform survival are distinct final rules. |

## Evidence and confidence

- **High confidence — roster and category names:** the original Fall Guys YouTube channel's August 2020 gameplay description explicitly lists all 25 Season 1 rounds under Race, Survival, Team and Final.
- **Corroborating historical reference:** contemporary August 2020 level guides describe the same launch-era round pool and gameplay categories.
- **Not established:** the current Windows archive's numbered `level0`–`level45` files have not been mapped to these 25 rounds. The resource catalog only establishes that those numbered Unity level/resource containers exist. No round-to-file mapping should be claimed until it is independently verified.

## Sources

- Official Fall Guys channel, *Fall Guys: Ultimate Knockout Gameplay — Hex-A-Gone*, published 5 August 2020; description lists all Season 1 levels by category: https://www.youtube.com/watch?v=NYVNStX1OXA
- Contemporary launch-era round guide, published 18 August 2020: https://gamerjournalist.com/fall-guys-levels-stages-sources-survival-team-racing-finales/

This is a historical roster and implementation checklist. It is not a playable build, a claim of recovered proprietary code, or proof that the archive contains all 25 original round scenes.
