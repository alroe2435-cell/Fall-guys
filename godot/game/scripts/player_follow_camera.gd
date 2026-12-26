extends Camera3D

@export var follow_offset := Vector3(0.0, 4.5, 8.0)
@export var look_offset := Vector3(0.0, 1.0, 0.0)
@export var follow_speed := 5.0

var _target: Node3D

func _ready() -> void:
	add_to_group("player_camera")
	current = true

func _process(delta: float) -> void:
	if _target == null or not is_instance_valid(_target):
		var candidate := get_tree().get_first_node_in_group("player")
		if candidate is Node3D:
			_target = candidate as Node3D
	if _target == null:
		return
	var desired_position := _target.global_position + follow_offset
	var blend := 1.0 - exp(-follow_speed * delta)
	global_position = global_position.lerp(desired_position, blend)
	look_at(_target.global_position + look_offset, Vector3.UP)
