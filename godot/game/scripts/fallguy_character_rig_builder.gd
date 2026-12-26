extends Node3D

## Reconstructs the original Fall Guy prefab hierarchy and its skinned Body mesh.
## It uses the AssetRipper prefab graph, Unity Mesh bind poses, vertex bone indices
## and weights. AnimationController curves are extracted separately and applied
## in a later step; this builder does not claim animation parity yet.

@export_file("*.json") var rig_graph_path := "res://game/data/fallguy-prefab-rig-graph.json"
@export_file("*.json") var mesh_manifest_path := "res://game/data/unity-yaml-mesh-export-report.json"

var _objects_by_id: Dictionary = {}
var _transform_to_object: Dictionary = {}
var _nodes_by_id: Dictionary = {}
var _mesh_by_source: Dictionary = {}
var _building: Dictionary = {}
var _stats: Dictionary = {}

func _ready() -> void:
	set_meta("build_stats", build_original_character())

func build_original_character() -> Dictionary:
	_objects_by_id.clear()
	_transform_to_object.clear()
	_nodes_by_id.clear()
	_mesh_by_source.clear()
	_building.clear()
	_stats = {
		"game_objects": 0,
		"mesh_instances": 0,
		"skinned_meshes": 0,
		"skeleton_bones": 0,
		"skin_vertices": 0,
		"skin_errors": 0,
		"colliders": 0,
		"rigidbodies": 0,
		"status": "NOT_BUILT"
	}
	if not FileAccess.file_exists(rig_graph_path) or not FileAccess.file_exists(mesh_manifest_path):
		_stats["status"] = "MISSING_RIG_OR_MESH_DATA"
		push_error("Original Fall Guy rig graph or mesh manifest is missing.")
		return _stats

	var graph: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(rig_graph_path))
	var manifest: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(mesh_manifest_path))
	for record in manifest.get("meshes", []):
		_mesh_by_source[String(record.get("source_path", ""))] = record
	for object_data in graph.get("objects", []):
		var object_id := int(object_data.get("file_id", 0))
		_objects_by_id[object_id] = object_data
		var transform_id := int(object_data.get("transform_file_id", 0))
		if transform_id != 0:
			_transform_to_object[transform_id] = object_id

	for object_id in _objects_by_id.keys():
		_create_object_node(int(object_id))

	var skeletons_by_root: Dictionary = {}
	for object_data in graph.get("objects", []):
		var object_id := int(object_data.get("file_id", 0))
		var node: Node3D = _nodes_by_id.get(object_id)
		if node == null:
			continue
		_add_colliders(node, object_data)
		_add_static_meshes(node, object_data)
		for skinned_renderer in object_data.get("skinned_renderers", []):
			var skin_result := _add_skinned_mesh(node, object_data, skinned_renderer, skeletons_by_root)
			if not skin_result:
				_stats["skin_errors"] += 1

	_stats["game_objects"] = _objects_by_id.size()
	_stats["status"] = "CHARACTER_HIERARCHY_AND_SKIN_BUILT_WITH_ANIMATION_PENDING"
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
	var parent_node: Node = self
	if parent_object_id != 0 and parent_object_id != object_id and _objects_by_id.has(parent_object_id):
		parent_node = _create_object_node(parent_object_id)

	var rigidbodies: Array = object_data.get("rigidbodies", [])
	var colliders: Array = object_data.get("colliders", [])
	var node: Node3D
	if not rigidbodies.is_empty():
		node = RigidBody3D.new()
	elif not colliders.is_empty():
		node = StaticBody3D.new()
	else:
		node = Node3D.new()
	node.name = _safe_node_name(String(object_data.get("name", "GameObject"))) + "__" + str(object_id)
	parent_node.add_child(node)
	_nodes_by_id[object_id] = node
	_apply_transform(node, object_data)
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
		_stats["rigidbodies"] += 1
	_building.erase(object_id)
	return node

func _apply_transform(node: Node3D, object_data: Dictionary) -> void:
	var p := _vector3_from_unity(object_data.get("position", {}), true)
	var s := _vector3_from_unity(object_data.get("scale", {"x":1,"y":1,"z":1}), false)
	var r: Dictionary = object_data.get("rotation", {"x":0,"y":0,"z":0,"w":1})
	var q := Quaternion(-float(r.get("x",0.0)), -float(r.get("y",0.0)), float(r.get("z",0.0)), float(r.get("w",1.0))).normalized()
	node.transform = Transform3D(Basis(q).scaled(s), p)

func _add_static_meshes(node: Node3D, object_data: Dictionary) -> void:
	var skinned_component_ids: Array = []
	for renderer in object_data.get("skinned_renderers", []):
		skinned_component_ids.append(int(renderer.get("component_file_id", 0)))
	for mesh_ref in object_data.get("mesh_references", []):
		if mesh_ref.get("component_type") == "SkinnedMeshRenderer":
			continue
		var mesh_info: Dictionary = mesh_ref.get("mesh", {})
		var mesh := _resolve_mesh(mesh_info)
		if mesh == null:
			continue
		var instance := MeshInstance3D.new()
		instance.name = "OriginalMesh_" + str(_stats["mesh_instances"])
		instance.mesh = mesh
		node.add_child(instance)
		_stats["mesh_instances"] += 1

func _add_skinned_mesh(node: Node3D, object_data: Dictionary, renderer: Dictionary, skeletons_by_root: Dictionary) -> bool:
	var mesh_info: Dictionary = renderer.get("mesh", {})
	var source_path := String(mesh_info.get("resolved_asset_path", ""))
	if source_path.is_empty() or not _mesh_by_source.has(source_path):
		return false
	var mesh_record: Dictionary = _mesh_by_source[source_path]
	var skin_data: Dictionary = mesh_record.get("skin_data", {})
	if skin_data.is_empty():
		return false
	var bone_ids: Array = renderer.get("bone_transform_file_ids", [])
	if bone_ids.is_empty():
		var static_mesh := _resolve_mesh(mesh_info)
		if static_mesh == null:
			return false
		var static_instance := MeshInstance3D.new()
		static_instance.mesh = static_mesh
		static_instance.name = "OriginalSkinnedFallback"
		node.add_child(static_instance)
		_stats["mesh_instances"] += 1
		return true

	var skeleton_root_id := _find_skeleton_root_transform()
	if skeleton_root_id == 0:
		return false
	var skeleton: Skeleton3D = skeletons_by_root.get(skeleton_root_id)
	if skeleton == null:
		var root_object_id := int(_transform_to_object.get(skeleton_root_id, 0))
		var root_node: Node3D = _nodes_by_id.get(root_object_id)
		if root_node == null:
			return false
		skeleton = Skeleton3D.new()
		skeleton.name = "OriginalSkeleton"
		root_node.add_child(skeleton)
		if not _build_skeleton_bones(skeleton, skeleton_root_id, bone_ids):
			skeleton.queue_free()
			return false
		skeletons_by_root[skeleton_root_id] = skeleton
		_stats["skeleton_bones"] += skeleton.get_bone_count()

	var base_mesh := _resolve_mesh(mesh_info)
	if base_mesh == null:
		return false
	var vertex_weights: Array = skin_data.get("vertex_bone_weights", [])
	var vertex_indices: Array = skin_data.get("vertex_bone_indices", [])
	if vertex_weights.is_empty() or vertex_indices.size() != vertex_weights.size():
		return false
	var remap: Array[int] = []
	for original_bone_id in bone_ids:
		var skeleton_index := skeleton.find_bone(_bone_name_for_transform(int(original_bone_id)))
		if skeleton_index < 0:
			return false
		remap.append(skeleton_index)

	var skinned_mesh := ArrayMesh.new()
	for surface in range(base_mesh.get_surface_count()):
		var arrays: Array = base_mesh.surface_get_arrays(surface)
		var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		if vertices.size() != vertex_weights.size():
			return false
		var bones := PackedInt32Array()
		var weights := PackedFloat32Array()
		for vertex_index in range(vertices.size()):
			var weight_row: Array = vertex_weights[vertex_index]
			var index_row: Array = vertex_indices[vertex_index]
			for influence in range(4):
				var original_index := int(index_row[influence]) if influence < index_row.size() else 0
				var weight := float(weight_row[influence]) if influence < weight_row.size() else 0.0
				var skeleton_index := remap[original_index] if original_index >= 0 and original_index < remap.size() else 0
				bones.append(skeleton_index)
				weights.append(weight)
		arrays[Mesh.ARRAY_BONES] = bones
		arrays[Mesh.ARRAY_WEIGHTS] = weights
		skinned_mesh.add_surface_from_arrays(base_mesh.surface_get_primitive_type(surface), arrays)
		var material := base_mesh.surface_get_material(surface)
		if material != null:
			skinned_mesh.surface_set_material(surface, material)

	var bind_poses: Array = skin_data.get("bind_poses", [])
	if bind_poses.size() != bone_ids.size():
		return false
	var skin := Skin.new()
	for original_index in range(bone_ids.size()):
		var bone_id := int(bone_ids[original_index])
		var skeleton_index := skeleton.find_bone(_bone_name_for_transform(bone_id))
		skin.add_bind(skeleton_index, _matrix_to_transform(bind_poses[original_index]))
	var instance := MeshInstance3D.new()
	instance.name = "OriginalSkinnedMesh"
	instance.mesh = skinned_mesh
	instance.skin = skin
	instance.skeleton = instance.get_path_to(skeleton)
	node.add_child(instance)
	_stats["mesh_instances"] += 1
	_stats["skinned_meshes"] += 1
	_stats["skin_vertices"] += vertex_weights.size()
	return true

func _build_skeleton_bones(skeleton: Skeleton3D, skeleton_root_id: int, bone_ids: Array) -> bool:
	var required: Dictionary = {}
	for bone_id_value in bone_ids:
		var current := int(bone_id_value)
		while current != 0 and current != skeleton_root_id and not required.has(current):
			required[current] = true
			var object_id := int(_transform_to_object.get(current, 0))
			if object_id == 0:
				break
			var object_data: Dictionary = _objects_by_id[object_id]
			current = int(object_data.get("parent_transform_file_id", 0))
	var ordered: Array[int] = []
	for transform_id in required.keys():
		_append_bone_parent_first(int(transform_id), required, ordered)
	var transform_to_bone: Dictionary = {}
	for transform_id in ordered:
		var object_id := int(_transform_to_object.get(transform_id, 0))
		if object_id == 0:
			return false
		var object_data: Dictionary = _objects_by_id[object_id]
		var bone_name := _safe_node_name(String(object_data.get("name", "Bone"))) + "__" + str(transform_id)
		var index := skeleton.add_bone(bone_name)
		transform_to_bone[transform_id] = index
	for transform_id in ordered:
		var object_id := int(_transform_to_object.get(transform_id, 0))
		var object_data: Dictionary = _objects_by_id[object_id]
		var index := int(transform_to_bone[transform_id])
		var parent_transform_id := int(object_data.get("parent_transform_file_id", 0))
		var parent_index := int(transform_to_bone.get(parent_transform_id, -1))
		skeleton.set_bone_parent(index, parent_index)
		skeleton.set_bone_rest(index, _transform_from_object(object_data))
	return skeleton.get_bone_count() > 0

func _append_bone_parent_first(transform_id: int, required: Dictionary, ordered: Array[int]) -> void:
	if ordered.has(transform_id):
		return
	var object_id := int(_transform_to_object.get(transform_id, 0))
	if object_id == 0:
		return
	var object_data: Dictionary = _objects_by_id[object_id]
	var parent_id := int(object_data.get("parent_transform_file_id", 0))
	if required.has(parent_id):
		_append_bone_parent_first(parent_id, required, ordered)
	ordered.append(transform_id)

func _find_skeleton_root_transform() -> int:
	for object_id in _objects_by_id.keys():
		var object_data: Dictionary = _objects_by_id[object_id]
		if String(object_data.get("name", "")) == "SKELETON":
			return int(object_data.get("transform_file_id", 0))
	return 0

func _bone_name_for_transform(transform_id: int) -> String:
	var object_id := int(_transform_to_object.get(transform_id, 0))
	if object_id == 0:
		return ""
	var object_data: Dictionary = _objects_by_id[object_id]
	return _safe_node_name(String(object_data.get("name", "Bone"))) + "__" + str(transform_id)

func _transform_from_object(object_data: Dictionary) -> Transform3D:
	var p := _vector3_from_unity(object_data.get("position", {}), true)
	var s := _vector3_from_unity(object_data.get("scale", {"x":1,"y":1,"z":1}), false)
	var r: Dictionary = object_data.get("rotation", {"x":0,"y":0,"z":0,"w":1})
	var q := Quaternion(-float(r.get("x",0.0)), -float(r.get("y",0.0)), float(r.get("z",0.0)), float(r.get("w",1.0))).normalized()
	return Transform3D(Basis(q).scaled(s), p)

func _matrix_to_transform(matrix: Dictionary) -> Transform3D:
	var x_axis := Vector3(float(matrix.get("e00",1.0)), float(matrix.get("e10",0.0)), -float(matrix.get("e20",0.0)))
	var y_axis := Vector3(float(matrix.get("e01",0.0)), float(matrix.get("e11",1.0)), -float(matrix.get("e21",0.0)))
	var z_axis := Vector3(-float(matrix.get("e02",0.0)), -float(matrix.get("e12",0.0)), float(matrix.get("e22",1.0)))
	var origin := Vector3(float(matrix.get("e03",0.0)), float(matrix.get("e13",0.0)), -float(matrix.get("e23",0.0)))
	return Transform3D(Basis(x_axis, y_axis, z_axis), origin)

func _resolve_mesh(mesh_info: Dictionary) -> Mesh:
	var guid := String(mesh_info.get("guid", ""))
	var file_id := int(mesh_info.get("file_id", 0))
	if guid == "0000000000000000e000000000000000" and file_id == 10202:
		return BoxMesh.new()
	var source_path := String(mesh_info.get("resolved_asset_path", ""))
	if source_path.is_empty() or not _mesh_by_source.has(source_path):
		return null
	var record: Dictionary = _mesh_by_source[source_path]
	var resource_path := "res://game/assets/original_meshes/" + String(record.get("output", "")).get_file()
	var resource: Resource = ResourceLoader.load(resource_path)
	return resource as Mesh if resource is Mesh else null

func _add_colliders(node: Node3D, object_data: Dictionary) -> void:
	for collider_data in object_data.get("colliders", []):
		var shape: Shape3D
		match String(collider_data.get("type", "")):
			"BoxCollider":
				var box := BoxShape3D.new()
				box.size = _vector3_from_unity(collider_data.get("size", {"x":1,"y":1,"z":1}), false)
				shape = box
			"SphereCollider":
				var sphere := SphereShape3D.new()
				sphere.radius = float(collider_data.get("radius", 0.5))
				shape = sphere
			"CapsuleCollider":
				var capsule := CapsuleShape3D.new()
				capsule.radius = float(collider_data.get("radius", 0.5))
				capsule.height = maxf(float(collider_data.get("height", 1.0)), capsule.radius * 2.0)
				shape = capsule
		if shape == null:
			continue
		var collision := CollisionShape3D.new()
		collision.shape = shape
		collision.position = _vector3_from_unity(collider_data.get("center", {}), true)
		node.add_child(collision)
		_stats["colliders"] += 1

static func _vector3_from_unity(value: Variant, flip_z: bool) -> Vector3:
	if not (value is Dictionary):
		return Vector3.ZERO
	var z := float(value.get("z", 0.0))
	return Vector3(float(value.get("x", 0.0)), float(value.get("y", 0.0)), -z if flip_z else z)

static func _safe_node_name(value: String) -> String:
	var cleaned := value.replace("/", "_").replace(":", "_").replace("\\", "_")
	return cleaned if not cleaned.is_empty() else "GameObject"
