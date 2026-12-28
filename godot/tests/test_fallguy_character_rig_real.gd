extends SceneTree

const CHARACTER_SCENE = preload("res://game/scenes/fallguy_character_legacy.tscn")

func _initialize() -> void:
	var character: Node3D = CHARACTER_SCENE.instantiate()
	root.add_child(character)
	await process_frame
	var stats: Dictionary = character.get_meta("build_stats", {})
	print("Original Fall Guy prefab reconstruction stats: ", JSON.stringify(stats))
	_assert(stats.get("status") in ["CHARACTER_RIG_AND_TRANSFORM_CLIPS_IMPORTED", "CHARACTER_HIERARCHY_AND_SKIN_BUILT_WITH_ANIMATION_PENDING"], "original character prefab builds")
	_assert(int(stats.get("game_objects", 0)) >= 130, "original prefab hierarchy reconstructed")
	_assert(int(stats.get("skinned_meshes", 0)) >= 1, "original body skin imported")
	_assert(int(stats.get("skeleton_bones", 0)) >= 34, "original body skeleton bones imported")
	_assert(int(stats.get("skin_vertices", 0)) >= 1000, "original body vertex weights imported")
	_assert(int(stats.get("skin_errors", 0)) == 0, "no original skin import errors")
	_assert(int(stats.get("colliders", 0)) >= 5, "original player colliders reconstructed")
	_assert(int(stats.get("rigidbodies", 0)) >= 4, "original ragdoll rigidbodies reconstructed")
	_assert(int(stats.get("animation_clips", 0)) > 0, "original transform animation clips imported")
	_assert(int(stats.get("animation_tracks", 0)) > 0, "original transform animation tracks imported")
	var mapped_state_names: Array = stats.get("mapped_animator_state_names", [])
	var unsupported_state_names: Array = stats.get("unsupported_animator_state_names", [])
	var unsupported_state_details: Array = stats.get("unsupported_animator_state_details", [])
	_assert(mapped_state_names.size() == int(stats.get("mapped_animator_states", 0)), "mapped Animator state names are reported")
	_assert(unsupported_state_names.size() == int(stats.get("unsupported_animator_states", 0)), "unsupported Animator state names are reported")
	_assert(unsupported_state_details.size() == unsupported_state_names.size(), "unsupported Animator state diagnostics are complete")
	for detail in unsupported_state_details:
		_assert(not str(detail.get("reason", "")).is_empty(), "each unsupported Animator state has a diagnostic reason")
	var body_node := character.find_child("Body__*", true, false)
	_assert(body_node != null, "original Body GameObject exists")
	var mesh_instance := character.find_child("OriginalSkinnedMesh", true, false)
	_assert(mesh_instance is MeshInstance3D, "original skinned mesh instance exists")
	var animation_player := character.get_node_or_null("OriginalAnimationPlayer") as AnimationPlayer
	_assert(animation_player != null, "original animation player is instantiated")
	if animation_player != null:
		var animation_names: PackedStringArray = animation_player.get_meta("original_animation_names", PackedStringArray())
		_assert(not animation_names.is_empty(), "original animation library contains clips")
		if not animation_names.is_empty():
			_assert(character.call("play_original_animation", str(animation_names[0])), "original animation clip can be played")
		var state_map: Dictionary = animation_player.get_meta("original_state_to_animation", {})
		_assert(not state_map.is_empty(), "source Animator states map to recovered original clips")
		if not state_map.is_empty():
			var state_name := str(state_map.keys()[0])
			_assert(character.call("play_original_state", state_name), "source Animator state can be played by its original state name")
	if failures == 0:
		print("PASS: original Fall Guy prefab rig integration test")
		quit(0)
	else:
		push_error("FAIL: %d original Fall Guy integration assertion(s)" % failures)
		quit(1)

var failures := 0

func _assert(condition: bool, description: String) -> void:
	if condition:
		print("PASS: ", description)
	else:
		failures += 1
		push_error("FAIL: " + description)
