# Fall Guys Unity asset extraction — verified result

Research and extraction date: 2026-12-25

## Result

<badge>AssetRipper export completed</badge>

The exact release archive `FG_070820.zip` was downloaded from release tag `Fun`, SHA-256 verified, and processed with AssetRipper 2.0.0. The exported Unity project passed the structural checks in the extraction workflow.

- Input archive SHA-256: `8b7a12344d002f921152d06f2d4a9f67a61630139695464ef515d5896586f874`
- Unity editor version recorded in the exported project: `2019.3.14f1`
- Exported project layout: `Assets/`, `ProjectSettings/`, and `Packages/manifest.json`
- Files under exported `Assets/`: 14,705, including 7,327 metadata files
- The full reconstructed asset project is available as the GitHub Actions artifact **fall-guys-reconstructed-unity-project** (about 1.71 GB, retained until 2027-01-24):
  https://github.com/alroe2435-cell/Fall-guys/actions/runs/51787492231

The artifact is a reconstructed Unity asset project, not an original editable source project and not a playable build.

## Recovered content inventory

| Content | Verified count |
|---|---:|
| Unity scene files | 46 |
| Prefabs | 652 |
| Mesh asset records | 3,376 |
| Texture exports / Texture2D objects | 1,464 |
| Audio bank files | 50 |
| Animation clips and animator controllers | 231 |
| Materials | 685 |
| Shaders | 116 |
| Exported assembly DLLs | 52 |
| Editable C# source files | 0 |

The 1,464 texture count comprises 1,193 PNG/JPG image exports and 271 Unity `.texture2d` object files. The 3,376 meshes are Unity mesh asset records; the export did not produce separate FBX/OBJ model files.

## Recovered scenes

These are the 46 scene assets found by AssetRipper. They include boot/menu/utility scenes as well as round scenes; **46 scenes does not mean 46 Season 1 rounds**.

- `StartUp`
- `Init`
- `Skydive`
- `LoadingScreen`
- `SeeSaw_variant2`
- `Empty_Loading_Scene`
- `ChompChomp`
- `Default`
- `Victory_Scene`
- `TailTag`
- `HighTide`
- `Block_Party`
- `Qualification_Scene`
- `Treasure_Hunt`
- `EggGrab`
- `JumpClub`
- `FallMountain_Hub_Complete`
- `MainMenu`
- `ConveyorArena`
- `EnvSelection`
- `DoorDash`
- `WallGuys`
- `DoorDash_100players`
- `Arena_01`
- `BallHogs`
- `Reward_Screen`
- `MatchFall`
- `AutomationPlayground`
- `TipToe`
- `Tunnel`
- `Jinxed`
- `Lava_02`
- `Lava_01`
- `JumpShowdown`
- `ChickenChase`
- `Musical_Squares`
- `FallBall`
- `DodgeFall`
- `Hoops`
- `SeeSaw_100`
- `Gauntlet_03`
- `Gauntlet_02_01`
- `Gauntlet_01`
- `FloorFall`
- `TeamInfected`
- `RocknRoll`

## Menu and settings evidence

The recovered prefab inventory includes original-named UI resources such as:

- `MainMenuCanvas`, `Prefab_UI_TitleScreen`, `Prefab_UI_Menus_Main`, and `Prefab_UI_Menus_TopBar`
- `Prefab_UI_Menu_Options`, `Prefab_UI_SubMenu_Settings`, and `Prefab_UI_SubMenu_Settings_InGame`
- `Prefab_UI_Settings_Page_Video`, `Prefab_UI_Settings_Page_Audio`
- `Prefab_UI_Settings_Page_KeyboardControls`, `Prefab_UI_Settings_Page_JoystickControls`
- `Prefab_UI_Character_Customiser`, `Prefab_UI_Credits`, and `Prefab_UI_Eliminated`

This is useful evidence for reconstructing the original menu/settings hierarchy, but the presence of a prefab does not by itself prove that every interaction or script dependency has been restored.

## Structural integrity audit

A second workflow downloaded the reconstructed project artifact and audited its Unity YAML scene/prefab structure:

- 46 scene files and 46 Build Settings entries;
- 155,848 serialized objects across scenes, including 41,622 GameObjects and 21,863 MonoBehaviours;
- all 46 scene YAML files passed the structural parser;
- 7,327 unique asset GUIDs were present;
- zero unresolved project asset GUID references after excluding 3,113 known Unity built-in resource references;
- zero unresolved script GUID references across 37,487 script-reference occurrences.

This is strong evidence that the exported scene/prefab references are structurally coherent. It is not a Unity Editor import test or runtime test. See [the scene integrity audit](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51788422478).

## Season 1 coverage finding

The export contains 46 scenes, but this is not 46 original Season 1 rounds. Only 10 rounds have direct internal scene-name matches and two more have probable matches; 13 launch rounds have no obvious scene-name match yet. Several scenes are clearly outside the verified 25-round 2020 launch roster. See [the round-to-scene mapping](SEASON_1_ASSET_MAPPING.md).

## What this extraction did not recover

- No original editable C# source was present or recovered.
- IL2CPP gameplay logic was not decompiled into C#; the extraction used `DllExportWithoutRenaming` and `Level2` settings. The 52 DLLs are not proof of original editable gameplay code.
- The original backend/server implementation and credentials are absent.
- AssetRipper reported repeated `CinemachineShot` MonoBehaviour layout mismatches and an invalid script ID for `PS4PluginManager`; some component data may therefore be incomplete.
- No Android, iOS, Web, or PC player was built or runtime-tested.

## Engineering conclusion

A substantial portion of the original Unity content has now been reconstructed into a Unity 2019.3.14f1 project. This is a real advance: scenes, prefabs, mesh records, textures, animations, materials, shaders, audio banks, and UI resources are now available in one exported project artifact.

It is **not yet the original playable game**. The next high-value work is to audit scene/prefab integrity and dependencies, identify which scenes/assets belong to the exact original Season 1 target, and establish how to implement the missing gameplay and service logic without falsely claiming that IL2CPP binaries have become source code.


## Expanded code and prefab reconstruction pipelines (2026-12-25)

The repository now includes two additional analysis workflows:

- Whole-project prefab and dependency reconstruction: builds asset GUID edges across serialized files, maps MonoBehaviour script GUIDs, reconstructs prefab object-parent/component relationships, and indexes UI-related prefabs.
- IL2CPP metadata reconstruction: uses the verified original Windows player binaries to attempt a metadata dump containing type/member declarations, dummy assembly shells, native method offsets and string literals.

Their runs must be verified before counts or outputs are reported as recovered. IL2CPP dummy assemblies are metadata shells and do not contain the original executable C# method bodies. See [the IL2CPP reconstruction notes](IL2CPP_METADATA_RECONSTRUCTION.md) and [the whole-project asset graph notes](WHOLE_PROJECT_ASSET_GRAPH.md).

## Godot integration verification update (2026-12-28)

The recovered original See Saw scene and original Fall Guy player rig have now been integrated together in Godot 4.9-dev1 and exercised by headless engine tests.

### Original See Saw scene

- 684 GameObjects reconstructed.
- 259 mesh instances imported.
- 64 colliders, 22 rigidbodies, 22 hinge joints, and 7 lights reconstructed.
- 0 unresolved mesh references in the converted scene graph.
- 320 original MonoBehaviour components remain unimplemented; this is a structural scene integration, not yet a fully playable See Saw round.

### Original Fall Guy player rig and animation

- 132 GameObjects, 36 skeleton bones, one original skinned Body mesh with 2,360 weighted vertices, 7 colliders, 4 rigidbodies, and 3 joints.
- 0 skin-import errors.
- 80 source animation clips converted; 6,235 transform tracks processed and 1,945 remain unresolved.
- After correcting the normalized clip paths to be root-relative, 56 of 73 original Animator states now map to recovered clips. The previous result was 0 of 73.
- The integration test confirms that an original animation clip and an original Animator state can be played by their source names.

### Combined scene test

The Godot test instantiated the original See Saw scene and Fall Guy character rig together, ran the original player motor, and verified forward movement. This confirms a real engine-level integration of original stage geometry, imported meshes, character skin/skeleton, and player movement.

Remaining gaps are explicit: 17 Animator states are not yet mapped, 1,945 transform tracks remain unresolved, 320 See Saw MonoBehaviour components are not implemented, and complete round logic, triggers, UI, audio, and online authority are not yet verified. No full-game APK is claimed from this milestone.

A separate verification path now extracts and instantiates `FallGuy_SeeSaw_variant2`, the scene name cross-referenced by Kudo's Season 1 See Saw round record. The existing `FallGuy_SeeSaw_100` integration remains intact so the two original scene variants can be compared rather than silently substituting one for the other. The variant2 integration test is queued in the next full asset-conversion workflow.

The Season 1 structural-preview loader has also been extended to use Kudo-to-original scene cross-references when a direct original round-name mapping is unavailable or only a candidate. Such previews are explicitly labeled `kudo_crossbuild_scene_reference_only`; direct original confirmed mappings remain preferred, and candidate-only mappings without Kudo corroboration still require review. This makes source-backed geometry inspection possible for the full 25-round roster without claiming that any preview is a complete playable round.

The next asset-conversion pass also generates a structural comparison report between the original `SeeSaw_100` and Kudo-crosschecked `SeeSaw_variant2` scene graphs. It compares object names, mesh references, component types, colliders, rigidbodies, joints, and lights; it does not choose a variant solely by similarity.

