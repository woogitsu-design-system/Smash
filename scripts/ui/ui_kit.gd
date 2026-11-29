class_name UIKit
extends RefCounted
## Shared look & helpers for every Snack Smash screen: palette, font, chunky styles, labels,
## icons, juicy tweens and safe-area maths. Screens are composed in code from these pieces so
## map, workshop, HUD and popups stay consistent.

const NAVY := Color("203A51")
const NAVY_2 := Color("24374D")
const NAVY_DARK := Color("12263A")
const NAVY_RIM := Color("4E9BD6")
const CREAM := Color("F3D5A1")
const CREAM_LIGHT := Color("F5E8D3")
const CREAM_DARK := Color("C9A266")
const TEAL := Color("14A4AF")
const TEAL_DARK := Color("0B737C")
const TEAL_LIGHT := Color("5FD4DC")
const CORAL := Color("E76A51")
const CORAL_DARK := Color("A8402B")
const ORANGE := Color("F58A1F")
const ORANGE_DARK := Color("B8560B")
const YELLOW := Color("F7C34F")
const YELLOW_DARK := Color("C98A1A")
const GREEN := Color("5DB843")
const GREEN_DARK := Color("32781F")
const WHITE := Color("FFFFFF")
const INK := Color("4A2C17")            ## dark brown text on cream
const GOLD := Color("FFD23F")
const DIM := Color(0.05, 0.11, 0.18, 0.62)

const FONT_PATH := "res://assets/fonts/Baloo2.ttf"
const ICON_DIR := "res://assets/ui/icons/"
const THEME_PATH := "res://assets/ui/theme.tres"

static var _fonts: Dictionary = {}
static var _icons: Dictionary = {}

# ---- fonts / labels ----------------------------------------------------------------------------
static func font(weight: int = 800) -> Font:
	if _fonts.has(weight):
		return _fonts[weight]
	var fv := FontVariation.new()
	if ResourceLoader.exists(FONT_PATH):
		fv.base_font = load(FONT_PATH)
	fv.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): weight}
	# Baloo 2 carries tall Indic line metrics; tighten so text sits centred in pills.
	fv.spacing_top = -6
	fv.spacing_bottom = -10
	_fonts[weight] = fv
	return fv

static func label(text: String, size: int = 44, color: Color = WHITE, outline: int = -1,
		outline_color: Color = NAVY_DARK) -> Label:
	var l := Label.new()
	l.text = text
	style_label(l, size, color, outline, outline_color)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	return l

static func style_label(l: Control, size: int, color: Color = WHITE, outline: int = -1,
		outline_color: Color = NAVY_DARK, weight: int = 800) -> void:
	var o := outline if outline >= 0 else int(clampf(size * 0.2, 6.0, 14.0))
	l.add_theme_font_override("font", font(weight))
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	l.add_theme_constant_override("outline_size", o)
	l.add_theme_color_override("font_outline_color", outline_color)
	if o > 0:
		l.add_theme_color_override("font_shadow_color", Color(outline_color, 0.55))
		l.add_theme_constant_override("shadow_offset_x", 0)
		l.add_theme_constant_override("shadow_offset_y", maxi(2, size / 12))
		l.add_theme_constant_override("shadow_outline_size", o)

## Dark text for cream surfaces (no outline).
static func ink_label(text: String, size: int = 40, color: Color = INK, weight: int = 700) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", font(weight))
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	l.add_theme_constant_override("outline_size", 0)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	return l

# ---- icons -------------------------------------------------------------------------------------
static func icon(name: String) -> Texture2D:
	if _icons.has(name):
		return _icons[name]
	var path := ICON_DIR + name + ".svg"
	var tex: Texture2D = null
	if ResourceLoader.exists(path):
		tex = load(path)
	_icons[name] = tex
	return tex

## Large (512 px) version of an icon for hero art (chest, gift…); falls back to the normal one.
static func big_icon(name: String) -> Texture2D:
	var key := "big/" + name
	if _icons.has(key):
		return _icons[key]
	var path := ICON_DIR + "big/" + name + ".svg"
	var tex: Texture2D = load(path) if ResourceLoader.exists(path) else icon(name)
	_icons[key] = tex
	return tex

static func icon_rect(name: String, size: float = 64.0) -> TextureRect:
	var t := TextureRect.new()
	t.texture = icon(name)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.custom_minimum_size = Vector2(size, size)
	t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	t.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t

# ---- chunky styles -----------------------------------------------------------------------------
## kinds: navy | cream | card | teal | coral | orange | yellow | green | disabled | slot | white
static func style(kind: String, radius: int = 40, depth: int = 10) -> ChunkyStyle:
	var s: ChunkyStyle
	match kind:
		"navy":
			s = ChunkyStyle.make(NAVY_2, NAVY_DARK, NAVY_RIM, radius, depth)
			s.gloss = 0.10
		"cream":
			s = ChunkyStyle.make(CREAM_LIGHT, CREAM_DARK, TEAL, radius, depth)
			s.gloss = 0.35
		"card":
			s = ChunkyStyle.make(CREAM_LIGHT, CREAM_DARK, WHITE, radius, depth, 6)
			s.gloss = 0.0
		"paper":
			s = ChunkyStyle.make(Color("FFF6E6"), Color("E3C79A"), Color("E3C79A"), radius, depth, 3)
			s.gloss = 0.0
			s.shadow_alpha = 0.0
		"teal":
			s = ChunkyStyle.make(TEAL, TEAL_DARK, Color("D9FBFF"), radius, depth)
			s.gloss = 0.22
		"coral":
			s = ChunkyStyle.make(CORAL, CORAL_DARK, Color("FFE3D6"), radius, depth)
			s.gloss = 0.22
		"orange":
			s = ChunkyStyle.make(ORANGE, ORANGE_DARK, Color("FFE7BF"), radius, depth)
			s.gloss = 0.25
		"yellow":
			s = ChunkyStyle.make(Color("FFC02E"), YELLOW_DARK, Color("FFF6CF"), radius, depth)
			s.gloss = 0.3
		"green":
			s = ChunkyStyle.make(GREEN, GREEN_DARK, Color("E6FFD2"), radius, depth)
			s.gloss = 0.24
		"disabled":
			s = ChunkyStyle.make(Color("8A99A8"), Color("5E6C7A"), Color("C5D0DA"), radius, depth)
			s.gloss = 0.12
		"slot":
			s = ChunkyStyle.make(Color("162B40"), Color("162B40"), Color("3B5876"), radius, 0, 4)
			s.gloss = 0.0
			s.shadow_alpha = 0.0
		"white":
			s = ChunkyStyle.make(WHITE, Color("C9D6E2"), WHITE, radius, depth)
			s.gloss = 0.0
		_:
			s = ChunkyStyle.make(NAVY_2, NAVY_DARK, NAVY_RIM, radius, depth)
	return s

## A PanelContainer pill / card in the given style.
static func panel(kind: String = "navy", radius: int = 40, depth: int = 10, margin_h: float = 32.0,
		margin_v: float = 14.0) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", style(kind, radius, depth).with_margins(margin_h, margin_v))
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return p

static func button(text: String, kind: String = "teal", icon_name: String = "", font_size: int = 50,
		min_size: Vector2 = Vector2(0, 124)) -> ChunkyButton:
	var b := ChunkyButton.new()
	b.setup(text, kind, icon_name, font_size, min_size)
	return b

static func icon_button(icon_name: String, kind: String = "orange", side: float = 120.0, radius: int = 34) -> ChunkyButton:
	var b := ChunkyButton.new()
	b.corner_radius = radius
	b.setup("", kind, icon_name, 40, Vector2(side, side))
	return b

static func hbox(separation: int = 16) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", separation)
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	return h

static func vbox(separation: int = 16) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", separation)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return v

static func spacer(min_size: Vector2 = Vector2.ZERO, expand: bool = true) -> Control:
	var c := Control.new()
	c.custom_minimum_size = min_size
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if expand:
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		c.size_flags_vertical = Control.SIZE_EXPAND_FILL
	return c

static func full_rect(c: Control) -> void:
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

## Shared theme: the saved resource when present, otherwise built in code.
static func load_theme() -> Theme:
	if ResourceLoader.exists(THEME_PATH):
		return load(THEME_PATH)
	return build_theme()

## The shared Theme (saved to assets/ui/theme.tres by tools/ui/build_theme.gd).
static func build_theme() -> Theme:
	var t := Theme.new()
	t.default_font = font(800)
	t.default_font_size = 40
	t.set_color("font_color", "Label", WHITE)
	t.set_color("font_outline_color", "Label", NAVY_DARK)
	t.set_constant("outline_size", "Label", 8)
	var normal := style("teal").with_margins(36, 16)
	t.set_stylebox("normal", "Button", normal)
	t.set_stylebox("hover", "Button", normal)
	t.set_stylebox("pressed", "Button", normal.as_pressed())
	t.set_stylebox("disabled", "Button", style("disabled").with_margins(36, 16))
	t.set_stylebox("focus", "Button", StyleBoxEmpty.new())
	t.set_font_size("font_size", "Button", 48)
	for c: String in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]:
		t.set_color(c, "Button", WHITE)
	t.set_color("font_disabled_color", "Button", Color("E6EDF3"))
	t.set_color("font_outline_color", "Button", NAVY_DARK)
	t.set_constant("outline_size", "Button", 10)
	t.set_constant("h_separation", "Button", 14)
	t.set_stylebox("panel", "PanelContainer", style("card", 48, 12).with_margins(40, 36))
	t.set_stylebox("panel", "Panel", style("navy").with_margins(24, 12))
	return t

# ---- juice -------------------------------------------------------------------------------------
static func center_pivot(c: Control) -> void:
	c.pivot_offset = c.size * 0.5

## Scale pop: starts at `from` and overshoots back to 1.
static func pop(c: Control, from: float = 0.6, duration: float = 0.35, delay: float = 0.0) -> Tween:
	center_pivot(c)
	c.scale = Vector2(from, from)
	var tw := c.create_tween().set_ignore_time_scale(true)
	tw.tween_property(c, "scale", Vector2.ONE, duration).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).set_delay(delay)
	return tw

## Quick squash-and-return "punch" for value changes.
static func punch(c: Control, amount: float = 1.25, duration: float = 0.28) -> Tween:
	center_pivot(c)
	var tw := c.create_tween().set_ignore_time_scale(true)
	tw.tween_property(c, "scale", Vector2(amount, amount), duration * 0.35).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(c, "scale", Vector2.ONE, duration * 0.65).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	return tw

## Horizontal "no" shake (insufficient funds, locked level).
static func shake(c: Control, strength: float = 14.0) -> Tween:
	var base := c.position.x
	var tw := c.create_tween().set_ignore_time_scale(true)
	for i in 4:
		var dir := 1.0 if i % 2 == 0 else -1.0
		tw.tween_property(c, "position:x", base + dir * strength * (1.0 - i * 0.2), 0.05)
	tw.tween_property(c, "position:x", base, 0.05)
	return tw

static func fade_in(c: CanvasItem, duration: float = 0.2) -> Tween:
	c.visible = true
	c.modulate.a = 0.0
	var tw := c.create_tween().set_ignore_time_scale(true)
	tw.tween_property(c, "modulate:a", 1.0, duration)
	return tw

static func fade_out(c: CanvasItem, duration: float = 0.18, hide: bool = true) -> Tween:
	var tw := c.create_tween().set_ignore_time_scale(true)
	tw.tween_property(c, "modulate:a", 0.0, duration)
	if hide:
		tw.tween_callback(c.hide)
	return tw

## Counts an integer label from `from` to `to`.
static func count_to(l: Label, from: int, to: int, duration: float = 0.7, prefix: String = "", delay: float = 0.0) -> Tween:
	l.text = prefix + format_int(from)
	var tw := l.create_tween().set_ignore_time_scale(true)
	tw.tween_method(func(v: float) -> void: l.text = prefix + format_int(int(round(v))), float(from), float(to), duration) \
		.set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT).set_delay(delay)
	return tw

## 12450 → "12 450" (thin, language-neutral grouping).
static func format_int(value: int) -> String:
	var s := str(absi(value))
	var out := ""
	while s.length() > 3:
		out = " " + s.substr(s.length() - 3) + out
		s = s.substr(0, s.length() - 3)
	return ("-" if value < 0 else "") + s + out

# ---- safe area ---------------------------------------------------------------------------------
## Safe-area insets in canvas (viewport) units: Vector4(left, top, right, bottom).
## Handles notches, punch-holes and rounded corners; (0,0,0,0) on desktop.
static func safe_insets(node: Node) -> Vector4:
	var vp := node.get_viewport()
	if vp == null:
		return Vector4.ZERO
	var win_size := Vector2(DisplayServer.window_get_size())
	if win_size.x <= 0.0 or win_size.y <= 0.0:
		return Vector4.ZERO
	var override := OS.get_environment("UI_SAFE")      # debug: "left,top,right,bottom" in window px
	var safe := Rect2(DisplayServer.get_display_safe_area())
	var screen := Rect2(Vector2.ZERO, Vector2(DisplayServer.screen_get_size()))
	var left := 0.0
	var top := 0.0
	var right := 0.0
	var bottom := 0.0
	if OS.has_feature("mobile") and safe.size.x > 0.0 and safe.size.y > 0.0:
		left = maxf(0.0, safe.position.x)
		top = maxf(0.0, safe.position.y)
		right = maxf(0.0, screen.size.x - safe.end.x)
		bottom = maxf(0.0, screen.size.y - safe.end.y)
	if not override.is_empty() and OS.is_debug_build():
		var parts := override.split_floats(",")
		if parts.size() == 4:
			left = parts[0]; top = parts[1]; right = parts[2]; bottom = parts[3]
	var visible := vp.get_visible_rect().size
	var sx := visible.x / win_size.x
	var sy := visible.y / win_size.y
	return Vector4(left * sx, top * sy, right * sx, bottom * sy)

## Applies the safe area + a base padding to a MarginContainer.
static func apply_safe_margins(m: MarginContainer, pad: float = 28.0) -> void:
	var s := safe_insets(m)
	m.add_theme_constant_override("margin_left", int(pad + s.x))
	m.add_theme_constant_override("margin_top", int(pad + s.y))
	m.add_theme_constant_override("margin_right", int(pad + s.z))
	m.add_theme_constant_override("margin_bottom", int(pad + s.w))
