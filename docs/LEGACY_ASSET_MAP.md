# Legacy asset map and reconstruction blueprint

**Evidence source:** read-only catalog generated from release asset `FG_070820.zip`.
**Archive SHA-256:** `8b7a12344d002f921152d06f2d4a9f67a61630139695464ef515d5896586f874`.
**Catalog totals:** 262 files: 128 Unity asset/resource files, 50 audio banks, 10 binaries, 10 configuration files, 1 image/texture candidate, and 63 other files.

This document maps what the archive visibly contains. It does not decode protected binaries, prove that a named bank is used by a particular round, or claim that the original game has been rebuilt.

## 1. Confirmed content groups

### Unity scene/resource containers

The archive contains numbered `level0` through `level45` entries, with matching `.resS` sidecar files for many of them. The catalog also identifies large shared asset containers such as `sharedassets*.assets`, `sharedassets*.assets.resS`, and `resources.assets`.

**What this establishes:** the Windows player package contains substantial Unity serialized content and a numbered level/resource sequence.

**What it does not establish:** the number of playable Season 1 rounds, round names, scene-to-round mapping, scene dependencies, or whether every required asset is present. Numbered Unity levels are not automatically equivalent to playable rounds.

### Audio banks

The 50 audio files are Wwise-style `.bank` files. Their filenames expose useful subsystem groupings:

| Group | Confirmed bank names | What can safely be inferred |
|---|---|---|
| Music | `BNK_Music_Gameplay.bank`, `BNK_Music_Gameplay_Final.bank`, `BNK_Music_Gameplay_Hunt.bank`, `BNK_Music_Gameplay_Logic.bank`, `BNK_Music_Gameplay_Race.bank`, `BNK_Music_Gameplay_Survival.bank`, `BNK_Music_Gameplay_Team.bank`, `BNK_Music_Menu.bank`, `BNK_Music_RoundReveal.bank` | Separate music groupings exist for menu, round reveal, broad gameplay, and named gameplay categories. |
| Core audio | `BNK_PlayGo.bank`, `Master.bank`, `Master.strings.bank` | Core audio-bank infrastructure is present. |
| UI/results | `BNK_UI_MainMenu.bank`, `BNK_UI_RewardScreen.bank`, `BNK_SFX_ElimBoard.bank`, `BNK_SFX_WinnerScreen.bank` | Dedicated menu, reward, elimination-board, and winner-screen audio groups exist. |
| Obstacles/objects | `BNK_SFX_OBJ_BlockPartyWall.bank`, `BNK_SFX_OBJ_Boulder.bank`, `BNK_SFX_OBJ_BouncingBlock.bank`, `BNK_SFX_OBJ_BreakDoor.bank`, `BNK_SFX_OBJ_BumperPole.bank`, `BNK_SFX_OBJ_CameraDrone.bank`, `BNK_SFX_OBJ_Cannon.bank`, `BNK_SFX_OBJ_Chevron.bank`, `BNK_SFX_OBJ_Conveyor.bank`, `BNK_SFX_OBJ_Crown.bank`, `BNK_SFX_OBJ_Egg.bank`, `BNK_SFX_OBJ_FallBall.bank`, `BNK_SFX_OBJ_FloorFall.bank`, `BNK_SFX_OBJ_FloorTile.bank`, `BNK_SFX_OBJ_GauntletWall.bank`, `BNK_SFX_OBJ_GungePool.bank`, `BNK_SFX_OBJ_Hammer.bank`, `BNK_SFX_OBJ_HoopFan.bank`, `BNK_SFX_OBJ_Jinx.bank`, `BNK_SFX_OBJ_Jumbotron.bank`, `BNK_SFX_OBJ_MatchFall.bank`, `BNK_SFX_OBJ_MovableBlock.bank`, `BNK_SFX_OBJ_MovingBar.bank`, `BNK_SFX_OBJ_MovingLava.bank`, `BNK_SFX_OBJ_MusicalSquare.bank`, `BNK_SFX_OBJ_RockRollBall.bank`, `BNK_SFX_OBJ_SeeSaws.bank`, `BNK_SFX_OBJ_SlidingDoor.bank`, `BNK_SFX_OBJ_SpinningArms.bank`, `BNK_SFX_OBJ_SpinningHammer.bank`, `BNK_SFX_OBJ_SpinningWindmill.bank`, `BNK_SFX_OBJ_TurnTable.bank`, `BNK_SFX_OBJ_Turnstile.bank`, `BNK_SFX_OBJ_WreckingBall.bank` | The package names audio groups for a wide range of obstacle/object families. A filename is evidence of an audio group, not proof of a particular map or exact gameplay behavior. |

### Other visible content

- `PS4SessionImage.jpg` is the only image/texture candidate surfaced by the broad filename/extension catalog. It is not a representative inventory of all textures, because many Unity textures are embedded in serialized asset containers.
- Windows-specific binaries include the player executable, `GameAssembly.dll`, `UnityPlayer.dll`, and x86_64 plug-ins. These are not Android native libraries.
- `global-metadata.dat` is present, but this inventory does not inspect or reconstruct its protected program logic.

## 2. Reconstruction system map

The following is the complete system-level work breakdown for a clean-room implementation. It is a design/verification map, not a claim that the code exists.

| System | Evidence/inputs available now | Required implementation and proof |
|---|---|---|
| App boot and platform layer | Unity Windows player layout; Unity version previously identified as 2019.3.14f1 | Android-native project boot, device lifecycle, asset loading, crash-safe startup; cold-launch test. |
| Main menu and navigation | Menu music and UI audio-bank names | Recreate navigation and state flow from legitimate reference material; verify every menu route and back action. |
| Player avatar and movement | Serialized Unity content exists, but this catalog does not identify rig or physics data | Character controller, acceleration, jump, dive/grab where confirmed, animation state machine, collision tuning; movement test suite. |
| Camera | Serialized Unity content exists; camera-specific objects not yet mapped | Follow/orbit behavior, framing, collision, spectator/result cameras; recorded comparison tests. |
| Round selection and lifecycle | Numbered level/resource containers and music category names | Explicit round registry, loading/unloading, qualification/elimination/final state transitions; one complete match-flow test. |
| Course geometry and obstacles | Unity asset containers; object audio bank names | Per-course geometry, obstacle timing, collision, moving-platform behavior, checkpoints and fall/reset rules; per-course acceptance tests. |
| UI/audio feedback | Named menu, round reveal, elimination, winner, reward and obstacle banks | Audio event routing and UI state binding; event-by-event audio regression checks, using only assets authorized for the project. |
| Multiplayer | No backend implementation or protocol documentation in the archive inventory | A separately specified server/client architecture; authoritative state, matchmaking, reconnect, latency handling and abuse prevention; integration tests. Do not assume the original service is available. |
| Android input/display | No Android player payload in the archive | Touch/controller mapping, safe areas, aspect ratio, logical resolution, lifecycle and device GPU validation; physical-device tests. |
| Release pipeline | Existing inventory/preflight workflows only | Reproducible Android release pipeline, ABI validation, signing, artifact hashes and automated runtime acceptance. |

## 3. Asset-to-system work order

1. **Preserve the source archive unchanged.** Keep the recorded SHA-256 as the immutable baseline.
2. **Build a lawful reference/evidence set.** Use user-provided gameplay captures, official public footage, and assets the project is authorized to use. Record each observation with its source and confidence.
3. **Map scenes without reconstructing protected program code.** Any future asset inspection must remain within permitted use and focus on content identification, not bypassing protection or recovering proprietary executable logic.
4. **Implement shared gameplay systems as independently authored code.** Keep movement, camera, round state, obstacle simulation, UI, audio routing, and networking separate so each can be tested.
5. **Implement courses against a verified course matrix.** Do not treat `level0`–`level45` as 46 rounds; prove every course identity and dependency before marking it complete.
6. **Build Android only from an actual Android-capable project.** Require both `arm64-v8a` and `armeabi-v7a` plugin coverage before enabling the two-ABI release.
7. **Do not mark complete on compilation alone.** A release is accepted only after menu-to-match-to-results, lifecycle, reconnect, performance, and crash checks pass on devices.

## 4. Current hard blockers

The source preflight found no editable Unity project markers (`Assets/`, `ProjectSettings/`, `Packages/manifest.json`), no C# source files, no Android `.so` libraries, and no `arm64-v8a` or `armeabi-v7a` payload. The archive is a Windows IL2CPP player.

Therefore this catalog supports an evidence-based reconstruction plan, but it cannot produce a genuine Android build by itself. Windows player binaries must not be relabeled as Android libraries, and this project must not claim original server compatibility without the required authorized service/protocol materials.

## 5. Completion definition

The project is complete only when a reproducible Android release:

- installs and launches on supported ARM64 and ARMv7 devices;
- has the complete verified Season 1 Legacy course roster and menu/settings flow;
- implements the verified player movement, camera, obstacle, qualification, elimination, final and results behavior;
- completes full matches without fatal crashes or missing content;
- survives pause/resume, backgrounding, network interruption and reconnect;
- has measured performance/memory results and recorded APK SHA-256;
- has a clear statement of what online services are genuinely supported.

Until those results exist, the project status remains **reconstruction research / implementation pending**, not a finished port.
