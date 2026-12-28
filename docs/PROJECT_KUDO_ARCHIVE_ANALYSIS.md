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
