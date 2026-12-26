extends Node3D

const STAGE_SCENE = preload("res://game/scenes/seesaw_legacy.tscn")
const CHARACTER_SCENE = preload("res://game/scenes/fallguy_character_legacy.tscn")
const DATA = preload("res://game/core/original_character_controller_data.gd")
const CAMERA_SCRIPT = preload("res://game/scripts/player_follow_camera.gd")
const TOUCH_SCRIPT = preload("res://game/scripts/mobile_touch_controls.gd")

var stage_instance: Node3D
var character_instance: Node3D
var player_body: RigidBody3D
var follow_camera: Camera3D

func _ready() -> void:
	stage_instance = STAGE_SCENE.instantiate()
	stage_instance.name = "OriginalSeeSawStage"
	add_child(stage_instance)

	character_instance = CHARACTER_SCENE.instantiate()
	character_instance.name = "OriginalFallGuyPrefab"
	add_child(character_instance)

	await get_tree().process_frame
	var player_candidate := get_tree().get_first_node_in_group("player")
	if player_candidate is RigidBody3D:
		player_body = player_candidate as RigidBody3D
		player_body.global_position = DATA.SEESAW_SPAWN_POSITION + Vector3.UP * 0.05
		_build_camera()
		_build_touch_controls()
	else:
		push_error("Original FallGuy Rigidbody root was not created by the prefab builder.")

func _build_camera() -> void:
	follow_camera = Camera3D.new()
	follow_camera.name = "PlayerFollowCamera"
	follow_camera.set_script(CAMERA_SCRIPT)
	follow_camera.current = true
	add_child(follow_camera)
	follow_camera.global_position = player_body.global_position + Vector3(0.0, 4.5, 8.0)

func _build_touch_controls() -> void:
	var controls := CanvasLayer.new()
	controls.name = "MobileTouchControls"
	controls.set_script(TOUCH_SCRIPT)
	add_child(controls)
