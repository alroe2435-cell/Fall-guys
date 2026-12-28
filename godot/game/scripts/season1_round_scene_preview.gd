extends Node3D

## Loads a source-backed Unity scene graph as a structural preview.
## This does not implement the original round's MonoBehaviour gameplay rules.

@export_file("*.json") var round_catalog_path := "res://game/data/season1-round-catalog.json"
@export_dir var graph_root_path := "res://game/data/all-scene-graphs"
@export_file("*.json") var mesh_manifest_path := "res://game/data/unity-yaml-mesh-export-report.json"

var current_preview: Node3D
var last_result: Dictionary = {}

func load_round_preview(round_name: String, allow_unverified_candidate: bool = false) -> Dictionary:
	if not FileAccess.file_exists(round_catalog_path):
		return _fail("ROUND_CATALOG_MISSING", round_catalog_path)
	if not FileAccess.file_exists(mesh_manifest_path):
		return _fail("MESH_MANIFEST_MISSING", mesh_manifest_path)

	var catalog_value: Variant = JSON.parse_string(FileAccess.get_file_as_string(round_catalog_path))
	if not (catalog_value is Dictionary):
		return _fail("ROUND_CATALOG_INVALID", round_catalog_path)

	var selected: Dictionary = {}
	for row in catalog_value.get("rounds", []):
		if row is Dictionary and str(row.get("official_round_name", "")) == round_name:
			selected = row
			break
	if selected.is_empty():
		return _fail("ROUND_NOT_IN_SEASON1_CATALOG", round_name)

	var original_mapping_status := str(selected.get("mapping_status", "no_scene_name_match"))
	var preview_mapping_status := original_mapping_status
	var source_scene_name := ""
	var relative_graph_path := ""
	var evidence_source := "original_source_round_scene_mapping"
	var source_rows: Array = selected.get("source_scenes", [])
	var source: Dictionary = {}
	var kudo_evidence: Dictionary = selected.get("kudo_evidence", {})
	for candidate in source_rows:
		if candidate is Dictionary and bool(candidate.get("graph_available", false)):
			source = candidate
			break

	var cross_build_status := str(kudo_evidence.get("cross_build_mapping_status", ""))
	if original_mapping_status == "confirmed_scene_name_match" and not source.is_empty():
		relative_graph_path = str(source.get("graph_path", ""))
		source_scene_name = str(source.get("scene_name", ""))
	elif cross_build_status == "kudo_config_crosschecked_to_original_scene_asset":
		relative_graph_path = str(kudo_evidence.get("original_graph_path", ""))
		source_scene_name = str(kudo_evidence.get("matched_original_scene_name", ""))
		if relative_graph_path.is_empty() or source_scene_name.is_empty():
			return _fail("KUDO_CROSSBUILD_SCENE_REFERENCE_INCOMPLETE", round_name)
		preview_mapping_status = "kudo_crossbuild_scene_reference_only"
		evidence_source = "kudo_round_config_plus_original_windows_scene_inventory"
	elif original_mapping_status == "candidate_scene_name_match_not_verified":
		if not allow_unverified_candidate:
			return _fail("SCENE_MATCH_REQUIRES_REVIEW", original_mapping_status)
		if source.is_empty():
			return _fail("NO_AVAILABLE_SCENE_GRAPH", round_name)
		relative_graph_path = str(source.get("graph_path", ""))
		source_scene_name = str(source.get("scene_name", ""))
	else:
		return _fail("NO_SOURCE_SCENE_GRAPH", original_mapping_status)

	if relative_graph_path.is_empty() or relative_graph_path.begins_with("/") or relative_graph_path.contains(".."):
		return _fail("INVALID_SCENE_GRAPH_PATH", relative_graph_path)
	var graph_path := graph_root_path.path_join(relative_graph_path)
	if not FileAccess.file_exists(graph_path):
		return _fail("SCENE_GRAPH_FILE_MISSING", graph_path)

	if current_preview != null and is_instance_valid(current_preview):
		current_preview.queue_free()
		current_preview = null

	var builder := Node3D.new()
	builder.name = "SourceScenePreview_" + _safe_name(round_name)
	builder.set_script(load("res://game/scripts/unity_scene_runtime_builder.gd"))
	builder.set("scene_graph_path", graph_path)
	builder.set("mesh_manifest_path", mesh_manifest_path)
	builder.set_meta("official_round_name", round_name)
	builder.set_meta("source_scene_name", source_scene_name)
	builder.set_meta("mapping_status", preview_mapping_status)
	builder.set_meta("original_mapping_status", original_mapping_status)
	builder.set_meta("evidence_source", evidence_source)
	builder.set_meta("preview_only", true)
	add_child(builder)
	current_preview = builder

	var stats: Dictionary = builder.get_meta("build_stats", {})
	var build_status := str(stats.get("status", "BUILD_STATUS_MISSING"))
	var built_objects := int(stats.get("game_objects", 0))
	if build_status != "SCENE_GRAPH_BUILT_WITH_UNIMPLEMENTED_COMPONENTS" or built_objects <= 0:
		builder.queue_free()
		current_preview = null
		return _fail("SCENE_GRAPH_BUILD_FAILED", "%s; game_objects=%d" % [build_status, built_objects])

	last_result = {
		"status": "STRUCTURAL_PREVIEW_BUILT_NOT_PLAYABLE_ROUND",
		"official_round_name": round_name,
		"source_scene_name": source_scene_name,
		"mapping_status": original_mapping_status,
		"preview_mapping_status": preview_mapping_status,
		"cross_build_mapping_status": kudo_evidence.get("cross_build_mapping_status", ""),
		"evidence_source": evidence_source,
		"preview_only": true,
		"build_stats": stats,
	}
	return last_result
func _fail(code: String, detail: String) -> Dictionary:
	last_result = {"status": code, "detail": detail, "preview_only": true}
	return last_result

func _safe_name(value: String) -> String:
	var result := ""
	for character in value:
		if character.is_valid_identifier() or character == " ":
			result += character
		else:
			result += "_"
	return result.replace(" ", "_")
