class_name OriginalCharacterControllerData
extends RefCounted

## Values copied from the AssetRipper-exported CharacterControllerData.asset.
## Source SHA-256: 9b6a83e8eb2d1840b6af7247eb6413f2b6dba4909c2b1f66bd0cfd85239f1ba6
## Unity version: 2019.3.14f1
## Curves use Unity key times, values and unweighted in/out tangents.

const PLAYER_MASS := 64.0
const PLAYER_ANGULAR_DRAG := 1.0
const PLAYER_CAPSULE_RADIUS := 0.5
const PLAYER_CAPSULE_HEIGHT := 1.4
const PLAYER_CAPSULE_CENTER := Vector3(0.0, 0.7, 0.0)
const CHEST_MASS := 10.0
const CHEST_CAPSULE_RADIUS := 0.5
const CHEST_CAPSULE_HEIGHT := 1.3
const ARM_MASS := 1.0
const ARM_CAPSULE_RADIUS := 0.2
const ARM_CAPSULE_HEIGHT := 0.7
const CARRY_TRIGGER_SIZE := Vector3(1.0, 1.926383, 1.0)
const CARRY_TRIGGER_CENTER := Vector3(0.0, 1.0004377, -0.15)
const CLOSE_CHARACTERS_TRIGGER_RADIUS := 6.0
const LEFT_HAND_TRIGGER_RADIUS := 1.0
const LEFT_HAND_TRIGGER_HEIGHT := 2.4
# Center spawn derived from the original See Saw 100-player start-position grid.
const SEESAW_SPAWN_POSITION := Vector3(1.0, 0.0, 15.5)
const SEESAW_FINISH_POSITION := Vector3(0.0, 2.6, -333.0)

const NORMAL_MAX_SPEED := 9.5
const GET_UP_MAX_SPEED := 9.5
const ROLLING_MAX_SPEED := 7.0
const ROLLING_IN_AIR_MAX_SPEED := 0.2
const GRABBING_MAX_SPEED := 5.0
const GRABBING_ATTEMPT_MAX_SPEED := 7.0
const CARRY_MAX_SPEED := 8.0

const NORMAL_TURN_SPEED := 8.0
const AERIAL_TURN_SPEED := 4.0
const DIVE_TURN_SPEED := 1.1
const ROLLING_TURN_SPEED := 3.0
const ROLLING_IN_AIR_TURN_SPEED := 0.3
const GRABBING_TURN_SPEED := 4.0
const GRABBING_ATTEMPT_TURN_SPEED := 6.0
const GRABBED_TURN_SPEED := 0.5

const MAX_SLOPE_INCLINE := 48.0
const MAX_SLOPE_INCLINE_FOR_ANIM := 30.0
const GRAVITY_SCALE := 1.5
const MAX_GRAVITY_VELOCITY := 40.0
const UNINTENTIONAL_MOVE_SPEED_THRESHOLD := 0.75
const UNINTENTIONAL_MOVE_SPEED_THRESHOLD_DURING_EMOTE := 1.5

const JUMP_FORCE := Vector3(0.0, 15.0, 0.0)
const GRABBED_JUMP_FORCE := Vector3(0.0, 6.0, 0.0)
const GROUNDED_JUMP_TIME_TOLERANCE := 0.2
const JUMP_SLOPE_FACTOR := 0.8
const LANDING_JUMP_DELAY := 0.05

const DIVE_ANGLE_DEGREES := 50.0
const DIVE_FORCE := 16.5
const AIR_DIVE_ANGLE_DEGREES := 60.0
const AIR_DIVE_FORCE := 7.0
const DIVE_CURVE_TURN_SPEED := 5.5
const DIVE_APPLY_FORCE_AFTER_TIME := 0.09
const DIVE_START_GET_UP_AFTER_TIME := 0.04
const DIVE_SLOPE_FACTOR := 3.0

const BREAK_GRAB_ANGLE := 75.0
const ARM_LENGTH := 1.0
const MINIMUM_ARM_LENGTH := 0.8
const ARM_BOUNDS_FORCE := 400.0
const ARM_BOUNDS_TORQUE := 1000.0
const ARM_SPRING_DAMPER := 1000.0
const ARM_SPRING_VALUE := 5000.0
const FORCE_RELEASE_REGRAB_COOLDOWN := 1.0
const GRAB_COOLDOWN := 0.5

const CARRY_PICKUP_DURATION := 0.1
const CARRY_NORMAL_DROP_FORCE := 50.0
const CARRY_DIVE_DROP_FORCE := 90.0
const PLAYER_GRAB_DETECT_RADIUS := 6.0
const PLAYER_GRAB_CHECK_DISTANCE := 2.0
const PLAYER_GRAB_ANGLE := 45.0
const PLAYER_GRAB_BREAK_TIME := 1.2
const PLAYER_GRAB_REGRAB_DELAY := 2.0
const PLAYER_GRABBEE_INVULNERABILITY_WINDOW := 1.5

const STAGGER_FORCE := 0.8
const DYNAMIC_COLLISION_STUN_FORCE := 10.0
const ANY_COLLISION_STUN_FORCE := 28.0
const MIN_STUN_TIME := 0.1
const MAX_GROUNDED_STUN_TIME := 5.0
const STUNNED_MOVEMENT_DELAY := 0.2
const STUNNED_MOVEMENT_ACCELERATION := 5.5
const GET_UP_DELAY := 0.0
const GET_UP_ROLLOVER_ROTATION_SPEED := 4.0
const GET_UP_STAND_UPRIGHT_ROTATION_SPEED := 3.0
const GET_UP_JUMP_INTERRUPT_TIME := 0.2

# Each point: [time, value, in_slope, out_slope]
const CURVES := {
	"normal_velocity_scaling": [
		[-0.0051574707, 4.5128784, -0.044731468, -0.044731468],
		[0.50622374, 4.4900036, -0.040681742, -0.040681742],
		[0.99731445, 1.3966796, 0.0010469315, 0.0010469315]
	],
	"rolling_velocity_scaling": [
		[0.0, 6.5, -2.1897, -2.1897],
		[0.99316406, 4.3252687, 0.0010469315, 0.0010469315]
	],
	"aerial_velocity_scaling": [
		[0.0, 1.436676, 0.0, 0.0],
		[0.99731445, 1.436676, 0.0010469315, 0.0010469315]
	],
	"ragdoll_ground_drag": [
		[0.0, 1.1986953, 0.0, 0.0],
		[1.0, 1.1986953, 0.0, 0.0]
	],
	"ragdoll_aerial_drag": [
		[0.0, 0.35237187, 0.0, 0.0],
		[1.0, 0.35237187, 0.0, 0.0]
	],
	"normal_drag": [
		[0.0, 5.5, -0.4992078, -0.4992078],
		[1.0015869, 5.0, -0.4992078, -0.4992078]
	],
	"aerial_drag": [
		[0.0015182495, 0.5057731, 0.0, 0.0],
		[1.0, 0.5057731, -0.031125873, -0.031125873]
	],
	"forward_acceleration": [
		[0.0, 8.0, 0.0, 0.0],
		[1.0, 10.0, 0.0, 0.0]
	],
	"turn_mod": [
		[0.0, 0.0, 0.0, 0.0],
		[0.5, 1.0, 0.000450415, 0.000450415],
		[1.0, 1.0, 0.0, 0.0]
	],
	"dive_rotation": [
		[0.050502777, -0.0016479492, 43.822506, 43.822506],
		[0.2, 1.0, -4.7660108, -4.7660108]
	],
	"dive_get_up_speed": [
		[-0.0008277893, 0.0, 3.8337903, 3.8337903],
		[0.16013214, 0.85672647, 2.4114976, 2.4114976],
		[0.4, 1.0, 0.26671386, 0.26671386]
	],
	"dive_get_up_turn": [
		[-0.0043525696, 1.0, 0.0, 0.0],
		[0.6, 1.0, 0.0, 0.0]
	]
}

static func evaluate_curve(curve_name: String, x: float) -> float:
	var points: Array = CURVES.get(curve_name, [])
	if points.is_empty():
		return 0.0
	if x <= float(points[0][0]):
		return float(points[0][1])
	if x >= float(points[points.size() - 1][0]):
		return float(points[points.size() - 1][1])

	for index in range(points.size() - 1):
		var a: Array = points[index]
		var b: Array = points[index + 1]
		var t0 := float(a[0])
		var t1 := float(b[0])
		if x < t0 or x > t1:
			continue
		var duration := t1 - t0
		var t := (x - t0) / duration
		var t2 := t * t
		var t3 := t2 * t
		var h00 := 2.0 * t3 - 3.0 * t2 + 1.0
		var h10 := t3 - 2.0 * t2 + t
		var h01 := -2.0 * t3 + 3.0 * t2
		var h11 := t3 - t2
		return (
			h00 * float(a[1])
			+ h10 * duration * float(a[3])
			+ h01 * float(b[1])
			+ h11 * duration * float(b[2])
		)
	return float(points[points.size() - 1][1])
