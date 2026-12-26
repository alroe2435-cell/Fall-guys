extends SceneTree

const BUILDER_SCENE = preload("res://game/scenes/fallguy_character_legacy.tscn")

func _initialize() -> void:
	var builder: Node3D = BUILDER_SCENE.instantiate()
	builder.rig_graph_path = "res://tests/fixtures/fallguy-rig-graph.json"
	builder.mesh_manifest_path = "res://tests/fixtures/fallguy-skin-mesh-manifest.json"
	root.add_child(builder)
	await process_frame
	var stats: Dictionary = builder.get_meta("build_stats", {})
	print("Fall Guy rig test stats: ", JSON.stringify(stats))
	_assert(stats.get("status") == "CHARACTER_HIERARCHY_AND_SKIN_BUILT_WITH_ANIMATION_PENDING", "character hierarchy builds")
	_assert(stats.get("game_objects") == 7, "all prefab GameObjects reconstructed")
	_assert(stats.get("skeleton_bones") == 2, "original bone hierarchy reconstructed")
	_assert(stats.get("skinned_meshes") == 1, "skinned body mesh reconstructed")
	_assert(stats.get("skin_vertices") == 3, "all source vertices receive skin weights")
	_assert(stats.get("skin_errors") == 0, "no skin reconstruction errors")
	_assert(stats.get("rigidbodies") == 2, "ragdoll rigidbodies reconstructed")
	_assert(stats.get("joints") == 1, "ConfigurableJoint reconstructed")
	var body_node := builder.find_child("Body__7", true, false)
	var mesh_instance := body_node.find_child("OriginalSkinnedMesh", true, false) if body_node != null else null
	_assert(mesh_instance is MeshInstance3D, "body skinned MeshInstance exists")
	if mesh_instance is MeshInstance3D:
		var skeleton := mesh_instance.get_node(mesh_instance.skeleton)
		_assert(skeleton is Skeleton3D, "body mesh references its Skeleton3D")
		_assert((mesh_instance.mesh as Mesh).get_surface_count() == 1, "skinned body surface exists")
	if failures == 0:
		print("PASS: original Fall Guy skeleton and skin import tests")
		quit(0)
	else:
		push_error("FAIL: %d Fall Guy rig assertion(s)" % failures)
		quit(1)

var failures := 0

func _assert(condition: bool, description: String) -> void:
	if condition:
		print("PASS: ", description)
	else:
		failures += 1
		push_error("FAIL: " + description)
