class_name Workshop
extends Control
## Workshop (scenes/menu/Workshop.tscn): the real 3D cannon on a workbench (drag to orbit) and a
## card with three tabs — Upgrades (Power I–IV, Ammo I–II), Boosters (heavy / burst / bounce) and
## Skins (live preview, buy / equip, star-locked ones show the requirement). Every purchase goes
## through Profile (one atomic save); this screen only shows the returned state.

const TABS: Array[String] = ["upgrades", "boosters", "skins"]
const TAB_KEYS := {"upgrades": "TAB_UPGRADES", "boosters": "TAB_BOOSTERS", "skins": "TAB_SKINS"}
const ROMAN: Array[String] = ["0", "I", "II", "III", "IV", "V", "VI"]
const BOOSTER_KEYS := {"heavy": "BOOSTER_HEAVY", "burst": "BOOSTER_BURST", "bounce": "BOOSTER_BOUNCE"}

var stage: WorkshopStage
var coin_pill: CoinPill
var current_tab: String = "upgrades"
var selected_skin: String = "default"
var fx_layer: Control

var _ui: MarginContainer
var _preview: Control
var _skin_tag: PanelContainer
var _skin_tag_label: Label
var _hint: PanelContainer
var _card_wrap: VBoxContainer
var _tab_buttons: Dictionary = {}
var _content: VBoxContainer
var _buy_buttons: Dictionary = {}          ## id -> ChunkyButton (upgrades / boosters)
var _skin_tiles: Dictionary = {}           ## id -> PanelContainer
var _skin_action: ChunkyButton
var _skin_info: Label
var _orbiting: bool = false

func _ready() -> void:
	UIKit.full_rect(self)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	stage = WorkshopStage.new()
	stage.name = "Stage3D"
	add_child(stage)
	selected_skin = Profile.get_equipped_skin()
	stage.set_skin(selected_skin)
	_build_ui()
	fx_layer = Control.new()
	fx_layer.name = "FxLayer"
	fx_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UIKit.full_rect(fx_layer)
	add_child(fx_layer)
	show_tab(current_tab)
	_apply_layout()
	Profile.coins_changed.connect(_on_coins_changed)
	Settings.changed.connect(_on_setting_changed)
	get_viewport().size_changed.connect(_on_viewport_resized)
	Router.push_back_handler(self, _on_back)
	AudioService.play_music("menu")
	_frame_stage.call_deferred()

# ---- chrome ------------------------------------------------------------------------------------
func _build_ui() -> void:
	# soft shade behind the top bar so white text reads on the wall
	var veil := TextureRect.new()
	var g := Gradient.new()
	g.set_color(0, Color(0.02, 0.12, 0.2, 0.55))
	g.set_color(1, Color(0.02, 0.12, 0.2, 0.0))
	var gt := GradientTexture2D.new()
	gt.gradient = g
	gt.fill_from = Vector2(0.5, 0.0)
	gt.fill_to = Vector2(0.5, 1.0)
	gt.width = 8
	gt.height = 64
	veil.texture = gt
	veil.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	veil.stretch_mode = TextureRect.STRETCH_SCALE
	veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	veil.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	veil.offset_bottom = 320.0
	add_child(veil)

	_ui = MarginContainer.new()
	_ui.name = "UI"
	_ui.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UIKit.full_rect(_ui)
	add_child(_ui)
	var column := UIKit.vbox(0)
	_ui.add_child(column)

	var top := UIKit.hbox(18)
	top.name = "TopBar"
	column.add_child(top)
	var back := UIKit.icon_button("arrow_left", "orange", 128, 42)
	back.name = "BackButton"
	back.sfx = "back"
	back.pressed.connect(func() -> void: Router.go_to_map())
	top.add_child(back)
	var title := UIKit.label("WORKSHOP_TITLE", 76, UIKit.WHITE, 16)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(title)
	coin_pill = CoinPill.new()
	coin_pill.name = "CoinPill"
	coin_pill.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	top.add_child(coin_pill)

	_preview = Control.new()
	_preview.name = "Preview"
	_preview.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_preview.custom_minimum_size = Vector2(0, 380)
	_preview.mouse_filter = Control.MOUSE_FILTER_STOP
	_preview.gui_input.connect(_on_preview_input)
	column.add_child(_preview)
	_hint = UIKit.panel("navy", 30, 0, 22, 6)
	_hint.modulate.a = 0.85
	var hint_row := UIKit.hbox(10)
	_hint.add_child(hint_row)
	hint_row.add_child(UIKit.icon_rect("hand", 40))
	hint_row.add_child(UIKit.label("WORKSHOP_DRAG_HINT", 30, UIKit.WHITE, 6))
	_hint.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_hint.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_hint.offset_top = 16.0
	_preview.add_child(_hint)
	_skin_tag = UIKit.panel("navy", 34, 6, 26, 4)
	_skin_tag.name = "SkinTag"
	var tag_row := UIKit.hbox(10)
	_skin_tag.add_child(tag_row)
	tag_row.add_child(UIKit.icon_rect("palette", 42))
	_skin_tag_label = UIKit.label("", 38)
	tag_row.add_child(_skin_tag_label)
	_skin_tag.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_skin_tag.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_skin_tag.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_skin_tag.offset_bottom = -22.0
	_preview.add_child(_skin_tag)

	_card_wrap = UIKit.vbox(-18)
	_card_wrap.name = "CardWrap"
	_card_wrap.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	column.add_child(_card_wrap)
	var tabs := UIKit.hbox(10)
	tabs.name = "Tabs"
	tabs.z_index = 1
	_card_wrap.add_child(tabs)
	for id: String in TABS:
		var b := ChunkyButton.new()
		b.name = "Tab_" + id
		b.corner_radius = 36
		b.lip = 10
		b.setup(TAB_KEYS[id], "navy", "", 36, Vector2(0, 116))
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.tight_margins = true
		b.set_kind("navy")
		b.pressed.connect(show_tab.bind(id))
		tabs.add_child(b)
		_tab_buttons[id] = b
	var card := UIKit.panel("card", 56, 14, 28, 30)
	card.name = "Card"
	card.mouse_filter = Control.MOUSE_FILTER_STOP
	(card.get_theme_stylebox("panel") as ChunkyStyle).content_margin_top = 44.0
	_card_wrap.add_child(card)
	_content = UIKit.vbox(16)
	_content.name = "Content"
	_content.custom_minimum_size = Vector2(0, 760)
	card.add_child(_content)

func _apply_layout() -> void:
	UIKit.apply_safe_margins(_ui, 28.0)
	var insets := UIKit.safe_insets(self)
	_card_wrap.custom_minimum_size.x = minf(maxf(320.0, size.x - 56.0 - insets.x - insets.z), 1024.0)
	_frame_stage.call_deferred()

## Points the 3D camera so the cannon sits in the middle of the free preview area.
func _frame_stage() -> void:
	if stage == null or _preview == null or size.y <= 0.0:
		return
	var rect := _preview.get_global_rect()
	var frac_h := clampf(rect.size.y / size.y, 0.15, 1.0)
	stage.focus_screen_y = clampf((rect.position.y + rect.size.y * 0.56) / size.y, 0.1, 0.9)
	var k := 2.0 * tan(deg_to_rad(stage.camera.fov * 0.5))
	var by_height := 1.95 / (k * frac_h)
	var by_width := 2.25 / (k * (size.x / size.y))
	stage.distance = clampf(maxf(by_height, by_width), 5.0, 16.0)

func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED and _card_wrap != null:
		_apply_layout()

func _on_preview_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		_orbiting = event.pressed
		if _orbiting:
			stage.begin_drag()
			if _hint.visible:
				UIKit.fade_out(_hint, 0.3)
		else:
			stage.end_drag()
	elif event is InputEventMouseMotion and _orbiting:
		stage.drag(event.relative)

func _on_coins_changed(_coins: int) -> void:
	_refresh_affordability()

func _on_viewport_resized() -> void:
	_apply_layout.call_deferred()

func _on_setting_changed(key: String, _value: Variant) -> void:
	if key == "language":
		show_tab.call_deferred(current_tab)

func _on_back() -> bool:
	AudioService.play_ui("back")
	Router.go_to_map()
	return true

# ---- tabs --------------------------------------------------------------------------------------
func show_tab(id: String) -> void:
	if not TABS.has(id):
		return
	current_tab = id
	for key: String in _tab_buttons:
		(_tab_buttons[key] as ChunkyButton).set_kind("orange" if key == id else "navy")
	for c: Node in _content.get_children():
		_content.remove_child(c)
		c.queue_free()
	_buy_buttons.clear()
	_skin_tiles.clear()
	_skin_action = null
	_skin_info = null
	match id:
		"upgrades":
			_build_upgrades()
		"boosters":
			_build_boosters()
		"skins":
			_build_skins()
	if id != "skins":
		# leaving the skins tab ends the preview: show what is really equipped
		selected_skin = Profile.get_equipped_skin()
		stage.set_skin(selected_skin)
	_refresh_skin_tag()

func _refresh_skin_tag() -> void:
	_skin_tag_label.text = tr("SKIN_" + selected_skin.to_upper())

func _row_panel(row_name: String, min_height: float) -> HBoxContainer:
	var panel := UIKit.panel("paper", 40, 8, 24, 16)
	panel.name = row_name
	panel.custom_minimum_size = Vector2(0, min_height)
	panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_content.add_child(panel)
	var row := UIKit.hbox(22)
	panel.add_child(row)
	return row

func _badge(icon_name: String, kind: String, side: float = 150.0) -> PanelContainer:
	var badge := UIKit.panel(kind, 44, 8, 14, 10)
	badge.custom_minimum_size = Vector2(side, side)
	badge.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var holder := CenterContainer.new()
	holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	badge.add_child(holder)
	var tex := TextureRect.new()
	tex.texture = UIKit.big_icon(icon_name)
	tex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tex.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	tex.custom_minimum_size = Vector2(side * 0.66, side * 0.66)
	tex.mouse_filter = Control.MOUSE_FILTER_IGNORE
	holder.add_child(tex)
	return badge

## Price button: green when affordable, grey (still tappable → "N coins short") otherwise.
func _price_button(cost: int, affordable: bool, action: Callable, min_size: Vector2 = Vector2(270, 136)) -> ChunkyButton:
	var b := ChunkyButton.new()
	b.sfx = ""
	b.corner_radius = 40
	b.setup(UIKit.format_int(cost), "green" if affordable else "disabled", "coin", 52, min_size)
	b.add_theme_constant_override("icon_max_width", 62)
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	b.set_meta("cost", cost)
	b.pressed.connect(action)
	return b

func _max_badge() -> PanelContainer:
	var p := UIKit.panel("yellow", 40, 8, 30, 12)
	p.name = "MaxBadge"
	p.custom_minimum_size = Vector2(270, 120)
	p.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	p.add_child(UIKit.label("UPGRADE_MAX", 58, UIKit.WHITE, 12, Color("8A4B06")))
	return p

func _refresh_affordability() -> void:
	var coins := Profile.get_coins()
	for id: Variant in _buy_buttons:
		var b: ChunkyButton = _buy_buttons[id]
		if is_instance_valid(b) and b.has_meta("cost"):
			b.set_kind("green" if coins >= int(b.get_meta("cost")) else "disabled")
	if current_tab == "skins" and _skin_action != null:
		_refresh_skin_action()

func _fail_purchase(button: Control, res: Dictionary) -> void:
	AudioService.play_ui("error")
	UIKit.shake(button, 12.0)
	Settings.vibrate(20)
	if str(res.get("reason", "")) == "insufficient":
		Router.toast(tr("SHOP_INSUFFICIENT") % int(res.get("missing", 0)))
		UIKit.punch(coin_pill, 1.12, 0.3)

func _celebrate_purchase(from: Control, recoil: bool = false) -> void:
	AudioService.play_ui("buy")
	Settings.vibrate(30)
	var at := from.global_position + from.size * 0.5 - fx_layer.global_position
	UIFx.float_text(fx_layer, tr("SHOP_PURCHASED"), at - Vector2(0, 90), 60)
	UIFx.sparkles(fx_layer, at, 150.0, 7)
	stage.celebrate(recoil)

# ---- upgrades ----------------------------------------------------------------------------------
static func upgrade_value_text(kind: String, value: Variant) -> String:
	if kind == "power":
		return "+%d%%" % int(round((float(value) - 1.0) * 100.0))
	return "+%d" % int(value)

func _build_upgrades() -> void:
	for kind: String in ["power", "ammo"]:
		var info: Dictionary = Profile.get_upgrade_info(kind)
		var row := _row_panel("Upgrade_" + kind, 300)
		row.add_child(_badge("bolt" if kind == "power" else "ammo", "navy" if kind == "power" else "teal", 170))
		var col := UIKit.vbox(4)
		col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		col.alignment = BoxContainer.ALIGNMENT_CENTER
		row.add_child(col)
		var head := UIKit.hbox(14)
		head.alignment = BoxContainer.ALIGNMENT_BEGIN
		col.add_child(head)
		head.add_child(UIKit.ink_label("UPGRADE_" + kind.to_upper(), 58, UIKit.INK, 800))
		var level := int(info.level)
		var tier := UIKit.panel("navy", 24, 0, 16, 2)
		tier.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		tier.add_child(UIKit.label(tr("UPGRADE_LEVEL") % (ROMAN[level] if level > 0 else "–"), 30, UIKit.WHITE, 0))
		head.add_child(tier)
		col.add_child(UIKit.ink_label("UPGRADE_%s_DESC" % kind.to_upper(), 34, UIKit.INK.lightened(0.2), 600))
		# tier pips
		var pips := UIFx.DrawLayer.new(_paint_pips)
		pips.name = "Pips"
		pips.set_meta("level", level)
		pips.set_meta("max", int(info.max_level))
		pips.custom_minimum_size = Vector2(int(info.max_level) * 62, 44)
		pips.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		col.add_child(pips)
		# current → next value
		var values := UIKit.hbox(12)
		values.name = "Values"
		values.alignment = BoxContainer.ALIGNMENT_BEGIN
		col.add_child(values)
		values.add_child(UIKit.ink_label(upgrade_value_text(kind, info.value), 54, UIKit.INK, 800))
		if not bool(info.is_max):
			var arrow := UIKit.icon_rect("arrow", 44)
			arrow.modulate = UIKit.GREEN_DARK
			values.add_child(arrow)
			values.add_child(UIKit.ink_label(upgrade_value_text(kind, info.next_value), 58, UIKit.GREEN_DARK, 800))
		if bool(info.is_max):
			row.add_child(_max_badge())
		else:
			var b := _price_button(int(info.cost), bool(info.affordable), _buy_upgrade.bind(kind))
			b.name = "Buy"
			row.add_child(b)
			_buy_buttons[kind] = b

func _paint_pips(layer: Control) -> void:
	var level := int(layer.get_meta("level", 0))
	var max_level := int(layer.get_meta("max", 4))
	var sb := StyleBoxFlat.new()
	sb.set_corner_radius_all(12)
	for i in max_level:
		var r := Rect2(i * 62.0, 6.0, 52.0, 30.0)
		sb.bg_color = Color(0.29, 0.17, 0.09, 0.22)
		sb.draw(layer.get_canvas_item(), r)
		if i < level:
			sb.bg_color = UIKit.ORANGE_DARK
			sb.draw(layer.get_canvas_item(), r)
			sb.bg_color = Color("FFC02E")
			sb.draw(layer.get_canvas_item(), Rect2(r.position, r.size - Vector2(0, 6)))
			sb.bg_color = Color(1, 1, 1, 0.4)
			sb.draw(layer.get_canvas_item(), Rect2(r.position + Vector2(6, 3), Vector2(r.size.x - 12, 8)))

func _buy_upgrade(kind: String) -> void:
	var button: Control = _buy_buttons.get(kind)
	var res: Dictionary = Profile.buy_upgrade(kind)
	if not bool(res.get("ok", false)):
		_fail_purchase(button if button != null else coin_pill, res)
		return
	_celebrate_purchase(button, kind == "power")
	show_tab("upgrades")
	var row := _content.get_node_or_null("Upgrade_" + kind)
	if row is Control:
		UIKit.punch.call_deferred(row, 1.04, 0.3)

# ---- boosters ----------------------------------------------------------------------------------
func _build_boosters() -> void:
	for id: String in Profile.get_booster_ids():
		var row := _row_panel("Booster_" + id, 196)
		row.add_child(_badge("booster_" + id, "cream", 150))
		var col := UIKit.vbox(0)
		col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		col.alignment = BoxContainer.ALIGNMENT_CENTER
		row.add_child(col)
		var key: String = BOOSTER_KEYS.get(id, "BOOSTER_" + id.to_upper())
		col.add_child(UIKit.ink_label(key, 48, UIKit.INK, 800))
		var desc := UIKit.ink_label(key + "_DESC", 30, UIKit.INK.lightened(0.2), 600)
		desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		desc.custom_minimum_size = Vector2(300, 0)
		col.add_child(desc)
		var owned := UIKit.panel("navy", 22, 0, 16, 2)
		owned.name = "Owned"
		owned.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		owned.add_child(UIKit.label(tr("SHOP_OWNED") % Profile.get_booster_count(id), 30, UIKit.WHITE, 0))
		col.add_child(owned)
		var cost := Profile.get_booster_cost(id)
		var b := _price_button(cost, Profile.get_coins() >= cost, _buy_booster.bind(id), Vector2(250, 124))
		b.name = "Buy"
		row.add_child(b)
		_buy_buttons[id] = b
	var hint := UIKit.ink_label("BOOSTER_HINT", 30, UIKit.INK.lightened(0.25), 600)
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	hint.custom_minimum_size = Vector2(600, 0)
	_content.add_child(hint)

func _buy_booster(id: String) -> void:
	var button: Control = _buy_buttons.get(id)
	var res: Dictionary = Profile.buy_booster(id)
	if not bool(res.get("ok", false)):
		_fail_purchase(button if button != null else coin_pill, res)
		return
	_celebrate_purchase(button)
	var row := _content.get_node_or_null("Booster_" + id)
	if row != null:
		var owned := row.find_child("Owned", true, false) as PanelContainer
		if owned != null:
			(owned.get_child(0) as Label).text = tr("SHOP_OWNED") % int(res.get("count", 0))
			UIKit.punch(owned, 1.25, 0.3)
	_refresh_affordability()

# ---- skins -------------------------------------------------------------------------------------
func _build_skins() -> void:
	var ids := Profile.get_skin_ids()
	var grid := GridContainer.new()
	grid.name = "SkinGrid"
	grid.columns = 4
	grid.add_theme_constant_override("h_separation", 14)
	grid.add_theme_constant_override("v_separation", 14)
	grid.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_content.add_child(grid)
	for id: String in ids:
		var tile := _make_skin_tile(id)
		grid.add_child(tile)
		_skin_tiles[id] = tile
	var bar := UIKit.panel("paper", 40, 8, 26, 14)
	bar.name = "SkinBar"
	bar.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_content.add_child(bar)
	var row := UIKit.hbox(18)
	bar.add_child(row)
	_skin_info = UIKit.ink_label("", 40, UIKit.INK, 700)
	_skin_info.name = "Info"
	_skin_info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_skin_info.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_skin_info.custom_minimum_size = Vector2(240, 0)
	row.add_child(_skin_info)
	_skin_action = ChunkyButton.new()
	_skin_action.name = "SkinAction"
	_skin_action.sfx = ""
	_skin_action.corner_radius = 40
	_skin_action.setup("BTN_EQUIP", "teal", "check", 50, Vector2(400, 136))
	_skin_action.add_theme_constant_override("icon_max_width", 60)
	_skin_action.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_skin_action.pressed.connect(_on_skin_action)
	row.add_child(_skin_action)
	if not ids.has(selected_skin):
		selected_skin = Profile.get_equipped_skin()
	select_skin(selected_skin, false)

func _make_skin_tile(id: String) -> PanelContainer:
	var info: Dictionary = Profile.get_skin_info(id)
	var tile := PanelContainer.new()
	tile.name = "Skin_" + id
	tile.custom_minimum_size = Vector2(0, 262)
	tile.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tile.mouse_filter = Control.MOUSE_FILTER_STOP
	tile.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	tile.gui_input.connect(_on_tile_input.bind(id))
	var col := UIKit.vbox(2)
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	tile.add_child(col)
	var swatch := UIFx.DrawLayer.new(_paint_swatch)
	swatch.name = "Swatch"
	swatch.set_meta("colors", info.get("swatch", []))
	swatch.custom_minimum_size = Vector2(132, 132)
	swatch.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	col.add_child(swatch)
	var name_label := UIKit.ink_label("SKIN_" + id.to_upper(), 30, UIKit.INK, 800)
	name_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	name_label.clip_text = true
	col.add_child(name_label)
	var status := UIKit.hbox(6)
	status.name = "Status"
	status.custom_minimum_size = Vector2(0, 46)
	col.add_child(status)
	_fill_skin_status(status, info)
	return tile

func _fill_skin_status(status: HBoxContainer, info: Dictionary) -> void:
	for c: Node in status.get_children():
		status.remove_child(c)
		c.queue_free()
	if bool(info.get("equipped", false)):
		var chip := UIKit.panel("green", 20, 0, 10, 2)
		chip.add_child(UIKit.icon_rect("check", 34))
		status.add_child(chip)
	elif bool(info.get("owned", false)):
		var dot := UIKit.icon_rect("check", 34)
		dot.modulate = UIKit.GREEN_DARK
		status.add_child(dot)
	elif int(info.get("stars_required", 0)) > 0:
		status.add_child(UIKit.icon_rect("lock", 30))
		(status.get_child(0) as TextureRect).modulate = UIKit.INK.lightened(0.2)
		status.add_child(UIKit.icon_rect("star", 38))
		status.add_child(UIKit.ink_label(str(int(info.stars_required)), 34, UIKit.INK, 800))
	else:
		status.add_child(UIKit.icon_rect("coin", 38))
		status.add_child(UIKit.ink_label(UIKit.format_int(int(info.get("cost", 0))), 34, UIKit.INK, 800))

func _paint_swatch(layer: Control) -> void:
	var cols: Array = layer.get_meta("colors", [])
	var a := Color(str(cols[0])) if cols.size() > 0 else UIKit.TEAL
	var b := Color(str(cols[1])) if cols.size() > 1 else UIKit.CORAL
	var c3 := Color(str(cols[2])) if cols.size() > 2 else UIKit.CREAM
	var c := layer.size * 0.5 - Vector2(0, 4)
	var r := minf(layer.size.x, layer.size.y) * 0.5 - 8.0
	layer.draw_circle(c + Vector2(0, 10), r, Color(0.03, 0.08, 0.14, 0.22), true, -1.0, true)
	layer.draw_circle(c + Vector2(0, 6), r, a.darkened(0.35), true, -1.0, true)
	layer.draw_circle(c, r, a, true, -1.0, true)
	layer.draw_circle(c, r * 0.68, b.darkened(0.25), true, -1.0, true)
	layer.draw_circle(c - Vector2(0, 3), r * 0.66, b, true, -1.0, true)
	layer.draw_circle(c - Vector2(0, 2), r * 0.36, c3, true, -1.0, true)
	layer.draw_circle(c - Vector2(0, 2), r * 0.2, Color(0.05, 0.1, 0.15, 0.85), true, -1.0, true)
	UIFx.draw_ellipse(layer, c - Vector2(r * 0.3, r * 0.62), r * 0.4, r * 0.18, Color(1, 1, 1, 0.4))

func _on_tile_input(event: InputEvent, id: String) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.pressed:
		AudioService.play_ui("click")
		select_skin(id)

## Previews a skin on the 3D cannon and updates the action bar (does not equip).
func select_skin(id: String, animate: bool = true) -> void:
	selected_skin = id
	stage.set_skin(id)
	for key: String in _skin_tiles:
		var tile: PanelContainer = _skin_tiles[key]
		var active := key == id
		tile.add_theme_stylebox_override("panel",
			(UIKit.style("cream", 36, 10) if active else UIKit.style("paper", 36, 8)).with_margins(8, 10))
		if active and animate:
			UIKit.punch(tile, 1.07, 0.25)
	if animate:
		stage.celebrate(false)
	_refresh_skin_tag()
	_refresh_skin_action()

func _refresh_skin_action() -> void:
	if _skin_action == null:
		return
	var info: Dictionary = Profile.get_skin_info(selected_skin)
	var name_text := tr("SKIN_" + selected_skin.to_upper())
	_skin_action.disabled = false
	if bool(info.get("equipped", false)):
		_skin_info.text = name_text
		_skin_action.text = "BTN_EQUIPPED"
		_skin_action.icon = UIKit.icon("check")
		_skin_action.set_kind("disabled")
		_skin_action.set_meta("mode", "equipped")
	elif bool(info.get("owned", false)):
		_skin_info.text = name_text
		_skin_action.text = "BTN_EQUIP"
		_skin_action.icon = UIKit.icon("palette")
		_skin_action.set_kind("teal")
		_skin_action.set_meta("mode", "equip")
	elif int(info.get("stars_required", 0)) > 0:
		var need := int(info.stars_required)
		_skin_info.text = "%s\n%s" % [name_text, tr("SHOP_STARS_REQUIRED") % need]
		_skin_action.text = "%d / %d" % [Profile.get_total_stars(), need]
		_skin_action.icon = UIKit.icon("star")
		_skin_action.set_kind("navy")
		_skin_action.set_meta("mode", "stars")
	else:
		_skin_info.text = name_text
		_skin_action.text = UIKit.format_int(int(info.get("cost", 0)))
		_skin_action.icon = UIKit.icon("coin")
		_skin_action.set_kind("green" if bool(info.get("affordable", false)) else "disabled")
		_skin_action.set_meta("mode", "buy")

func _on_skin_action() -> void:
	var mode := str(_skin_action.get_meta("mode", ""))
	match mode:
		"buy":
			var res: Dictionary = Profile.buy_skin(selected_skin)
			if not bool(res.get("ok", false)):
				_fail_purchase(_skin_action, res)
				return
			Profile.equip_skin(selected_skin)
			_celebrate_purchase(_skin_action, true)
			_refresh_skin_tiles()
		"equip":
			if Profile.equip_skin(selected_skin):
				AudioService.play_ui("click")
				stage.celebrate(true)
				_refresh_skin_tiles()
		"stars":
			AudioService.play_ui("error")
			UIKit.shake(_skin_action, 10.0)
			var info: Dictionary = Profile.get_skin_info(selected_skin)
			Router.toast(tr("SHOP_STARS_REQUIRED") % int(info.get("stars_required", 0)))
		_:
			UIKit.punch(_skin_action, 1.04, 0.2)

func _refresh_skin_tiles() -> void:
	for key: String in _skin_tiles:
		var tile: PanelContainer = _skin_tiles[key]
		var status := tile.find_child("Status", true, false) as HBoxContainer
		if status != null:
			_fill_skin_status(status, Profile.get_skin_info(key))
	_refresh_skin_action()

# ---- screenshots / QA --------------------------------------------------------------------------
## "upgrades" | "boosters" | "skins" | "skin:<id>" | "nohint"
func debug_show(state: String) -> void:
	if state.begins_with("skin:"):
		show_tab("skins")
		select_skin(state.substr(5), false)
	elif state == "nohint":
		_hint.visible = false
	else:
		show_tab(state)
