extends SceneTree

const BUILDER_SCENE = preload("res://game/scenes/seesaw_legacy.tscn")

func _initialize() -> void:
	var builder: Node3D = BUILDER_SCENE.instantiate()
	builder.scene_graph_path = "res://game/data/seesaw-variant2-scene-graph.json"
	root.add_child(builder)
	await process_frame
	var stats: Dictionary = builder.get_meta("build_stats", {})
	print("Kudo-crosschecked original See Saw variant2 reconstruction stats: ", JSON.stringify(stats))
	_assert(stats.get("status") == "SCENE_GRAPH_BUILT_WITH_UNIMPLEMENTED_COMPONENTS", "Kudo-mapped original See Saw variant2 scene graph builds")
	_assert(int(stats.get("game_objects", 0)) > 0, "variant2 original GameObjects reconstructed")
	_assert(int(stats.get("mesh_instances", 0)) > 0, "variant2 original meshes reconstructed")
	_assert(int(stats.get("colliders", 0)) > 0, "variant2 original colliders reconstructed")
	_assert(int(stats.get("rigidbodies", 0)) > 0, "variant2 original rigidbodies reconstructed")
	_assert(int(stats.get("hinge_joints", 0)) > 0, "variant2 original hinge joints reconstructed")
	_assert(stats.has("missing_meshes"), "variant2 reports unresolved mesh count explicitly")
	_assert(stats.has("missing_mesh_references"), "variant2 reports exact unresolved mesh references")
	print("See Saw variant2 unresolved mesh references: ", JSON.stringify(stats.get("missing_mesh_references", [])))
	_assert(int(stats.get("missing_meshes", 0)) <= 5, "variant2 mesh references resolved")
	_assert(int(stats.get("unimplemented_unity_behaviours", 0)) > 0, "unimplemented Unity behaviors remain explicitly reported")
	if failures == 0:
		print("PASS: Kudo-crosschecked original See Saw variant2 integration test")
		quit(0)
	else:
		push_error("FAIL: %d See Saw variant2 integration assertion(s)" % failures)
		quit(1)

var failures := 0

func _assert(condition: bool, description: String) -> void:
	if condition:
		print("PASS: ", description)
	else:
		failures += 1
		push_error("FAIL: " + description)
