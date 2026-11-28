class_name UIFx
extends RefCounted
## Small reusable "juice" pieces for menus and popups: flying coins, sunburst rays, sparkle pops,
## a white flash and a generic painter layer. Everything is plain Controls + tweens (no particles),
## ignores Engine.time_scale and frees itself.

## A Control whose drawing is delegated to a callable: painter.call(layer).
class DrawLayer extends Control:
	var painter: Callable
	func _init(p: Callable = Callable()) -> void:
		painter = p
		mouse_filter = Control.MOUSE_FILTER_IGNORE
	func _draw() -> void:
		if painter.is_valid():
			painter.call(self)

## Slowly rotating sunburst (behind chests / rewards).
class Sunburst extends Control:
	var rays: int = 14
	var color: Color = Color(1.0, 0.93, 0.55, 0.55)
	var speed: float = 0.35
	var radius: float = 420.0
	var _angle: float = 0.0
	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
	func _process(delta: float) -> void:
		_angle += delta * speed
		queue_redraw()
	func _draw() -> void:
		var step := TAU / float(rays)
		for i in rays:
			var a := _angle + i * step
			var pts := PackedVector2Array([Vector2.ZERO,
				Vector2(cos(a - step * 0.24), sin(a - step * 0.24)) * radius,
				Vector2(cos(a + step * 0.24), sin(a + step * 0.24)) * radius])
			var cols := PackedColorArray([color, Color(color, 0.0), Color(color, 0.0)])
			draw_polygon(pts, cols)
		draw_circle(Vector2.ZERO, radius * 0.42, Color(color, color.a * 0.35))
		draw_circle(Vector2.ZERO, radius * 0.26, Color(color, color.a * 0.45))

## Coins pop out of `from`, hang for a moment, then fly to `to` (both in `layer` local coordinates).
## `on_arrive` is called for every coin that lands. Returns the time until the last coin lands.
static func coin_burst(layer: Control, from: Vector2, to: Vector2, count: int = 10,
		on_arrive: Callable = Callable(), coin_size: float = 76.0, spread: float = 190.0) -> float:
	var tex := UIKit.icon("coin")
	var last := 0.0
	for i in count:
		var c := TextureRect.new()
		c.texture = tex
		c.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		c.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		c.size = Vector2(coin_size, coin_size)
		c.pivot_offset = c.size * 0.5
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		c.position = from - c.size * 0.5
		c.scale = Vector2(0.2, 0.2)
		layer.add_child(c)
		var ang := randf() * TAU
		var dist := spread * (0.35 + 0.65 * randf())
		var mid := from + Vector2(cos(ang), sin(ang) * 0.75 - 0.25) * dist - c.size * 0.5
		var delay := 0.035 * i
		var fly := 0.42 + randf() * 0.12
		var tw := c.create_tween().set_ignore_time_scale(true)
		tw.tween_interval(delay)
		tw.tween_property(c, "position", mid, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.parallel().tween_property(c, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_interval(0.12 + 0.02 * i)
		tw.tween_property(c, "position", to - c.size * 0.5, fly).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tw.parallel().tween_property(c, "scale", Vector2(0.62, 0.62), fly)
		if on_arrive.is_valid():
			tw.tween_callback(on_arrive)
		tw.tween_callback(c.queue_free)
		last = maxf(last, delay + 0.3 + 0.12 + 0.02 * i + fly)
	return last

## A handful of little stars popping outwards and fading.
static func sparkles(layer: Control, center: Vector2, radius: float = 220.0, count: int = 8,
		icon_name: String = "star", icon_size: float = 54.0) -> void:
	var tex := UIKit.icon(icon_name)
	for i in count:
		var s := TextureRect.new()
		s.texture = tex
		s.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		s.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		var sz := icon_size * (0.6 + randf() * 0.7)
		s.size = Vector2(sz, sz)
		s.pivot_offset = s.size * 0.5
		s.mouse_filter = Control.MOUSE_FILTER_IGNORE
		s.position = center - s.size * 0.5
		s.scale = Vector2.ZERO
		layer.add_child(s)
		var ang := TAU * (float(i) + randf() * 0.6) / float(count)
		var target := center + Vector2(cos(ang), sin(ang)) * radius * (0.7 + randf() * 0.5) - s.size * 0.5
		var tw := s.create_tween().set_ignore_time_scale(true)
		tw.tween_property(s, "position", target, 0.55).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		tw.parallel().tween_property(s, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.parallel().tween_property(s, "rotation", randf_range(-1.2, 1.2), 0.6)
		tw.tween_property(s, "modulate:a", 0.0, 0.3)
		tw.parallel().tween_property(s, "scale", Vector2(0.3, 0.3), 0.3)
		tw.tween_callback(s.queue_free)

## Full-rect white flash that fades away.
static func flash(layer: Control, strength: float = 0.75, duration: float = 0.35) -> void:
	var f := ColorRect.new()
	f.color = Color(1, 1, 1, strength)
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE
	f.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	layer.add_child(f)
	var tw := f.create_tween().set_ignore_time_scale(true)
	tw.tween_property(f, "color:a", 0.0, duration).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_callback(f.queue_free)

## Text that pops, floats up and fades ("+75", "Kupiono!").
static func float_text(layer: Control, text: String, at: Vector2, size: int = 64,
		color: Color = UIKit.GOLD, rise: float = 110.0, life: float = 1.0) -> Label:
	var l := UIKit.label(text, size, color)
	layer.add_child(l)
	l.reset_size()
	l.position = at - l.size * 0.5
	UIKit.pop(l, 0.3, 0.28)
	var tw := l.create_tween().set_ignore_time_scale(true)
	tw.tween_property(l, "position:y", l.position.y - rise, life).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(l, "modulate:a", 0.0, 0.3).set_delay(life - 0.3)
	tw.tween_callback(l.queue_free)
	return l

## Endless gentle scale pulse (returns the looping tween so callers can kill it).
static func pulse(c: Control, amount: float = 1.06, period: float = 0.9) -> Tween:
	c.pivot_offset = c.size * 0.5
	var tw := c.create_tween().set_ignore_time_scale(true).set_loops()
	tw.tween_property(c, "scale", Vector2(amount, amount), period * 0.5).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tw.tween_property(c, "scale", Vector2.ONE, period * 0.5).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	return tw

## Endless little hop ("tap me").
static func hop(c: Control, height: float = 16.0, period: float = 1.1) -> Tween:
	var base := c.position.y
	var tw := c.create_tween().set_ignore_time_scale(true).set_loops()
	tw.tween_property(c, "position:y", base - height, period * 0.3).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(c, "position:y", base, period * 0.3).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
	tw.tween_interval(period * 0.4)
	return tw

## Vertical gradient quad helper for _draw code.
static func draw_vgradient(ci: CanvasItem, rect: Rect2, top: Color, bottom: Color) -> void:
	ci.draw_polygon(PackedVector2Array([rect.position, Vector2(rect.end.x, rect.position.y), rect.end,
		Vector2(rect.position.x, rect.end.y)]), PackedColorArray([top, top, bottom, bottom]))

## Filled ellipse helper for _draw code.
static func draw_ellipse(ci: CanvasItem, center: Vector2, rx: float, ry: float, color: Color, segments: int = 28) -> void:
	var pts := PackedVector2Array()
	for i in segments:
		var a := TAU * float(i) / float(segments)
		pts.append(center + Vector2(cos(a) * rx, sin(a) * ry))
	ci.draw_colored_polygon(pts, color)
