class_name MapBackdrop
extends Control
## Hand-drawn (vector, in _draw) backdrop for a world page of the map. It is the fallback when a
## world's 3D environment scene does not exist yet, and it covers the page while the 3D world of
## another page is on screen. Boardwalk: sea, island with a ferris wheel, striped stall, plank deck.
## Harbor: golden horizon, lighthouse, boats, bunting, dark dock. Alpine: snowy peaks, pines,
## viaduct, honey-wood platform. Candy Works: mint factory hall with arched windows, candy-stripe
## column, gumball machine, lollipop, checkered floor. Rooftop Fair: sunset skyline, ferris wheel,
## water tower, striped stall, string lights, slate roof tiles. No text, no brands — just shapes.

var world_id: String = "boardwalk"
var horizon: float = 0.37            ## fraction of the height where the deck begins

## Worlds with their own drawing in `_draw()`; every other id is drawn as the boardwalk.
static func has_art(id: String) -> bool:
	return id in ["boardwalk", "harbor", "alpine", "candy_works", "rooftop_fair"]

func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	resized.connect(queue_redraw)

func _draw() -> void:
	match world_id:
		"harbor":
			_draw_harbor()
		"alpine":
			_draw_alpine()
		"candy_works":
			_draw_candy_works()
		"rooftop_fair":
			_draw_rooftop_fair()
		_:
			_draw_boardwalk()

# ---- shared pieces -----------------------------------------------------------------------------
func _cloud(c: Vector2, s: float, color: Color = Color(1, 1, 1, 0.95)) -> void:
	for blob: Array in [[-1.1, 0.12, 0.62], [-0.45, -0.22, 0.86], [0.35, -0.1, 0.78], [1.05, 0.14, 0.56], [0.0, 0.22, 0.8]]:
		draw_circle(c + Vector2(blob[0], blob[1]) * s, s * float(blob[2]), color, true, -1.0, true)
	draw_rect(Rect2(c + Vector2(-1.2, 0.2) * s, Vector2(2.4, 0.5) * s), color)

func _deck(top: Color, bottom: Color, line: Color, y0: float) -> void:
	var w := size.x
	var h := size.y
	UIFx.draw_vgradient(self, Rect2(0, y0, w, h - y0), top, bottom)
	# planks: horizontal seams that spread out towards the viewer + staggered butt joints
	var rows := 15
	var prev := y0
	for i in range(1, rows + 1):
		var t := float(i) / float(rows)
		var y := y0 + (h - y0) * pow(t, 1.55)
		draw_line(Vector2(0, y), Vector2(w, y), line, lerpf(2.0, 6.0, t), true)
		draw_line(Vector2(0, y + lerpf(2.0, 6.0, t)), Vector2(w, y + lerpf(2.0, 6.0, t)), Color(1, 1, 1, 0.10), 2.0)
		var joints := 3
		for j in joints:
			var x := w * fposmod(0.17 + 0.31 * j + 0.23 * i, 1.0)
			draw_line(Vector2(x, prev), Vector2(x, y), Color(line, line.a * 0.7), lerpf(2.0, 4.0, t))
		prev = y

func _railing(y: float, post: Color, rail: Color, post_h: float = 64.0, gap: float = 150.0) -> void:
	var w := size.x
	draw_rect(Rect2(0, y - post_h * 0.85, w, 10), rail)
	draw_rect(Rect2(0, y - post_h * 0.45, w, 8), rail.darkened(0.08))
	var n := int(ceil(w / gap)) + 1
	for i in n:
		var x := (w - (n - 1) * gap) * 0.5 + i * gap
		draw_rect(Rect2(x - 9, y - post_h, 18, post_h + 4), post)
		draw_circle(Vector2(x, y - post_h - 4), 12, post.lightened(0.12), true, -1.0, true)

func _sea(y0: float, y1: float, top: Color, bottom: Color) -> void:
	UIFx.draw_vgradient(self, Rect2(0, y0, size.x, y1 - y0), top, bottom)
	for i in 14:
		var fx := fposmod(0.13 + i * 0.277, 1.0)
		var fy := fposmod(0.21 + i * 0.391, 1.0)
		var p := Vector2(size.x * fx, lerpf(y0 + 14, y1 - 10, fy))
		var len := lerpf(26.0, 70.0, fy)
		draw_line(p, p + Vector2(len, 0), Color(1, 1, 1, 0.38), 4.0, true)

# ---- boardwalk ---------------------------------------------------------------------------------
func _draw_boardwalk() -> void:
	var w := size.x
	var h := size.y
	var hy := h * horizon
	UIFx.draw_vgradient(self, Rect2(0, 0, w, hy), Color("2496DA"), Color("A9E2F6"))
	draw_circle(Vector2(w * 0.8, h * 0.07), 190, Color(1, 0.98, 0.8, 0.22), true, -1.0, true)
	_cloud(Vector2(w * 0.2, h * 0.19), 46)
	_cloud(Vector2(w * 0.74, h * 0.13), 62)
	_cloud(Vector2(w * 0.48, h * 0.26), 34, Color(1, 1, 1, 0.8))
	var sea_y := hy - h * 0.085
	_sea(sea_y, hy, Color("1C8FD0"), Color("5CCBE6"))
	# island + ferris wheel (right)
	var ic := Vector2(w * 0.8, sea_y + 14)
	UIFx.draw_ellipse(self, ic + Vector2(0, 6), 230, 44, Color("7FA65A"))
	UIFx.draw_ellipse(self, ic + Vector2(-60, -6), 110, 40, Color("5E9A45"))
	UIFx.draw_ellipse(self, ic + Vector2(90, -2), 90, 34, Color("6EAD46"))
	var wc := ic + Vector2(10, -210)
	var wr := 170.0
	draw_line(wc, ic + Vector2(-70, 0), Color("F2A9C4"), 12, true)
	draw_line(wc, ic + Vector2(90, 0), Color("F2A9C4"), 12, true)
	draw_arc(wc, wr, 0, TAU, 48, Color("F48FB6"), 12, true)
	draw_arc(wc, wr * 0.72, 0, TAU, 40, Color("F8B9D1"), 6, true)
	var cols: Array[Color] = [Color("F7C34F"), Color("E54E42"), Color("3F8FE0"), Color("F58FB3")]
	for i in 10:
		var a := TAU * i / 10.0 + 0.2
		var p := wc + Vector2(cos(a), sin(a)) * wr
		draw_line(wc, p, Color("F8B9D1"), 5, true)
		draw_rect(Rect2(p + Vector2(-17, 2), Vector2(34, 26)), cols[i % cols.size()])
		draw_rect(Rect2(p + Vector2(-20, -2), Vector2(40, 8)), Color.WHITE)
	draw_circle(wc, 22, Color("FFE9A8"), true, -1.0, true)
	# sailboat
	var bp := Vector2(w * 0.5, sea_y + h * 0.045)
	draw_colored_polygon(PackedVector2Array([bp + Vector2(-44, 0), bp + Vector2(44, 0), bp + Vector2(30, 18), bp + Vector2(-30, 18)]), Color("E54E42"))
	draw_colored_polygon(PackedVector2Array([bp + Vector2(-4, -6), bp + Vector2(-4, -92), bp + Vector2(40, -6)]), Color.WHITE)
	draw_colored_polygon(PackedVector2Array([bp + Vector2(-10, -6), bp + Vector2(-10, -70), bp + Vector2(-38, -6)]), Color("FFF1D0"))
	_deck(Color("EEA962"), Color("C9783A"), Color(0.45, 0.22, 0.08, 0.38), hy)
	_railing(hy + 8, Color("C78A4E"), Color("E7BE85"))
	# striped stall (left)
	var sx := 0.0
	var sy := hy - h * 0.035
	var aw := w * 0.34
	draw_rect(Rect2(sx, sy, aw * 0.92, h * 0.16), Color("F6B7CB"))
	draw_rect(Rect2(sx, sy + h * 0.105, aw * 0.96, h * 0.02), Color("FBE3C2"))
	var stripes := 7
	var sw := aw / stripes
	for i in stripes:
		var col := Color("F27FA6") if i % 2 == 0 else Color.WHITE
		draw_colored_polygon(PackedVector2Array([Vector2(sx + i * sw * 0.86, sy - 96), Vector2(sx + (i + 1) * sw * 0.86, sy - 96),
			Vector2(sx + (i + 1) * sw, sy), Vector2(sx + i * sw, sy)]), col)
		draw_circle(Vector2(sx + (i + 0.5) * sw, sy), sw * 0.5, col, true, -1.0, true)
	# soft-serve sign
	var cone := Vector2(w * 0.12, sy - 190)
	draw_colored_polygon(PackedVector2Array([cone + Vector2(-44, 0), cone + Vector2(44, 0), cone + Vector2(0, 110)]), Color("E0A458"))
	draw_circle(cone + Vector2(0, -14), 52, Color("FFF4E6"), true, -1.0, true)
	draw_circle(cone + Vector2(0, -62), 40, Color("F9A9C4"), true, -1.0, true)
	draw_circle(cone + Vector2(0, -100), 27, Color("FFF4E6"), true, -1.0, true)
	draw_circle(cone + Vector2(4, -128), 14, Color("F9A9C4"), true, -1.0, true)
	# string lights
	var prev := Vector2(-20, h * 0.1)
	for i in range(1, 13):
		var t := i / 12.0
		var p := Vector2(lerpf(-20, w * 0.62, t), h * 0.1 + sin(t * PI) * h * 0.075 + t * h * 0.03)
		draw_line(prev, p, Color("203A51"), 4, true)
		if i % 2 == 0:
			draw_circle(p + Vector2(0, 14), 26, Color(1, 0.9, 0.5, 0.25), true, -1.0, true)
			draw_circle(p + Vector2(0, 14), 13, Color("FFE27A"), true, -1.0, true)
		prev = p

# ---- harbor ------------------------------------------------------------------------------------
func _draw_harbor() -> void:
	var w := size.x
	var h := size.y
	var hy := h * horizon
	UIFx.draw_vgradient(self, Rect2(0, 0, w, hy * 0.6), Color("1668B8"), Color("3E9EE0"))
	UIFx.draw_vgradient(self, Rect2(0, hy * 0.6, w, hy * 0.4), Color("3E9EE0"), Color("FFE3A8"))
	_cloud(Vector2(w * 0.68, h * 0.1), 58, Color(1, 1, 1, 0.92))
	_cloud(Vector2(w * 0.25, h * 0.2), 40, Color(1, 0.97, 0.9, 0.85))
	var sea_y := hy - h * 0.09
	# headland + lighthouse (right)
	var hc := Vector2(w * 0.83, sea_y + 10)
	UIFx.draw_ellipse(self, hc, 250, 60, Color("4E8F52"))
	UIFx.draw_ellipse(self, hc + Vector2(-90, 8), 150, 40, Color("6FA35A"))
	var lb := hc + Vector2(30, -44)
	for i in 5:
		var y0 := -i * 44.0
		var wb := 40.0 - i * 3.2
		var wt := 40.0 - (i + 1) * 3.2
		draw_colored_polygon(PackedVector2Array([lb + Vector2(-wb, y0), lb + Vector2(wb, y0), lb + Vector2(wt, y0 - 44), lb + Vector2(-wt, y0 - 44)]),
			Color("E54E42") if i % 2 == 0 else Color("FFF6EA"))
	draw_rect(Rect2(lb + Vector2(-34, -232), Vector2(68, 12)), Color("203A51"))
	draw_circle(lb + Vector2(0, -250), 46, Color(1, 0.93, 0.55, 0.3), true, -1.0, true)
	draw_rect(Rect2(lb + Vector2(-20, -268), Vector2(40, 38)), Color("FFE27A"))
	draw_colored_polygon(PackedVector2Array([lb + Vector2(-30, -268), lb + Vector2(30, -268), lb + Vector2(0, -306)]), Color("E54E42"))
	_sea(sea_y, hy, Color("1757A6"), Color("3C93D6"))
	# boats
	for b: Array in [[0.3, 0.6, 1.0, Color("FFF6EA"), Color("2F6FB5")], [0.56, 0.35, 0.7, Color("E54E42"), Color("FFF6EA")]]:
		var bp := Vector2(w * float(b[0]), lerpf(sea_y, hy, float(b[1])))
		var s: float = b[2]
		draw_colored_polygon(PackedVector2Array([bp + Vector2(-70, -12) * s, bp + Vector2(78, -12) * s, bp + Vector2(56, 20) * s, bp + Vector2(-56, 20) * s]), b[3])
		draw_rect(Rect2(bp + Vector2(-62, 2) * s, Vector2(124, 8) * s), b[4])
		draw_rect(Rect2(bp + Vector2(-26, -44) * s, Vector2(46, 32) * s), b[4])
		draw_line(bp + Vector2(34, -12) * s, bp + Vector2(34, -110) * s, Color("7A4526"), 6 * s, true)
		draw_colored_polygon(PackedVector2Array([bp + Vector2(34, -110) * s, bp + Vector2(70, -98) * s, bp + Vector2(34, -86) * s]), Color("F7C34F"))
	_deck(Color("D08455"), Color("965732"), Color(0.25, 0.1, 0.03, 0.4), hy)
	# mooring posts with rope
	var n := int(ceil(w / 210.0)) + 1
	var prev := Vector2(-40, hy - 30)
	for i in n:
		var x := (w - (n - 1) * 210.0) * 0.5 + i * 210.0
		var top := Vector2(x, hy - 48)
		var mid := (prev + top) * 0.5 + Vector2(0, 34)
		var pts := PackedVector2Array()
		for k in 9:
			var t := k / 8.0
			pts.append(prev.lerp(mid, t).lerp(mid.lerp(top, t), t))
		draw_polyline(pts, Color("EBD3A2"), 9, true)
		prev = top
	for i in n:
		var x := (w - (n - 1) * 210.0) * 0.5 + i * 210.0
		draw_rect(Rect2(x - 20, hy - 66, 40, 80), Color("8A5A32"))
		UIFx.draw_ellipse(self, Vector2(x, hy - 66), 24, 10, Color("A9744A"))
		draw_rect(Rect2(x - 20, hy - 40, 40, 10), Color("5E3A1D"))
	# striped awning (left) with lanterns
	var aw := w * 0.36
	var sy := hy - h * 0.06
	draw_rect(Rect2(0, sy, aw * 0.9, h * 0.18), Color("6B4A7E"))
	draw_rect(Rect2(0, sy + h * 0.12, aw * 0.95, h * 0.02), Color("C98C52"))
	var stripes := 7
	var sw := aw / stripes
	for i in stripes:
		var col := Color("E54E42") if i % 2 == 0 else Color("FFF6EA")
		draw_colored_polygon(PackedVector2Array([Vector2(i * sw * 0.86, sy - 100), Vector2((i + 1) * sw * 0.86, sy - 100),
			Vector2((i + 1) * sw, sy), Vector2(i * sw, sy)]), col)
		draw_circle(Vector2((i + 0.5) * sw, sy), sw * 0.5, col, true, -1.0, true)
	for i in 3:
		var lp := Vector2(aw * (0.2 + 0.28 * i), sy + sw * 0.5 + 46)
		draw_line(lp - Vector2(0, 50), lp, Color("203A51"), 4)
		draw_circle(lp + Vector2(0, 18), 40, Color(1, 0.85, 0.4, 0.25), true, -1.0, true)
		draw_rect(Rect2(lp + Vector2(-16, 0), Vector2(32, 40)), Color("FFD76A"))
		draw_rect(Rect2(lp + Vector2(-20, -6), Vector2(40, 8)), Color("203A51"))
		draw_rect(Rect2(lp + Vector2(-20, 40), Vector2(40, 6)), Color("203A51"))
	# bunting
	var flag_cols: Array[Color] = [Color("E54E42"), Color("FFF6EA"), Color("2F6FB5"), Color("F7C34F")]
	var a := Vector2(w * 0.22, h * 0.035)
	var b2 := Vector2(w + 30, h * 0.12)
	var prev_p := a
	for i in range(1, 15):
		var t := i / 14.0
		var p := a.lerp(b2, t) + Vector2(0, sin(t * PI) * h * 0.05)
		draw_line(prev_p, p, Color("203A51"), 4, true)
		var m := (prev_p + p) * 0.5
		draw_colored_polygon(PackedVector2Array([prev_p, p, m + Vector2(0, 58)]), flag_cols[i % flag_cols.size()])
		prev_p = p

# ---- alpine ------------------------------------------------------------------------------------
func _peak(base_x: float, base_y: float, half: float, height: float, rock: Color, shade: Color) -> void:
	var top := Vector2(base_x, base_y - height)
	draw_colored_polygon(PackedVector2Array([Vector2(base_x - half, base_y), top, Vector2(base_x + half, base_y)]), rock)
	draw_colored_polygon(PackedVector2Array([top, Vector2(base_x + half, base_y), Vector2(base_x + half * 0.12, base_y)]), shade)
	var k := 0.34
	var l := top.lerp(Vector2(base_x - half, base_y), k)
	var r := top.lerp(Vector2(base_x + half, base_y), k)
	draw_colored_polygon(PackedVector2Array([top, r, r.lerp(l, 0.25) + Vector2(0, 26), r.lerp(l, 0.5) + Vector2(0, -8),
		r.lerp(l, 0.75) + Vector2(0, 30), l]), Color("FFFFFF"))
	draw_colored_polygon(PackedVector2Array([top, r, r.lerp(l, 0.25) + Vector2(0, 26), top.lerp(Vector2(base_x + half * 0.12, base_y), k)]),
		Color("DCEBF7"))

func _pine(p: Vector2, s: float, col: Color) -> void:
	draw_rect(Rect2(p + Vector2(-5, -10) * s, Vector2(10, 14) * s), Color("6B4A2B"))
	for i in 3:
		var y := -10.0 - i * 26.0
		var half := 30.0 - i * 7.0
		draw_colored_polygon(PackedVector2Array([p + Vector2(-half, y) * s, p + Vector2(half, y) * s, p + Vector2(0, y - 44) * s]),
			col.lightened(0.06 * i))

func _draw_alpine() -> void:
	var w := size.x
	var h := size.y
	var hy := h * horizon
	UIFx.draw_vgradient(self, Rect2(0, 0, w, hy), Color("3F9FE3"), Color("D8EEFA"))
	_cloud(Vector2(w * 0.78, h * 0.09), 54)
	_cloud(Vector2(w * 0.3, h * 0.05), 38, Color(1, 1, 1, 0.85))
	var by := hy - h * 0.05
	_peak(w * 0.2, by, w * 0.34, h * 0.2, Color("8FB0D2"), Color("7697BC"))
	_peak(w * 0.84, by, w * 0.36, h * 0.17, Color("8FB0D2"), Color("7697BC"))
	_peak(w * 0.52, by, w * 0.4, h * 0.25, Color("A3C0DD"), Color("86A6C9"))
	# hills
	UIFx.draw_ellipse(self, Vector2(w * 0.25, by + 30), w * 0.5, 90, Color("5FA85A"))
	UIFx.draw_ellipse(self, Vector2(w * 0.8, by + 40), w * 0.5, 100, Color("4E9A54"))
	# viaduct
	var vy := by - 6
	draw_rect(Rect2(w * 0.3, vy - 58, w * 0.7, 20), Color("C9B79C"))
	for i in 6:
		var x := w * 0.34 + i * w * 0.12
		draw_rect(Rect2(x - 12, vy - 40, 24, 70), Color("B7A387"))
		draw_arc(Vector2(x + w * 0.06, vy - 38), w * 0.06 - 12, PI, TAU, 16, Color("C9B79C"), 14, true)
	# little red train on the viaduct
	for i in 3:
		var tx := w * 0.52 + i * 96.0
		draw_rect(Rect2(tx, vy - 96, 88, 38), Color("C8372D"))
		draw_rect(Rect2(tx + 8, vy - 88, 72, 14), Color("FFE9A8"))
		draw_rect(Rect2(tx, vy - 68, 88, 6), Color("F7C34F"))
	for i in 18:
		var fx := fposmod(0.05 + i * 0.173, 1.0)
		_pine(Vector2(w * fx, hy - 6 + (i % 3) * 8.0), 1.2 + (i % 4) * 0.28, Color("2F6B45") if i % 2 == 0 else Color("3E8F5A"))
	_deck(Color("E3B274"), Color("AE7A45"), Color(0.36, 0.2, 0.06, 0.36), hy)
	_railing(hy + 8, Color("8B5A33"), Color("B9824E"), 70.0, 170.0)
	# station roof corner (left) with a lantern and flower box
	draw_colored_polygon(PackedVector2Array([Vector2(0, h * 0.02), Vector2(w * 0.34, h * 0.1), Vector2(w * 0.34, h * 0.125), Vector2(0, h * 0.075)]), Color("9A2D26"))
	draw_colored_polygon(PackedVector2Array([Vector2(0, h * 0.075), Vector2(w * 0.34, h * 0.125), Vector2(w * 0.32, h * 0.14), Vector2(0, h * 0.095)]), Color("8B5A33"))
	draw_rect(Rect2(w * 0.06, h * 0.09, 26, hy - h * 0.09), Color("9C6B3F"))
	var lp := Vector2(w * 0.24, h * 0.16)
	draw_line(lp - Vector2(0, 46), lp, Color("203A51"), 5)
	draw_circle(lp + Vector2(0, 26), 52, Color(1, 0.86, 0.45, 0.28), true, -1.0, true)
	draw_colored_polygon(PackedVector2Array([lp + Vector2(-22, 0), lp + Vector2(22, 0), lp + Vector2(16, 50), lp + Vector2(-16, 50)]), Color("FFD76A"))
	draw_rect(Rect2(lp + Vector2(-28, -8), Vector2(56, 10)), Color("203A51"))
	draw_rect(Rect2(w * 0.1, hy - 44, w * 0.2, 36), Color("9C6B3F"))
	for i in 7:
		var fp := Vector2(w * 0.115 + i * w * 0.029, hy - 50 - (i % 2) * 10)
		draw_circle(fp, 20, Color("3E8F5A"), true, -1.0, true)
		draw_circle(fp + Vector2(0, -8), 13, Color("F27FA6") if i % 2 == 0 else Color("F7C34F"), true, -1.0, true)

# ---- candy works -------------------------------------------------------------------------------
## Tiled floor in perspective: rows spread out towards the viewer, columns fan out from a vanishing point.
func _tiles(a: Color, b: Color, y0: float, cols: int = 9, rows: int = 11, seam: Color = Color(0, 0, 0, 0)) -> void:
	var w := size.x
	var h := size.y
	var vp := Vector2(w * 0.5, y0 - (h - y0) * 0.55)
	var top_w := w * 1.25 / float(cols)
	var prev := y0
	for r in range(1, rows + 1):
		var y := y0 + (h - y0) * pow(float(r) / float(rows), 1.7)
		var k0 := (prev - vp.y) / (y0 - vp.y)
		var k1 := (y - vp.y) / (y0 - vp.y)
		var shade := lerpf(1.0, 0.86, float(r) / float(rows))
		for c in range(-cols * 2, cols * 2):
			var x0 := (float(c) - 0.5) * top_w
			var x1 := x0 + top_w
			if vp.x + maxf(x1 * k0, x1 * k1) < 0.0 or vp.x + minf(x0 * k0, x0 * k1) > w:
				continue
			var col := a if (r + c) % 2 == 0 else b
			draw_colored_polygon(PackedVector2Array([Vector2(vp.x + x0 * k0, prev), Vector2(vp.x + x1 * k0, prev),
				Vector2(vp.x + x1 * k1, y), Vector2(vp.x + x0 * k1, y)]), Color(col.r * shade, col.g * shade, col.b * shade))
			if seam.a > 0.0:
				draw_line(Vector2(vp.x + x0 * k0, prev), Vector2(vp.x + x0 * k1, y), seam, 3.0, true)
		if seam.a > 0.0:
			draw_line(Vector2(0, prev), Vector2(w, prev), seam, 3.0)
		prev = y

func _arched_window(c: Vector2, half: float, height: float, frame: Color) -> void:
	var r := half
	draw_circle(c + Vector2(0, -height + r), r + 14, frame, true, -1.0, true)
	draw_rect(Rect2(c + Vector2(-half - 14, -height + r), Vector2(half * 2 + 28, height - r + 14)), frame)
	draw_circle(c + Vector2(0, -height + r), r, Color("8FD3F4"), true, -1.0, true)
	UIFx.draw_vgradient(self, Rect2(c + Vector2(-half, -height + r), Vector2(half * 2, height - r)), Color("8FD3F4"), Color("D9F1FB"))
	_cloud(c + Vector2(-half * 0.1, -height * 0.52), half * 0.3, Color(1, 1, 1, 0.9))
	draw_line(c + Vector2(0, -height), c + Vector2(0, 0), frame, 10)
	draw_line(c + Vector2(-half, -height * 0.42), c + Vector2(half, -height * 0.42), frame, 10)
	draw_line(c + Vector2(-half, -height + r), c + Vector2(half, -height + r), frame, 10)

func _lollipop(p: Vector2, r: float, a: Color, b: Color) -> void:
	draw_line(p, p + Vector2(0, r * 2.6), Color("FFF8F2"), r * 0.16, true)
	draw_circle(p, r, b, true, -1.0, true)
	for i in 4:
		var rr := r * (1.0 - i * 0.24)
		draw_arc(p, rr * 0.86, i * 0.9, i * 0.9 + PI * 1.15, 24, a, r * 0.17, true)
	draw_arc(p, r, 0, TAU, 40, a.darkened(0.08), r * 0.1, true)

func _draw_candy_works() -> void:
	var w := size.x
	var h := size.y
	var hy := h * horizon
	# mint hall wall, cream cornice, pink wainscot
	UIFx.draw_vgradient(self, Rect2(0, 0, w, hy), Color("9FE3CF"), Color("C9F1E2"))
	draw_rect(Rect2(0, 0, w, h * 0.028), Color("FFF4E6"))
	draw_rect(Rect2(0, h * 0.028, w, h * 0.008), Color("F6B7CB"))
	for i in 3:
		_arched_window(Vector2(w * (0.2 + 0.3 * i), hy - h * 0.085), w * 0.1, h * 0.215, Color("FFF4E6"))
	draw_rect(Rect2(0, hy - h * 0.075, w, h * 0.075), Color("F9B9CE"))
	draw_rect(Rect2(0, hy - h * 0.083, w, h * 0.012), Color("FFF4E6"))
	for i in int(ceil(w / 90.0)) + 1:
		draw_rect(Rect2(i * 90.0 + 30, hy - h * 0.06, 12, h * 0.05), Color("F4A3BE"))
	# conveyor line with boxes (right)
	var cy := hy - h * 0.03
	draw_rect(Rect2(w * 0.46, cy - 26, w * 0.6, 30), Color("4FBFA6"))
	draw_rect(Rect2(w * 0.46, cy - 34, w * 0.6, 10), Color("2B6B5A"))
	for i in 5:
		draw_rect(Rect2(w * 0.5 + i * w * 0.115, cy, 14, hy - cy + 6), Color("3A9C87"))
	var box_cols: Array[Color] = [Color("F7C34F"), Color("F27FA6"), Color("8FD3F4"), Color("B79CE8")]
	for i in 4:
		var bx := w * 0.52 + i * w * 0.125
		draw_rect(Rect2(bx, cy - 96, 76, 62), box_cols[i])
		draw_rect(Rect2(bx + 31, cy - 96, 14, 62), Color("FFF8F2"))
		draw_rect(Rect2(bx, cy - 72, 76, 12), Color("FFF8F2"))
		draw_circle(Vector2(bx + 30, cy - 104), 13, Color("FFF8F2"), true, -1.0, true)
		draw_circle(Vector2(bx + 48, cy - 104), 13, Color("FFF8F2"), true, -1.0, true)
	# mixing machine with a gauge and a cog (far right)
	var mx := w * 0.86
	draw_rect(Rect2(mx, hy - h * 0.2, w * 0.16, h * 0.2), Color("7CC8E8"))
	draw_rect(Rect2(mx - 12, hy - h * 0.21, w * 0.2, h * 0.018), Color("FFF4E6"))
	draw_circle(Vector2(mx + w * 0.07, hy - h * 0.14), 44, Color("FFF8F2"), true, -1.0, true)
	draw_arc(Vector2(mx + w * 0.07, hy - h * 0.14), 44, 0, TAU, 32, Color("2B6B5A"), 7, true)
	draw_line(Vector2(mx + w * 0.07, hy - h * 0.14), Vector2(mx + w * 0.07 + 24, hy - h * 0.14 - 22), Color("EE5C8E"), 7, true)
	var cog := Vector2(mx + w * 0.02, hy - h * 0.225)
	for i in 8:
		var a := TAU * i / 8.0
		draw_circle(cog + Vector2(cos(a), sin(a)) * 46, 15, Color("F7C34F"), true, -1.0, true)
	draw_circle(cog, 44, Color("F7C34F"), true, -1.0, true)
	draw_circle(cog, 17, Color("F27FA6"), true, -1.0, true)
	# checkered floor
	_tiles(Color("FFF1DC"), Color("F7B98C"), hy)
	draw_rect(Rect2(0, hy - 4, w, 14), Color("F4A3BE"))
	# candy-stripe column (left)
	var px := w * 0.305
	var pw := 44.0
	draw_rect(Rect2(px, h * 0.036, pw, hy - h * 0.036 + 10), Color("FFF8F2"))
	var y := h * 0.036
	while y < hy:
		draw_colored_polygon(PackedVector2Array([Vector2(px, y + 34), Vector2(px + pw, y), Vector2(px + pw, y + 30),
			Vector2(px, y + 64)]), Color("EE5C8E"))
		y += 76.0
	draw_rect(Rect2(px - 14, hy - 10, pw + 28, 26), Color("7FDDB8"))
	draw_circle(Vector2(px + pw * 0.5, h * 0.036), 34, Color("F7C34F"), true, -1.0, true)
	# gumball machine (left)
	var g := Vector2(w * 0.13, hy - h * 0.1)
	draw_rect(Rect2(g + Vector2(-96, 60), Vector2(192, h * 0.1 - 40)), Color("6FD1BA"))
	draw_rect(Rect2(g + Vector2(-112, 44), Vector2(224, 26)), Color("FFF4E6"))
	draw_rect(Rect2(g + Vector2(-34, 110), Vector2(68, 54)), Color("2B6B5A"))
	draw_circle(g + Vector2(0, -50), 118, Color(0.86, 0.96, 1.0, 0.9), true, -1.0, true)
	var gum: Array[Color] = [Color("EE5C8E"), Color("F7C34F"), Color("4FB7E8"), Color("7FDDB8"), Color("B79CE8"), Color("F58A2C")]
	for i in 26:
		var fx := fposmod(0.11 + i * 0.381, 1.0) * 2.0 - 1.0
		var fy := fposmod(0.37 + i * 0.619, 1.0)
		var by := lerpf(10.0, 92.0, fy)             # below the globe centre: the globe is about half full
		var half := sqrt(maxf(0.0, 96.0 * 96.0 - by * by))
		draw_circle(g + Vector2(fx * half, by - 50), 21, gum[i % gum.size()], true, -1.0, true)
	draw_arc(g + Vector2(0, -50), 118, 0, TAU, 48, Color("FFF4E6"), 9, true)
	draw_arc(g + Vector2(0, -50), 92, PI * 1.1, PI * 1.45, 12, Color(1, 1, 1, 0.8), 10, true)
	draw_rect(Rect2(g + Vector2(-50, -196), Vector2(100, 34)), Color("EE5C8E"))
	draw_circle(g + Vector2(0, -206), 22, Color("F7C34F"), true, -1.0, true)
	# lollipops in front
	_lollipop(Vector2(w * 0.04, hy - h * 0.012), 78, Color("EE5C8E"), Color("FFF8F2"))
	_lollipop(Vector2(w * 0.4, hy - h * 0.03), 46, Color("4FBFA6"), Color("FFF8F2"))
	# pastel bunting
	var flag_cols: Array[Color] = [Color("F9A9C4"), Color("FFE08A"), Color("9FD8F5"), Color("C9B6F2"), Color("9FE3CF")]
	var a0 := Vector2(-20, h * 0.05)
	var b0 := Vector2(w + 20, h * 0.05)
	var prev_p := a0
	for i in range(1, 17):
		var t := i / 16.0
		var p := a0.lerp(b0, t) + Vector2(0, sin(t * PI) * h * 0.045)
		draw_line(prev_p, p, Color("FFF8F2"), 5, true)
		var m := (prev_p + p) * 0.5
		draw_colored_polygon(PackedVector2Array([prev_p, p, m + Vector2(0, 62)]), flag_cols[i % flag_cols.size()])
		prev_p = p
	# hanging lamps
	for i in 2:
		var lp := Vector2(w * (0.52 + 0.3 * i), h * 0.105)
		draw_line(Vector2(lp.x, h * 0.036), lp, Color("2B6B5A"), 5)
		draw_circle(lp + Vector2(0, 30), 60, Color(1, 0.95, 0.6, 0.25), true, -1.0, true)
		draw_colored_polygon(PackedVector2Array([lp + Vector2(-16, 0), lp + Vector2(16, 0), lp + Vector2(62, 34), lp + Vector2(-62, 34)]),
			Color("F9A9C4") if i == 0 else Color("FFE08A"))
		draw_circle(lp + Vector2(0, 38), 15, Color("FFF4C2"), true, -1.0, true)

# ---- rooftop fair ------------------------------------------------------------------------------
func _building(x: float, base_y: float, bw: float, bh: float, wall: Color, lit: Color, roof: Color) -> void:
	draw_rect(Rect2(x, base_y - bh, bw, bh), wall)
	draw_rect(Rect2(x - 8, base_y - bh - 14, bw + 16, 18), roof)
	var cols := maxi(2, int(bw / 62.0))
	var rows := maxi(1, int(bh / 84.0))
	var cw := bw / float(cols)
	for r in rows:
		for c in cols:
			if (r * 3 + c * 5 + int(x)) % 4 == 0:
				continue
			draw_rect(Rect2(x + c * cw + cw * 0.26, base_y - bh + 26 + r * 84.0, cw * 0.48, 44), lit)

func _draw_rooftop_fair() -> void:
	var w := size.x
	var h := size.y
	var hy := h * horizon
	# sunset sky
	UIFx.draw_vgradient(self, Rect2(0, 0, w, hy * 0.5), Color("F2A86A"), Color("F7C987"))
	UIFx.draw_vgradient(self, Rect2(0, hy * 0.5, w, hy * 0.5), Color("F7C987"), Color("FFE8C0"))
	draw_circle(Vector2(w * 0.6, hy * 0.72), 210, Color(1, 0.96, 0.75, 0.3), true, -1.0, true)
	draw_circle(Vector2(w * 0.6, hy * 0.72), 110, Color("FFF0B8"), true, -1.0, true)
	_cloud(Vector2(w * 0.3, h * 0.06), 44, Color(1, 0.86, 0.72, 0.9))
	_cloud(Vector2(w * 0.82, h * 0.1), 36, Color(1, 0.9, 0.78, 0.85))
	var by := hy - h * 0.012
	# far skyline
	for b: Array in [[0.3, 0.16, 0.085], [0.46, 0.12, 0.06], [0.58, 0.2, 0.1], [0.78, 0.14, 0.07], [0.9, 0.12, 0.11]]:
		_building(w * float(b[0]), by, w * float(b[1]), h * float(b[2]), Color("E8946A"), Color("FFE9A8"), Color("C96F4E"))
	# near buildings
	_building(w * 0.36, by, w * 0.2, h * 0.055, Color("F2B37A"), Color("FFF1C2"), Color("28A8DF"))
	_building(w * 0.66, by, w * 0.17, h * 0.085, Color("EFA06C"), Color("FFF1C2"), Color("F39832"))
	# water tower (right)
	var t := Vector2(w * 0.875, by - h * 0.105)
	for dx: float in [-58.0, 58.0]:
		draw_line(t + Vector2(dx, 60), Vector2(t.x + dx * 1.25, by), Color("7A4526"), 10, true)
	draw_line(t + Vector2(-66, 130), t + Vector2(66, 190), Color("7A4526"), 6, true)
	draw_line(t + Vector2(66, 130), t + Vector2(-66, 190), Color("7A4526"), 6, true)
	draw_rect(Rect2(t + Vector2(-84, -70), Vector2(168, 140)), Color("C98548"))
	for i in 5:
		draw_line(t + Vector2(-84 + i * 42, -70), t + Vector2(-84 + i * 42, 70), Color("A8682F"), 4)
	draw_rect(Rect2(t + Vector2(-90, -24), Vector2(180, 12)), Color("28A8DF"))
	draw_rect(Rect2(t + Vector2(-90, 34), Vector2(180, 12)), Color("28A8DF"))
	draw_colored_polygon(PackedVector2Array([t + Vector2(-100, -70), t + Vector2(100, -70), t + Vector2(0, -150)]), Color("F39832"))
	draw_circle(t + Vector2(0, -154), 13, Color("F7C34F"), true, -1.0, true)
	# ferris wheel (left)
	var wc := Vector2(w * 0.15, by - h * 0.125)
	var wr := w * 0.17
	draw_line(wc, Vector2(wc.x - wr * 0.55, by), Color("FFF6EA"), 14, true)
	draw_line(wc, Vector2(wc.x + wr * 0.55, by), Color("FFF6EA"), 14, true)
	draw_arc(wc, wr, 0, TAU, 48, Color("28A8DF"), 12, true)
	draw_arc(wc, wr * 0.7, 0, TAU, 40, Color("7CCBEE"), 6, true)
	var cab: Array[Color] = [Color("E54E42"), Color("F7C34F"), Color("28A8DF"), Color("F39832")]
	for i in 10:
		var a := TAU * i / 10.0 + 0.15
		var p := wc + Vector2(cos(a), sin(a)) * wr
		draw_line(wc, p, Color("7CCBEE"), 5, true)
		draw_rect(Rect2(p + Vector2(-18, 2), Vector2(36, 28)), cab[i % cab.size()])
		draw_rect(Rect2(p + Vector2(-21, -3), Vector2(42, 9)), Color("FFF6EA"))
	draw_circle(wc, 24, Color("F7C34F"), true, -1.0, true)
	# slate roof tiles + brick parapet
	_tiles(Color("6F92B8"), Color("6587AE"), hy, 8, 10, Color(0.16, 0.26, 0.4, 0.45))
	var ph := h * 0.036
	draw_rect(Rect2(0, hy - ph, w, ph + 6), Color("C9683F"))
	for r in 3:
		var yy := hy - ph + r * ph / 3.0
		draw_line(Vector2(0, yy), Vector2(w, yy), Color("A54E2C"), 3)
		for i in int(ceil(w / 96.0)) + 1:
			var bx := i * 96.0 + (48.0 if r % 2 == 1 else 0.0)
			draw_line(Vector2(bx, yy), Vector2(bx, yy + ph / 3.0), Color("A54E2C"), 3)
	draw_rect(Rect2(0, hy - ph - 14, w, 18), Color("F5E8D3"))
	# striped stall (right, in front of the parapet)
	var sx := w * 0.62
	var sy := hy - h * 0.075
	var aw := w * 0.4
	draw_rect(Rect2(sx + 16, sy, aw, h * 0.075 + 30), Color("FFF1D8"))
	draw_rect(Rect2(sx + 16, hy - 20, aw, 60), Color("F39832"))
	for i in 6:
		draw_rect(Rect2(sx + 16 + i * aw / 5.0 - 10, hy - 20, 20, 60), Color("FFF1D8"))
	var stripes := 7
	var sw := aw / stripes
	for i in stripes:
		var col := Color("E54E42") if i % 2 == 0 else Color("FFF6EA")
		draw_colored_polygon(PackedVector2Array([Vector2(sx + 30 + i * sw * 0.9, sy - 92), Vector2(sx + 30 + (i + 1) * sw * 0.9, sy - 92),
			Vector2(sx + (i + 1) * sw, sy), Vector2(sx + i * sw, sy)]), col)
		draw_circle(Vector2(sx + (i + 0.5) * sw, sy), sw * 0.5, col, true, -1.0, true)
	var prize: Array[Color] = [Color("28A8DF"), Color("F7C34F"), Color("E54E42"), Color("7FDDB8")]
	for i in 6:
		draw_circle(Vector2(sx + 70 + i * 62.0, hy - 44), 22, prize[i % prize.size()], true, -1.0, true)
	# balloons (left)
	for b: Array in [[0.33, 0.115, Color("28A8DF")], [0.375, 0.09, Color("E54E42")], [0.41, 0.125, Color("F7C34F")]]:
		var bp := Vector2(w * float(b[0]), hy - h * float(b[1]))
		draw_line(bp + Vector2(0, 40), Vector2(w * 0.375, hy - ph), Color("5A4634"), 3, true)
		UIFx.draw_ellipse(self, bp, 36, 44, b[2])
		draw_circle(bp + Vector2(-12, -14), 9, Color(1, 1, 1, 0.5), true, -1.0, true)
	# two strings of fair lights
	for s2: Array in [[Vector2(-20, h * 0.03), Vector2(w * 0.6, h * 0.12)], [Vector2(w * 0.4, h * 0.11), Vector2(w + 20, h * 0.035)]]:
		var a1: Vector2 = s2[0]
		var b1: Vector2 = s2[1]
		var prev := a1
		for i in range(1, 13):
			var tt := i / 12.0
			var p := a1.lerp(b1, tt) + Vector2(0, sin(tt * PI) * h * 0.04)
			draw_line(prev, p, Color("3A2E3F"), 4, true)
			draw_circle(p + Vector2(0, 14), 26, Color(1, 0.9, 0.5, 0.28), true, -1.0, true)
			draw_circle(p + Vector2(0, 14), 13, Color("FFE27A"), true, -1.0, true)
			prev = p
	# pennants from the pole in the middle
	var pole := Vector2(w * 0.5, h * 0.02)
	draw_line(pole, Vector2(pole.x, hy - ph), Color("FFF6EA"), 8)
	var pen: Array[Color] = [Color("F39832"), Color("28A8DF"), Color("E54E42"), Color("F7C34F")]
	for side: float in [-1.0, 1.0]:
		var end := Vector2(pole.x + side * w * 0.3, h * 0.16)
		var pp := pole
		for i in range(1, 7):
			var tt := i / 6.0
			var p := pole.lerp(end, tt) + Vector2(0, sin(tt * PI) * 30.0)
			var m := (pp + p) * 0.5
			draw_colored_polygon(PackedVector2Array([pp, p, m + Vector2(0, 54)]), pen[(i + int(side + 1.0)) % pen.size()])
			pp = p
