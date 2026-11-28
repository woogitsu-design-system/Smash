class_name ChestPopup
extends UIModal
## Star chest: one chest per 10 total stars. When a chest is waiting, tapping it shakes, flashes,
## pops open with a sunburst and sprays coins that fly to the coin counter. Otherwise it shows the
## progress towards the next chest. The reward is committed by Profile.claim_star_chest() BEFORE
## the animation, so closing the app mid-animation never loses it.

var coin_pill: CoinPill

var _stage: Control
var _burst: UIFx.Sunburst
var _chest: TextureRect
var _tap: Button
var _hint: Label
var _reward_row: HBoxContainer
var _reward_label: Label
var _bar: UIFx.DrawLayer
var _bar_text: Label
var _button: ChunkyButton
var _wobble: Tween
var _busy: bool = false
var _opened: bool = false

func _init() -> void:
	super._init()
	name = "ChestPopup"
	build("CHEST_TITLE", "orange", 860.0)

func _ready() -> void:
	_stage = Control.new()
	_stage.name = "Stage"
	_stage.custom_minimum_size = Vector2(760, 520)
	_stage.mouse_filter = Control.MOUSE_FILTER_IGNORE
	body.add_child(_stage)
	_burst = UIFx.Sunburst.new()
	_burst.position = Vector2(380, 270)
	_burst.radius = 400.0
	_burst.modulate.a = 0.0
	_stage.add_child(_burst)
	_chest = TextureRect.new()
	_chest.name = "Chest"
	_chest.texture = UIKit.big_icon("chest")
	_chest.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_chest.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_chest.size = Vector2(400, 400)
	_chest.position = Vector2(180, 70)
	_chest.pivot_offset = Vector2(200, 330)
	_chest.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_stage.add_child(_chest)
	_tap = Button.new()
	_tap.name = "Tap"
	_tap.flat = true
	_tap.focus_mode = Control.FOCUS_NONE
	for s: String in ["normal", "hover", "pressed", "focus", "disabled"]:
		_tap.add_theme_stylebox_override(s, StyleBoxEmpty.new())
	_tap.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_tap.pressed.connect(open_chest)
	_stage.add_child(_tap)

	_reward_row = UIKit.hbox(14)
	_reward_row.visible = false
	_reward_row.add_child(UIKit.icon_rect("coin", 96))
	_reward_label = UIKit.label("+0", 104, UIKit.GOLD, 20, Color("8A4B06"))
	_reward_row.add_child(_reward_label)
	body.add_child(_reward_row)

	_hint = UIKit.ink_label("", 44, UIKit.INK, 700)
	_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_hint.custom_minimum_size = Vector2(700, 0)
	body.add_child(_hint)

	_bar = UIFx.DrawLayer.new(_paint_bar)
	_bar.name = "Progress"
	_bar.custom_minimum_size = Vector2(620, 64)
	_bar.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	body.add_child(_bar)
	var bar_row := UIKit.hbox(8)
	bar_row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_bar.add_child(bar_row)
	bar_row.add_child(UIKit.icon_rect("star", 44))
	_bar_text = UIKit.label("", 36)
	bar_row.add_child(_bar_text)

	_button = add_button("BTN_OK", "teal", close, "", 54, Vector2(480, 128))
	_button.name = "ActionButton"
	_show_closed()

func _paint_bar(layer: Control) -> void:
	var sb := StyleBoxFlat.new()
	var rect := Rect2(Vector2.ZERO, layer.size)
	sb.set_corner_radius_all(int(rect.size.y * 0.5))
	sb.bg_color = Color("203A51")
	sb.draw(layer.get_canvas_item(), rect)
	var ratio := clampf(float(layer.get_meta("ratio", 0.0)), 0.0, 1.0)
	if ratio > 0.0:
		var inner := rect.grow(-6.0)
		inner.size.x = maxf(inner.size.y, inner.size.x * ratio)
		sb.bg_color = UIKit.ORANGE
		sb.draw(layer.get_canvas_item(), inner)
		sb.bg_color = Color(1, 1, 1, 0.3)
		sb.draw(layer.get_canvas_item(), Rect2(inner.position + Vector2(8, 4), Vector2(maxf(0.0, inner.size.x - 16), inner.size.y * 0.38)))

## Closed chest: either "tap to open" or the progress towards the next one.
func _show_closed() -> void:
	_opened = false
	_busy = false
	var st: Dictionary = Profile.get_chest_state()
	var claimable := int(st.get("claimable", 0))
	var per := int(st.get("stars_per_chest", 10))
	var into := int(st.get("stars_into_next", 0))
	_chest.texture = UIKit.big_icon("chest")
	_chest.rotation = 0.0
	_chest.scale = Vector2.ONE
	_burst.modulate.a = 0.0
	_reward_row.visible = false
	if _wobble != null:
		_wobble.kill()
		_wobble = null
	if claimable > 0:
		_chest.modulate = Color.WHITE
		_hint.text = tr("CHEST_TAP")
		_bar.visible = false
		_tap.disabled = false
		_button.visible = false
		_start_wobble.call_deferred()
	else:
		_chest.modulate = Color(0.82, 0.86, 0.92, 1.0)
		_hint.text = tr("CHEST_NEED") % (per - into)
		_bar.visible = true
		_bar.set_meta("ratio", float(into) / float(maxi(1, per)))
		_bar.queue_redraw()
		_bar_text.text = tr("CHEST_PROGRESS") % [into, per]
		_tap.disabled = true
		_button.visible = true
		_button.text = "BTN_OK"

func _start_wobble() -> void:
	if _opened or _busy or not is_instance_valid(_chest):
		return
	_wobble = _chest.create_tween().set_ignore_time_scale(true).set_loops()
	_wobble.tween_property(_chest, "rotation", 0.05, 0.12)
	_wobble.tween_property(_chest, "rotation", -0.05, 0.12)
	_wobble.tween_property(_chest, "rotation", 0.03, 0.1)
	_wobble.tween_property(_chest, "rotation", 0.0, 0.1)
	_wobble.tween_property(_chest, "scale", Vector2(1.05, 0.96), 0.12)
	_wobble.tween_property(_chest, "scale", Vector2.ONE, 0.2).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_wobble.tween_interval(0.7)

func _on_coin_arrive() -> void:
	AudioService.play_ui("coin")
	if coin_pill != null:
		coin_pill.bump()

func is_open() -> bool:
	return _opened

## Claims one chest and plays the opening sequence. No-op when none is waiting.
func open_chest() -> void:
	if _busy or _opened:
		return
	if Profile.get_claimable_chests() <= 0:
		UIKit.shake(_chest, 10.0)
		AudioService.play_ui("error")
		return
	_busy = true
	can_close = false
	_tap.disabled = true
	if coin_pill != null:
		coin_pill.hold()
	var res: Dictionary = Profile.claim_star_chest()
	if not bool(res.get("ok", false)):
		_busy = false
		can_close = true
		if coin_pill != null:
			coin_pill.release(0.1)
		return
	if _wobble != null:
		_wobble.kill()
		_wobble = null
	var reward := int(res.get("coins", 0))
	var remaining := int(res.get("remaining", 0))
	_hint.text = ""
	# anticipation: squash + rattle
	var tw := create_tween().set_ignore_time_scale(true)
	tw.tween_property(_chest, "scale", Vector2(1.12, 0.84), 0.16).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	for i in 6:
		tw.tween_property(_chest, "rotation", 0.09 if i % 2 == 0 else -0.09, 0.05)
	tw.tween_property(_chest, "rotation", 0.0, 0.04)
	tw.tween_callback(_burst_open.bind(reward, remaining))

func _burst_open(reward: int, remaining: int) -> void:
	_opened = true
	AudioService.play_ui("chest_open")
	Settings.vibrate(60)
	UIFx.flash(fx_layer, 0.7, 0.4)
	_chest.texture = UIKit.big_icon("chest_open")
	_chest.scale = Vector2(0.8, 1.3)
	var tw := create_tween().set_ignore_time_scale(true)
	tw.tween_property(_chest, "scale", Vector2.ONE, 0.5).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(_burst, "modulate:a", 1.0, 0.3)
	var from := _chest.global_position + Vector2(200, 150) - fx_layer.global_position
	UIFx.sparkles(fx_layer, from, 300.0, 12)
	var to := (coin_pill.coin_target() - fx_layer.global_position) if coin_pill != null else Vector2(size.x - 160.0, 90.0)
	var t := UIFx.coin_burst(fx_layer, from, to, 16, _on_coin_arrive, 84.0, 260.0)
	_reward_row.visible = true
	UIKit.pop.call_deferred(_reward_row, 0.2, 0.4)
	UIKit.count_to(_reward_label, 0, reward, 0.8, "+", 0.1)
	_hint.text = tr("CHEST_REWARD") % reward
	_bar.visible = false
	var done := create_tween().set_ignore_time_scale(true)
	done.tween_interval(maxf(0.6, t - 0.2))
	done.tween_callback(func() -> void:
		if coin_pill != null:
			coin_pill.release(0.7)
		_busy = false
		can_close = true
		_button.visible = true
		for c: Dictionary in _button.pressed.get_connections():
			_button.pressed.disconnect(c.callable)
		if remaining > 0:
			_button.text = "CHEST_NEXT"
			_button.set_kind("green")
			_button.pressed.connect(_show_closed)
		else:
			_button.text = "BTN_OK"
			_button.set_kind("green")
			_button.pressed.connect(close)
		UIKit.pop(_button, 0.6, 0.3))
