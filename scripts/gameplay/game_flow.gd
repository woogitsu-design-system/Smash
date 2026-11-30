class_name GameFlow
extends Node
## Level state machine (GDD §2):
##   Loading -> Ready -> Aiming -> ShotInFlight -> Resolving -> Ready | Victory | Defeat
## Pause is an overlay flag: it never changes the state, so resuming continues exactly
## where the game was. Victory and Defeat are terminal. All timing is physics time.

signal state_changed(previous: int, current: int)
signal pause_changed(paused: bool)

enum State { LOADING, READY, AIMING, SHOT_IN_FLIGHT, RESOLVING, VICTORY, DEFEAT, TURNING }

const TURN_SECONDS := 0.5

const SETTLE_TIME := 0.35         ## s of calm needed before a verdict
const MIN_RESOLVE_TIME := 0.25    ## never judge earlier than this after the flight ended
const RESOLVE_TIMEOUT := 4.0      ## s after the end of the flight
const RESOLVE_EXTENSION := 2.0    ## extra time while things are still visibly collapsing
const WIN_LINGER := 1.1           ## once the goal is reached, show the collapse this long at most

const _ALLOWED := {
	State.LOADING: [State.READY],
	State.READY: [State.AIMING],
	State.AIMING: [State.READY, State.SHOT_IN_FLIGHT],
	State.SHOT_IN_FLIGHT: [State.RESOLVING],
	State.RESOLVING: [State.READY, State.VICTORY, State.DEFEAT, State.TURNING],
	State.TURNING: [State.READY, State.VICTORY, State.DEFEAT],
	State.VICTORY: [],
	State.DEFEAT: [],
}

var state: int = State.LOADING
var paused: bool = false
var state_time: float = 0.0      ## seconds spent in the current state (not counting pause)
var _quiet: float = 0.0
var _goal_time: float = -1.0     ## resolve time at which the goal was first seen as reached


static func state_name(s: int) -> String:
	return State.keys()[s]


func is_terminal() -> bool:
	return state == State.VICTORY or state == State.DEFEAT


func can_aim() -> bool:
	return not paused and (state == State.READY or state == State.AIMING)


func can_transition(to: int) -> bool:
	return (_ALLOWED[state] as Array).has(to)


## Returns false (and does nothing) for an illegal transition.
func transition(to: int) -> bool:
	if not can_transition(to):
		return false
	var prev := state
	state = to
	state_time = 0.0
	_quiet = 0.0
	_goal_time = -1.0
	state_changed.emit(prev, to)
	return true


func set_paused(p: bool) -> void:
	if paused == p or is_terminal():
		return
	paused = p
	pause_changed.emit(p)


func _physics_process(delta: float) -> void:
	if not paused:
		state_time += delta


## Call every physics tick while RESOLVING. Returns true when a verdict is due.
## `moving`: a relevant body is still above the motion thresholds.
## `goal_reached`: the goal is already complete (shortens the wait).
func tick_resolving(delta: float, moving: bool, goal_reached: bool) -> bool:
	if state != State.RESOLVING or paused:
		return false
	if moving:
		_quiet = 0.0
	else:
		_quiet += delta
	if goal_reached:
		if _goal_time < 0.0:
			_goal_time = state_time
		if state_time - _goal_time >= WIN_LINGER:
			return true
	if state_time < MIN_RESOLVE_TIME:
		return false
	if _quiet >= SETTLE_TIME:
		return true
	if state_time >= RESOLVE_TIMEOUT + RESOLVE_EXTENSION:
		return true
	if state_time >= RESOLVE_TIMEOUT and not moving:
		return true
	return false
