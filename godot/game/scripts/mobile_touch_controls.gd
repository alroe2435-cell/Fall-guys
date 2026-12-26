extends CanvasLayer

@export var force_visible := false

func _ready() -> void:
	if not force_visible and not DisplayServer.is_touchscreen_available() and not OS.has_feature("mobile"):
		return
	var root := Control.new()
	root.name = "TouchControls"
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_PASS
	add_child(root)
	var viewport_size := get_viewport().get_visible_rect().size
	var left_x := 34.0
	var base_y := viewport_size.y - 168.0
	_add_button(root, "◀", "move_left", Vector2(left_x, base_y + 56.0), Vector2(64, 56))
	_add_button(root, "▶", "move_right", Vector2(left_x + 132.0, base_y + 56.0), Vector2(64, 56))
	_add_button(root, "▲", "move_forward", Vector2(left_x + 66.0, base_y), Vector2(64, 56))
	_add_button(root, "▼", "move_back", Vector2(left_x + 66.0, base_y + 112.0), Vector2(64, 56))
	var right_x := viewport_size.x - 126.0
	_add_button(root, "JUMP", "jump", Vector2(right_x, viewport_size.y - 236.0), Vector2(92, 58))
	_add_button(root, "DIVE", "dive", Vector2(right_x, viewport_size.y - 166.0), Vector2(92, 58))
	_add_button(root, "GRAB", "grab", Vector2(right_x, viewport_size.y - 96.0), Vector2(92, 58))

func _add_button(parent: Control, caption: String, action_name: String, button_position: Vector2, button_size: Vector2) -> void:
	var button := Button.new()
	button.text = caption
	button.position = button_position
	button.size = button_size
	button.focus_mode = Control.FOCUS_NONE
	button.modulate = Color(1.0, 1.0, 1.0, 0.78)
	button.button_down.connect(func() -> void: Input.action_press(action_name))
	button.button_up.connect(func() -> void: Input.action_release(action_name))
	button.tree_exiting.connect(func() -> void: Input.action_release(action_name))
	parent.add_child(button)
