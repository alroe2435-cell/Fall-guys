extends RigidBody3D

## Physics-driven controller for the original Fall Guy Rigidbody root.
## Tuning values are sourced from the original controller data and prefab.
## Target interaction, animation-state transitions and server-authoritative
## movement are not yet implemented in this local reconstruction slice.

const MOTOR = preload("res://game/core/original_player_motor_model.gd")
const DATA = preload("res://game/core/original_character_controller_data.gd")

@export var motor_state := "normal"
@export var allow_jump_buffer := true

var _ground_probe: RayCast3D
var _grounded := false
var _ground_normal := Vector3.UP
var _time_since_grounded := 999.0
var _jump_requested := false
var _dive_requested := false
var _dive_active := false
var _dive_elapsed := 0.0
var _dive_force_applied := false
var _dive_previous_continuous_cd := false
var _grab_cooldown := 0.0
var _is_grabbing := false
var _is_carrying := false
var _is_grabbed := false
var _move_input := Vector2.ZERO
var _camera: Camera3D

func _ready() -> void:
	add_to_group("player")
	mass = DATA.PLAYER_MASS
	gravity_scale = DATA.GRAVITY_SCALE
	angular_damp = DATA.PLAYER_ANGULAR_DRAG
	can_sleep = false
	contact_monitor = true
	max_contacts_reported = 8
	center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	center_of_mass = DATA.PLAYER_CAPSULE_CENTER
	_ensure_input_map()
	_ground_probe = RayCast3D.new()
	_ground_probe.name = "OriginalGroundProbe"
	_ground_probe.position = Vector3(0.0, 0.12, 0.0)
	_ground_probe.target_position = Vector3(0.0, -0.32, 0.0)
	_ground_probe.collision_mask = collision_mask
	_ground_probe.exclude_parent = true
	_ground_probe.enabled = true
	add_child(_ground_probe)

func _physics_process(delta: float) -> void:
	if _ground_probe != null:
		_ground_probe.force_raycast_update()
		_grounded = _ground_probe.is_colliding()
		_ground_normal = _ground_probe.get_collision_normal() if _grounded else Vector3.UP
	if _grounded:
		_time_since_grounded = 0.0
	else:
		_time_since_grounded += delta
	_grab_cooldown = maxf(_grab_cooldown - delta, 0.0)
	_move_input = Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	if Input.is_action_just_pressed("jump"):
		_jump_requested = true
	if Input.is_action_just_pressed("dive"):
		_dive_requested = true
	if Input.is_action_pressed("grab") and MOTOR.can_perform_grab(_is_grabbing, _grab_cooldown):
		_is_grabbing = true
		_grab_cooldown = MOTOR.get_grab_cooldown()
	if Input.is_action_just_released("grab"):
		_is_grabbing = false
	_find_player_camera()

func _integrate_forces(state: PhysicsDirectBodyState3D) -> void:
	var delta := state.step
	var forward := -state.transform.basis.z
	var right := state.transform.basis.x
	if _camera != null:
		forward = -_camera.global_basis.z
		right = _camera.global_basis.x
	forward.y = 0.0
	right.y = 0.0
	forward = forward.normalized()
	right = right.normalized()
	var desired_direction := right * _move_input.x - forward * _move_input.y
	if desired_direction.length_squared() > 1.0:
		desired_direction = desired_direction.normalized()

	var speed := MOTOR.max_speed_for_state(motor_state)
	if _is_carrying:
		speed = DATA.CARRY_MAX_SPEED
	var target_velocity := MOTOR.get_target_velocity(
		desired_direction,
		speed,
		_ground_normal,
		_grounded,
		state.linear_velocity.y
	)
	var updated_velocity := MOTOR.determine_new_horizontal_velocity(
		state.linear_velocity,
		target_velocity,
		_grounded,
		delta
	)
	state.linear_velocity.x = updated_velocity.x
	state.linear_velocity.z = updated_velocity.z

	if _jump_requested:
		if MOTOR.can_jump(_time_since_grounded, not allow_jump_buffer, _grounded):
			state.linear_velocity = MOTOR.apply_jump_velocity(state.linear_velocity, _is_grabbed)
		_jump_requested = false

	if _dive_requested:
		var slope_angle := rad_to_deg(Vector3.UP.angle_to(_ground_normal))
		if MOTOR.can_dive(motor_state == "normal", _is_grabbing, _is_carrying, slope_angle):
			_dive_active = true
			_dive_elapsed = 0.0
			_dive_force_applied = false
			_dive_previous_continuous_cd = continuous_cd
			continuous_cd = true
			center_of_mass = Vector3(0.0, 0.65, 0.0)
			motor_state = "dive"
		_dive_requested = false

	if _dive_active:
		_dive_elapsed += delta
		if not _dive_force_applied and MOTOR.dive_force_ready(_dive_elapsed):
			state.linear_velocity = MOTOR.calculate_dive_velocity(
				state.linear_velocity,
				forward,
				right,
				_grounded
			)
			_dive_force_applied = true
		if MOTOR.can_finish_dive(_grounded, _dive_force_applied, _dive_elapsed):
			_dive_active = false
			center_of_mass = DATA.PLAYER_CAPSULE_CENTER
			continuous_cd = _dive_previous_continuous_cd
			motor_state = "normal"

	if desired_direction.length_squared() > 0.01 and not _dive_active:
		var current_forward := -state.transform.basis.z
		current_forward.y = 0.0
		current_forward = current_forward.normalized()
		var turn_angle := atan2(current_forward.cross(desired_direction).y, current_forward.dot(desired_direction))
		var turn_rate := MOTOR.turn_speed_for_state(motor_state, _grounded)
		state.angular_velocity.y = clampf(turn_angle * 4.0, -turn_rate, turn_rate)

func set_mobile_move_input(value: Vector2) -> void:
	_move_input = value.limit_length(1.0)

func request_jump() -> void:
	_jump_requested = true

func request_dive() -> void:
	_dive_requested = true

func set_carrying(value: bool) -> void:
	_is_carrying = value

func set_grabbed(value: bool) -> void:
	_is_grabbed = value

func _find_player_camera() -> void:
	if _camera != null and is_instance_valid(_camera):
		return
	for candidate in get_tree().get_nodes_in_group("player_camera"):
		if candidate is Camera3D:
			_camera = candidate as Camera3D
			return

func _ensure_input_map() -> void:
	_add_key_action("move_left", KEY_A)
	_add_key_action("move_right", KEY_D)
	_add_key_action("move_forward", KEY_W)
	_add_key_action("move_back", KEY_S)
	_add_key_action("jump", KEY_SPACE)
	_add_key_action("dive", KEY_SHIFT)
	_add_key_action("grab", KEY_E)

func _add_key_action(action_name: String, keycode: Key) -> void:
	if not InputMap.has_action(action_name):
		InputMap.add_action(action_name)
	for event in InputMap.action_get_events(action_name):
		if event is InputEventKey and (event as InputEventKey).physical_keycode == keycode:
			return
	var key_event := InputEventKey.new()
	key_event.physical_keycode = keycode
	InputMap.action_add_event(action_name, key_event)
