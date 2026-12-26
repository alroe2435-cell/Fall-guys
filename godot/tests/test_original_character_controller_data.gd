extends SceneTree

const DATA = preload("res://game/core/original_character_controller_data.gd")

func _initialize() -> void:
	_assert(is_equal_approx(DATA.NORMAL_MAX_SPEED, 9.5), "original normal max speed")
	_assert(is_equal_approx(DATA.GET_UP_MAX_SPEED, 9.5), "original get-up max speed")
	_assert(is_equal_approx(DATA.JUMP_FORCE.y, 15.0), "original jump force")
	_assert(is_equal_approx(DATA.GRABBED_JUMP_FORCE.y, 6.0), "original grabbed jump force")
	_assert(is_equal_approx(DATA.DIVE_FORCE, 16.5), "original ground dive force")
	_assert(is_equal_approx(DATA.AIR_DIVE_FORCE, 7.0), "original air dive force")
	_assert(is_equal_approx(DATA.GRAB_COOLDOWN, 0.5), "original grab cooldown")
	_assert(is_equal_approx(DATA.evaluate_curve("normal_drag", 0.0), 5.5), "normal drag curve first key")
	_assert(is_equal_approx(DATA.evaluate_curve("normal_drag", 1.0015869), 5.0), "normal drag curve last key")
	_assert(is_equal_approx(DATA.evaluate_curve("forward_acceleration", 0.0), 8.0), "forward acceleration first key")
	_assert(is_equal_approx(DATA.evaluate_curve("forward_acceleration", 1.0), 10.0), "forward acceleration last key")
	if failures == 0:
		print("PASS: original character controller data tests")
		quit(0)
	else:
		push_error("FAIL: %d original character data assertion(s)" % failures)
		quit(1)

var failures := 0

func _assert(condition: bool, description: String) -> void:
	if condition:
		print("PASS: ", description)
	else:
		failures += 1
		push_error("FAIL: " + description)
