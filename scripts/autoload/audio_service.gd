extends Node
## AudioService (cannon agent) - all sound goes through here. Public API is stable:
## UI ids: "click", "back", "buy", "error", "star", "coin", "pause", "whoosh", "chest_open", "daily_reward"
## Gameplay ids: "cannon_fire", "cannon_aim_tick", "victory", "defeat", "combo", "booster_select", "burst",
##               "boing", "slowmo", "mega_smash", "splash", "splash_big", "crack_wood"
##               (water: use play_splash(); first damage stage of a crumbling product: use play_crack())
## Materials for impacts/breaks: "cardboard","plastic","glass","metal","ice","wood","rubber","deck","platform","special"
## Music ids: "menu" | "boardwalk" | "harbor" | "alpine"
##
## Sounds are synthesized by tools/audio/synth.py into res://assets/audio/*.ogg. Missing files are silently
## ignored, so calls are always safe. Fixed pools of players - nothing is allocated while playing.

const DIR := "res://assets/audio/"
const SFX_VOICES := 8
const IMPACT_VOICES := 6            ## hard cap of simultaneous impact / break sounds
const IMPACT_COOLDOWN := 0.07       ## seconds between two impacts of the same material
const IMPACT_GLOBAL_COOLDOWN := 0.02
const MUSIC_DB := -9.0
const SPLASH_COOLDOWN := 0.09       ## seconds between two splashes (a toppled tower hits the water as one "sploosh")
const SPLASH_BIG_SIZE := 0.6        ## play_splash(size): at / above this the heavy "splash_big" is used
const MATERIAL_ALIAS := {"platform": "deck", "special": "plastic"}
const BREAK_ALIAS := {"rubber": "plastic", "special": "glass", "deck": "wood", "platform": "wood"}

var _streams: Dictionary = {}        ## file base name -> AudioStream (null = known missing)
var _sfx: Array[AudioStreamPlayer] = []
var _impact: Array[AudioStreamPlayer] = []
var _sfx_next := 0
var _music: AudioStreamPlayer
var _music_id := ""                  ## requested track (kept while music is disabled)
var _music_tween: Tween
var _last_impact: Dictionary = {}    ## material -> msec of the last accepted impact
var _last_any_impact := -100000
var _last_splash := -100000
var _variant := 0
var _sfx_on := true
var _music_on := true
var _app_paused := false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for i in SFX_VOICES:
		_sfx.append(_new_player("Sfx%d" % i))
	for i in IMPACT_VOICES:
		_impact.append(_new_player("Impact%d" % i))
	_music = _new_player("Music")
	_music.volume_db = MUSIC_DB
	var settings := get_node_or_null(^"/root/Settings")
	if settings != null:
		_sfx_on = bool(settings.get("sfx_enabled"))
		_music_on = bool(settings.get("music_enabled"))
		if settings.has_signal("changed"):
			settings.connect("changed", _on_setting_changed)


func _new_player(player_name: String) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	p.name = player_name
	add_child(p)
	return p


# ------------------------------------------------------------------ public API

func play_sfx(id: String, volume_db: float = 0.0, pitch: float = 1.0) -> void:
	if not _sfx_on or _app_paused:
		return
	var stream := _stream(id)
	if stream == null:
		return
	var p := _sfx[_sfx_next]
	_sfx_next = (_sfx_next + 1) % SFX_VOICES
	_start(p, stream, volume_db, pitch)


## Positional variant: the game is a fixed-camera portrait scene, so distance only attenuates slightly.
func play_sfx_3d(id: String, _position: Vector3, volume_db: float = 0.0) -> void:
	play_sfx(id, volume_db)


## impulse: contact impulse magnitude (N*s). Service picks variant, volume, pitch; voice-limited.
func play_impact(material: String, impulse: float, _position: Vector3) -> void:
	if not _sfx_on or _app_paused or impulse < 0.15:
		return
	var mat: String = MATERIAL_ALIAS.get(material, material)
	var now := Time.get_ticks_msec()
	if now - _last_any_impact < int(IMPACT_GLOBAL_COOLDOWN * 1000.0):
		return
	if now - int(_last_impact.get(mat, -100000)) < int(IMPACT_COOLDOWN * 1000.0):
		return
	_variant = (_variant + 1) % 2
	var stream := _stream("impact_%s_%s" % [mat, "a" if _variant == 0 else "b"])
	if stream == null:
		stream = _stream("impact_plastic_a")
	if stream == null:
		return
	var p := _free_impact_voice()
	if p == null:
		return
	_last_impact[mat] = now
	_last_any_impact = now
	var k := clampf(impulse / 6.0, 0.0, 1.0)               # 0 = light tap, 1 = hard hit
	_start(p, stream, lerpf(-16.0, 0.0, sqrt(k)), lerpf(1.12, 0.9, k) + randf_range(-0.05, 0.05))


func play_break(material: String, _position: Vector3) -> void:
	if not _sfx_on or _app_paused:
		return
	var stream := _stream("break_" + material)
	if stream == null:
		stream = _stream("break_" + str(BREAK_ALIAS.get(material, "plastic")))
	if stream == null:
		return
	var p := _free_impact_voice()
	if p == null:
		p = _impact[0]                                      # breaks matter more than taps: steal a voice
	_start(p, stream, -1.0, randf_range(0.94, 1.06))


## Something fell into the water. size 0..1 (0.15 = a crumb, 0.4 = a can, 1 = a heavy crate): picks the light
## "splash" or the heavy "splash_big" recording, volume and pitch follow the size. Rate-limited.
func play_splash(size: float, _position: Vector3) -> void:
	if not _sfx_on or _app_paused:
		return
	var now := Time.get_ticks_msec()
	if now - _last_splash < int(SPLASH_COOLDOWN * 1000.0):
		return
	var k := clampf(size, 0.0, 1.0)
	var stream: AudioStream = null
	if k >= SPLASH_BIG_SIZE:
		stream = _stream("splash_big")
	if stream == null:
		stream = _stream("splash")
	if stream == null:
		return
	var p := _free_impact_voice()
	if p == null:
		return
	_last_splash = now
	_start(p, stream, lerpf(-14.0, -1.0, sqrt(k)), lerpf(1.25, 0.94, k) + randf_range(-0.05, 0.05))


## First damage stage (crack, no break yet) of a product: "crack_<material>" when recorded (wood),
## otherwise a firm impact of that material.
func play_crack(material: String, impulse: float, position: Vector3) -> void:
	if not _sfx_on or _app_paused:
		return
	var stream := _stream("crack_" + material)
	if stream == null:
		play_impact(material, impulse * 1.5, position)
		return
	var p := _free_impact_voice()
	if p == null:
		p = _impact[0]
	_start(p, stream, -2.0, randf_range(0.95, 1.07))


func play_ui(id: String) -> void:
	play_sfx(id)


## "menu" | "boardwalk" | "harbor" | "alpine" | "candy_works" | "rooftop_fair" (the `music` id of data/worlds.json).
## The file is assets/audio/music_<id>.ogg (or .wav); an id without a file plays the boardwalk track.
## Re-requesting the playing track is a no-op.
func play_music(id: String) -> void:
	if id == _music_id and (_music.playing or not _music_on):
		return
	_music_id = id
	_kill_music_tween()
	if not _music_on or _app_paused:
		return
	var stream := _stream("music_" + id)
	if stream == null:
		stream = _stream("music_boardwalk")
	if stream == null:
		_music.stop()
		return
	if stream is AudioStreamOggVorbis:
		(stream as AudioStreamOggVorbis).loop = true
	elif stream is AudioStreamWAV:
		(stream as AudioStreamWAV).loop_mode = AudioStreamWAV.LOOP_FORWARD
	_music.stream = stream
	_music.volume_db = MUSIC_DB
	_music.stream_paused = false
	_music.play()


func stop_music(fade: float = 0.5) -> void:
	_music_id = ""
	_fade_out_music(fade)


func is_music_playing() -> bool:
	return _music.playing and not _music.stream_paused


func get_music_id() -> String:
	return _music_id


## Number of impact/break voices currently sounding (tests / debugging).
func get_active_impact_voices() -> int:
	var n := 0
	for p in _impact:
		if p.playing:
			n += 1
	return n


func has_sound(id: String) -> bool:
	return _stream(id) != null


# ------------------------------------------------------------------ internals

func _start(p: AudioStreamPlayer, stream: AudioStream, volume_db: float, pitch: float) -> void:
	p.stream = stream
	p.volume_db = volume_db
	p.pitch_scale = clampf(pitch, 0.5, 2.0)
	p.play()


func _free_impact_voice() -> AudioStreamPlayer:
	for p in _impact:
		if not p.playing:
			return p
	return null


func _stream(base: String) -> AudioStream:
	if _streams.has(base):
		return _streams[base]
	var stream: AudioStream = null
	for ext: String in [".ogg", ".wav"]:
		if ResourceLoader.exists(DIR + base + ext):
			stream = load(DIR + base + ext) as AudioStream
			break
	_streams[base] = stream
	return stream


func _kill_music_tween() -> void:
	if _music_tween != null and _music_tween.is_valid():
		_music_tween.kill()
	_music_tween = null


func _fade_out_music(fade: float) -> void:
	_kill_music_tween()
	if not _music.playing:
		return
	if fade <= 0.01:
		_music.stop()
		return
	_music_tween = create_tween()
	_music_tween.tween_property(_music, "volume_db", -50.0, fade)
	_music_tween.tween_callback(_music.stop)


func _on_setting_changed(key: String, value: Variant) -> void:
	if key == "sfx_enabled":
		_sfx_on = bool(value)
		if not _sfx_on:
			_stop_sfx()
	elif key == "music_enabled":
		_music_on = bool(value)
		if _music_on:
			var id := _music_id
			if id != "":
				_music_id = ""
				play_music(id)
		else:
			_fade_out_music(0.2)       # keeps _music_id so the track resumes when re-enabled


func _stop_sfx() -> void:
	for p in _sfx:
		p.stop()
	for p in _impact:
		p.stop()


func _set_app_paused(paused: bool) -> void:
	if paused == _app_paused:
		return
	_app_paused = paused
	if paused:
		_stop_sfx()
		_kill_music_tween()
		if _music.playing:
			_music.stream_paused = true
	elif _music_on and _music_id != "":
		if _music.stream != null and _music.stream_paused:
			_music.volume_db = MUSIC_DB
			_music.stream_paused = false
		else:
			var id := _music_id
			_music_id = ""
			play_music(id)


func _notification(what: int) -> void:
	match what:
		NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_APPLICATION_FOCUS_OUT:
			_set_app_paused(true)
		NOTIFICATION_APPLICATION_RESUMED, NOTIFICATION_APPLICATION_FOCUS_IN:
			_set_app_paused(false)
