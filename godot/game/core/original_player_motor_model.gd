class_name OriginalPlayerMotorModel
extends RefCounted

## Physics model reconstructed from FallGuysCharacterController and MotorFunction ISIL.
## It consumes exact tuning values from OriginalCharacterControllerData. Surface
## modifiers default to 1.0; state-machine/animation details remain separate.

const DATA = preload("res://game/core/original_character_controller_data.gd")
const EPSILON := 0.00001

static func max_speed_for_state(state_name: String) -> float:
	match state_name:
		"normal":
			return DATA.NORMAL_MAX_SPEED
		"get_up":
			return DATA.GET_UP_MAX_SPEED
		"rolling":
			return DATA.ROLLING_MAX_SPEED
		"rolling_air":
			return DATA.ROLLING_IN_AIR_MAX_SPEED
		"grabbing":
			return DATA.GRABBING_MAX_SPEED
		"grabbing_attempt":
			return DATA.GRABBING_ATTEMPT_MAX_SPEED
		"carry":
			return DATA.CARRY_MAX_SPEED
		_:
			return DATA.NORMAL_MAX_SPEED

static func turn_speed_for_state(state_name: String, grounded: bool = true) -> float:
	match state_name:
		"normal":
			return DATA.NORMAL_TURN_SPEED if grounded else DATA.AERIAL_TURN_SPEED
		"rolling":
			return DATA.ROLLING_TURN_SPEED if grounded else DATA.ROLLING_IN_AIR_TURN_SPEED
		"grabbing":
			return DATA.GRABBING_TURN_SPEED
		"grabbing_attempt":
			return DATA.GRABBING_ATTEMPT_TURN_SPEED
		"grabbed":
			return DATA.GRABBED_TURN_SPEED
		"dive":
			return DATA.DIVE_TURN_SPEED
		_:
			return DATA.NORMAL_TURN_SPEED

static func can_jump(time_since_grounded: float, temporarily_disable_jump_buffer: bool, motor_state_allows_jump: bool = true) -> bool:
	return motor_state_allows_jump and not temporarily_disable_jump_buffer and time_since_grounded <= DATA.GROUNDED_JUMP_TIME_TOLERANCE

static func can_dive(motor_state_allows_dive: bool, is_grabbing: bool, is_carrying: bool, slope_angle_degrees: float) -> bool:
	return motor_state_allows_dive and not is_grabbing and not is_carrying and slope_angle_degrees <= DATA.MAX_SLOPE_INCLINE

static func can_perform_grab(is_performing_grab: bool, cooldown_timer: float) -> bool:
	return not is_performing_grab and cooldown_timer <= 0.0

static func get_grab_cooldown() -> float:
	return DATA.GRAB_COOLDOWN

static func dive_force_ready(time_active: float) -> bool:
	return time_active >= DATA.DIVE_APPLY_FORCE_AFTER_TIME

static func can_finish_dive(grounded: bool, force_applied: bool, time_active: float) -> bool:
	# Recovered MotorFunctionDiveStateDive enters landing only when grounded
	# and after the dive has remained active for more than 0.2 seconds.
	return grounded and force_applied and time_active > 0.2

static func get_target_velocity(direction: Vector3, speed: float, surface_normal: Vector3 = Vector3.UP, grounded: bool = true, current_vertical_velocity: float = 0.0, maintain_vertical_velocity: bool = true) -> Vector3:
	var planar_direction := direction
	if grounded and surface_normal.length_squared() > EPSILON:
		planar_direction = direction.slide(surface_normal.normalized())
	planar_direction.y = 0.0
	if planar_direction.length_squared() > EPSILON:
		planar_direction = planar_direction.normalized() * speed
	else:
		planar_direction = Vector3.ZERO
	planar_direction.y = current_vertical_velocity if maintain_vertical_velocity else 0.0
	return planar_direction

static func determine_new_horizontal_velocity(
	current_velocity: Vector3,
	target_velocity: Vector3,
	grounded: bool,
	delta: float,
	surface_velocity_modifier: float = 1.0,
	surface_acceleration_modifier: float = 1.0
) -> Vector3:
	var current := Vector3(current_velocity.x, 0.0, current_velocity.z)
	var target := Vector3(target_velocity.x, 0.0, target_velocity.z)
	var difference := current.distance_to(target)
	if difference <= EPSILON or delta <= 0.0:
		return target if difference <= EPSILON else current

	var drag_curve := "normal_drag" if grounded else "aerial_drag"
	var normalized_difference := clampf(difference / (DATA.NORMAL_MAX_SPEED * 2.0), 0.0, 1.0)
	var drag_scale := DATA.evaluate_curve(drag_curve, normalized_difference)
	var drag_step := drag_scale * difference * delta * surface_velocity_modifier
	var updated := current.move_toward(target, maxf(drag_step, 0.0))

	var normalized_forward_speed := clampf(target.length() / DATA.NORMAL_MAX_SPEED, 0.0, 1.0)
	var forward_acceleration := DATA.evaluate_curve("forward_acceleration", normalized_forward_speed)
	var acceleration_step := forward_acceleration * delta * surface_acceleration_modifier
	updated = updated.move_toward(target, maxf(acceleration_step, 0.0))

	var turn_angle := updated.angle_to(target)
	var turn_modifier := DATA.evaluate_curve("turn_mod", clampf(turn_angle / PI, 0.0, 1.0))
	updated = updated.move_toward(target, maxf(turn_modifier * difference, 0.0))
	return updated

static func apply_jump_velocity(current_velocity: Vector3, grabbed: bool = false) -> Vector3:
	var jump_force: Vector3 = DATA.GRABBED_JUMP_FORCE if grabbed else DATA.JUMP_FORCE
	return current_velocity + jump_force

static func calculate_dive_velocity(
	current_velocity: Vector3,
	facing_direction: Vector3,
	character_right: Vector3,
	grounded: bool,
	dive_force_modifier: float = 1.0
) -> Vector3:
	var angle := DATA.DIVE_ANGLE_DEGREES if grounded else DATA.AIR_DIVE_ANGLE_DEGREES
	var force := DATA.DIVE_FORCE if grounded else DATA.AIR_DIVE_FORCE
	var direction := facing_direction.normalized().rotated(character_right.normalized(), deg_to_rad(angle))
	return current_velocity + direction * force * dive_force_modifier
