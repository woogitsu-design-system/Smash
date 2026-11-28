extends Node
## STUB — owned by Cannon/VFX/Audio agent. All sound goes through here.
## Public API (keep stable):
## UI ids: "click", "back", "buy", "error", "star", "coin", "pause"
## Gameplay ids: "cannon_fire", "cannon_aim_tick", "victory", "defeat", "combo", "whoosh"
## Materials for impacts/breaks: "cardboard","plastic","glass","metal","ice","wood","rubber","deck","platform"
func play_sfx(_id: String, _volume_db: float = 0.0, _pitch: float = 1.0) -> void: pass
func play_sfx_3d(_id: String, _position: Vector3, _volume_db: float = 0.0) -> void: pass
## impulse: contact impulse magnitude (N·s). Service picks variant, volume, pitch; voice-limited.
func play_impact(_material: String, _impulse: float, _position: Vector3) -> void: pass
func play_break(_material: String, _position: Vector3) -> void: pass
func play_ui(id: String) -> void: play_sfx(id)
func play_music(_id: String) -> void: pass   ## "menu" | "boardwalk"
func stop_music(_fade: float = 0.5) -> void: pass
