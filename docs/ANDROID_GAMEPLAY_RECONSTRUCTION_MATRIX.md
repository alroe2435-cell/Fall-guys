# Android gameplay reconstruction matrix — Season 1 Legacy

**Repository target:** `main`  
**Source build:** release asset `FG_070820.zip` (Windows x64 Unity IL2CPP, Unity 2019.3.14f1)  
**Evidence inputs:** AssetRipper export, Cpp2IL/ISIL method index, recovered C# inventory, serialized Unity scenes/prefabs, and the Unity script crosswalk.  
**Status:** evidence-backed reconstruction plan; **not an Android build and not runtime-validated**.

## 1. What is now verified

- AssetRipper export: 46 scenes, 652 prefabs, 14,705 Assets-tree files.
- Scene/prefab audit: 155,848 serialized objects and 41,622 GameObjects; no unresolved project GUID references after built-in GUID exclusions.
- Cpp2IL index: 98,492 method blocks, 95,145 native-disassembly methods, 98,492 ISIL representations, and 12,039 gameplay candidates.
- Recovered C# inventory: 9,425 decompiled C# files. These are approximations, not original source.
- Unity script crosswalk (run 51969476279): 36,548 serialized MonoBehaviour components; 36,542 carry script GUID references; 18 unique script DLL GUIDs. These resolve to assemblies, but the serialized DLL fileIDs are not yet joined to exact MonoScript type identities.
- Recovered C# build audit: restore succeeded for 9 selected projects, but **0/9 compiled**. Decompiler-generated pointer/reference and reconstruction errors remain.
- The supplied archive is a Windows x64 IL2CPP player, not an editable Unity source project and not an Android build.

## 2. Gameplay-critical code evidence

The following names and method signatures are present in the recovered method index. They identify where to reconstruct and validate behavior; they do not by themselves prove exact runtime semantics.

| System | Recovered type | High-value methods found |
|---|---|---|
| Character core | `FG.Common.FallGuysCharacterController` | 196 indexed methods; collision, stun, impact, carrying, teleport and motor events |
| Locomotion | `MotorFunctionMovement` | Rigidbody/data access, movement modifiers, max-speed and turn-speed overrides |
| Jump | `MotorFunctionJump` | `CanJump()`, `get_JumpForce()`, `CalculateSlopeAdjustedVertical(...)` |
| Dive | `MotorFunctionDiveStateDive` | `Begin(...)`, `UpdateState()`, `FixedUpdate()`, `Dive()`, `End(...)` |
| Grab | `MotorFunctionGrab` | `CanPerformGrabAction`, `OnUpdate()`, `FixedUpdate()`, `CheckValidGrabTarget()`, `IsValidTarget(...)` |
| Ragdoll | `MotorFunctionRagdoll` | ragdoll initialization, snapshot application and physics-material switching |
| Round state | `MT.FGClient.ClientGameManager` | game-state events, objective message, qualification/elimination counts and round completion handlers |
| Rules | `FG.Common.GameRules` | overtime, solo/team mode, required qualifiers, qualified/eliminated UI flags |
| Lobby | `MT.FGClient.MainMenuManager`, `Prefab_UI_Lobby` | splash/menu transitions, lobby enable/disable, listener registration and reset |
| Block Party | `BlockPartyTrigger` | `Awake()`, `FixedUpdate()` |
| Door Dash | `COMMON_FakeDoorRandomiser` | `CreateBreakableDoors()`, server initialization and network serialization |
| Hoopsie Daisy | `COMMON_Hoop` | enter/exit sensors, score/team VFX and animation sequences |
| Egg Scramble | `EggGrabBotAI` | egg targeting, movement to egg/nest, drop and stuck recovery |
| Tail Tag | `TailTagBotAI`, `TailTagManager` | chase/flee thinking, tail state, tag execution |
| Tip Toe | `TipToe_Platform`, `TipToe_RowController` | fake/real platform state, collision, shaking and real-path selection |
| Jump Showdown | `JumpShowdown_PlatformsController` | platform selection, pre-shake, falling and completion check |
| Roll Out | `RolloutManager` | level creation, ring instantiation and network serialization |

### Required reconstruction order

1. Character controller + motor state machine + movement/jump/dive/grab + ragdoll/collision.
2. Camera follow and animation/event integration; preserve original timing and transitions.
3. Round lifecycle, qualification/elimination, respawn and authoritative game rules.
4. Round-specific obstacle/objective systems and collision/network state.
5. Lobby, menus, customization, HUD, audio and settings.
6. Android touch/controller mapping, safe areas, aspect ratios, lifecycle and performance.
7. Full Season 1 round-by-round acceptance testing.

Do not replace original physics with generic Rigidbody movement or substitute round logic with scripted approximations. Lighting/shadow adjustments are the only currently approved fidelity compromise, and only if required for compatibility or performance.

## 3. Season 1 scene evidence

The scene inventory directly identified these likely round scenes:

- See Saw: `FallGuy_SeeSaw_100`, `FallGuy_SeeSaw_variant2`
- Door Dash: `FallGuy_DoorDash`, `FallGuy_DoorDash_100players`
- Tip Toe: `FallGuy_TipToe`
- Block Party: `FallGuy_Block_Party`
- Jump Club: `FallGuy_JumpClub_01`
- Tail Tag: `FallGuy_TailTag_2`
- Fall Ball: `FallGuy_FallBall_5`
- Jinxed: `FallGuy_Jinxed`
- Rock 'N' Roll: `FallGuy_RocknRoll`
- Jump Showdown: `FallGuy_JumpShowdown_01`

Egg Scramble → `FallGuy_EggGrab` and Hoopsie Daisy → `FallGuy_Hoops_01` are probable, not yet confirmed. Hit Parade, Dizzy Heights, The Whirlygig, Gate Crash, Fruit Chute, Slime Climb, Roll Out, Perfect Match, Hoarders, Team Tail Tag, Fall Mountain, Royal Fumble and Hex-A-Gone still need evidence-backed scene mapping. A scene-name resemblance is not sufficient proof.

## 4. Android release gates — no shortcuts

| Gate | Required evidence | Current state |
|---|---|---|
| Editable project | Valid Unity project with source/assemblies and packages | **Blocked** — AssetRipper export is reconstructed; original editable project was not supplied |
| Script identity | Join DLL script GUID + serialized fileID to exact managed type | **Partial** — assembly-level crosswalk only |
| Buildable code | Critical source compiles against Unity 2019.3.14f1 APIs | **Blocked** — 0/9 selected decompiled projects compiled |
| Android toolchain | Unity Android Build Support, SDK/NDK/JDK and compatible packages | Not yet validated in Unity Editor |
| Android packaging | Signed APK/AAB for arm64-v8a; add armeabi-v7a only if supported and needed | Not built |
| Runtime | Cold launch, lobby, course load, gameplay, results, pause/resume and repeated rounds on Android | Not tested |
| Fidelity | Compare original reference behavior, timing, physics, UI, animation and audio | Not tested |
| Online services | Authorized compatible backend/protocol and service availability | Not established by supplied archive |

A GitHub Actions green check on extraction or analysis is not an Android build. Do not publish an APK or call the port playable until the Android packaging and runtime gates pass.

## 5. Immediate next engineering milestone

Resolve exact MonoScript identities for the 18 DLL references (using serialized script fileIDs plus available metadata/type information), then produce a **critical component map** for the player prefab, lobby/HUD prefabs and every confirmed Season 1 round. For each component, record:
- scene/prefab and GameObject;
- assembly, script GUID and serialized fileID;
- exact managed type identity (or explicitly unresolved);
- serialized fields and referenced assets;
- relevant recovered methods and ISIL/native evidence;
- reconstruction status and test case.

Only after this map is stable should the minimum buildable Unity source layer be reconstructed and the Android build pipeline enabled. This avoids spending time producing an APK that opens to a black screen or crashes, and avoids silently replacing the original game with a lookalike.
