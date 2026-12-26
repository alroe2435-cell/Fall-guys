extends Node

const SESSION_SCRIPT := preload("res://game/core/round_session.gd")

func _ready() -> void:
	var session = SESSION_SCRIPT.new()
	print("Fall Guys Season 1 Legacy reconstruction shell loaded.")
	print("Status: source reconstruction required; no gameplay is being simulated.")
	print("Round-session state: ", session.current_state)
