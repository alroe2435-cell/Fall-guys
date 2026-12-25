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
