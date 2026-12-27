extends SceneTree

const MOTOR = preload("res://game/core/original_player_motor_model.gd")
const DATA = preload("res://game/core/original_character_controller_data.gd")

func _initialize() -> void:
	_assert(MOTOR.can_jump(0.19, false), "jump buffer remains valid inside 0.2s tolerance")
	_assert(not MOTOR.can_jump(0.21, false), "jump buffer expires after original tolerance")
	_assert(not MOTOR.can_jump(0.1, true), "temporary jump-buffer disable is respected")
	_assert(not MOTOR.can_jump(0.1, false, false), "motor state can deny jump")
	_assert(MOTOR.can_dive(true, false, false, 47.0), "dive allowed below original slope limit")
	_assert(not MOTOR.can_dive(true, false, false, 49.0), "dive blocked above original slope limit")
	_assert(not MOTOR.can_dive(true, true, false, 0.0), "dive blocked while performing grab")
	_assert(not MOTOR.can_dive(true, false, true, 0.0), "dive blocked while carrying")
	_assert(MOTOR.can_perform_grab(false, 0.0), "grab available when cooldown is clear")
	_assert(not MOTOR.can_perform_grab(true, 0.0), "grab blocked while already performing")
	_assert(not MOTOR.can_perform_grab(false, 0.01), "grab blocked during cooldown")
	_assert(not MOTOR.dive_force_ready(0.089), "dive force waits for original 0.09s delay")
	_assert(MOTOR.dive_force_ready(0.09), "dive force activates at original 0.09s delay")
	_assert(not MOTOR.can_finish_dive(true, true, 0.2), "dive cannot land at the 0.2s boundary")
	_assert(MOTOR.can_finish_dive(true, true, 0.201), "dive can land after 0.2s when grounded and force applied")
	_assert(not MOTOR.can_finish_dive(false, true, 0.3), "dive cannot enter landing while airborne")
	_assert(not MOTOR.can_finish_dive(true, false, 0.3), "dive cannot enter landing before its force is applied")
	var jump_velocity: Vector3 = MOTOR.apply_jump_velocity(Vector3.ZERO)
	_assert(is_equal_approx(jump_velocity.y, 15.0), "jump uses original 15 vertical force")
	var grabbed_jump: Vector3 = MOTOR.apply_jump_velocity(Vector3.ZERO, true)
	_assert(is_equal_approx(grabbed_jump.y, 6.0), "grabbed jump uses original 6 vertical force")
	var target: Vector3 = MOTOR.get_target_velocity(Vector3(0, 0, -1), DATA.NORMAL_MAX_SPEED)
	_assert(is_equal_approx(target.length(), 9.5), "target velocity uses original normal max speed")
	var ground_target: Vector3 = MOTOR.get_target_velocity(Vector3(1, 0, 0), 5.0, Vector3.UP, true)
	var ground_velocity: Vector3 = MOTOR.determine_new_horizontal_velocity(Vector3.ZERO, ground_target, true, 0.02)
	_assert(ground_velocity.length() > 0.0, "ground motor accelerates toward requested velocity")
	var air_velocity: Vector3 = MOTOR.determine_new_horizontal_velocity(Vector3.ZERO, ground_target, false, 0.02)
	_assert(air_velocity.length() > 0.0, "aerial motor accelerates toward requested velocity")
	var dive: Vector3 = MOTOR.calculate_dive_velocity(Vector3.ZERO, Vector3(0, 0, -1), Vector3.RIGHT, true)
	_assert(is_equal_approx(dive.length(), 16.5), "ground dive uses original 16.5 force")
	var air_dive: Vector3 = MOTOR.calculate_dive_velocity(Vector3.ZERO, Vector3(0, 0, -1), Vector3.RIGHT, false)
	_assert(is_equal_approx(air_dive.length(), 7.0), "air dive uses original 7 force")
	if failures == 0:
		print("PASS: source-derived player motor model tests")
		quit(0)
	else:
		push_error("FAIL: %d player motor assertion(s)" % failures)
		quit(1)

var failures := 0

func _assert(condition: bool, description: String) -> void:
	if condition:
		print("PASS: ", description)
	else:
		failures += 1
		push_error("FAIL: " + description)
