extends SceneTree

const GAMEPLAY_SCENE = preload("res://game/scenes/season1_gameplay.tscn")
const DATA = preload("res://game/core/original_character_controller_data.gd")

func _initialize() -> void:
	var gameplay: Node3D = GAMEPLAY_SCENE.instantiate()
	root.add_child(gameplay)
	await process_frame
	await process_frame
	var player := get_first_node_in_group("player")
	var camera := get_first_node_in_group("player_camera")
	var stage := gameplay.get_node_or_null("OriginalSeeSawStage")
	var character := gameplay.get_node_or_null("OriginalFallGuyPrefab")
	_assert(player is RigidBody3D, "original FallGuy player Rigidbody is present")
	_assert(camera is Camera3D, "player follow camera is present")
	_assert(stage != null, "original See Saw stage is present")
	_assert(character != null, "original FallGuy prefab is present")
	if stage != null:
		var stage_stats: Dictionary = stage.get_meta("build_stats", {})
		_assert(int(stage_stats.get("game_objects", 0)) >= 600, "original stage graph instantiated")
	if character != null:
		var rig_stats: Dictionary = character.get_meta("build_stats", {})
		_assert(int(rig_stats.get("skinned_meshes", 0)) >= 1, "original player body skin instantiated")
	if player is RigidBody3D:
		var body := player as RigidBody3D
		_assert(is_equal_approx(body.mass, DATA.PLAYER_MASS), "original player mass applied")
		_assert(is_equal_approx(body.gravity_scale, DATA.GRAVITY_SCALE), "original player gravity applied")
		_assert(absf(body.global_position.x - DATA.SEESAW_SPAWN_POSITION.x) < 0.5, "original center spawn X applied")
		_assert(absf(body.global_position.z - DATA.SEESAW_SPAWN_POSITION.z) < 0.5, "original center spawn Z applied")
		for frame in range(30):
			await physics_frame
		_assert(body.global_position.y > -3.0, "player remains in the reconstructed stage physics world")
		Input.action_press("move_forward")
		for frame in range(30):
			await physics_frame
		Input.action_release("move_forward")
		_assert(body.global_position.z < DATA.SEESAW_SPAWN_POSITION.z - 0.2 or body.linear_velocity.z < -0.2, "original player motor moves forward")
	if failures == 0:
		print("PASS: original Fall Guys Season 1 gameplay scene integration")
		quit(0)
	else:
		push_error("FAIL: %d Season 1 gameplay scene assertion(s)" % failures)
		quit(1)

var failures := 0

func _assert(condition: bool, description: String) -> void:
	if condition:
		print("PASS: ", description)
	else:
		failures += 1
		push_error("FAIL: " + description)
