extends SceneTree

const BUILDER_SCENE = preload("res://game/scenes/seesaw_legacy.tscn")

func _initialize() -> void:
	var builder: Node3D = BUILDER_SCENE.instantiate()
	builder.scene_graph_path = "res://tests/fixtures/seesaw-scene-graph.json"
	builder.mesh_manifest_path = "res://tests/fixtures/mesh-manifest.json"
	root.add_child(builder)
	await process_frame
	var stats: Dictionary = builder.get_meta("build_stats", {})
	_assert(stats.get("status") == "SCENE_GRAPH_BUILT_WITH_UNIMPLEMENTED_COMPONENTS", "scene graph builder completed")
	_assert(stats.get("game_objects") == 2, "both Unity GameObjects reconstructed")
	_assert(stats.get("mesh_instances") == 2, "both built-in cube meshes reconstructed")
	_assert(stats.get("colliders") == 2, "both original box colliders reconstructed")
	_assert(stats.get("rigidbodies") == 2, "both Unity rigidbodies reconstructed")
	_assert(stats.get("hinge_joints") == 1, "connected Unity hinge joint reconstructed")
	_assert(_contains_hinge(builder), "hinge joint node exists")
	if failures == 0:
		print("PASS: original See Saw scene builder tests")
		quit(0)
	else:
		push_error("FAIL: %d See Saw builder assertion(s)" % failures)
		quit(1)

var failures := 0

func _contains_hinge(node: Node) -> bool:
	if node is HingeJoint3D:
		return true
	for child in node.get_children():
		if _contains_hinge(child):
			return true
	return false

func _assert(condition: bool, description: String) -> void:
	if condition:
		print("PASS: ", description)
	else:
		failures += 1
		push_error("FAIL: " + description)
