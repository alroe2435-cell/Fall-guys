extends Node3D

## Reconstructs the original Fall Guy prefab hierarchy and its skinned Body mesh.
## It uses the AssetRipper prefab graph, Unity Mesh bind poses, vertex bone indices
## and weights. Direct Animator clip states are mapped from source controller data;
## BlendTree conversion and full animation parity remain under active verification.

const DATA = preload("res://game/core/original_character_controller_data.gd")

@export_file("*.json") var rig_graph_path := "res://game/data/fallguy-prefab-rig-graph.json"
@export_file("*.json") var mesh_manifest_path := "res://game/data/unity-yaml-mesh-export-report.json"

var _objects_by_id: Dictionary = {}
var _transform_to_object: Dictionary = {}
var _nodes_by_id: Dictionary = {}
var _component_to_object: Dictionary = {}
var _mesh_by_source: Dictionary = {}
var _building: Dictionary = {}
var _stats: Dictionary = {}
var _active_skeleton: Skeleton3D
var _animation_player: AnimationPlayer

func _ready() -> void:
	set_meta("build_stats", build_original_character())

func build_original_character() -> Dictionary:
	_objects_by_id.clear()
	_transform_to_object.clear()
	_component_to_object.clear()
	_nodes_by_id.clear()
	_mesh_by_source.clear()
	_building.clear()
	_active_skeleton = null
	_animation_player = null
	_stats = {
		"game_objects": 0,
		"mesh_instances": 0,
		"skinned_meshes": 0,
		"skeleton_bones": 0,
		"skin_vertices": 0,
		"skin_errors": 0,
		"colliders": 0,
		"rigidbodies": 0,
		"joints": 0,
		"skipped_joints": 0,
		"animation_clips": 0,
		"animation_tracks": 0,
		"animation_unresolved_tracks": 0,
		"animator_states": 0,
		"mapped_animator_states": 0,
		"unsupported_animator_states": 0,
		"blend_tree_states": 0,
		"blend_tree_definitions": 0,
		"mapped_animator_state_names": [],
		"unsupported_animator_state_names": [],
		"unsupported_animator_state_details": [],
		"status": "NOT_BUILT"
	}
	if not FileAccess.file_exists(rig_graph_path) or not FileAccess.file_exists(mesh_manifest_path):
		_stats["status"] = "MISSING_RIG_OR_MESH_DATA"
		push_error("Original Fall Guy rig graph or mesh manifest is missing.")
		return _stats

	var graph: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(rig_graph_path))
	var manifest: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(mesh_manifest_path))
	for record in manifest.get("meshes", []):
		_mesh_by_source[str(record.get("source_path", ""))] = record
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

	_add_configurable_joints(graph.get("objects", []))
	_build_original_animations()
	_stats["game_objects"] = _objects_by_id.size()
	_stats["status"] = "CHARACTER_RIG_AND_TRANSFORM_CLIPS_IMPORTED" if int(_stats["animation_tracks"]) > 0 else "CHARACTER_HIERARCHY_AND_SKIN_BUILT_WITH_ANIMATION_PENDING"
	return _stats

func _build_original_animations() -> void:
	var data_path := "res://game/data/fallguy-animation-godot.json"
	if not FileAccess.file_exists(data_path):
		return
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(data_path))
	if not (parsed is Dictionary):
		push_error("Normalized original animation data is not a JSON object.")
		return
	_animation_player = AnimationPlayer.new()
	_animation_player.name = "OriginalAnimationPlayer"
	_animation_player.root_node = NodePath("..")
	add_child(_animation_player)
	var library := AnimationLibrary.new()
	var clip_path_to_animation: Dictionary = {}
	for clip_data in parsed.get("clips", []):
		if not (clip_data is Dictionary):
			continue
		var clip_name := str(clip_data.get("name", ""))
		if clip_name.is_empty():
			continue
		var animation := Animation.new()
		animation.length = maxf(float(clip_data.get("duration", 0.0)), 0.001)
		animation.step = 1.0 / maxf(float(clip_data.get("sample_rate", 60.0)), 1.0)
		animation.loop_mode = Animation.LOOP_LINEAR if bool(clip_data.get("loop_time", false)) else Animation.LOOP_NONE
		for track_data in clip_data.get("tracks", []):
			if not (track_data is Dictionary):
				continue
			var target_path := _resolve_animation_track_path(str(track_data.get("unity_path", "")))
			if target_path.is_empty():
				_stats["animation_unresolved_tracks"] += 1
				continue
			var channel := str(track_data.get("channel", ""))
			var track_type := Animation.TYPE_POSITION_3D
			match channel:
				"position":
					track_type = Animation.TYPE_POSITION_3D
				"rotation":
					track_type = Animation.TYPE_ROTATION_3D
				"scale":
					track_type = Animation.TYPE_SCALE_3D
				_:
					continue
			var track_index := animation.add_track(track_type)
			animation.track_set_path(track_index, target_path)
			animation.track_set_interpolation_type(track_index, Animation.INTERPOLATION_LINEAR)
			for key_data in track_data.get("keys", []):
				if not (key_data is Dictionary):
					continue
				var values: Array = key_data.get("value", [])
				var key_value: Variant
				if channel == "rotation":
					if values.size() < 4:
						continue
					key_value = Quaternion(float(values[0]), float(values[1]), float(values[2]), float(values[3])).normalized()
				else:
					if values.size() < 3:
						continue
					key_value = Vector3(float(values[0]), float(values[1]), float(values[2]))
				animation.track_insert_key(track_index, float(key_data.get("time", 0.0)), key_value)
			_stats["animation_tracks"] += 1
		if animation.get_track_count() > 0:
			var safe_name := _safe_node_name(clip_name)
			if library.has_animation(safe_name):
				safe_name += "__" + str(_stats["animation_clips"])
			library.add_animation(safe_name, animation)
			var source_path := str(clip_data.get("source_path", ""))
			if not source_path.is_empty():
				clip_path_to_animation[source_path] = safe_name
			_stats["animation_clips"] += 1
	if _stats["animation_clips"] > 0:
		_animation_player.add_animation_library("", library)
		_animation_player.set_meta("original_animation_names", library.get_animation_list())
		_animation_player.set_meta("unsupported_curve_count", parsed.get("unsupported_curves", []).size())
		_build_animator_state_map(parsed.get("controller", {}), clip_path_to_animation)

func _build_animator_state_map(controller_data: Dictionary, clip_path_to_animation: Dictionary) -> void:
	var state_to_animation: Dictionary = {}
	_stats["blend_tree_definitions"] = controller_data.get("blend_trees", []).size()
	for state_data in controller_data.get("states", []):
		if not (state_data is Dictionary):
			continue
		_stats["animator_states"] += 1
		var state_name := str(state_data.get("name", ""))
		var motion: Dictionary = state_data.get("motion", {})
		var source_path := str(motion.get("resolved_path", ""))
		var motion_type := str(state_data.get("motion_type", "AnimationClip" if not source_path.is_empty() else "unresolved"))
		if motion_type == "BlendTree":
			_stats["blend_tree_states"] += 1
		if not source_path.is_empty() and clip_path_to_animation.has(source_path):
			state_to_animation[state_name] = clip_path_to_animation[source_path]
			continue
		_stats["unsupported_animator_states"] += 1
		_stats["unsupported_animator_state_names"].append(state_name)
		var reason := "motion_path_unresolved"
		if motion_type == "BlendTree":
			reason = "blend_tree_runtime_conversion_pending"
		elif not source_path.is_empty():
			reason = "clip_path_not_in_normalized_animation_catalog"
		_stats["unsupported_animator_state_details"].append({
			"state_name": state_name,
			"motion_type": motion_type,
			"motion_name": str(state_data.get("motion_name", "")),
			"resolved_path": source_path,
			"blend_tree_id": state_data.get("blend_tree_id"),
			"blend_tree_name": str(state_data.get("blend_tree_name", "")),
			"reason": reason,
		})
	_stats["mapped_animator_states"] = state_to_animation.size()
	_stats["mapped_animator_state_names"] = state_to_animation.keys()
	_animation_player.set_meta("original_state_to_animation", state_to_animation)
	_animation_player.set_meta("unsupported_animator_state_details", _stats["unsupported_animator_state_details"])

func play_original_state(state_name: String, blend_time: float = 0.1) -> bool:
	if _animation_player == null:
		return false
	var state_map: Dictionary = _animation_player.get_meta("original_state_to_animation", {})
	if not state_map.has(state_name):
		return false
	return play_original_animation(str(state_map[state_name]), blend_time)

func play_original_animation(animation_name: String, blend_time: float = 0.1) -> bool:
	if _animation_player == null:
		return false
	var library := _animation_player.get_animation_library("")
	if library == null or not library.has_animation(animation_name):
		return false
	_animation_player.play(animation_name, blend_time)
	return true

func _resolve_animation_track_path(unity_path: String) -> NodePath:
	var normalized := unity_path.strip_edges().trim_prefix("/").trim_suffix("/")
	if normalized.is_empty():
		for object_id_value in _objects_by_id.keys():
			var root_data: Dictionary = _objects_by_id[object_id_value]
			if not root_data.get("animators", []).is_empty():
				var animator_root: Node3D = _nodes_by_id.get(int(object_id_value))
				if animator_root != null:
					return get_path_to(animator_root)
		return NodePath()
	var parts: Array[String] = []
	for part in normalized.split("/", false):
		parts.append(str(part))
	var matched_object_id := 0
	var best_score := -1
	for object_id_value in _objects_by_id.keys():
		var object_id := int(object_id_value)
		var chain: Array[String] = []
		var current_id := object_id
		var visited: Dictionary = {}
		while current_id != 0 and _objects_by_id.has(current_id) and not visited.has(current_id):
			visited[current_id] = true
			var item: Dictionary = _objects_by_id[current_id]
			chain.push_front(str(item.get("name", "")))
			var parent_transform_id := int(item.get("parent_transform_file_id", 0))
			current_id = int(_transform_to_object.get(parent_transform_id, 0))
		if chain.size() > parts.size():
			chain = chain.slice(chain.size() - parts.size())
		var matches := chain == parts or (chain.size() >= parts.size() and chain.slice(chain.size() - parts.size()) == parts)
		if matches:
			var score := parts.size()
			if score > best_score:
				best_score = score
				matched_object_id = object_id
	if matched_object_id == 0:
		return NodePath()
	var object_data: Dictionary = _objects_by_id[matched_object_id]
	var transform_id := int(object_data.get("transform_file_id", 0))
	if _active_skeleton != null:
		var bone_name := _bone_name_for_transform(transform_id)
		if not bone_name.is_empty() and _active_skeleton.find_bone(bone_name) >= 0:
			return NodePath(str(get_path_to(_active_skeleton)) + ":" + bone_name)
	var target: Node3D = _nodes_by_id.get(matched_object_id)
	if target == null:
		return NodePath()
	return get_path_to(target)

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
		if str(object_data.get("name", "")) == "FallGuy":
			node.set_script(load("res://game/scripts/original_fallguy_player_controller.gd"))
	elif has_solid_collider:
		node = StaticBody3D.new()
	elif has_trigger_collider:
		node = Area3D.new()
	else:
		node = Node3D.new()
	node.name = _safe_node_name(str(object_data.get("name", "GameObject"))) + "__" + str(object_id)
	node.set_meta("unity_name", str(object_data.get("name", "GameObject")))
	node.set_meta("unity_file_id", object_id)
	parent_node.add_child(node)
	_nodes_by_id[object_id] = node
	if is_rigidbody:
		node.transform = _global_transform_for_object(object_data)
	else:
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
		if str(object_data.get("name", "")) == "FallGuy":
			body.mass = DATA.PLAYER_MASS
			body.angular_damp = DATA.PLAYER_ANGULAR_DRAG
			body.gravity_scale = DATA.GRAVITY_SCALE
			body.center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
			body.center_of_mass = DATA.PLAYER_CAPSULE_CENTER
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
	var p := _vector3_from_unity(object_data.get("position", {}), true)
	var s := _vector3_from_unity(object_data.get("scale", {"x":1,"y":1,"z":1}), false)
	var r: Dictionary = object_data.get("rotation", {"x":0,"y":0,"z":0,"w":1})
	var q := Quaternion(-float(r.get("x",0.0)), -float(r.get("y",0.0)), float(r.get("z",0.0)), float(r.get("w",1.0))).normalized()
	return Transform3D(Basis(q).scaled(s), p)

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
	var source_path := str(mesh_info.get("resolved_asset_path", ""))
	if source_path.is_empty() or not _mesh_by_source.has(source_path):
		return false
	var mesh_record: Dictionary = _mesh_by_source[source_path]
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
	var skin_data: Dictionary = mesh_record.get("skin_data", {})
	if skin_data.is_empty():
		return false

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
		_active_skeleton = skeleton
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
				var bind_index := original_index if original_index >= 0 and original_index < remap.size() else 0
				bones.append(bind_index)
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
	node.add_child(instance)
	instance.skeleton = instance.get_path_to(skeleton)
	_stats["mesh_instances"] += 1
	_stats["skinned_meshes"] += 1
	_stats["skin_vertices"] += vertex_weights.size()
	return true

func _add_configurable_joints(objects: Array) -> void:
	for object_data in objects:
		var object_id := int(object_data.get("file_id", 0))
		var body_a: Node3D = _nodes_by_id.get(object_id)
		if body_a == null:
			continue
		for joint_data in object_data.get("joints", []):
			if str(joint_data.get("type", "")) != "ConfigurableJoint":
				continue
			var connected_component_id := int(joint_data.get("connected_body_file_id", 0))
			var connected_object_id := int(_component_to_object.get(connected_component_id, 0))
			var body_b: Node3D = _nodes_by_id.get(connected_object_id)
			if not (body_a is RigidBody3D) or (connected_component_id != 0 and (body_b == null or not (body_b is RigidBody3D))):
				_stats["skipped_joints"] += 1
				continue
			var joint := Generic6DOFJoint3D.new()
			joint.name = "OriginalConfigurableJoint_" + str(joint_data.get("component_file_id", 0))
			add_child(joint)
			joint.node_a = joint.get_path_to(body_a)
			joint.node_b = joint.get_path_to(body_b) if body_b != null else NodePath("")
			var anchor := _vector3_from_unity(joint_data.get("anchor", {}), true)
			var axis_local := _vector3_from_unity(joint_data.get("axis", {"x":1,"y":0,"z":0}), true).normalized()
			var secondary_local := _vector3_from_unity(joint_data.get("secondary_axis", {"x":0,"y":1,"z":0}), true).normalized()
			var x_axis := (body_a.global_basis * axis_local).normalized()
			var y_axis := (body_a.global_basis * secondary_local).normalized()
			if x_axis.length_squared() < 0.9:
				x_axis = Vector3.RIGHT
			if y_axis.length_squared() < 0.9 or absf(x_axis.dot(y_axis)) > 0.99:
				y_axis = Vector3.UP if absf(x_axis.dot(Vector3.UP)) < 0.99 else Vector3.FORWARD
			var z_axis := x_axis.cross(y_axis).normalized()
			y_axis = z_axis.cross(x_axis).normalized()
			joint.global_transform = Transform3D(Basis(x_axis, y_axis, z_axis), body_a.to_global(anchor))
			var linear_limit: Dictionary = _as_dictionary(joint_data.get("linear_limit", {}))
			var linear_limit_value := float(linear_limit.get("limit", 0.0))
			_apply_linear_joint_axis(joint, "x", int(joint_data.get("x_motion", 0)), linear_limit_value)
			_apply_linear_joint_axis(joint, "y", int(joint_data.get("y_motion", 0)), linear_limit_value)
			_apply_linear_joint_axis(joint, "z", int(joint_data.get("z_motion", 0)), linear_limit_value)
			var low_x_data := _as_dictionary(joint_data.get("low_angular_x_limit", {}))
			var high_x_data := _as_dictionary(joint_data.get("high_angular_x_limit", {}))
			var y_limit_data := _as_dictionary(joint_data.get("angular_y_limit", {}))
			var z_limit_data := _as_dictionary(joint_data.get("angular_z_limit", {}))
			var low_x := float(low_x_data.get("limit", 0.0))
			var high_x := float(high_x_data.get("limit", 0.0))
			var limit_y := absf(float(y_limit_data.get("limit", 0.0)))
			var limit_z := absf(float(z_limit_data.get("limit", 0.0)))
			_apply_angular_joint_axis(joint, "x", int(joint_data.get("angular_x_motion", 0)), low_x, high_x)
			_apply_angular_joint_axis(joint, "y", int(joint_data.get("angular_y_motion", 0)), -limit_y, limit_y)
			_apply_angular_joint_axis(joint, "z", int(joint_data.get("angular_z_motion", 0)), -limit_z, limit_z)
			var linear_spring: Dictionary = joint_data.get("linear_limit_spring", {})
			for suffix in ["x", "y", "z"]:
				_set_joint_spring(joint, "linear_spring_" + suffix, float(linear_spring.get("spring", 0.0)), float(linear_spring.get("damper", 0.0)))
			var angular_x_spring: Dictionary = joint_data.get("angular_x_limit_spring", {})
			var angular_yz_spring: Dictionary = joint_data.get("angular_yz_limit_spring", {})
			_set_joint_spring(joint, "angular_spring_x", float(angular_x_spring.get("spring", 0.0)), float(angular_x_spring.get("damper", 0.0)))
			_set_joint_spring(joint, "angular_spring_y", float(angular_yz_spring.get("spring", 0.0)), float(angular_yz_spring.get("damper", 0.0)))
			_set_joint_spring(joint, "angular_spring_z", float(angular_yz_spring.get("spring", 0.0)), float(angular_yz_spring.get("damper", 0.0)))
			joint.set_meta("unity_component_file_id", int(joint_data.get("component_file_id", 0)))
			_stats["joints"] += 1

func _apply_linear_joint_axis(joint: Generic6DOFJoint3D, axis: String, motion: int, limit: float) -> void:
	var enabled := motion != 2
	joint.set("linear_limit_" + axis + "/enabled", enabled)
	joint.set("linear_limit_" + axis + "/lower_distance", -limit if motion == 1 else 0.0)
	joint.set("linear_limit_" + axis + "/upper_distance", limit if motion == 1 else 0.0)

func _apply_angular_joint_axis(joint: Generic6DOFJoint3D, axis: String, motion: int, lower: float, upper: float) -> void:
	var enabled := motion != 2
	joint.set("angular_limit_" + axis + "/enabled", enabled)
	joint.set("angular_limit_" + axis + "/lower_angle", lower if motion == 1 else 0.0)
	joint.set("angular_limit_" + axis + "/upper_angle", upper if motion == 1 else 0.0)

func _set_joint_spring(joint: Generic6DOFJoint3D, property_prefix: String, stiffness: float, damping: float) -> void:
	if stiffness <= 0.0 and damping <= 0.0:
		return
	joint.set(property_prefix + "/enabled", true)
	joint.set(property_prefix + "/stiffness", stiffness)
	joint.set(property_prefix + "/damping", damping)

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
		var bone_name := _safe_node_name(str(object_data.get("name", "Bone"))) + "__" + str(transform_id)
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
		if str(object_data.get("name", "")) == "SKELETON":
			return int(object_data.get("transform_file_id", 0))
	return 0

func _bone_name_for_transform(transform_id: int) -> String:
	var object_id := int(_transform_to_object.get(transform_id, 0))
	if object_id == 0:
		return ""
	var object_data: Dictionary = _objects_by_id[object_id]
	return _safe_node_name(str(object_data.get("name", "Bone"))) + "__" + str(transform_id)

func _matrix_to_transform(matrix: Dictionary) -> Transform3D:
	var x_axis := Vector3(float(matrix.get("e00",1.0)), float(matrix.get("e10",0.0)), -float(matrix.get("e20",0.0)))
	var y_axis := Vector3(float(matrix.get("e01",0.0)), float(matrix.get("e11",1.0)), -float(matrix.get("e21",0.0)))
	var z_axis := Vector3(-float(matrix.get("e02",0.0)), -float(matrix.get("e12",0.0)), float(matrix.get("e22",1.0)))
	var origin := Vector3(float(matrix.get("e03",0.0)), float(matrix.get("e13",0.0)), -float(matrix.get("e23",0.0)))
	return Transform3D(Basis(x_axis, y_axis, z_axis), origin)

func _resolve_mesh(mesh_info: Dictionary) -> Mesh:
	var guid := str(mesh_info.get("guid", ""))
	var file_id := int(mesh_info.get("file_id", 0))
	if guid == "0000000000000000e000000000000000" and file_id == 10202:
		return BoxMesh.new()
	var source_path := str(mesh_info.get("resolved_asset_path", ""))
	if source_path.is_empty() or not _mesh_by_source.has(source_path):
		return null
	var record: Dictionary = _mesh_by_source[source_path]
	var resource_path := "res://game/assets/original_meshes/" + str(record.get("output", "")).get_file()
	var resource: Resource = ResourceLoader.load(resource_path)
	return resource as Mesh if resource is Mesh else null

func _add_colliders(node: Node3D, object_data: Dictionary) -> void:
	for collider_data in object_data.get("colliders", []):
		if not bool(collider_data.get("enabled", 1)):
			continue
		var shape: Shape3D
		match str(collider_data.get("type", "")):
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
		if bool(collider_data.get("is_trigger", 0)) and not (node is Area3D):
			var area := Area3D.new()
			area.name = "OriginalTriggerArea"
			node.add_child(area)
			area.add_child(collision)
		else:
			node.add_child(collision)
		_stats["colliders"] += 1

static func _as_dictionary(value: Variant) -> Dictionary:
	return value if value is Dictionary else {}

static func _vector3_from_unity(value: Variant, flip_z: bool) -> Vector3:
	if not (value is Dictionary):
		return Vector3.ZERO
	var z := float(value.get("z", 0.0))
	return Vector3(float(value.get("x", 0.0)), float(value.get("y", 0.0)), -z if flip_z else z)

static func _safe_node_name(value: String) -> String:
	var cleaned := value.replace("/", "_").replace(":", "_").replace("\\", "_")
	return cleaned if not cleaned.is_empty() else "GameObject"
