extends SceneTree

const BUILDER_SCENE = preload("res://game/scenes/seesaw_legacy.tscn")

func _initialize() -> void:
	var builder: Node3D = BUILDER_SCENE.instantiate()
	root.add_child(builder)
	await process_frame
	var stats: Dictionary = builder.get_meta("build_stats", {})
	print("See Saw source reconstruction stats: ", JSON.stringify(stats))
	_assert(stats.get("status") == "SCENE_GRAPH_BUILT_WITH_UNIMPLEMENTED_COMPONENTS", "original See Saw scene graph builds")
	_assert(int(stats.get("game_objects", 0)) >= 600, "original stage GameObjects reconstructed")
	_assert(int(stats.get("mesh_instances", 0)) >= 250, "original stage meshes reconstructed")
	_assert(int(stats.get("colliders", 0)) >= 30, "original stage colliders reconstructed")
	_assert(int(stats.get("rigidbodies", 0)) >= 20, "original stage rigidbodies reconstructed")
	_assert(int(stats.get("hinge_joints", 0)) >= 20, "original stage hinge joints reconstructed")
	_assert(int(stats.get("missing_meshes", 0)) <= 5, "stage mesh references resolved")
	if failures == 0:
		print("PASS: original See Saw stage reconstruction integration test")
		quit(0)
	else:
		push_error("FAIL: %d See Saw integration assertion(s)" % failures)
		quit(1)

var failures := 0

func _assert(condition: bool, description: String) -> void:
	if condition:
		print("PASS: ", description)
	else:
		failures += 1
		push_error("FAIL: " + description)
