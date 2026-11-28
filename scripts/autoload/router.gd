extends Node
## STUB — owned by UI/Meta agent. Scene navigation with fade transitions.
## Public API (keep stable):
var current_level_id: int = 1

func play_level(level_id: int) -> void:
	current_level_id = level_id
	get_tree().change_scene_to_file("res://scenes/gameplay/Gameplay.tscn")

func go_to_map() -> void:
	get_tree().change_scene_to_file("res://scenes/menu/MainMenu.tscn")

func go_to_workshop() -> void:
	get_tree().change_scene_to_file("res://scenes/menu/MainMenu.tscn")

func reload_level() -> void:
	play_level(current_level_id)
