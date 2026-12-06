class_name GameHUD
extends Control
## Gameplay HUD (CONTRACTS.md §3 + §5). Root is a full-rect Control with mouse_filter IGNORE so
## aiming gestures pass through; only buttons stop the mouse.
##
## Top pills (level, goal, pause), ammo pill, combo / message pops, pause (with settings) / victory /
## defeat cards, and one compact booster button that opens a 3-slot picker (hidden when the player
## owns no boosters). The ammo pill's ball icon shows a special ball granted by the level (`set_next_ball`).
## Protected items ("must stay on the table", `set_protected_items` / `show_protected_lost`): a shield chip in
## the goal pill, a level-start hint, a floating `ProtectedMarker` over each item and a defeat card with the reason.

signal pause_pressed
signal retry_pressed
signal next_pressed
signal map_pressed
signal resume_pressed
signal booster_selected(id: String)       ## "" = normal ball

const GOAL_ICONS := {"remove_count": "crate", "remove_percent": "crate", "remove_tagged": "goal_jar", "break_ice": "goal_ice",
	"lower_height": "crate"}
const PRODUCTS_PATH := "res://data/products.json"
const HINT_GLASS := Color("8fdcf0")
const HINT_METAL := Color("cfd9e2")
const BOOSTER_ORDER: Array[String] = ["", "heavy", "burst", "bounce"]
const ICON_BALLS: Array[String] = ["heavy", "burst", "bounce"]     ## special balls that have a `booster_<id>` icon

var _level_id: int = 1
var _goal_type: String = "remove_count"
var _shots: int = 0
var _booster_counts: Dictionary = {}
var _booster_selected: String = ""
var _state: String = "play"                ## play | pause | victory | defeat

var _margin: MarginContainer
var _top: HBoxContainer
var _bottom: HBoxContainer
var _level_label: Label
var _goal_icon: TextureRect
var _goal_icon_top: TextureRect           ## untinted detail layer (lid, label) over a tinted goal icon
var _goal_label: Label
var _combo_pop: Label                     ## the one live "Combo ×n" label (replaced, never stacked)
var _pause_button: ChunkyButton
var _ammo_pill: PanelContainer
var _ammo_label: Label
var _ammo_icon: TextureRect
var _next_ball: String = "normal"
var _aim_hint: PanelContainer
var _booster_button: ChunkyButton
var _booster_tray: PanelContainer
var _booster_slots: Dictionary = {}        ## id -> ChunkyButton
var _booster_badge: PanelContainer
var _booster_badge_label: Label
var _popups: Control
var _markers: Control                     ## ProtectedMarker badges (under the pills)
var _protect_chip: ShieldIcon             ## shield in the goal pill while the level has protected items
var _protect_hint: PanelContainer         ## "keep it on the table" banner, shown until the first shot
var _protect_hint_icon: ShieldIcon
var _goal_hint: PanelContainer            ## lower_height: "bring the cargo below the rope" banner until the first shot
var _protected_lost: bool = false
var _overlay: ColorRect
var _card_holder: CenterContainer

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS          # buttons must work while the tree is paused
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	UIKit.full_rect(self)
	_build()
	_apply_layout()
	Settings.changed.connect(_on_setting_changed)
	get_viewport().size_changed.connect(_apply_layout)
	Router.push_back_handler(self, _on_back)

# ---- construction ------------------------------------------------------------------------------
func _build() -> void:
	_markers = Control.new()
	_markers.name = "ProtectedMarkers"
	_markers.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UIKit.full_rect(_markers)
	add_child(_markers)

	_margin = MarginContainer.new()
	_margin.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UIKit.full_rect(_margin)
	add_child(_margin)
	var column := UIKit.vbox(0)
	_margin.add_child(column)

	_top = UIKit.hbox(18)
	column.add_child(_top)
	var level_pill := UIKit.panel("navy", 44, 8, 34, 10)
	level_pill.name = "LevelPill"
	_level_label = UIKit.label("", 50)
	level_pill.add_child(_level_label)
	var goal_pill := UIKit.panel("navy", 44, 8, 26, 10)
	goal_pill.name = "GoalPill"
	var goal_row := UIKit.hbox(12)
	_goal_icon = UIKit.icon_rect("crate", 64)
	_goal_icon_top = UIKit.icon_rect("", 64)
	_goal_icon_top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UIKit.full_rect(_goal_icon_top)
	_goal_icon.add_child(_goal_icon_top)
	_goal_label = UIKit.label("0/0", 50)
	goal_row.add_child(_goal_icon)
	goal_row.add_child(_goal_label)
	_protect_chip = ShieldIcon.create(60.0)
	_protect_chip.name = "ProtectChip"
	_protect_chip.visible = false
	goal_row.add_child(_protect_chip)
	goal_pill.add_child(goal_row)
	_pause_button = UIKit.icon_button("pause", "orange", 124, 38)
	_pause_button.name = "PauseButton"
	_pause_button.sfx = "pause"
	_pause_button.pressed.connect(_on_pause_button)
	_top.add_child(level_pill)
	_top.add_child(UIKit.spacer())
	_top.add_child(goal_pill)
	_top.add_child(UIKit.spacer())
	_top.add_child(_pause_button)

	column.add_child(UIKit.spacer(Vector2(0, 20), false))
	_protect_hint = UIKit.panel("navy", 40, 6, 26, 8)
	_protect_hint.name = "ProtectHint"
	_protect_hint.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_protect_hint.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_protect_hint.visible = false
	var protect_row := UIKit.hbox(14)
	_protect_hint_icon = ShieldIcon.create(64.0)
	protect_row.add_child(_protect_hint_icon)
	protect_row.add_child(UIKit.label("HUD_PROTECT_HINT", 38))
	_protect_hint.add_child(protect_row)
	column.add_child(_protect_hint)
	_goal_hint = UIKit.panel("navy", 40, 6, 26, 8)
	_goal_hint.name = "GoalHint"
	_goal_hint.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_goal_hint.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_goal_hint.visible = false
	var goal_hint_row := UIKit.hbox(14)
	goal_hint_row.add_child(UIKit.icon_rect("crate", 56))
	goal_hint_row.add_child(UIKit.label("GOAL_LOWER_HEIGHT", 38))
	_goal_hint.add_child(goal_hint_row)
	column.add_child(_goal_hint)

	column.add_child(UIKit.spacer())

	_bottom = UIKit.hbox(18)
	column.add_child(_bottom)
	_ammo_pill = UIKit.panel("cream", 44, 8, 26, 10)
	_ammo_pill.name = "AmmoPill"
	var ammo_row := UIKit.hbox(16)
	_ammo_icon = UIKit.icon_rect("ball", 72)
	_ammo_icon.name = "AmmoIcon"
	ammo_row.add_child(_ammo_icon)
	_ammo_label = UIKit.ink_label("0", 62, UIKit.INK, 800)
	_ammo_label.custom_minimum_size = Vector2(70, 0)
	_ammo_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	ammo_row.add_child(_ammo_label)
	_ammo_pill.add_child(ammo_row)
	_aim_hint = UIKit.panel("navy", 36, 6, 28, 8)
	_aim_hint.add_child(UIKit.label("HUD_AIM_HINT", 34))
	_aim_hint.visible = false
	_aim_hint.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_booster_button = UIKit.icon_button("ball", "teal", 128, 38)
	_booster_button.name = "BoosterButton"
	_booster_button.sfx = "booster_select"
	_booster_button.visible = false
	_booster_button.pressed.connect(_on_booster_button)
	_bottom.add_child(_ammo_pill)
	_bottom.add_child(UIKit.spacer())
	_bottom.add_child(_aim_hint)
	_bottom.add_child(UIKit.spacer())
	_bottom.add_child(_booster_button)

	_booster_badge = UIKit.panel("coral", 26, 4, 12, 0)
	_booster_badge_label = UIKit.label("0", 32, UIKit.WHITE, 6)
	_booster_badge.add_child(_booster_badge_label)
	_booster_badge.position = Vector2(80, -14)
	_booster_badge.visible = false
	_booster_button.add_child(_booster_badge)

	# 3-slot booster picker, opened by the booster button
	_booster_tray = UIKit.panel("navy", 44, 8, 18, 14)
	_booster_tray.name = "BoosterTray"
	_booster_tray.mouse_filter = Control.MOUSE_FILTER_STOP
	_booster_tray.visible = false
	var tray_row := UIKit.hbox(14)
	_booster_tray.add_child(tray_row)
	for id: String in ["heavy", "burst", "bounce"]:
		var slot := UIKit.icon_button("booster_" + id, "teal", 124, 36)
		slot.name = "Slot_" + id
		slot.sfx = "booster_select"
		slot.add_theme_constant_override("icon_max_width", 84)
		slot.pressed.connect(_on_booster_slot.bind(id))
		var count := UIKit.label("0", 34, UIKit.WHITE, 8)
		count.name = "Count"
		count.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
		count.offset_left = -52.0
		count.offset_top = -62.0
		count.offset_right = -8.0
		count.offset_bottom = -16.0
		slot.add_child(count)
		tray_row.add_child(slot)
		_booster_slots[id] = slot
	add_child(_booster_tray)

	_popups = Control.new()
	_popups.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UIKit.full_rect(_popups)
	add_child(_popups)

	_overlay = ColorRect.new()
	_overlay.color = UIKit.DIM
	_overlay.mouse_filter = Control.MOUSE_FILTER_STOP      # blocks aiming while a card is open
	_overlay.visible = false
	UIKit.full_rect(_overlay)
	add_child(_overlay)
	_card_holder = CenterContainer.new()
	UIKit.full_rect(_card_holder)
	_overlay.add_child(_card_holder)

func _apply_layout() -> void:
	if _margin == null:
		return
	UIKit.apply_safe_margins(_margin, 28.0)
	var mirrored := Settings.left_handed
	# Left-handed: pause moves to the left thumb, ammo/booster swap sides. The camera never mirrors.
	_top.move_child(_pause_button, 0 if mirrored else _top.get_child_count() - 1)
	_top.move_child(_top.get_node("LevelPill"), _top.get_child_count() - 1 if mirrored else 0)
	_bottom.move_child(_ammo_pill, _bottom.get_child_count() - 1 if mirrored else 0)
	_bottom.move_child(_booster_button, 0 if mirrored else _bottom.get_child_count() - 1)

func _on_setting_changed(key: String, _value: Variant) -> void:
	if key == "left_handed":
		_apply_layout()
	elif key == "language":
		_refresh_texts()

func _refresh_texts() -> void:
	_level_label.text = tr("HUD_LEVEL") % _level_id

# ---- public API --------------------------------------------------------------------------------
func setup(level_id: int, goal_type: String, goal_required: int, shots: int) -> void:
	_level_id = level_id
	_goal_type = goal_type
	_state = "play"
	_close_card()
	_clear_protected()
	_set_goal_icon(str(GOAL_ICONS.get(goal_type, "crate")), Color("e8b04a") if goal_type == "remove_tagged" else Color.WHITE)
	_goal_hint.visible = goal_type == "lower_height"
	if _goal_hint.visible:
		_goal_hint.modulate.a = 1.0
		UIKit.pop.call_deferred(_goal_hint, 0.7, 0.3, 0.25)
	_refresh_texts()
	set_goal_progress(0, goal_required)
	_shots = shots
	_ammo_label.text = str(maxi(0, shots))
	set_aiming(false)

func set_goal_progress(current: int, required: int) -> void:
	var text := "%d/%d" % [maxi(0, current), maxi(0, required)]
	if _goal_label.text != text:
		_goal_label.text = text
		if current > 0:
			UIKit.punch(_goal_label, 1.2)

func set_shots(remaining: int) -> void:
	var value := maxi(0, remaining)
	if value < _shots and _protect_hint.visible:
		UIKit.fade_out(_protect_hint, 0.35)        # the hint has done its job once the first ball flies
	if value < _shots and _goal_hint.visible:
		UIKit.fade_out(_goal_hint, 0.35)
	if value != _shots:
		_shots = value
		_ammo_label.text = str(value)
		UIKit.punch(_ammo_label, 1.35)
	_ammo_label.add_theme_color_override("font_color", UIKit.CORAL_DARK if value <= 1 else UIKit.INK)

func set_aiming(active: bool) -> void:
	_aim_hint.visible = active and _state == "play"
	if active:
		_close_booster_tray()

## Optional (gameplay calls it `has_method`-guarded right after `setup`): what a `remove_tagged` goal counts.
## Uses the target’s catalog tags to choose the goal icon.
func set_goal_hint(tags: Array, product_ids: Array) -> void:
	if _goal_type != "remove_tagged":
		return
	var shape := "goal_jar"
	var tint := Color("e8b04a")
	var product: Dictionary = {}
	if not product_ids.is_empty():
		product = _product_info(str(product_ids[0]))
	var all_tags: Array = tags.duplicate()
	all_tags.append_array(product.get("tags", []))
	if all_tags.has("prize"):
		shape = "gift"
		tint = Color.WHITE
	elif all_tags.has("cookies"):
		shape = "goal_cookie"
		tint = Color.WHITE
	elif all_tags.has("metal") or all_tags.has("tin") or all_tags.has("can"):
		shape = "goal_tin"
		tint = HINT_METAL
	elif all_tags.has("glass"):
		tint = HINT_GLASS
	if shape not in ["gift", "goal_cookie"] and product.has("tint"):
		var c := Color(str(product["tint"]))
		tint = Color.from_hsv(c.h, minf(c.s, 0.78), maxf(c.v, 0.88))   # keep it readable on the navy pill
	_set_goal_icon(shape, tint)
	UIKit.punch(_goal_icon, 1.15)

func _set_goal_icon(icon_name: String, tint: Color) -> void:
	var tex := UIKit.icon(icon_name)
	_goal_icon.texture = tex if tex != null else UIKit.icon("crate")
	_goal_icon.self_modulate = tint if tex != null else Color.WHITE
	_goal_icon_top.texture = UIKit.icon(icon_name + "_top") if tex != null else null

static var _products_cache: Dictionary = {}

func _product_info(id: String) -> Dictionary:
	if _products_cache.is_empty() and FileAccess.file_exists(PRODUCTS_PATH):
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(PRODUCTS_PATH))
		if parsed is Dictionary and (parsed as Dictionary).get("products", null) is Array:
			for p: Variant in (parsed as Dictionary)["products"]:
				if p is Dictionary:
					_products_cache[str((p as Dictionary).get("id", ""))] = p
	var info: Variant = _products_cache.get(id, {})
	return info if info is Dictionary else {}

## Optional (gameplay calls it `has_method`-guarded right after `setup`): the level's protected products
## (`ProductBody.is_protected`; any Node3D with an `item_id` works) and the gameplay camera. Shows the shield chip
## in the goal pill, the "keep it on the table" hint until the first shot, and one floating marker per item.
## An empty list clears everything. Nothing here touches the bodies.
func set_protected_items(items: Array, camera: Camera3D) -> void:
	_clear_protected()
	for it: Variant in items:
		if it is Node3D and is_instance_valid(it):
			var marker := ProtectedMarker.new()
			_markers.add_child(marker)
			marker.setup(it as Node3D, camera)
	if items.is_empty():
		return
	_protect_chip.visible = true
	UIKit.punch.call_deferred(_protect_chip, 1.3)
	_protect_hint.visible = true
	_protect_hint.modulate.a = 1.0
	UIKit.pop.call_deferred(_protect_hint, 0.7, 0.3, 0.25)

## Optional: a protected item left the table (`GoalTracker.protected_lost`) - the level is lost at the verdict.
## Its marker cracks and pops, the chip turns coral, a message pops, and `show_defeat` will name the reason.
func show_protected_lost(item_id: String) -> void:
	_protected_lost = true
	_protect_chip.visible = true
	_protect_chip.broken = true
	UIKit.shake(_protect_chip, 10.0)
	_protect_hint.visible = false
	var at := get_viewport_rect().size * Vector2(0.5, 0.36)
	for m: Node in _markers.get_children():
		if m is ProtectedMarker and (m as ProtectedMarker).item_id == item_id and not (m as ProtectedMarker).lost:
			(m as ProtectedMarker).lose()
			if (m as ProtectedMarker).visible:
				at = (m as ProtectedMarker).badge_position() + Vector2(0.0, -110.0)
	_spawn_pop(tr("MSG_PROTECTED_LOST"), 84, UIKit.CORAL, at, 1.3)

func has_protected_items() -> bool:
	return _protect_chip.visible

func is_protected_lost() -> bool:
	return _protected_lost

func protected_marker_count() -> int:
	var n := 0
	for m: Node in _markers.get_children():
		if not m.is_queued_for_deletion():
			n += 1
	return n

func _clear_protected() -> void:
	_protected_lost = false
	for m: Node in _markers.get_children():
		m.queue_free()
	_protect_chip.visible = false
	_protect_chip.broken = false
	_protect_hint.visible = false

## One combo label at a time: a chain step replaces the previous label (and inherits its spot when the
## new one would land on top of it), growing with the count — big collapses no longer stack 8 labels.
func show_combo(count: int, screen_pos: Vector2) -> void:
	if count < 2:
		return
	if is_instance_valid(_combo_pop):
		_combo_pop.queue_free()
	var font_px := 56 + 4 * mini(count - 2, 8)
	_combo_pop = _spawn_pop(tr("HUD_COMBO") % count, font_px, UIKit.GOLD, screen_pos, 0.9)

## key: "MEGA_SMASH" | "LAST_SHOT" | "COMBO" (translated through "MSG_<key>") or any translation key.
func show_message(key: String) -> void:
	var tkey := "MSG_" + key
	var text := tr(tkey)
	if text == tkey:
		text = tr(key)
	var view := get_viewport_rect().size
	_spawn_pop(text, 96, UIKit.GOLD if key != "LAST_SHOT" else UIKit.WHITE, Vector2(view.x * 0.5, view.y * 0.3), 1.1)

## Ball the level loads for the next shot (level-granted special balls, `ball_sequence` in the level file).
## `variant`: "normal" | "heavy" | "burst" | "bounce"; `granted` = handed out free by the level.
## The ammo pill swaps its ball icon (the booster icons double as ball icons) and pops once.
func set_next_ball(variant: String, granted: bool) -> void:
	var v := variant if granted and ICON_BALLS.has(variant) else "normal"
	if v == _next_ball:
		return
	_next_ball = v
	_ammo_icon.texture = UIKit.icon("ball" if v == "normal" else "booster_" + v)
	if v != "normal":
		UIKit.punch(_ammo_icon, 1.3)

func get_next_ball() -> String:
	return _next_ball

func set_boosters(counts: Dictionary, selected: String) -> void:
	_booster_counts = counts.duplicate()
	var owned := 0
	for id: Variant in counts:
		owned += maxi(0, int(counts[id]))
	_booster_selected = selected if int(counts.get(selected, 0)) > 0 else ""
	_booster_button.visible = owned > 0
	_booster_button.icon = UIKit.icon("ball" if _booster_selected.is_empty() else "booster_" + _booster_selected)
	_booster_button.set_kind("teal" if _booster_selected.is_empty() else "yellow")
	_booster_badge.visible = owned > 0
	_booster_badge_label.text = str(int(counts.get(_booster_selected, 0)) if not _booster_selected.is_empty() else owned)
	for id: String in _booster_slots:
		var slot: ChunkyButton = _booster_slots[id]
		var n := maxi(0, int(counts.get(id, 0)))
		slot.set_kind("yellow" if id == _booster_selected else ("teal" if n > 0 else "disabled"))
		slot.modulate.a = 1.0 if n > 0 else 0.7
		(slot.get_node("Count") as Label).text = str(n)
	if owned <= 0:
		_close_booster_tray()

func show_pause(visible_now: bool) -> void:
	if not visible_now:
		if _state == "pause":
			_state = "play"
			_close_card()
		return
	if _state != "play":
		return
	_close_booster_tray()
	_state = "pause"
	var card := _open_card("PAUSE_TITLE")
	card.add_child(_card_button("BTN_RESUME", "green", "play", func() -> void: _emit_or(resume_pressed, func() -> void: show_pause(false))))
	card.add_child(_card_button("BTN_RESTART", "teal", "retry", func() -> void: _emit_or(retry_pressed, Router.reload_level)))
	card.add_child(_card_button("BTN_MAP", "navy", "map", func() -> void: _emit_or(map_pressed, Router.go_to_map)))
	var settings := _card_button("SETTINGS_TITLE", "cream", "gear", open_settings, 44, 104.0)
	settings.name = "SettingsButton"
	settings.add_theme_color_override("font_color", UIKit.INK)
	for c: String in ["font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]:
		settings.add_theme_color_override(c, UIKit.INK)
	settings.add_theme_constant_override("outline_size", 0)
	settings.add_theme_constant_override("shadow_outline_size", 0)
	settings.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0))
	settings.add_theme_color_override("icon_normal_color", UIKit.INK)
	settings.add_theme_color_override("icon_hover_color", UIKit.INK)
	settings.add_theme_color_override("icon_pressed_color", UIKit.INK)
	card.add_child(settings)

## Settings popup on top of the pause card (music, sfx, haptics, language, fps, left-handed).
func open_settings() -> void:
	for c: Node in get_children():
		if c is UIModal:
			return
	SettingsPanel.new().open(self)

## result = Profile.commit_level_result(...) return value; shows exactly those numbers.
func show_victory(result: Dictionary) -> void:
	_state = "victory"
	set_aiming(false)
	_close_booster_tray()
	var card := _open_card("VICTORY_TITLE")
	var stars := clampi(int(result.get("stars", 0)), 0, 3)
	var star_row := UIKit.hbox(10)
	for i in 3:
		var star := UIKit.icon_rect("star" if i < stars else "star_empty", 150 if i == 1 else 120)
		star_row.add_child(star)
		if i < stars:
			UIKit.pop.call_deferred(star, 0.0, 0.45, 0.25 + 0.3 * i)
	card.add_child(star_row)
	card.add_child(UIKit.ink_label(tr("VICTORY_SHOTS") % int(result.get("shots_used", 0)), 42))
	var coins: Dictionary = result.get("coins", {})
	var total := int(coins.get("total", 0))
	if total > 0:
		for row: Array in [["VICTORY_REWARD_BASE", "base"], ["VICTORY_REWARD_STARS", "stars"], ["VICTORY_REWARD_MILESTONE", "milestone"]]:
			var amount := int(coins.get(row[1], 0))
			if amount > 0:
				card.add_child(_reward_row(tr(row[0]), amount, 38))
		card.add_child(_reward_row(tr("VICTORY_REWARD_TOTAL"), total, 50))
	else:
		card.add_child(UIKit.ink_label("VICTORY_NO_REWARD", 38))
	card.add_child(UIKit.ink_label(tr("VICTORY_BALANCE") % UIKit.format_int(int(result.get("balance", 0))), 36, UIKit.CREAM_DARK.darkened(0.3)))
	if int(result.get("chests_claimable", 0)) > 0:
		card.add_child(_notice_row("chest", tr("VICTORY_CHEST_READY")))
	var unlocked_world := str(result.get("world_unlocked", ""))
	if not unlocked_world.is_empty():
		card.add_child(_notice_row("map", tr("VICTORY_WORLD_UNLOCKED") % tr("WORLD_" + unlocked_world.to_upper())))
	if int(result.get("next_level", int(result.get("unlocked_level", 0)))) > int(result.get("level_id", _level_id)):
		card.add_child(_card_button("BTN_NEXT", "green", "arrow", func() -> void: _emit_or(next_pressed, func() -> void: Router.play_level(int(result.get("level_id", _level_id)) + 1)), 60, 140))
	card.add_child(_card_button("BTN_REPLAY", "teal", "retry", func() -> void: _emit_or(retry_pressed, Router.reload_level)))
	card.add_child(_card_button("BTN_MAP", "navy", "map", func() -> void: _emit_or(map_pressed, Router.go_to_map)))

## The defeat card names the reason: out of shots, or (after `show_protected_lost`) the protected item fell.
func show_defeat(level_id: int, goal_current: int, goal_required: int) -> void:
	_state = "defeat"
	_level_id = level_id
	set_aiming(false)
	_close_booster_tray()
	_protect_hint.visible = false
	_goal_hint.visible = false
	var card := _open_card("DEFEAT_PROTECTED_TITLE" if _protected_lost else "DEFEAT_TITLE")
	(card.get_child(0) as Control).name = "DefeatTitle"
	if _protected_lost:
		var reason := UIKit.hbox(18)
		reason.name = "DefeatProtectedReason"
		reason.alignment = BoxContainer.ALIGNMENT_CENTER
		var broken := ShieldIcon.create(96.0)
		broken.broken = true
		reason.add_child(broken)
		var why := UIKit.ink_label("DEFEAT_PROTECTED_HINT", 38)
		why.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		why.custom_minimum_size = Vector2(520, 0)
		why.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		reason.add_child(why)
		card.add_child(reason)
		UIKit.pop.call_deferred(broken, 0.0, 0.45, 0.3)
	card.add_child(UIKit.ink_label(tr("DEFEAT_PROGRESS") % [goal_current, goal_required], 46 if not _protected_lost else 38))
	if not _protected_lost:
		card.add_child(UIKit.ink_label("DEFEAT_HINT", 36))
	card.add_child(_card_button("BTN_RETRY", "green", "retry", func() -> void: _emit_or(retry_pressed, Router.reload_level), 56, 140))
	card.add_child(_card_button("BTN_MAP", "navy", "map", func() -> void: _emit_or(map_pressed, Router.go_to_map)))

# ---- internals ---------------------------------------------------------------------------------
## Emits the signal; when nobody listens (previews) runs the fallback so no button is ever dead.
func _emit_or(sig: Signal, fallback: Callable) -> void:
	if sig.get_connections().is_empty():
		fallback.call()
	else:
		sig.emit()

func _on_pause_button() -> void:
	if _state == "play":
		_emit_or(pause_pressed, func() -> void: show_pause(true))

func _on_booster_button() -> void:
	if _booster_tray.visible:
		_close_booster_tray()
	else:
		_open_booster_tray()

func is_booster_tray_open() -> bool:
	return _booster_tray.visible

func _open_booster_tray() -> void:
	if _state != "play":
		return
	_booster_tray.visible = true
	_booster_tray.reset_size()
	var view := get_viewport_rect().size
	var b := _booster_button.get_global_rect()
	var x := b.end.x - _booster_tray.size.x if not Settings.left_handed else b.position.x
	_booster_tray.global_position = Vector2(clampf(x, 16.0, maxf(16.0, view.x - _booster_tray.size.x - 16.0)),
		b.position.y - _booster_tray.size.y - 18.0)
	UIKit.pop(_booster_tray, 0.7, 0.22)

func _close_booster_tray() -> void:
	if _booster_tray != null:
		_booster_tray.visible = false

## Tap a slot: select it (one booster per shot); tap the selected one again to go back to the normal ball.
func _on_booster_slot(id: String) -> void:
	if int(_booster_counts.get(id, 0)) <= 0:
		UIKit.shake(_booster_slots[id], 8.0)
		return
	var choice := "" if _booster_selected == id else id
	set_boosters(_booster_counts, choice)
	booster_selected.emit(choice)
	UIKit.punch(_booster_button, 1.2)
	_close_booster_tray()

## Android back / Esc: play → pause, pause → resume, result → map.
func _on_back() -> bool:
	match _state:
		"play":
			_emit_or(pause_pressed, func() -> void: show_pause(true))
		"pause":
			_emit_or(resume_pressed, func() -> void: show_pause(false))
		_:
			_emit_or(map_pressed, Router.go_to_map)
	return true

func _spawn_pop(text: String, size: int, color: Color, at: Vector2, life: float) -> Label:
	var l := UIKit.label(text, size, color)
	_popups.add_child(l)
	l.reset_size()
	var view := get_viewport_rect().size
	l.position = Vector2(clampf(at.x - l.size.x * 0.5, 16.0, maxf(16.0, view.x - l.size.x - 16.0)), at.y - l.size.y * 0.5)
	l.rotation = randf_range(-0.06, 0.06)
	UIKit.pop(l, 0.3, 0.3)
	var tw := l.create_tween().set_ignore_time_scale(true)
	tw.tween_property(l, "position:y", l.position.y - 70.0, life)
	tw.parallel().tween_property(l, "modulate:a", 0.0, 0.25).set_delay(life - 0.25)
	tw.tween_callback(l.queue_free)
	return l

func _open_card(title_key: String) -> VBoxContainer:
	_close_card()
	var card := UIKit.panel("card", 56, 14, 48, 40)
	card.mouse_filter = Control.MOUSE_FILTER_STOP
	card.custom_minimum_size = Vector2(820, 0)
	var column := UIKit.vbox(22)
	column.alignment = BoxContainer.ALIGNMENT_CENTER
	card.add_child(column)
	var title := UIKit.label(title_key, 72)
	title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	column.add_child(title)
	_card_holder.add_child(card)
	UIKit.fade_in(_overlay, 0.18)
	UIKit.pop.call_deferred(card, 0.8, 0.3)
	return column

func _close_card() -> void:
	for child: Node in _card_holder.get_children():
		child.queue_free()
	_overlay.visible = false

func _card_button(text_key: String, kind: String, icon_name: String, action: Callable, font_size: int = 50,
		height: float = 120.0) -> ChunkyButton:
	var b := UIKit.button(text_key, kind, icon_name, font_size, Vector2(560, height))
	b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	b.pressed.connect(action)
	return b

func _notice_row(icon_name: String, text: String) -> PanelContainer:
	var pill := UIKit.panel("navy", 30, 0, 22, 8)
	pill.name = "Notice_" + icon_name
	var row := UIKit.hbox(12)
	pill.add_child(row)
	row.add_child(UIKit.icon_rect(icon_name, 52))
	var l := UIKit.label(text, 32, UIKit.WHITE, 0)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size = Vector2(560, 0)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	row.add_child(l)
	return pill

func _reward_row(text: String, amount: int, size: int) -> HBoxContainer:
	var row := UIKit.hbox(14)
	var name_label := UIKit.ink_label(text, size)
	name_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(name_label)
	row.add_child(UIKit.ink_label("+" + UIKit.format_int(amount), size, UIKit.INK, 800))
	row.add_child(UIKit.icon_rect("coin", size * 1.2))
	return row
