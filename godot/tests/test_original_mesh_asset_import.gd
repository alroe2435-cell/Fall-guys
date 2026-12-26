extends SceneTree

const BODY_PATH := "res://game/assets/original_meshes/Body_4c67ee28f7.obj"

func _initialize() -> void:
	var resource: Resource = ResourceLoader.load(BODY_PATH)
	if resource == null:
		push_error("Original Body mesh failed to import: " + BODY_PATH)
		quit(1)
		return
	if not resource is Mesh:
		push_error("Original Body asset did not import as a Mesh resource.")
		quit(1)
		return
	var mesh := resource as Mesh
	if mesh.get_surface_count() <= 0:
		push_error("Original Body mesh imported without surfaces.")
		quit(1)
		return
	print("PASS: original Fall Guys Body mesh imported; surfaces=", mesh.get_surface_count())
	quit(0)
