class_name ComboTracker
extends Node
## Detects chains of removals: every removal within `WINDOW` seconds of the previous
## one extends the chain. Purely cosmetic (GDD §7) — never touches the economy.

signal combo(count: int, world_position: Vector3)
signal mega(count: int)

const WINDOW := 0.9
const MEGA_COUNT := 5

var _count: int = 0
var _timer: float = 0.0
var _mega_sent: bool = false


func reset() -> void:
	_count = 0
	_timer = 0.0
	_mega_sent = false


func add_removal(world_position: Vector3) -> void:
	_count += 1
	_timer = WINDOW
	if _count >= 2:
		combo.emit(_count, world_position)
	if _count >= MEGA_COUNT and not _mega_sent:
		_mega_sent = true
		mega.emit(_count)


func _physics_process(delta: float) -> void:
	if _timer > 0.0:
		_timer -= delta
		if _timer <= 0.0:
			_count = 0
			_mega_sent = false
