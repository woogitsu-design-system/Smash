class_name Ballistics
## Pure ballistic math shared by the aim solver, the trajectory guide and the tests.
## Fixed launch speed, constant gravity, no drag. All functions are static and allocation-light.

const EPS := 0.0001


## Solve the launch velocity that takes a projectile from `origin` through `target`
## with a fixed `speed`. Low arc by default. Returns {ok, velocity, time}.
static func solve(origin: Vector3, target: Vector3, speed: float, gravity: float, high_arc: bool = false) -> Dictionary:
	var d := target - origin
	var flat := Vector3(d.x, 0.0, d.z)
	var dist := flat.length()
	if speed <= EPS:
		return {"ok": false, "velocity": Vector3.ZERO, "time": 0.0}
	if dist < EPS:
		# Straight up / down.
		var vy := speed if d.y >= 0.0 else -speed
		return {"ok": true, "velocity": Vector3(0.0, vy, 0.0), "time": absf(d.y) / speed}
	var v2 := speed * speed
	var disc := v2 * v2 - gravity * (gravity * dist * dist + 2.0 * d.y * v2)
	if disc < 0.0:
		return {"ok": false, "velocity": Vector3.ZERO, "time": 0.0}
	var root := sqrt(disc)
	var tan_theta := (v2 + root if high_arc else v2 - root) / (gravity * dist)
	var cos_theta := 1.0 / sqrt(1.0 + tan_theta * tan_theta)
	var sin_theta := tan_theta * cos_theta
	var dir := flat / dist
	var vel := dir * (speed * cos_theta) + Vector3.UP * (speed * sin_theta)
	return {"ok": true, "velocity": vel, "time": dist / (speed * cos_theta)}


## True when `target` can be reached from `origin` at `speed`.
static func is_reachable(origin: Vector3, target: Vector3, speed: float, gravity: float) -> bool:
	var d := target - origin
	var dist2 := d.x * d.x + d.z * d.z
	var v2 := speed * speed
	return v2 * v2 - gravity * (gravity * dist2 + 2.0 * d.y * v2) >= 0.0


## Pull an unreachable target back toward the muzzle (same direction, shorter range)
## until it is on the reachable envelope. Never teleports the shot: the result is a
## point the ball really flies through.
static func clamp_reachable(origin: Vector3, target: Vector3, speed: float, gravity: float) -> Vector3:
	if is_reachable(origin, target, speed, gravity):
		return target
	var lo := 0.0
	var hi := 1.0
	for i in 24:
		var mid := (lo + hi) * 0.5
		if is_reachable(origin, origin.lerp(target, mid), speed, gravity):
			lo = mid
		else:
			hi = mid
	return origin.lerp(target, lo)


## Position on the trajectory after `t` seconds.
static func point_at(origin: Vector3, velocity: Vector3, gravity: float, t: float) -> Vector3:
	return origin + velocity * t + Vector3(0.0, -0.5 * gravity * t * t, 0.0)


## Velocity on the trajectory after `t` seconds.
static func velocity_at(velocity: Vector3, gravity: float, t: float) -> Vector3:
	return velocity + Vector3(0.0, -gravity * t, 0.0)
