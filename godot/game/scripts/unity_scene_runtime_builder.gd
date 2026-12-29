extends Node3D

## Builds the original See Saw Unity scene graph from the evidence artifacts
## produced by the AssetRipper conversion workflow. The scene graph retains
## original transforms, mesh references, primitive/mesh colliders, rigidbodies,
## hinge joints and lights. Unity MonoBehaviour gameplay scripts, materials,
## particle systems, animation and audio are not silently faked.

@export_file("*.json") var scene_graph_path := "res://game/data/seesaw-scene-graph.json"
@export_file("*.json") var mesh_manifest_path := "res://game/data/unity-yaml-mesh-export-report.json"

var _objects_by_id: Dictionary = {}
var _transform_to_object: Dictionary = {}
var _component_to_object: Dictionary = {}
var _nodes_by_id: Dictionary = {}
var _mesh_by_source: Dictionary = {}
var _building: Dictionary = {}
var _stats: Dictionary = {}

func _ready() -> void:
	var result := build_original_scene()
	set_meta("build_stats", result)

func build_original_scene() -> Dictionary:
	_objects_by_id.clear()
	_transform_to_object.clear()
	_component_to_object.clear()
	_nodes_by_id.clear()
	_mesh_by_source.clear()
	_building.clear()
	_stats = {
		"game_objects": 0,
		"mesh_instances": 0,
		"missing_meshes": 0,
		"missing_mesh_references": [],
		"colliders": 0,
		"rigidbodies": 0,
		"hinge_joints": 0,
		"skipped_hinge_joints": 0,
		"lights": 0,
		"unimplemented_unity_behaviours": 0
	}

	if not FileAccess.file_exists(scene_graph_path):
		push_error("Missing original Unity scene graph: " + scene_graph_path)
		_stats["status"] = "MISSING_SCENE_GRAPH"
		return _stats
	if not FileAccess.file_exists(mesh_manifest_path):
		push_error("Missing original Unity mesh manifest: " + mesh_manifest_path)
		_stats["status"] = "MISSING_MESH_MANIFEST"
		return _stats

	var graph: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(scene_graph_path))
	var manifest: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(mesh_manifest_path))
	for mesh_record in manifest.get("meshes", []):
		_mesh_by_source[str(mesh_record.get("source_path", ""))] = mesh_record

	for object_data in graph.get("objects", []):
		var object_id := int(object_data.get("file_id", 0))
		_objects_by_id[object_id] = object_data
		var transform_id := int(object_data.get("transform_file_id", 0))
		if transform_id != 0:
			_transform_to_object[transform_id] = object_id
		for rigidbody_data in object_data.get("rigidbodies", []):
			_component_to_object[int(rigidbody_data.get("component_file_id", 0))] = object_id

	for object_id in _objects_by_id.keys():
		_create_object_node(int(object_id))

	for object_data in graph.get("objects", []):
		var object_id := int(object_data.get("file_id", 0))
		var object_node: Node3D = _nodes_by_id.get(object_id)
		if object_node == null:
			continue
		var original_behaviours: Array = object_data.get("mono_behaviours", [])
		object_node.set_meta("original_unity_mono_behaviours", original_behaviours)
		_add_mesh_instances(object_node, object_data)
		_add_colliders(object_node, object_data)
		_add_lights(object_node, object_data)
		_stats["unimplemented_unity_behaviours"] += int(object_data.get("mono_behaviours", []).size())

	_add_hinge_joints(graph.get("objects", []))
	_stats["game_objects"] = _objects_by_id.size()
	_stats["status"] = "SCENE_GRAPH_BUILT_WITH_UNIMPLEMENTED_COMPONENTS"
	return _stats

func _create_object_node(object_id: int) -> Node3D:
	if _nodes_by_id.has(object_id):
		return _nodes_by_id[object_id]
	if _building.has(object_id):
		return self
	_building[object_id] = true

	var object_data: Dictionary = _objects_by_id[object_id]
	var parent_transform_id := int(object_data.get("parent_transform_file_id", 0))
	var parent_object_id := int(_transform_to_object.get(parent_transform_id, 0))
	var rigidbodies: Array = object_data.get("rigidbodies", [])
	var colliders: Array = object_data.get("colliders", [])
	var has_solid_collider := false
	var has_trigger_collider := false
	for collider_data in colliders:
		if not bool(collider_data.get("enabled", 1)):
			continue
		if bool(collider_data.get("is_trigger", 0)):
			has_trigger_collider = true
		else:
			has_solid_collider = true
	var is_rigidbody := not rigidbodies.is_empty()
	var parent_node: Node = self
	if not is_rigidbody and parent_object_id != 0 and parent_object_id != object_id and _objects_by_id.has(parent_object_id):
		parent_node = _create_object_node(parent_object_id)

	var node: Node3D
	if is_rigidbody:
		node = RigidBody3D.new()
	elif has_solid_collider:
		node = StaticBody3D.new()
	elif has_trigger_collider:
		node = Area3D.new()
	else:
		node = Node3D.new()

	var raw_name := str(object_data.get("name", "GameObject"))
	node.name = _safe_node_name(raw_name) + "__" + str(object_id)
	parent_node.add_child(node)
	_nodes_by_id[object_id] = node
	if is_rigidbody:
		node.transform = _global_transform_for_object(object_data)
	else:
		_apply_unity_transform(node, object_data)

	if not bool(object_data.get("active", 1)):
		node.visible = false
		node.process_mode = Node.PROCESS_MODE_DISABLED

	if node is RigidBody3D:
		var body := node as RigidBody3D
		var rb: Dictionary = rigidbodies[0]
		body.mass = maxf(float(rb.get("mass", 1.0)), 0.001)
		body.linear_damp = float(rb.get("drag", 0.0))
		body.angular_damp = float(rb.get("angular_drag", 0.05))
		body.gravity_scale = 1.0 if bool(rb.get("use_gravity", 1)) else 0.0
		if bool(rb.get("is_kinematic", 0)):
			body.freeze = true
			body.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
		_stats["rigidbodies"] += 1

	_building.erase(object_id)
	return node

func _global_transform_for_object(object_data: Dictionary) -> Transform3D:
	var chain: Array = []
	var current: Dictionary = object_data
	var visited: Dictionary = {}
	while not current.is_empty():
		var current_id := int(current.get("file_id", 0))
		if visited.has(current_id):
			break
		visited[current_id] = true
		chain.push_front(current)
		var parent_transform_id := int(current.get("parent_transform_file_id", 0))
		var parent_object_id := int(_transform_to_object.get(parent_transform_id, 0))
		if parent_object_id == 0 or not _objects_by_id.has(parent_object_id):
			break
		current = _objects_by_id[parent_object_id]
	var result := Transform3D.IDENTITY
	for item in chain:
		result = result * _transform_from_object(item)
	return result

func _transform_from_object(object_data: Dictionary) -> Transform3D:
	var position := _vector3_from_unity(object_data.get("position", {}), true)
	var scale := _vector3_from_unity(object_data.get("scale", {"x":1,"y":1,"z":1}), false)
	var rotation_data: Dictionary = object_data.get("rotation", {"x":0,"y":0,"z":0,"w":1})
	var unity_quaternion := Quaternion(
		float(rotation_data.get("x", 0.0)),
		float(rotation_data.get("y", 0.0)),
		float(rotation_data.get("z", 0.0)),
		float(rotation_data.get("w", 1.0))
	)
	var godot_quaternion := Quaternion(-unity_quaternion.x, -unity_quaternion.y, unity_quaternion.z, unity_quaternion.w).normalized()
	return Transform3D(Basis(godot_quaternion).scaled(scale), position)

func _apply_unity_transform(node: Node3D, object_data: Dictionary) -> void:
	var position := _vector3_from_unity(object_data.get("position", {}), true)
	var scale := _vector3_from_unity(object_data.get("scale", {"x":1,"y":1,"z":1}), false)
	var rotation_data: Dictionary = object_data.get("rotation", {"x":0,"y":0,"z":0,"w":1})
	var unity_quaternion := Quaternion(
		float(rotation_data.get("x", 0.0)),
		float(rotation_data.get("y", 0.0)),
		float(rotation_data.get("z", 0.0)),
		float(rotation_data.get("w", 1.0))
	)
	# Reflect Unity's left-handed Z axis into Godot's right-handed coordinate space.
	var godot_quaternion := Quaternion(-unity_quaternion.x, -unity_quaternion.y, unity_quaternion.z, unity_quaternion.w).normalized()
	node.transform = Transform3D(Basis(godot_quaternion).scaled(scale), position)

func _add_mesh_instances(node: Node3D, object_data: Dictionary) -> void:
	var seen_sources: Dictionary = {}
	for mesh_reference in object_data.get("mesh_references", []):
		var mesh_info: Dictionary = mesh_reference.get("mesh", {})
		var key := str(mesh_info.get("resolved_asset_path", ""))
		var mesh_resource: Mesh = _resolve_mesh(mesh_info)
		if mesh_resource == null:
			_stats["missing_meshes"] += 1
			_record_missing_mesh(mesh_info, str(node.name) + " mesh instance")
			continue
		if seen_sources.has(key) and not key.is_empty():
			continue
		seen_sources[key] = true
		var instance := MeshInstance3D.new()
		instance.name = "OriginalMesh_" + str(_stats["mesh_instances"])
		instance.mesh = mesh_resource
		node.add_child(instance)
		_stats["mesh_instances"] += 1

func _resolve_mesh(mesh_info: Dictionary) -> Mesh:
	var guid := str(mesh_info.get("guid", ""))
	var file_id := int(mesh_info.get("file_id", 0))
	if guid == "0000000000000000e000000000000000" and file_id == 10202:
		return BoxMesh.new()
	var source_path := str(mesh_info.get("resolved_asset_path", ""))
	if source_path.is_empty() or not _mesh_by_source.has(source_path):
		return null
	var record: Dictionary = _mesh_by_source[source_path]
	var output_name := str(record.get("output", "")).get_file()
	var resource_path := "res://game/assets/original_meshes/" + output_name
	var resource: Resource = ResourceLoader.load(resource_path)
	if resource is Mesh:
		return resource as Mesh
	return null

func _record_missing_mesh(mesh_info: Dictionary, context: String) -> void:
	var record := {
		"context": context,
		"guid": str(mesh_info.get("guid", "")),
		"file_id": int(mesh_info.get("file_id", 0)),
		"resolved_asset_path": str(mesh_info.get("resolved_asset_path", ""))
	}
	var missing: Array = _stats.get("missing_mesh_references", [])
	missing.append(record)
	_stats["missing_mesh_references"] = missing

func _add_colliders(node: Node3D, object_data: Dictionary) -> void:
	for collider_data in object_data.get("colliders", []):
		if not bool(collider_data.get("enabled", 1)):
			continue
		var shape := _make_collider_shape(collider_data, node is RigidBody3D)
		if shape == null:
			continue
		var shape_node := CollisionShape3D.new()
		shape_node.name = "OriginalCollider_" + str(_stats["colliders"])
		shape_node.shape = shape
		shape_node.position = _vector3_from_unity(collider_data.get("center", {}), true)
		if bool(collider_data.get("is_trigger", 0)):
			var area: Area3D
			if node is Area3D:
				area = node as Area3D
			else:
				area = Area3D.new()
				area.name = "OriginalTrigger_" + str(_stats["colliders"])
				node.add_child(area)
			area.add_child(shape_node)
		else:
			node.add_child(shape_node)
		_stats["colliders"] += 1

func _make_collider_shape(collider_data: Dictionary, dynamic_body: bool) -> Shape3D:
	var collider_type := str(collider_data.get("type", ""))
	match collider_type:
		"BoxCollider":
			var shape := BoxShape3D.new()
			shape.size = _vector3_from_unity(collider_data.get("size", {"x":1,"y":1,"z":1}), false)
			return shape
		"SphereCollider":
			var shape := SphereShape3D.new()
			shape.radius = float(collider_data.get("radius", 0.5))
			return shape
		"CapsuleCollider":
			var shape := CapsuleShape3D.new()
			shape.radius = float(collider_data.get("radius", 0.5))
			shape.height = maxf(float(collider_data.get("height", 1.0)), shape.radius * 2.0)
			return shape
		"MeshCollider":
			var mesh_info: Dictionary = collider_data.get("mesh", {})
			var mesh := _resolve_mesh(mesh_info)
			if mesh == null:
				_stats["missing_meshes"] += 1
				return null
			if bool(collider_data.get("convex", 0)) or dynamic_body:
				return mesh.create_convex_shape()
			return mesh.create_trimesh_shape()
	return null

func _add_lights(node: Node3D, object_data: Dictionary) -> void:
	for light_data in object_data.get("lights", []):
		var light_type := int(light_data.get("type", 2))
		var light: Light3D
		if light_type == 1:
			light = DirectionalLight3D.new()
		elif light_type == 0:
			light = SpotLight3D.new()
		else:
			light = OmniLight3D.new()
		var color_data: Dictionary = light_data.get("color", {})
		light.light_color = Color(
			float(color_data.get("r", color_data.get("x", 1.0))),
			float(color_data.get("g", color_data.get("y", 1.0))),
			float(color_data.get("b", color_data.get("z", 1.0))),
			float(color_data.get("a", color_data.get("w", 1.0)))
		)
		light.light_energy = float(light_data.get("intensity", 1.0))
		if light is OmniLight3D:
			(light as OmniLight3D).omni_range = maxf(float(light_data.get("range", 5.0)), 0.1)
		elif light is SpotLight3D:
			(light as SpotLight3D).spot_range = maxf(float(light_data.get("range", 5.0)), 0.1)
			(light as SpotLight3D).spot_angle = float(light_data.get("spot_angle", 30.0))
		node.add_child(light)
		_stats["lights"] += 1

func _add_hinge_joints(objects: Array) -> void:
	for object_data in objects:
		var object_id := int(object_data.get("file_id", 0))
		var body_a: Node3D = _nodes_by_id.get(object_id)
		if body_a == null:
			continue
		for joint_data in object_data.get("joints", []):
			var connected_component_id := int(joint_data.get("connected_body_file_id", 0))
			var connected_object_id := int(_component_to_object.get(connected_component_id, 0))
			var body_b: Node3D = _nodes_by_id.get(connected_object_id)
			if not body_a is RigidBody3D or (connected_component_id != 0 and (body_b == null or not body_b is RigidBody3D)):
				_stats["skipped_hinge_joints"] += 1
				continue
			var joint := HingeJoint3D.new()
			joint.name = "OriginalHinge_" + str(joint_data.get("component_file_id", 0))
			add_child(joint)
			joint.node_a = joint.get_path_to(body_a)
			if body_b != null:
				joint.node_b = joint.get_path_to(body_b)
			else:
				joint.node_b = NodePath("")
			var anchor := _vector3_from_unity(joint_data.get("anchor", {}), true)
			joint.global_position = body_a.to_global(anchor)
			var axis_local := _vector3_from_unity(joint_data.get("axis", {"x":0,"y":0,"z":1}), true).normalized()
			var axis_world := (body_a.global_basis * axis_local).normalized()
			if axis_world.length_squared() > 0.9:
				joint.global_transform = Transform3D(Basis(Quaternion(Vector3.UP, axis_world)), joint.global_position)
			var limits: Dictionary = joint_data.get("limits", {})
			if bool(joint_data.get("use_limits", 0)):
				joint.set("angular_limit/enable", true)
				joint.set("angular_limit/lower", float(limits.get("min", -180.0)))
				joint.set("angular_limit/upper", float(limits.get("max", 180.0)))
			var motor: Dictionary = joint_data.get("motor", {})
			if bool(joint_data.get("use_motor", 0)):
				joint.set("motor/enable", true)
				joint.set("motor/target_velocity", float(motor.get("targetVelocity", 0.0)))
				joint.set("motor/max_impulse", float(motor.get("force", 0.0)))
			joint.set_meta("unity_spring", joint_data.get("spring", {}))
			_stats["hinge_joints"] += 1

static func _vector3_from_unity(value: Variant, flip_z: bool) -> Vector3:
	if not value is Dictionary:
		return Vector3.ZERO
	var z := float(value.get("z", 0.0))
	return Vector3(float(value.get("x", 0.0)), float(value.get("y", 0.0)), -z if flip_z else z)

static func _safe_node_name(value: String) -> String:
	var cleaned := value.replace("/", "_").replace(":", "_").replace("\\", "_")
	return cleaned if not cleaned.is_empty() else "GameObject"
