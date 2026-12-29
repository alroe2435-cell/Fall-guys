# Project Kudo Android APK — evidence inventory

Inspection date: 2026-12-28  
Source: ProjectKudo.zip, attached to the Fun release.  
Expected SHA-256: cc5e8d81a22b280f7147f8daad747e4521527277c7441fc98e2fc489ac1782ba

## 1. Archive verification

The archive was downloaded from the release asset and its SHA-256 matched the GitHub release metadata. ZIP integrity validation passed.

- Archive size: 601,442,578 bytes.
- Entries: 108 total; 93 files and 15 directories.
- Uncompressed file data: 855,570,604 bytes.
- Unsafe paths: 0.
- Duplicate paths: 0.
- Nested archives: none detected.

The archive is an extracted Android application payload, not an editable Unity project directory.

## 2. Unity and IL2CPP evidence

Verified paths:

- assets/bin/Data/data.unity3d — 553,774,550 bytes.
- assets/bin/Data/Managed/Metadata/global-metadata.dat — 14,171,088 bytes.
- lib/arm64-v8a/libil2cpp.so — 71,704,176 bytes.
- lib/armeabi-v7a/libil2cpp.so — 62,269,004 bytes.
- lib/arm64-v8a/libunity.so and lib/armeabi-v7a/libunity.so.
- Android boot.config, RuntimeInitializeOnLoads.json, and ScriptingAssemblies.json.

This is direct evidence that the uploaded package is a Unity Android IL2CPP build with both ARM64 and ARMv7 native payloads. It is not evidence that the APK contains the original editable C# source.

## 3. Managed assembly inventory

ScriptingAssemblies.json lists 127 assemblies. Notable names include:

- Assembly-CSharp.dll
- MT.FGClient.dll
- TheMultiplayerGuys.FGCommon.dll
- Kudo.Net.dll
- FallGuys.Gateway.Protocol.Client.dll
- FallGuys.Player.Protocol.Client.dll
- FallGuys.GeneratedProtocol.dll
- Catapult.ClientSdk.dll
- Catapult.Protocol.dll
- Catapult.Services.Gateway.Protocol.Client.dll
- Catapult.Services.Login.Protocol.Client.dll
- Catapult.Modules.Items.Protocol.dll
- Catapult.Modules.Store.Protocol.dll
- Fusion.Unity.dll, Fusion.Common.dll, Fusion.Sockets.dll, Fusion.Realtime.dll, Fusion.Runtime.dll
- Photon3Unity3D.dll
- Unity.Networking.Transport.dll
- FMOD.dll

The assembly list is valuable evidence of the code and middleware linked into this client. It does not establish which systems are active in a given match, how their methods behave, or whether Kudo uses the same server protocol as the official game.

## 4. Runtime initialization evidence

RuntimeInitializeOnLoads.json exposes named initialization methods, including:

- StandaloneClientInitialisationStatic.BeforeSceneLoad and AfterSceneLoad.
- Kudo.Net.KudoBackend.BootAccount.
- Kudo.Net.KudoNetSession.HookMenu and Boot.
- KudoServer.Show.UseLevelFiles (reported as class Show in namespace KudoServer).
- Kudo.KudoRewards.Boot.
- Kudo.KudoGraphics.Boot.
- Kudo.KudoPlayerBoot.Boot.
- Kudo.KudoServerLobby.Boot.
- Kudo.KudoShowFlow.Boot.
- Kudo.KudoTouch.Boot.
- Kudo.KudoUI.LoadStringsEarly.

These names reveal a Kudo-specific startup and integration layer around Fall Guys-related client assemblies. They are symbol-level clues, not proof of implementation details.

## 5. Audio and native middleware

The archive contains 50 FMOD .bank files and native FMOD/FMOD Studio libraries for ARM64 and ARMv7. Examples include:

- BNK_UI_MainMenu.bank
- BNK_UI_RewardScreen.bank
- BNK_Music_Menu.bank
- BNK_Music_RoundReveal.bank
- BNK_Music_Gameplay_Race.bank
- BNK_Music_Gameplay_Survival.bank
- BNK_Music_Gameplay_Final.bank
- BNK_SFX_OBJ_SeeSaws.bank
- BNK_SFX_OBJ_TurnTable.bank
- BNK_SFX_OBJ_Cannon.bank
- BNK_SFX_OBJ_Crown.bank
- BNK_SFX_OBJ_FallBall.bank

This is a useful source for matching original audio event groups and middleware integration. The banks have not yet been parsed into event/sample inventories or integrated into Godot.

## 6. Android package clues

Binary Android manifest string inspection identifies package name com.Kudo.ProjectKudo, app label Online Test 0.2.0, Unity's UnityPlayerActivity, and network-related permissions including Internet, network state, and Wi-Fi multicast state.

The manifest is binary XML. These are string-level observations; aapt/apkanalyzer decoding is still required before treating every attribute/value as authoritative.

## 7. What this can improve in the Season 1 reconstruction

High-value next investigations:

1. Parse data.unity3d with UnityPy and inventory scenes, prefabs, GameObjects, MonoBehaviours, meshes, textures, animations, and container paths.
2. Run Il2CppDumper against the ARM64 libil2cpp.so and metadata to recover class/method/type/field names and native offsets.
3. Attempt Cpp2IL method recovery on the Android ARM64 build; accept only outputs validated against the exact binary and metadata.
4. Compare Kudo symbols and data against the existing original Windows client evidence, separating identical names from verified identical behavior.
5. Extract FMOD event metadata and compare it with the already recovered original audio inventory.
6. Use only corroborated new evidence to improve the existing Godot Season 1 implementation.

## 8. Limitations and guardrails

- The archive contains no standalone .cs source files, Unity Editor project settings, editable scene/prefab tree, or backend source in its first-pass inventory.
- The large data.unity3d file may contain many Unity serialized assets, but this has to be confirmed by parsing it.
- IL2CPP metadata and native code can expose useful structure, but recovered C# or IL is approximate and must not be presented as original source.
- The presence of Catapult, Fall Guys protocol, Fusion, Photon, and Kudo-specific assemblies does not prove the online service is live, compatible with the official service, or reproducible.
- Kudo's Android build is a separate evidence source. Do not replace original Season 1 source assets with Kudo assets unless identity, version, provenance, and fidelity are verified.
- The current project target remains Fall Guys Season 1 Legacy in Godot 4.9-dev1. Kudo analysis is research input, not a change of engine or scope.

## 9. Deeper Unity serialized-object and Kudo content results

UnityPy successfully parsed the 553,774,550-byte data.unity3d file as one Unity serialized file. It reported 210,015 objects. Important structural counts:

- 56,278 GameObjects; 45,659 Transforms; 34,336 MonoBehaviours.
- 15,551 MeshFilters; 15,491 MeshRenderers; 1,253 Meshes; 1,327 Texture2D objects; 945 Sprites.
- 167 AnimationClips; 44 AnimatorControllers; 430 Animators; 315 SkinnedMeshRenderers.
- 551 Rigidbodies; 4,853 MeshColliders; 2,548 BoxColliders; 672 CapsuleColliders; 472 SphereColliders; 75 HingeJoints.

These are counts of serialized objects in the Kudo Android build. They are not counts of unique playable assets or proof that every object is used by Season 1.

The KudoContent TextAsset has content version 0.0.1 and includes:

- 27 level-round records: all 25 names from the original Season 1 launch roster, plus Wall Guys and Penguin Pursuit.
- A scene_name field for every round record, plus loading-screen and level-badge identifiers.
- Eight level archetypes: Final, Hunt, Invisibeans, Logic, Race, Survival, Team, and Time attack. Each record includes sound-bank and sound-event identifiers.
- 12,883 localization records.
- Cosmetic collection counts including 56 colour schemes, 84 lower costume pieces, 86 upper costume pieces, 2 monolithic costumes, 14 emotes, 10 faceplates, 64 patterns, 10 punchlines, 5 currencies, and 11 rarities.

The separate cms_data TextAsset describes 34 achievements, 7 challenges, 3 badges, 205 store bundles, 188 store bundle slots, 5 store sections, 5 store bundle groups, 2 stores, and additional progression/economy collections. These are structural counts only; live prices, availability, stock, and account state must not be inferred from them.

The 27 Kudo scene-name mappings are useful corroborating evidence, but remain a separate Kudo-build source until each scene name is cross-checked against the original Windows archive's scene graph. Do not promote a Kudo mapping to an original-source confirmed mapping solely because it appears in this APK.

Caution: some Kudo round configuration fields are generic or inconsistent with the known launch roster (for example, final-round classification flags do not consistently identify the rounds whose archetype is Final). Do not copy Kudo's duration, participant limits, qualification values, or round rules into the original Season 1 game without independent corroboration.

The BuildInfo TextAsset reports a build date of 29/03/2019, time 16:48, and revision identifier f5161080. This is a build-info clue, not proof of the Unity Editor version or the exact public game release.

## 10. IL2CPP symbol-level architecture

Il2CppDumper successfully parsed the ARM64 libil2cpp.so and global-metadata.dat, detected metadata version 31, found code and metadata registration addresses, and generated dump.cs plus DummyDll assemblies. Its process then threw a console ReadKey exception after printing that dumping and dummy-DLL generation were complete. The generated declarations are useful; the non-zero process exit is not evidence that method bodies were recovered.

The symbol dump contains the following Kudo systems and method declarations:

- KudoServer.Show: round selection, SceneOf, NewShow, Advance, PlanRound, Score, EstimatedOut, QualifyPercent, RunsItsWholeTime, EndsWhenEnoughOut, UseLevelFiles, PlayCopyIn, and UseLevel.
- KudoShowFlow: client first-level loading, after-round flow, next-round flow, victory, show-over, reward screen, and scene loading.
- KudoServerLobby: lobby boot, status publication, starting the show, and restarting.
- Kudo.Net.KudoBackend: account resolution, login state, account identity, retry state, and server state.
- Kudo.Net.KudoNetSession: Connect, Matchmake, BackendLogin, MatchmakeBackend, StartRunner, SyncRoundBeans, SyncSpawnedObjects, player join/leave callbacks, round reporting, and elimination state.
- KudoNetBean, KudoNetThing, and KudoNetPuppetDriver: player and object replication/puppet-related components.
- KudoRewards, KudoUI, KudoTouch, KudoGraphics, and KudoPlayerBoot: progression, interface, controls, graphics, and startup systems.

The referenced networking types include Photon Fusion NetworkRunner/NetworkBehaviour callbacks, alongside Catapult and Fall Guys protocol assemblies. This establishes a Kudo-specific Fusion-based networking layer in the Android client. It does not prove that its backend is currently online or that it is compatible with official Fall Guys services.

The first Cpp2IL attempt failed because the extracted directory was passed as a desktop game folder. The corrected workflow presents the verified ZIP as an APK to Cpp2IL's Android APK handler. That handler successfully identified Unity 2021.3.45f2, metadata version 31, and the ARM64 native binary.

Cpp2IL produced 108 managed DLL outputs (about 27.6 MB) and reported 59,041 of 59,041 methods successfully decompiled. Its log explicitly says analysis was skipped for three oversized methods: KudoServer.Bots.RaceThink (37,568 bytes), KudoServer.BotNames static constructor (78,860 bytes), and Fusion.Statistics.FusionStatsGraphBase static constructor (857,728 bytes). The RaceThink method is gameplay-relevant and needs a separate review. The 100% tool-reported method count is not a guarantee that every method body is semantically complete or correct. The generated assemblies and method bodies still require targeted review and comparison against source-derived evidence.

A targeted ILSpy pass is being run against KudoBackend, KudoNetSession, KudoServer.Show/Bots, KudoServer.SeeSaw/Hex/Hoops/TipToe/PerfectMatch/Rock-and-Roll helpers, KudoShowFlow, KudoRewards, KudoLevel, KudoTouch, KudoUI, and related types. ILSpy output is analyzed in memory; public artifacts contain only method signatures, call/member identifiers, numeric constants, and control-flow shape. Decompiled C# source and method-body text are not uploaded. String literals, URLs, bearer values, credential-like assignments, and byte-array initializers are redacted before analysis.

Raw IL2CPP dumps, raw Cpp2IL DLLs, decompiled source, string-literal tables, and TextAsset values are intentionally excluded from public workflow artifacts. Public artifacts contain only sanitized class, field, method, offset, method-call, numeric-constant, control-flow, structural-asset, and configuration metadata.

## 11. Exact FMOD bank comparison

The original Windows archive and Kudo Android archive each contain 50 FMOD banks, and all 50 basenames match.

- 7 banks are byte-identical by SHA-256.
- 43 banks have different content hashes.
- Master.bank and Master.strings.bank are byte-identical.
- The Master.strings.bank inventory contains 388 printable string fragments, including music/round category prefixes and UI, character Foley, grab, impact, and obstacle-audio labels. This is not a complete FMOD event list and does not by itself validate every KudoContent soundevent identifier.

Most of the 43 differing Kudo banks are substantially smaller than the corresponding original Windows banks. The size difference alone does not establish whether Kudo recompressed, removed, or rebuilt audio content. The identical Master.strings.bank is strong evidence that the two builds share the same event-string table; individual bank events and sample payloads still need comparison.

## 12. Sensitive TextAsset handling

A TextAsset name indicates a possible Azure storage key. Its value was not included in the report or used. The first unfiltered deep-analysis workflow artifact was deleted. The inspection workflow has been changed to redact key-, token-, credential-, and authentication-like TextAsset names and values, summarize only selected game-data structure, and publish no raw IL2CPP dump or string-literal table.

Because ProjectKudo.zip remains attached to a public GitHub Release, treat the key-like TextAsset as potentially sensitive. Do not use or redistribute its value. If it is an active credential, the credential owner should rotate it and the public release asset should be replaced or removed.

### Additional level-loading and network-replication symbols

- KudoLevel exposes Load, For(roundId), ForScene(scene), PlayCopyIn(scene), All, and Copies.
- KudoServer.Show exposes SetPicks, SceneOf, AllRounds, FinalRounds, Pick, NewShow, Advance, PlanRound, UseLevelFiles, and UseLevel.
- Together, these declarations point to a level registry/override mechanism that can associate round IDs with scene names and apply custom level-file changes. The exact file format and loading behavior still require method-body inspection.
- KudoNetBean carries networked player pose, velocity, animation, emote, team, tail, grab/carry, spawn and elimination state. It also exposes pose RPC, server-side grab/carry/drop/throw methods, and remote puppet creation/rendering.
- KudoNetThing carries networked scene-object identity, level, spawn type, position, rotation, velocity, spin, scale, active/kinematic and possession state, plus snapshot interpolation and scene-object copy/takeover methods.

These declarations provide concrete targets for the next targeted method-body review: KudoLevel.Load, KudoServer.Show.UseLevelFiles, KudoServer.Show.UseLevel, KudoNetSession.Matchmake/StartRunner/SyncRoundBeans/SyncSpawnedObjects, KudoNetBean.FixedUpdateNetwork/RPC_Pose, and KudoNetThing.FixedUpdateNetwork/FollowScripted.

### Packaged level-file inventory caveat

The full ZIP manifest contains no nested APK/archive and no separate .unity, .level, or loose round-file collection. The 553.8 MB data.unity3d file is the primary serialized Unity asset container. Therefore the Show.UseLevelFiles and KudoLevel.Load/PlayCopyIn symbols do not prove that standalone level files are packaged beside the APK. They may refer to runtime-generated, downloaded, or data-driven level overrides, or to files inside the Unity data container. The exact behavior must come from method-body review.

### Android ABI coverage

The archive contains matching native runtime libraries for both arm64-v8a and armeabi-v7a: libil2cpp, libunity, libfmod, libfmodstudio, libmain, and libnanosockets. This confirms that this Kudo build was packaged for both 64-bit and 32-bit ARM Android devices. These Unity native libraries are architectural evidence only and are not directly reusable as Godot runtime libraries.

### Kudo-to-original scene-name cross-check

The KudoContent round-to-scene_name records were compared with the verified 46-scene original Windows inventory. All 25 Season 1 launch rounds have a matching original scene asset name after stripping the Kudo-specific FallGuy_ prefix and applying ten explicit variant aliases. The round-catalog builder now records the matched original scene, match method, and a separate cross-build status without changing the original-source mapping status. An automated 25/25 regression test has been added; its next full asset-conversion workflow run is pending.

### Kudo implementation approach inferred from its type inventory

The type inventory includes Kudo.HarmonyPatch, multiple KudoServer.*Patch classes (including bot-grab and mirrored-grab patches), a KudoServer gameplay namespace, Kudo.Net Fusion session/network types, and Kudo front-end/mobile classes. This strongly suggests Kudo's build is not a simple Unity wrapper: it combines original Fall Guys client assemblies/assets with runtime patching, custom round/server logic, a separate account/matchmaking layer, Photon Fusion gameplay networking, and mobile-specific input/graphics systems. Exact patch behavior and authority semantics still require method-body evidence. This architecture is a research reference only; the active project remains Godot 4.9-dev1.

### Kudo round-config default-value warning

The 27 KudoContent round records carry generic-looking values across the roster (for example, 120-second duration, 60 maximum participants, 100% qualification, and `is_final_round=false`, including records whose archetype is Final). These are not reliable per-round gameplay rules. KudoServer.Show separately exposes runtime duration, qualification, timer-visibility, final-round, and round-planning logic, so the generic TextAsset values must not be treated as authoritative original Season 1 rules. The round evidence JSON intentionally preserves scene/archetype identity but excludes these generic rule values.

### Round-system field evidence

The KudoServer type index also exposes concrete state fields useful for later physics/rule comparison:

- See Saw: `BeanMass`, `Stiffer`, `FirstSetStiffer`, and a collection of plank records.
- Hex: layer heights/spacing, inradius, sink delay/raw sink values, tile collections, and per-tile state/tick collections.
- Hoops: through-detection slack, watch duration, hoop spacing, inner radius, slot geometry, and respawn tracking.
- Perfect Match: tile positions/half-size, center/spread, correct-tile set, choice count, target display/drop timing, and flash schedule.
- Tip Toe: grid rows/columns, tile half-size/pitch/top height, board axes, start/finish positions, and along-track bounds.
- Round authority: finish zones, elimination volumes, respawn volumes, go-time/end-time state, and player qualification/elimination methods.

These are field identifiers, not verified runtime values. The next method-evidence pass is intended to extract relevant numeric constants and call relationships without publishing method bodies.

The round-by-round research plan is maintained in [KUDO_SEASON1_MECHANIC_EVIDENCE_MAP.md](KUDO_SEASON1_MECHANIC_EVIDENCE_MAP.md), which maps Kudo-side server classes to all 25 original Season 1 rounds and their original Windows scene cross-references.

### Source-free method evidence result (2026-12-28)

The targeted ILSpy pass completed successfully for 39/39 requested types and emitted 928 method-level summaries without uploading decompiled C# or method-body text. Selected counts include KudoServer.Bots (244 round-relevant method summaries), SeeSaw (15), Hex (16), Hoops (29), PerfectMatchInfo (9), TipToeInfo (12), RnrBraceProbe (8), and Show (22). The summaries contain signatures, call/member references, numeric constants, and control-flow shape. Numeric constants that may be IEEE float bit patterns are being decoded separately before using them as physics values.

The first float-bit decoding pass recovered candidate values including 7.0, 1000.0, and 64.0 in See Saw methods, 0.6 in Hex setup/reset, and 100.0 in Hoops/Perfect Match/show methods. These are recorded as candidate constants only; their exact semantic role must be established from call relationships, field assignments, and comparison with original Unity data before using them in Godot.

The verified toolchain/output and the extracted Kudo-side field/method evidence are recorded in [KUDO_IL2CPP_REVERSE_ENGINEERING_RESULTS.md](KUDO_IL2CPP_REVERSE_ENGINEERING_RESULTS.md). The Il2CppDumper output was valid even though the executable returned a console `ReadKey` exception after writing `dump.cs` and `DummyDll`; the workflow now validates the artifacts directly. Cpp2IL completed with 108 output files, and ILSpy generated 928 sanitized method summaries across 39 selected types.

