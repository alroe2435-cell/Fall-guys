extends SceneTree

const SESSION_SCRIPT = preload("res://game/core/round_session.gd")

func _initialize() -> void:
	var session = SESSION_SCRIPT.new()
	_assert(session.current_state == SESSION_SCRIPT.State.IDLE, "initial state is IDLE")
	_assert(not session.transition_to(SESSION_SCRIPT.State.IN_ROUND, "test"), "cannot skip lobby/countdown")
	_assert(not session.transition_to(SESSION_SCRIPT.State.LOBBY, ""), "transition requires evidence")
	_assert(session.transition_to(SESSION_SCRIPT.State.LOBBY, "local test fixture"), "IDLE -> LOBBY")
	_assert(session.transition_to(SESSION_SCRIPT.State.COUNTDOWN, "local test fixture"), "LOBBY -> COUNTDOWN")
	_assert(session.transition_to(SESSION_SCRIPT.State.IN_ROUND, "local test fixture"), "COUNTDOWN -> IN_ROUND")
	_assert(session.transition_to(SESSION_SCRIPT.State.ROUND_RESULTS, "local test fixture"), "IN_ROUND -> ROUND_RESULTS")
	_assert(session.transition_to(SESSION_SCRIPT.State.MATCH_RESULTS, "local test fixture"), "ROUND_RESULTS -> MATCH_RESULTS")
	_assert(session.transition_history.size() == 5, "history records accepted transitions only")
	session.reset()
	_assert(session.current_state == SESSION_SCRIPT.State.IDLE, "reset restores IDLE")
	_assert(session.transition_history.is_empty(), "reset clears transition history")
	if failures == 0:
		print("PASS: round-session state tests")
		quit(0)
	else:
		push_error("FAIL: %d round-session assertion(s)" % failures)
		quit(1)

var failures := 0

func _assert(condition: bool, description: String) -> void:
	if condition:
		print("PASS: ", description)
	else:
		failures += 1
		push_error("FAIL: " + description)
