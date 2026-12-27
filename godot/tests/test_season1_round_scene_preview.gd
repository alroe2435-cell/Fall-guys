extends SceneTree

const PREVIEW_SCRIPT = preload("res://game/scripts/season1_round_scene_preview.gd")

func _initialize() -> void:
	var catalog := {
		"rounds": [
			{
				"official_round_name": "See Saw",
				"mapping_status": "confirmed_scene_name_match",
				"source_scenes": [{
					"scene_name": "FallGuy_SeeSaw_100.unity",
					"graph_path": "seesaw-scene-graph.json",
					"graph_available": true
				}]
			},
			{
				"official_round_name": "Egg Scramble",
				"mapping_status": "candidate_scene_name_match_not_verified",
				"source_scenes": [{
					"scene_name": "EggGrab.unity",
					"graph_path": "seesaw-scene-graph.json",
					"graph_available": true
				}]
			},
			{
				"official_round_name": "Dizzy Heights",
				"mapping_status": "no_scene_name_match",
				"source_scenes": []
			}
		]
	}
	var file := FileAccess.open("user://round-preview-test-catalog.json", FileAccess.WRITE)
	file.store_string(JSON.stringify(catalog))
	file.close()

	var preview := Node3D.new()
	preview.set_script(PREVIEW_SCRIPT)
	preview.set("round_catalog_path", "user://round-preview-test-catalog.json")
	preview.set("graph_root_path", "res://tests/fixtures")
	preview.set("mesh_manifest_path", "res://tests/fixtures/mesh-manifest.json")
	root.add_child(preview)
	await process_frame

	var candidate: Dictionary = preview.load_round_preview("Egg Scramble")
	_assert(candidate.get("status") == "SCENE_MATCH_REQUIRES_REVIEW", "candidate scene mapping is not treated as confirmed")
	var unknown: Dictionary = preview.load_round_preview("Dizzy Heights")
	_assert(unknown.get("status") == "NO_SOURCE_SCENE_GRAPH", "unknown round does not load a fabricated scene")
	var confirmed: Dictionary = preview.load_round_preview("See Saw")
	_assert(confirmed.get("status") == "STRUCTURAL_PREVIEW_BUILT_NOT_PLAYABLE_ROUND", "confirmed source scene builds as structural preview")
	_assert(bool(confirmed.get("preview_only", false)), "preview is explicitly marked non-playable")
	var build_stats: Dictionary = confirmed.get("build_stats", {})
	_assert(build_stats.get("status") == "SCENE_GRAPH_BUILT_WITH_UNIMPLEMENTED_COMPONENTS", "scene builder reports a completed source graph build")
	_assert(int(build_stats.get("game_objects", 0)) > 0, "scene builder instantiated source GameObjects")

	if failures == 0:
		print("PASS: evidence-backed Season 1 round scene preview")
		quit(0)
	else:
		push_error("FAIL: %d round preview assertion(s)" % failures)
		quit(1)

var failures := 0

func _assert(condition: bool, description: String) -> void:
	if condition:
		print("PASS: ", description)
	else:
		failures += 1
		push_error("FAIL: " + description)
