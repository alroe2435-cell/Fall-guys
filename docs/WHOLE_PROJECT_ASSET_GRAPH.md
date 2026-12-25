# Whole-project prefab and dependency reconstruction

This analysis builds a project-wide crosswalk from the AssetRipper export rather than only scanning scenes.

It indexes every asset file and GUID, scans serialized scenes/prefabs/materials/controllers/animations/assets for GUID references, maps MonoBehaviour script GUIDs to exported script assets, and reconstructs prefab GameObject parent/component relationships from Transform and RectTransform records.

Outputs:
- asset-index.csv
- asset-guid-dependencies.csv
- script-guid-crosswalk.csv
- prefab-hierarchy.csv
- prefab-component-inventory.csv
- prefab-deep-summary.csv
- ui-prefab-deep-index.csv
- whole-project-asset-graph.json
- WHOLE-PROJECT-ASSET-GRAPH.md

The graph is static evidence. It does not prove that every prefab imports or runs correctly in Unity, and a resolved script GUID is not proof that editable original C# source exists.


## Verified full-project scan (2026-12-25)

The whole-project graph workflow completed successfully: [run #51793916193](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51793916193), artifact [fall-guys-whole-project-asset-graph](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51793916193/artifacts/17851199136).

Verified counts:
- 14,705 asset files and 5,752 serialized Unity files scanned;
- 7,327 unique asset GUIDs and 167,835 dependency-reference occurrences;
- 37,489 MonoBehaviour script-reference occurrences, with 0 unresolved script GUIDs;
- 652 prefabs deeply analyzed, 23,431 prefab GameObjects and 52,898 prefab component rows.

The first raw dependency report showed 3,238 unresolved GUID occurrences. Inspection proved they are exactly two Unity built-in GUIDs (1,690 and 1,548 references), not missing project assets. The analyzer has now been corrected to classify these as built-in references and to count only genuine missing references as unresolved; the corrected rerun is pending.

The strongest script-reference counts point to TheMultiplayerGuys.FGCommon.dll (16,177), UnityEngine.UI.dll (9,176), Unity.TextMeshPro.dll (2,741), Cinemachine.dll (2,003), MT.FGClient.dll (1,839), TheMultiplayerGuys.Utility.dll (1,713), Coffee.SoftMaskForUGUI.dll (1,397) and mvvmbindings.dll (1,247). This identifies TheMultiplayerGuys.FGCommon and MT.FGClient as priority code assemblies for the port.

Important original UI prefab targets include MainMenuCanvas, PB_UI_InGameMenu, Prefab_UI_Client_Game_Overlay, PB_UI_Playing, PB_UI_SharedOverlay, Prefab_UI_Menu_Options, Prefab_UI_Character_Customiser, Menu_Screen_Lobby, Menu_Screen__Main and Menu_Screen__Settings. The prefab index contains serialized GameObject hierarchies and component references, not just filenames.
