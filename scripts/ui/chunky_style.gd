class_name ChunkyStyle
extends StyleBox
## Chunky "toy" style box: soft drop shadow, coloured rim, darker bottom lip (fake 3D depth),
## face and a glossy highlight band. Used for every pill, card and button so the whole UI shares
## one look. Drawn from a few cached StyleBoxFlat layers.

@export var face: Color = Color("24374D")
@export var edge: Color = Color("152839")        ## bottom lip (depth) colour
@export var rim: Color = Color("3D8FCB")         ## outline colour
@export var radius: int = 40
@export var rim_width: int = 5
@export var depth: int = 10                      ## height of the bottom lip
@export var gloss: float = 0.16                  ## 0 = matte
@export var shadow_alpha: float = 0.28
@export var shadow_size: int = 10
@export var shadow_drop: int = 8
@export var pressed: bool = false                ## face pushed down into the lip

var _shadow := StyleBoxFlat.new()
var _rim := StyleBoxFlat.new()
var _edge := StyleBoxFlat.new()
var _face := StyleBoxFlat.new()
var _gloss := StyleBoxFlat.new()

static func make(face_color: Color, edge_color: Color, rim_color: Color, corner_radius: int = 40,
		lip: int = 10, rim_w: int = 5) -> ChunkyStyle:
	var s := ChunkyStyle.new()
	s.face = face_color
	s.edge = edge_color
	s.rim = rim_color
	s.radius = corner_radius
	s.depth = lip
	s.rim_width = rim_w
	return s

func with_margins(h: float, top: float, bottom: float = -1.0) -> ChunkyStyle:
	content_margin_left = h
	content_margin_right = h
	content_margin_top = top
	content_margin_bottom = (bottom if bottom >= 0.0 else top) + depth
	return self

func as_pressed() -> ChunkyStyle:
	var s: ChunkyStyle = duplicate()
	s.pressed = true
	var shift := depth * 0.6
	s.content_margin_top = content_margin_top + shift
	s.content_margin_bottom = maxf(0.0, content_margin_bottom - shift)
	return s

func _draw(to_canvas_item: RID, rect: Rect2) -> void:
	var r := mini(radius, int(minf(rect.size.x, rect.size.y) * 0.5))
	var push := int(depth * 0.6) if pressed else 0
	var body := Rect2(rect.position + Vector2(0, push), rect.size - Vector2(0, push))
	if shadow_alpha > 0.0:
		_shadow.draw_center = false
		_shadow.shadow_color = Color(0.03, 0.08, 0.14, shadow_alpha * (0.6 if pressed else 1.0))
		_shadow.shadow_size = shadow_size
		_shadow.shadow_offset = Vector2(0, shadow_drop * (0.5 if pressed else 1.0))
		_shadow.set_corner_radius_all(r)
		_shadow.draw(to_canvas_item, body.grow(-2.0))
	_rim.bg_color = rim
	_rim.set_corner_radius_all(r)
	_rim.draw(to_canvas_item, body)
	var inner := body.grow(-float(rim_width))
	var ir := maxi(0, r - rim_width)
	_edge.bg_color = edge
	_edge.set_corner_radius_all(ir)
	_edge.draw(to_canvas_item, inner)
	var lip := maxi(0, depth - push)
	var face_rect := Rect2(inner.position, inner.size - Vector2(0, lip))
	_face.bg_color = face
	_face.set_corner_radius_all(ir)
	_face.draw(to_canvas_item, face_rect)
	if gloss > 0.0 and face_rect.size.y > 12.0:
		var g := face_rect.grow_individual(-5.0, -4.0, -5.0, 0.0)
		g.size.y = face_rect.size.y * 0.46
		var gr := maxi(0, ir - 5)
		_gloss.bg_color = Color(1, 1, 1, gloss)
		_gloss.corner_radius_top_left = gr
		_gloss.corner_radius_top_right = gr
		_gloss.corner_radius_bottom_left = mini(gr, int(g.size.y * 0.5))
		_gloss.corner_radius_bottom_right = mini(gr, int(g.size.y * 0.5))
		_gloss.draw(to_canvas_item, g)
