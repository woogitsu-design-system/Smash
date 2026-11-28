class_name GameHUD
extends Control
## Gameplay HUD (CONTRACTS.md §3 + §5). Root is a full-rect Control with mouse_filter IGNORE so
## aiming gestures pass through; only buttons stop the mouse.
##
## STATUS: functional baseline — top pills (level, goal, pause), ammo pill, combo / message pops,
## simple pause / victory / defeat cards, booster cycle button. See docs/agents/ui.md for the
## polish TODO (star animation, coin count-up, 3-slot booster picker, sound toggles in pause).

signal pause_pressed
signal retry_pressed
signal next_pressed
signal map_pressed
signal resume_pressed
signal booster_selected(id: String)       ## "" = normal ball

const GOAL_ICONS := {"remove_count": "crate", "remove_tagged": "jar"}
const BOOSTER_ORDER: Array[String] = ["", "heavy", "burst", "bounce"]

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
var _goal_label: Label
var _pause_button: ChunkyButton
var _ammo_pill: PanelContainer
var _ammo_label: Label
var _aim_hint: PanelContainer
var _booster_button: ChunkyButton
var _popups: Control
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
	_goal_label = UIKit.label("0/0", 50)
	goal_row.add_child(_goal_icon)
	goal_row.add_child(_goal_label)
	goal_pill.add_child(goal_row)
	_pause_button = UIKit.icon_button("pause", "orange", 112, 34)
	_pause_button.name = "PauseButton"
	_pause_button.sfx = "pause"
	_pause_button.pressed.connect(_on_pause_button)
	_top.add_child(level_pill)
	_top.add_child(UIKit.spacer())
	_top.add_child(goal_pill)
	_top.add_child(UIKit.spacer())
	_top.add_child(_pause_button)

	column.add_child(UIKit.spacer())

	_bottom = UIKit.hbox(18)
	column.add_child(_bottom)
	_ammo_pill = UIKit.panel("cream", 44, 8, 26, 10)
	_ammo_pill.name = "AmmoPill"
	var ammo_row := UIKit.hbox(16)
	ammo_row.add_child(UIKit.icon_rect("ball", 72))
	_ammo_label = UIKit.ink_label("0", 62, UIKit.INK, 800)
	_ammo_label.custom_minimum_size = Vector2(70, 0)
	_ammo_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	ammo_row.add_child(_ammo_label)
	_ammo_pill.add_child(ammo_row)
	_aim_hint = UIKit.panel("navy", 36, 6, 28, 8)
	_aim_hint.add_child(UIKit.label("HUD_AIM_HINT", 34))
	_aim_hint.visible = false
	_aim_hint.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_booster_button = UIKit.icon_button("ball", "teal", 120, 36)
	_booster_button.name = "BoosterButton"
	_booster_button.sfx = "booster_select"
	_booster_button.visible = false
	_booster_button.pressed.connect(_on_booster_button)
	_bottom.add_child(_ammo_pill)
	_bottom.add_child(UIKit.spacer())
	_bottom.add_child(_aim_hint)
	_bottom.add_child(UIKit.spacer())
	_bottom.add_child(_booster_button)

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
	_goal_icon.texture = UIKit.icon(GOAL_ICONS.get(goal_type, "crate"))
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
	if value != _shots:
		_shots = value
		_ammo_label.text = str(value)
		UIKit.punch(_ammo_label, 1.35)
	_ammo_label.add_theme_color_override("font_color", UIKit.CORAL_DARK if value <= 1 else UIKit.INK)

func set_aiming(active: bool) -> void:
	_aim_hint.visible = active and _state == "play"

func show_combo(count: int, screen_pos: Vector2) -> void:
	if count < 2:
		return
	_spawn_pop(tr("HUD_COMBO") % count, 56, UIKit.GOLD, screen_pos, 0.8)

## key: "MEGA_SMASH" | "LAST_SHOT" | "COMBO" (translated through "MSG_<key>") or any translation key.
func show_message(key: String) -> void:
	var tkey := "MSG_" + key
	var text := tr(tkey)
	if text == tkey:
		text = tr(key)
	var view := get_viewport_rect().size
	_spawn_pop(text, 96, UIKit.GOLD if key != "LAST_SHOT" else UIKit.WHITE, Vector2(view.x * 0.5, view.y * 0.3), 1.1)

func set_boosters(counts: Dictionary, selected: String) -> void:
	_booster_counts = counts.duplicate()
	var owned := 0
	for id: Variant in counts:
		owned += maxi(0, int(counts[id]))
	_booster_selected = selected if int(counts.get(selected, 0)) > 0 else ""
	_booster_button.visible = owned > 0
	_booster_button.icon = UIKit.icon("ball" if _booster_selected.is_empty() else "booster_" + _booster_selected)
	_booster_button.set_kind("teal" if _booster_selected.is_empty() else "yellow")

func show_pause(visible_now: bool) -> void:
	if not visible_now:
		if _state == "pause":
			_state = "play"
			_close_card()
		return
	if _state != "play":
		return
	_state = "pause"
	var card := _open_card("PAUSE_TITLE")
	card.add_child(_card_button("BTN_RESUME", "green", "play", func() -> void: _emit_or(resume_pressed, func() -> void: show_pause(false))))
	card.add_child(_card_button("BTN_RESTART", "teal", "retry", func() -> void: _emit_or(retry_pressed, Router.reload_level)))
	card.add_child(_card_button("BTN_MAP", "navy", "map", func() -> void: _emit_or(map_pressed, Router.go_to_map)))

## result = Profile.commit_level_result(...) return value; shows exactly those numbers.
func show_victory(result: Dictionary) -> void:
	_state = "victory"
	set_aiming(false)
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
	if int(result.get("next_level", int(result.get("unlocked_level", 0)))) > int(result.get("level_id", _level_id)):
		card.add_child(_card_button("BTN_NEXT", "green", "arrow", func() -> void: _emit_or(next_pressed, func() -> void: Router.play_level(int(result.get("level_id", _level_id)) + 1)), 60, 140))
	card.add_child(_card_button("BTN_REPLAY", "teal", "retry", func() -> void: _emit_or(retry_pressed, Router.reload_level)))
	card.add_child(_card_button("BTN_MAP", "navy", "map", func() -> void: _emit_or(map_pressed, Router.go_to_map)))

func show_defeat(level_id: int, goal_current: int, goal_required: int) -> void:
	_state = "defeat"
	_level_id = level_id
	set_aiming(false)
	var card := _open_card("DEFEAT_TITLE")
	card.add_child(UIKit.ink_label(tr("DEFEAT_PROGRESS") % [goal_current, goal_required], 46))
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
	# Baseline: cycles through owned boosters ("" → heavy → burst → bounce → ""). TODO: 3-slot picker.
	var idx := BOOSTER_ORDER.find(_booster_selected)
	for step in range(1, BOOSTER_ORDER.size() + 1):
		var candidate: String = BOOSTER_ORDER[(idx + step) % BOOSTER_ORDER.size()]
		if candidate.is_empty() or int(_booster_counts.get(candidate, 0)) > 0:
			set_boosters(_booster_counts, candidate)
			booster_selected.emit(candidate)
			UIKit.punch(_booster_button, 1.2)
			return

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

func _spawn_pop(text: String, size: int, color: Color, at: Vector2, life: float) -> void:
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

func _reward_row(text: String, amount: int, size: int) -> HBoxContainer:
	var row := UIKit.hbox(14)
	var name_label := UIKit.ink_label(text, size)
	name_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(name_label)
	row.add_child(UIKit.ink_label("+" + UIKit.format_int(amount), size, UIKit.INK, 800))
	row.add_child(UIKit.icon_rect("coin", size * 1.2))
	return row
