class_name ShieldIcon
extends Control
## Hand-drawn "protected" badge: a chunky shield with a heart (no texture, no text), drawn in code so it stays
## crisp at any size. Used as the chip in the HUD goal pill, in the level-start hint and by `ProtectedMarker`.
## `broken = true` turns it coral with a crack (the protected item left the table).

const FILL := Color("5FD4DC")
const FILL_DARK := Color("14A4AF")
const RIM := Color("FFFFFF")
const OUTLINE := Color("12263A")
const HEART := Color("FFFFFF")
const BROKEN_FILL := Color("E76A51")
const BROKEN_DARK := Color("A8402B")

var broken: bool = false:
	set(v):
		broken = v
		queue_redraw()


static func create(side: float = 56.0) -> ShieldIcon:
	var s := ShieldIcon.new()
	s.custom_minimum_size = Vector2(side, side)
	s.mouse_filter = Control.MOUSE_FILTER_IGNORE
	s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	return s


func _draw() -> void:
	draw_shield(self, size * 0.5, minf(size.x, size.y), broken)


const _HALF: Array[Vector2] = [Vector2(0.0, -1.0), Vector2(0.28, -0.93), Vector2(0.62, -0.84), Vector2(1.0, -0.8),
	Vector2(1.0, -0.12), Vector2(0.95, 0.18), Vector2(0.82, 0.45), Vector2(0.6, 0.7), Vector2(0.32, 0.88), Vector2(0.0, 1.0)]


## Outline of a shield of height `h` centred on `c`, scaled by `k` (1 = full size).
static func _outline(c: Vector2, h: float, k: float) -> PackedVector2Array:
	var s := Vector2(h * 0.42 * k, h * 0.48 * k)
	var pts := PackedVector2Array()
	for p in _HALF:
		pts.append(c + p * s)
	for i in range(_HALF.size() - 2, 0, -1):   # mirror
		pts.append(c + Vector2(-_HALF[i].x, _HALF[i].y) * s)
	return pts


static func _heart(c: Vector2, r: float) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i in 28:
		var t := TAU * float(i) / 28.0
		var x := 16.0 * pow(sin(t), 3.0)
		var y := -(13.0 * cos(t) - 5.0 * cos(2.0 * t) - 2.0 * cos(3.0 * t) - cos(4.0 * t))
		pts.append(c + Vector2(x, y) * (r / 17.0))
	return pts


## Draws the badge on any CanvasItem (inside its `_draw`). `h` = overall height in px.
static func draw_shield(ci: CanvasItem, c: Vector2, h: float, is_broken: bool = false, alpha: float = 1.0) -> void:
	var fill := BROKEN_FILL if is_broken else FILL
	var dark := BROKEN_DARK if is_broken else FILL_DARK
	var a := func(col: Color) -> Color: return Color(col.r, col.g, col.b, col.a * alpha)
	ci.draw_colored_polygon(_outline(c + Vector2(0.0, h * 0.05), h, 1.0), a.call(Color(0.03, 0.08, 0.14, 0.35)))   # soft drop shadow
	ci.draw_colored_polygon(_outline(c, h, 1.0), a.call(OUTLINE))
	ci.draw_colored_polygon(_outline(c, h, 0.92), a.call(RIM))
	ci.draw_colored_polygon(_outline(c, h, 0.76), a.call(dark))
	ci.draw_colored_polygon(_outline(c + Vector2(0.0, -h * 0.025), h, 0.70), a.call(fill))
	if is_broken:
		var crack := PackedVector2Array([c + Vector2(-h * 0.04, -h * 0.30), c + Vector2(h * 0.07, -h * 0.10),
			c + Vector2(-h * 0.07, 0.0), c + Vector2(h * 0.05, h * 0.14), c + Vector2(-h * 0.02, h * 0.30)])
		ci.draw_polyline(crack, a.call(OUTLINE), maxf(2.0, h * 0.075), true)
		ci.draw_polyline(crack, a.call(RIM), maxf(1.0, h * 0.03), true)
	else:
		ci.draw_colored_polygon(_heart(c + Vector2(0.0, -h * 0.04), h * 0.17), a.call(HEART))
