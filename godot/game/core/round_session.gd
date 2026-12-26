class_name RoundSession
extends RefCounted

## State model only. It does not invent original round rules or server outcomes.
enum State {
	IDLE,
	LOBBY,
	COUNTDOWN,
	IN_ROUND,
	ROUND_RESULTS,
	MATCH_RESULTS,
	DISCONNECTED
}

const ALLOWED_TRANSITIONS := {
	State.IDLE: [State.LOBBY, State.DISCONNECTED],
	State.LOBBY: [State.COUNTDOWN, State.DISCONNECTED],
	State.COUNTDOWN: [State.IN_ROUND, State.LOBBY, State.DISCONNECTED],
	State.IN_ROUND: [State.ROUND_RESULTS, State.DISCONNECTED],
	State.ROUND_RESULTS: [State.COUNTDOWN, State.MATCH_RESULTS, State.DISCONNECTED],
	State.MATCH_RESULTS: [State.LOBBY, State.DISCONNECTED],
	State.DISCONNECTED: [State.IDLE]
}

var current_state: State = State.IDLE
var transition_history: Array[Dictionary] = []

func can_transition(next_state: State) -> bool:
	return ALLOWED_TRANSITIONS.get(current_state, []).has(next_state)

func transition_to(next_state: State, evidence: String) -> bool:
	if not can_transition(next_state):
		return false
	if evidence.strip_edges().is_empty():
		return false
	transition_history.append({
		"from": current_state,
		"to": next_state,
		"evidence": evidence
	})
	current_state = next_state
	return true

func reset() -> void:
	current_state = State.IDLE
	transition_history.clear()
