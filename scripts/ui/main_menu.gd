class_name MainMenu
extends Control
## World map (scenes/menu/MainMenu.tscn). One page per world from data/worlds.json, swiped
## horizontally; each page is an illustrated path with 20 level medallions. Behind the active page
## the world's real 3D environment drifts slowly (drawn backdrop when the scene does not exist).
## Top: settings, daily gift, coins. Bottom (thumb zone): workshop, big Play CTA, star chest.

const PAGE_SWIPE_START := 36.0
const TOP_BLOCK := 344.0              ## top bar + title block height (without safe area)
const BOTTOM_BLOCK := 300.0           ## dots + bottom row height (without safe area)

## Set to false before adding to the tree to skip the 3D backdrop (tests, low-end fallback).
static var use_3d_backdrop: bool = true
## Set to false to stop the daily-reward popup from opening by itself (tests, screenshots).
static var auto_daily_popup: bool = true
static var _daily_shown_day: int = -1

var worlds: Array = []
var pages: Array[MapPage] = []
var page_index: int = 0
var selected_level: int = 1
var coin_pill: CoinPill
var play_button: ChunkyButton
var workshop_button: ChunkyButton
var chest_button: ChunkyButton
var settings_button: ChunkyButton
var daily_button: ChunkyButton
var fx_layer: Control

var _stage: Node3D
var _camera: Camera3D
var _world_node: Node3D
var _world_loaded_id: String = ""
var _clip: Control
var _holder: Control
var _ui: MarginContainer
var _bottom_row: HBoxContainer
var _title: Label
var _stats_pill: PanelContainer
var _stars_label: Label
var _levels_label: Label
var _prev_button: ChunkyButton
var _next_button: ChunkyButton
var _dots: UIFx.DrawLayer
var _play_title: Label
var _play_sub: Label
var _play_icon: TextureRect
var _play_pulse: Tween
var _chest_icon: TextureRect
var _chest_bar: UIFx.DrawLayer
var _chest_text: Label
var _chest_badge: PanelContainer
var _chest_badge_label: Label
var _chest_hop: Tween
var _daily_badge: Control
var _workshop_label: Label
var _time: float = 0.0
var _pressing: bool = false
var _dragging: bool = false
var _swiped: bool = false
var _press_pos: Vector2 = Vector2.ZERO
var _drag_origin_x: float = 0.0
var _press_time: int = 0
var _slide: Tween
var _insets: Vector4 = Vector4.ZERO

func _ready() -> void:
	UIKit.full_rect(self)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	worlds = Profile.get_worlds()
	_build_stage()
	_build_pages()
	_build_veils()
	_build_ui()
	fx_layer = Control.new()
	fx_layer.name = "FxLayer"
	fx_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UIKit.full_rect(fx_layer)
	add_child(fx_layer)

	selected_level = _playable_or_current(Profile.get_current_level())
	page_index = _start_page()
	_apply_layout()
	refresh()
	_snap_to_page()
	_settle_backdrop(true)

	Settings.changed.connect(_on_setting_changed)
	Profile.chest_claimed.connect(_on_bonus_claimed)
	Profile.daily_claimed.connect(_on_bonus_claimed)
	get_viewport().size_changed.connect(_on_viewport_resized)
	Router.push_back_handler(self, _on_back)
	AudioService.play_music("menu")
	_maybe_show_daily.call_deferred()

# ---- 3D backdrop -------------------------------------------------------------------------------
func _build_stage() -> void:
	_stage = Node3D.new()
	_stage.name = "Stage3D"
	add_child(_stage)
	_camera = Camera3D.new()
	_camera.name = "Camera"
	_camera.fov = 52.0
	_camera.near = 0.2
	_camera.far = 400.0
	_stage.add_child(_camera)
	_update_camera()

func _update_camera() -> void:
	# Slow figure-eight drift; never mirrored, never fast enough to distract from the path.
	var p := Vector3(sin(_time * 0.11) * 0.75, 2.75 + sin(_time * 0.17) * 0.12, 7.2 + cos(_time * 0.09) * 0.35)
	var target := Vector3(sin(_time * 0.07 + 1.0) * 0.45, 2.2, 0.0)
	_camera.position = p
	_camera.look_at(target, Vector3.UP)

func _process(delta: float) -> void:
	_time += delta
	if _world_node != null and _world_node.visible:
		_update_camera()

func _world_scene_path(index: int) -> String:
	return str((worlds[index] as Dictionary).get("environment_scene", ""))

## Makes sure the 3D world behind the settled page is the right one, then reveals it.
func _settle_backdrop(instant: bool = false) -> void:
	var w: Dictionary = worlds[page_index]
	var id := str(w.get("id", ""))
	var path := _world_scene_path(page_index)
	var can_3d := use_3d_backdrop and not path.is_empty() and ResourceLoader.exists(path)
	if can_3d and _world_loaded_id != id:
		if _world_node != null:
			_world_node.queue_free()
			_world_node = null
		var packed := load(path) as PackedScene
		if packed != null:
			_world_node = packed.instantiate() as Node3D
			if _world_node != null:
				_world_node.name = "World"
				_stage.add_child(_world_node)
				_world_loaded_id = id
		for p: MapPage in pages:
			p.backdrop.modulate.a = 1.0
			p.backdrop.visible = true
	if _world_node != null:
		_world_node.visible = _world_loaded_id == id
	_camera.current = _world_node != null and _world_node.visible
	for i in pages.size():
		var show_3d := _world_node != null and str((worlds[i] as Dictionary).get("id", "")) == _world_loaded_id
		var b := pages[i].backdrop
		if not show_3d:
			b.visible = true
			b.modulate.a = 1.0
		elif i == page_index:
			if instant:
				b.visible = false
			elif b.visible:
				var tw := b.create_tween().set_ignore_time_scale(true)
				tw.tween_interval(0.08)
				tw.tween_property(b, "modulate:a", 0.0, 0.45)
				tw.tween_callback(b.hide)

func has_3d_backdrop() -> bool:
	return _world_node != null

# ---- pages -------------------------------------------------------------------------------------
func _build_pages() -> void:
	_clip = Control.new()
	_clip.name = "Pages"
	_clip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_clip.clip_contents = true
	UIKit.full_rect(_clip)
	add_child(_clip)
	_holder = Control.new()
	_holder.name = "Holder"
	_holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_clip.add_child(_holder)
	for w: Dictionary in worlds:
		var page := MapPage.new()
		page.name = "Page_" + str(w.get("id", "world"))
		page.setup(w)
		page.level_pressed.connect(_on_level_pressed)
		_holder.add_child(page)
		pages.append(page)

func _build_veils() -> void:
	for spec: Array in [[true, 520.0, Color(0.03, 0.15, 0.3, 0.62)], [false, 400.0, Color(0.04, 0.11, 0.2, 0.72)]]:
		var g := Gradient.new()
		var solid: Color = spec[2]
		if spec[0]:
			g.set_color(0, solid)
			g.set_color(1, Color(solid, 0.0))
		else:
			g.set_color(0, Color(solid, 0.0))
			g.set_color(1, solid)
		var tex := GradientTexture2D.new()
		tex.gradient = g
		tex.fill_from = Vector2(0.5, 0.0)
		tex.fill_to = Vector2(0.5, 1.0)
		tex.width = 8
		tex.height = 128
		var r := TextureRect.new()
		r.name = "VeilTop" if spec[0] else "VeilBottom"
		r.texture = tex
		r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		r.stretch_mode = TextureRect.STRETCH_SCALE
		r.mouse_filter = Control.MOUSE_FILTER_IGNORE
		r.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE if spec[0] else Control.PRESET_BOTTOM_WIDE)
		if spec[0]:
			r.offset_bottom = spec[1]
		else:
			r.offset_top = -float(spec[1])
		add_child(r)

func _start_page() -> int:
	var hint := str(Router.map_world_hint)
	var want := hint if not hint.is_empty() else Profile.get_world_of_level(selected_level)
	for i in worlds.size():
		if str((worlds[i] as Dictionary).get("id", "")) == want:
			return i
	return 0

func _page_width() -> float:
	return maxf(1.0, size.x)

func _snap_to_page() -> void:
	_holder.position.x = -page_index * _page_width()

func go_to_page(index: int, animate: bool = true) -> void:
	var target := clampi(index, 0, pages.size() - 1)
	var changed := target != page_index
	page_index = target
	if _slide != null:
		_slide.kill()
	if _world_node != null:
		_world_node.visible = true
		_camera.current = true
	_refresh_header()
	if not animate or not is_inside_tree():
		_snap_to_page()
		_settle_backdrop(true)
		return
	if changed:
		AudioService.play_ui("whoosh")
	_slide = create_tween().set_ignore_time_scale(true)
	_slide.tween_property(_holder, "position:x", -page_index * _page_width(), 0.34).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_slide.tween_callback(_settle_backdrop)

func _has_modal() -> bool:
	for c: Node in get_children():
		if c is UIModal:
			return true
	return false

func _input(event: InputEvent) -> void:
	if _has_modal() or Router.is_transitioning():
		_pressing = false
		_dragging = false
		return
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed:
			# pages are dragged from the path area only (never from the top bar or the bottom buttons)
			var y: float = event.position.y
			_pressing = y > TOP_BLOCK + _insets.y - 60.0 and y < size.y - BOTTOM_BLOCK - _insets.w + 20.0
			_dragging = false
			_swiped = false
			_press_pos = event.position
			_press_time = Time.get_ticks_msec()
			_drag_origin_x = -page_index * _page_width()
		elif _pressing:
			_pressing = false
			if _dragging:
				_dragging = false
				_finish_drag(event.position)
	elif event is InputEventMouseMotion and _pressing:
		var d: Vector2 = event.position - _press_pos
		if not _dragging and absf(d.x) > PAGE_SWIPE_START and absf(d.x) > absf(d.y) * 1.25:
			_dragging = true
			_swiped = true
			if _slide != null:
				_slide.kill()
			if _world_node != null:
				_world_node.visible = true
				_camera.current = true
			# the page we are leaving keeps its look; neighbours are already opaque
		if _dragging:
			var x := _drag_origin_x + d.x
			var min_x := -(pages.size() - 1) * _page_width()
			if x > 0.0:
				x *= 0.3                    # rubber band at the ends
			elif x < min_x:
				x = min_x + (x - min_x) * 0.3
			_holder.position.x = x

func _finish_drag(release: Vector2) -> void:
	var dx := release.x - _press_pos.x
	var dt := maxf(0.016, (Time.get_ticks_msec() - _press_time) / 1000.0)
	var fast := absf(dx) / dt > 900.0 and absf(dx) > 60.0
	var target := page_index
	if absf(dx) > _page_width() * 0.28 or fast:
		target += -1 if dx > 0.0 else 1
	go_to_page(target)

# ---- UI ----------------------------------------------------------------------------------------
func _build_ui() -> void:
	_ui = MarginContainer.new()
	_ui.name = "UI"
	_ui.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UIKit.full_rect(_ui)
	add_child(_ui)
	var column := UIKit.vbox(0)
	_ui.add_child(column)

	# top bar ------------------------------------------------------------------------------------
	var top := UIKit.hbox(18)
	top.name = "TopBar"
	column.add_child(top)
	settings_button = UIKit.icon_button("gear", "teal", 128, 42)
	settings_button.name = "SettingsButton"
	settings_button.pressed.connect(open_settings)
	top.add_child(settings_button)
	var daily_wrap := Control.new()
	daily_wrap.custom_minimum_size = Vector2(128, 128)
	daily_wrap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top.add_child(daily_wrap)
	daily_button = UIKit.icon_button("gift", "cream", 128, 42)
	daily_button.name = "DailyButton"
	daily_button.add_theme_constant_override("icon_max_width", 84)
	daily_button.pressed.connect(open_daily)
	daily_wrap.add_child(daily_button)
	_daily_badge = _make_dot_badge()
	_daily_badge.position = Vector2(96, -8)
	daily_wrap.add_child(_daily_badge)
	top.add_child(UIKit.spacer())
	coin_pill = CoinPill.new()
	coin_pill.name = "CoinPill"
	coin_pill.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	top.add_child(coin_pill)

	column.add_child(UIKit.spacer(Vector2(0, 18), false))

	# title block --------------------------------------------------------------------------------
	var title_row := UIKit.hbox(14)
	title_row.name = "TitleRow"
	column.add_child(title_row)
	_prev_button = UIKit.icon_button("arrow_left", "navy", 112, 56)
	_prev_button.name = "PrevWorld"
	_prev_button.lip = 8
	_prev_button.set_kind("navy")
	_prev_button.add_theme_constant_override("icon_max_width", 52)
	_prev_button.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_prev_button.pressed.connect(func() -> void: go_to_page(page_index - 1))
	title_row.add_child(_prev_button)
	var title_box := UIKit.vbox(6)
	title_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title_box.alignment = BoxContainer.ALIGNMENT_CENTER
	title_row.add_child(title_box)
	_title = UIKit.label("", 78, UIKit.WHITE, 16)
	_title.name = "WorldTitle"
	_title.clip_text = false
	title_box.add_child(_title)
	_stats_pill = UIKit.panel("navy", 34, 6, 26, 4)
	_stats_pill.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	var stat_row := UIKit.hbox(10)
	_stats_pill.add_child(stat_row)
	stat_row.add_child(UIKit.icon_rect("star", 46))
	_stars_label = UIKit.label("0 / 60", 38)
	stat_row.add_child(_stars_label)
	var sep := ColorRect.new()
	sep.color = Color(1, 1, 1, 0.25)
	sep.custom_minimum_size = Vector2(4, 34)
	sep.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	sep.mouse_filter = Control.MOUSE_FILTER_IGNORE
	stat_row.add_child(UIKit.spacer(Vector2(6, 0), false))
	stat_row.add_child(sep)
	stat_row.add_child(UIKit.spacer(Vector2(6, 0), false))
	stat_row.add_child(UIKit.icon_rect("map", 44))
	_levels_label = UIKit.label("0 / 20", 38)
	stat_row.add_child(_levels_label)
	title_box.add_child(_stats_pill)
	_stats_pill.item_rect_changed.connect(_update_stats_pill_rect)
	_next_button = UIKit.icon_button("arrow", "navy", 112, 56)
	_next_button.name = "NextWorld"
	_next_button.lip = 8
	_next_button.set_kind("navy")
	_next_button.add_theme_constant_override("icon_max_width", 52)
	_next_button.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_next_button.pressed.connect(func() -> void: go_to_page(page_index + 1))
	title_row.add_child(_next_button)

	column.add_child(UIKit.spacer())

	# page dots ----------------------------------------------------------------------------------
	_dots = UIFx.DrawLayer.new(_paint_dots)
	_dots.name = "Dots"
	_dots.custom_minimum_size = Vector2(0, 44)
	column.add_child(_dots)
	column.add_child(UIKit.spacer(Vector2(0, 14), false))

	# bottom row ---------------------------------------------------------------------------------
	_bottom_row = UIKit.hbox(20)
	_bottom_row.name = "BottomRow"
	_bottom_row.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	column.add_child(_bottom_row)

	workshop_button = ChunkyButton.new()
	workshop_button.name = "WorkshopButton"
	workshop_button.corner_radius = 48
	workshop_button.setup("", "teal", "", 40, Vector2(204, 204))
	workshop_button.pressed.connect(func() -> void: Router.go_to_workshop())
	var ws_col := _button_column(workshop_button)
	ws_col.add_child(UIKit.icon_rect("wrench", 96))
	_workshop_label = UIKit.label("BTN_WORKSHOP", 34, UIKit.WHITE, 8, UIKit.TEAL_DARK.darkened(0.35))
	ws_col.add_child(_workshop_label)
	_bottom_row.add_child(workshop_button)

	play_button = ChunkyButton.new()
	play_button.name = "PlayButton"
	play_button.corner_radius = 56
	play_button.lip = 16
	play_button.setup("", "yellow", "", 40, Vector2(520, 204))
	play_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	play_button.pressed.connect(_on_play_pressed)
	var play_center := CenterContainer.new()
	play_center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UIKit.full_rect(play_center)
	play_center.offset_bottom = -16.0
	play_button.add_child(play_center)
	var play_row := UIKit.hbox(22)
	play_center.add_child(play_row)
	_play_icon = UIKit.icon_rect("play", 104)
	play_row.add_child(_play_icon)
	var play_col := UIKit.vbox(-12)
	play_col.alignment = BoxContainer.ALIGNMENT_CENTER
	play_row.add_child(play_col)
	_play_title = UIKit.label("BTN_PLAY", 96, UIKit.WHITE, 18, Color("8A4B06"))
	_play_sub = UIKit.label("", 44, Color("FFF6CF"), 10, Color("8A4B06"))
	play_col.add_child(_play_title)
	play_col.add_child(_play_sub)
	_bottom_row.add_child(play_button)

	var chest_wrap := Control.new()
	chest_wrap.custom_minimum_size = Vector2(204, 204)
	chest_wrap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_bottom_row.add_child(chest_wrap)
	chest_button = ChunkyButton.new()
	chest_button.name = "ChestButton"
	chest_button.corner_radius = 48
	chest_button.setup("", "navy", "", 40, Vector2(204, 204))
	chest_button.pressed.connect(open_chest)
	chest_wrap.add_child(chest_button)
	var chest_col := _button_column(chest_button)
	_chest_icon = UIKit.icon_rect("chest", 104)
	chest_col.add_child(_chest_icon)
	_chest_bar = UIFx.DrawLayer.new(_paint_chest_bar)
	_chest_bar.custom_minimum_size = Vector2(150, 40)
	_chest_bar.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	chest_col.add_child(_chest_bar)
	_chest_text = UIKit.label("0/10", 30, UIKit.WHITE, 8)
	_chest_text.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_chest_bar.add_child(_chest_text)
	_chest_badge = UIKit.panel("coral", 30, 6, 16, 0)
	_chest_badge.name = "ChestBadge"
	_chest_badge_label = UIKit.label("1", 38)
	_chest_badge.add_child(_chest_badge_label)
	_chest_badge.position = Vector2(142, -16)
	_chest_badge.visible = false
	chest_wrap.add_child(_chest_badge)

func _button_column(button: Control) -> VBoxContainer:
	var center := CenterContainer.new()
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UIKit.full_rect(center)
	center.offset_bottom = -12.0
	button.add_child(center)
	var col := UIKit.vbox(2)
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	center.add_child(col)
	return col

func _make_dot_badge() -> Control:
	var dot := UIFx.DrawLayer.new(func(l: Control) -> void:
		l.draw_circle(Vector2(20, 22), 20, Color(0.03, 0.08, 0.14, 0.3), true, -1.0, true)
		l.draw_circle(Vector2(20, 20), 20, Color.WHITE, true, -1.0, true)
		l.draw_circle(Vector2(20, 20), 14, Color("E5382C"), true, -1.0, true))
	dot.custom_minimum_size = Vector2(40, 40)
	dot.size = Vector2(40, 40)
	dot.visible = false
	return dot

func _apply_layout() -> void:
	if _ui == null or _bottom_row == null or _holder == null:
		return
	_insets = UIKit.safe_insets(self)
	UIKit.apply_safe_margins(_ui, 28.0)
	var avail := maxf(320.0, size.x - 56.0 - _insets.x - _insets.z)
	_bottom_row.custom_minimum_size.x = minf(avail, 1024.0)
	var w := _page_width()
	_holder.size = Vector2(w * pages.size(), size.y)
	for i in pages.size():
		var p := pages[i]
		p.position = Vector2(i * w, 0)
		p.size = Vector2(w, size.y)
		p.top_inset = TOP_BLOCK + _insets.y
		p.bottom_inset = BOTTOM_BLOCK + _insets.w
		p.layout()
	_snap_to_page()
	_update_stats_pill_rect.call_deferred()

func _update_stats_pill_rect() -> void:
	var bounds := _stats_pill.get_global_rect()
	bounds.position -= get_global_position()
	for p: MapPage in pages:
		p.stats_pill_rect = bounds

func _on_viewport_resized() -> void:
	_apply_layout.call_deferred()

func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED and _holder != null:
		_apply_layout()

# ---- state → widgets ---------------------------------------------------------------------------
func _playable_or_current(level_id: int) -> int:
	return clampi(level_id, 1, Profile.get_max_level())

## Re-reads the whole profile (call after anything changed).
func refresh() -> void:
	for p: MapPage in pages:
		p.refresh(selected_level)
	_refresh_header()
	_refresh_play()
	_refresh_chest()
	_refresh_daily()

func _refresh_header() -> void:
	var w: Dictionary = worlds[page_index]
	var id := str(w.get("id", ""))
	_title.text = tr(str(w.get("name_key", id)))
	var prog: Dictionary = Profile.get_world_progress(id)
	_stars_label.text = "%d / %d" % [int(prog.get("stars", 0)), int(prog.get("stars_max", 60))]
	_levels_label.text = "%d / %d" % [int(prog.get("levels_completed", 0)), int(prog.get("levels_total", 20))]
	_prev_button.disabled = page_index <= 0
	_prev_button.modulate.a = 0.0 if page_index <= 0 else 1.0
	_next_button.disabled = page_index >= pages.size() - 1
	_next_button.modulate.a = 0.0 if page_index >= pages.size() - 1 else 1.0
	_dots.queue_redraw()

func is_selected_playable() -> bool:
	return Profile.is_level_unlocked(selected_level) and MapPage.level_exists(selected_level)

func _refresh_play() -> void:
	var playable := is_selected_playable()
	var all_done := Profile.is_level_completed(Profile.get_max_level())
	play_button.set_kind("yellow" if playable else "disabled")
	var ink := Color("8A4B06") if playable else Color("3D4B59")
	_play_title.add_theme_color_override("font_outline_color", ink)
	_play_title.add_theme_color_override("font_shadow_color", Color(ink, 0.55))
	_play_sub.add_theme_color_override("font_outline_color", ink)
	_play_sub.add_theme_color_override("font_shadow_color", Color(ink, 0.55))
	_play_icon.texture = UIKit.icon("play" if playable else "lock")
	_play_icon.modulate = Color.WHITE if playable else Color(1, 1, 1, 0.85)
	if playable:
		var replay := Profile.is_level_completed(selected_level)
		_play_title.text = tr("BTN_REPLAY") if replay else tr("BTN_PLAY")
		_play_sub.text = tr("MAP_LEVEL_N") % selected_level
	else:
		_play_title.text = tr("MAP_ALL_DONE_SHORT") if all_done else tr("MAP_SOON")
		_play_sub.text = tr("MAP_LEVEL_N") % selected_level
	_play_title.add_theme_font_size_override("font_size", 96 if _play_title.text.length() <= 6 else (76 if _play_title.text.length() <= 9 else 60))
	if _play_pulse != null:
		_play_pulse.kill()
		_play_pulse = null
		play_button.scale = Vector2.ONE
	if playable and is_inside_tree():
		_play_pulse = UIFx.pulse(play_button, 1.035, 1.1)

func _refresh_chest() -> void:
	var st: Dictionary = Profile.get_chest_state()
	var claimable := int(st.get("claimable", 0))
	var per := int(st.get("stars_per_chest", 10))
	var into := per if claimable > 0 else int(st.get("stars_into_next", 0))
	_chest_text.text = "%d/%d" % [into, per]
	_chest_bar.set_meta("ratio", float(into) / float(maxi(1, per)))
	_chest_bar.queue_redraw()
	_chest_badge.visible = claimable > 0
	_chest_badge_label.text = str(claimable)
	chest_button.set_kind("orange" if claimable > 0 else "navy")
	if _chest_hop != null:
		_chest_hop.kill()
		_chest_hop = null
		_chest_icon.position.y = 0.0
	if claimable > 0 and is_inside_tree():
		_start_chest_hop.call_deferred()

func _start_chest_hop() -> void:
	if _chest_hop == null and is_instance_valid(_chest_icon) and Profile.get_claimable_chests() > 0:
		_chest_hop = UIFx.hop(_chest_icon, 18.0, 1.2)

func _refresh_daily() -> void:
	_daily_badge.visible = bool(Profile.get_daily_reward_state().get("claimable", false))

func _on_bonus_claimed(_result: Dictionary) -> void:
	_refresh_chest()
	_refresh_daily()

func _refresh_texts() -> void:
	refresh()

func _on_setting_changed(key: String, _value: Variant) -> void:
	if key == "language":
		_refresh_texts.call_deferred()

func _paint_dots(layer: Control) -> void:
	var n := pages.size()
	var gap := 54.0
	var x0 := layer.size.x * 0.5 - (n - 1) * gap * 0.5
	var y := layer.size.y * 0.5
	for i in n:
		var c := Vector2(x0 + i * gap, y)
		var unlocked := Profile.is_world_unlocked(str((worlds[i] as Dictionary).get("id", "")))
		if i == page_index:
			layer.draw_circle(c + Vector2(0, 3), 17, Color(0.03, 0.08, 0.14, 0.35), true, -1.0, true)
			layer.draw_circle(c, 17, Color.WHITE, true, -1.0, true)
			layer.draw_circle(c, 10, UIKit.YELLOW, true, -1.0, true)
		else:
			layer.draw_circle(c + Vector2(0, 3), 12, Color(0.03, 0.08, 0.14, 0.3), true, -1.0, true)
			layer.draw_circle(c, 12, Color(1, 1, 1, 0.85 if unlocked else 0.45), true, -1.0, true)

func _paint_chest_bar(layer: Control) -> void:
	var rect := Rect2(Vector2(0, 4), Vector2(layer.size.x, layer.size.y - 8))
	var sb := StyleBoxFlat.new()
	sb.set_corner_radius_all(int(rect.size.y * 0.5))
	sb.bg_color = Color(0.04, 0.1, 0.17, 0.85)
	sb.draw(layer.get_canvas_item(), rect)
	var ratio := clampf(float(layer.get_meta("ratio", 0.0)), 0.0, 1.0)
	if ratio > 0.0:
		var inner := rect.grow(-4.0)
		inner.size.x = maxf(inner.size.y, inner.size.x * ratio)
		sb.bg_color = UIKit.GOLD
		sb.draw(layer.get_canvas_item(), inner)
		sb.bg_color = Color(1, 1, 1, 0.35)
		sb.draw(layer.get_canvas_item(), Rect2(inner.position + Vector2(4, 2), Vector2(inner.size.x - 8, inner.size.y * 0.4)))

# ---- actions -----------------------------------------------------------------------------------
func _on_level_pressed(level_id: int) -> void:
	if _swiped or _has_modal():
		return
	var page := pages[page_index]
	var node := page.node_for(level_id)
	if node == null:
		return
	match node.state:
		LevelNode.State.SOON:
			AudioService.play_ui("error")
			UIKit.shake(node, 10.0)
			Router.toast(tr("TOAST_LEVEL_SOON"))
		LevelNode.State.LOCKED:
			AudioService.play_ui("error")
			UIKit.shake(node, 10.0)
			Router.toast(tr("MAP_LEVEL_LOCKED") % (level_id - 1))
		_:
			if selected_level == level_id:
				_on_play_pressed()
				return
			AudioService.play_ui("click")
			select_level(level_id)

func select_level(level_id: int) -> void:
	selected_level = level_id
	for p: MapPage in pages:
		p.set_selected_level(level_id)
	_refresh_play()
	UIKit.punch(play_button, 1.06, 0.25)

func _on_play_pressed() -> void:
	if is_selected_playable():
		Router.play_level(selected_level)
	else:
		AudioService.play_ui("error")
		UIKit.shake(play_button, 12.0)
		Router.toast(tr("TOAST_LEVEL_SOON"))

func open_settings() -> void:
	if _has_modal():
		return
	SettingsPanel.new().open(self)

func open_daily() -> void:
	if _has_modal():
		return
	var popup := DailyPopup.new()
	popup.coin_pill = coin_pill
	popup.open(self)

func open_chest() -> void:
	if _has_modal():
		return
	var popup := ChestPopup.new()
	popup.coin_pill = coin_pill
	popup.open(self)

func _maybe_show_daily() -> void:
	if not auto_daily_popup:
		return
	var state: Dictionary = Profile.get_daily_reward_state()
	if not bool(state.get("claimable", false)):
		return
	var today := BonusService.day_of(float(Profile.clock.call()))
	if _daily_shown_day == today:
		return
	_daily_shown_day = today
	# let the scene transition finish first
	var guard := 0
	while Router.is_transitioning() and guard < 240:
		guard += 1
		await get_tree().process_frame
	if is_inside_tree() and not _has_modal():
		open_daily()

func _on_back() -> bool:
	if _has_modal():
		return false
	if not Router.can_quit():
		return true
	var m := UIModal.new().build("QUIT_TITLE", "coral", 760.0, false)
	m.name = "QuitDialog"
	var text := UIKit.ink_label("QUIT_BODY", 44)
	text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	m.body.add_child(text)
	var row := UIKit.hbox(24)
	m.body.add_child(row)
	var no := UIKit.button("BTN_NO", "teal", "", 54, Vector2(300, 128))
	no.pressed.connect(m.close)
	var yes := UIKit.button("BTN_YES", "coral", "", 54, Vector2(300, 128))
	yes.pressed.connect(Router.quit_game)
	row.add_child(yes)
	row.add_child(no)
	m.open(self)
	return true

# ---- screenshots / QA --------------------------------------------------------------------------
## Opens a state for the preview harness: "", "daily", "chest", "chest_open", "settings", "quit",
## "page:<index>".
func debug_show(state: String) -> void:
	if state.begins_with("page:"):
		go_to_page(int(state.substr(5)), false)
		return
	match state:
		"daily":
			if not _has_modal():
				open_daily()
		"daily_claim":
			if not _has_modal():
				open_daily()
			for c: Node in get_children():
				if c is DailyPopup:
					(c as DailyPopup).claim()
		"chest":
			open_chest()
		"chest_open":
			open_chest()
			for c: Node in get_children():
				if c is ChestPopup:
					(c as ChestPopup).open_chest()
		"settings":
			open_settings()
		"quit":
			_on_back()
