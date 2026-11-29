class_name DailyPopup
extends UIModal
## Daily reward: a 7-day strip (4 + 3 tiles). Claimed days carry a green check, today's tile is a
## raised yellow key that pulses; day 7 is the big gift. Claiming pays through
## Profile.claim_daily_reward() first (one atomic save), then plays the coin burst.

var coin_pill: CoinPill

var _state: Dictionary = {}
var _tiles: Array[PanelContainer] = []
var _claim_button: ChunkyButton
var _info: Label
var _today_index: int = -1
var _pulse: Tween
var _claimed: bool = false

func _init() -> void:
	super._init()
	name = "DailyPopup"
	build("DAILY_TITLE", "coral", 940.0)

func _ready() -> void:
	_state = Profile.get_daily_reward_state()
	_populate()

func _populate() -> void:
	var cycle: Array = _state.get("cycle", [])
	var n := cycle.size()
	var claimable := bool(_state.get("claimable", false))
	var day := int(_state.get("day", 1))
	var streak := int(_state.get("streak", 0))
	var claimed_count := day - 1 if claimable else (((streak - 1) % maxi(1, n)) + 1 if streak > 0 else 0)
	_today_index = day - 1 if claimable else -1

	var sub := UIKit.ink_label("DAILY_STREAK_RESET" if bool(_state.get("streak_reset", false)) else "DAILY_SUBTITLE", 38,
		UIKit.INK.lightened(0.15), 600)
	sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	sub.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	sub.custom_minimum_size = Vector2(760, 0)
	body.add_child(sub)

	var rows: Array[HBoxContainer] = [UIKit.hbox(16), UIKit.hbox(16)]
	for r: HBoxContainer in rows:
		body.add_child(r)
	for i in n:
		var tile := _make_tile(i, int(cycle[i]), i < claimed_count, i == _today_index, i == n - 1)
		rows[0 if i < 4 else 1].add_child(tile)
		_tiles.append(tile)

	_info = UIKit.ink_label("", 36, UIKit.INK.lightened(0.2), 600)
	_info.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	body.add_child(_info)
	if claimable:
		_info.visible = false
		_claim_button = add_button("BTN_CLAIM", "green", claim, "coin", 60, Vector2(560, 140))
	else:
		_info.text = tr("DAILY_NEXT_IN") % _format_wait(int(_state.get("seconds_until_next", 0)))
		_claim_button = add_button("DAILY_CLAIMED", "teal", close, "check", 50, Vector2(560, 128))
	_claim_button.name = "ClaimButton"
	_start_pulse.call_deferred()

func _start_pulse() -> void:
	if _today_index >= 0 and _today_index < _tiles.size() and not _claimed:
		_pulse = UIFx.pulse(_tiles[_today_index], 1.06, 0.8)

static func _format_wait(seconds: int) -> String:
	var h := seconds / 3600
	var m := (seconds % 3600) / 60
	if h > 0:
		return "%d h %02d min" % [h, m]
	return "%d min" % maxi(1, m)

func _make_tile(index: int, amount: int, claimed: bool, today: bool, big: bool) -> PanelContainer:
	var kind := "yellow" if today else ("green" if claimed else "paper")
	var tile := UIKit.panel(kind, 32, 10 if today else 8, 10, 10)
	tile.name = "Day%d" % (index + 1)
	tile.custom_minimum_size = Vector2(404 if big else 194, 232)
	tile.set_meta("claimed", claimed)
	tile.set_meta("today", today)
	var col := UIKit.vbox(0)
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	tile.add_child(col)
	var on_dark := today or claimed
	var head: Label
	if on_dark:
		head = UIKit.label(tr("DAILY_DAY") % (index + 1), 34, UIKit.WHITE, 8, Color("8A4B06") if today else UIKit.GREEN_DARK.darkened(0.3))
	else:
		head = UIKit.ink_label(tr("DAILY_DAY") % (index + 1), 32, UIKit.INK.lightened(0.2), 700)
		head.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(head)
	var icon_holder := CenterContainer.new()
	icon_holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	icon_holder.custom_minimum_size = Vector2(0, 108)
	col.add_child(icon_holder)
	var icon := UIKit.icon_rect("check" if claimed else ("gift" if big else "coin"), 80 if claimed else (104 if big else 84))
	icon.name = "Icon"
	icon_holder.add_child(icon)
	var value: Label
	if on_dark:
		value = UIKit.label("+%d" % amount, 46, UIKit.WHITE, 10, Color("8A4B06") if today else UIKit.GREEN_DARK.darkened(0.3))
	else:
		value = UIKit.ink_label("+%d" % amount, 44, UIKit.INK, 800)
		value.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(value)
	return tile

func _on_coin_arrive() -> void:
	AudioService.play_ui("coin")
	if coin_pill != null:
		coin_pill.bump()

func is_claimable() -> bool:
	return bool(_state.get("claimable", false)) and not _claimed

## Pays the reward and plays the celebration.
func claim() -> void:
	if not is_claimable():
		return
	if coin_pill != null:
		coin_pill.hold()
	var res: Dictionary = Profile.claim_daily_reward()
	if not bool(res.get("ok", false)):
		if coin_pill != null:
			coin_pill.release(0.1)
		AudioService.play_ui("error")
		return
	_claimed = true
	can_close = false
	_claim_button.disabled = true
	AudioService.play_ui("daily_reward")
	Settings.vibrate(40)
	if _pulse != null:
		_pulse.kill()
	var tile := _tiles[_today_index]
	tile.scale = Vector2.ONE
	var from := tile.global_position + tile.size * 0.5 - fx_layer.global_position
	UIFx.sparkles(fx_layer, from, 200.0, 9)
	UIFx.float_text(fx_layer, "+%d" % int(res.get("coins", 0)), from - Vector2(0, 120), 84)
	var to := (coin_pill.coin_target() - fx_layer.global_position) if coin_pill != null else Vector2(size.x - 160.0, 90.0)
	var t := UIFx.coin_burst(fx_layer, from, to, 10, _on_coin_arrive)
	# the tile flips to "claimed"
	tile.add_theme_stylebox_override("panel", UIKit.style("green", 32, 8).with_margins(10, 10))
	tile.set_meta("claimed", true)
	var icon := tile.find_child("Icon", true, false) as TextureRect
	if icon != null:
		icon.texture = UIKit.icon("check")
		UIKit.pop(icon, 0.2, 0.4)
	UIKit.punch(tile, 1.12, 0.35)
	var tw := create_tween().set_ignore_time_scale(true)
	tw.tween_interval(maxf(0.2, t - 0.25))
	tw.tween_callback(func() -> void:
		if coin_pill != null:
			coin_pill.release(0.7)
		can_close = true
		_claim_button.disabled = false
		_claim_button.text = "BTN_OK"
		_claim_button.icon = UIKit.icon("check")
		_claim_button.set_kind("teal")
		for c: Dictionary in _claim_button.pressed.get_connections():
			_claim_button.pressed.disconnect(c.callable)
		_claim_button.pressed.connect(close)
		_info.text = tr("DAILY_NEXT_IN") % _format_wait(int(Profile.get_daily_reward_state().get("seconds_until_next", 0)))
		_info.visible = true)
