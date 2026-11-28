extends RefCounted
## Minimal assertion helper shared by the unit test files. Every test file extends this and
## defines `test_*` methods; run_all.gd discovers and runs them.

const ProfileScript := preload("res://scripts/autoload/profile.gd")
const SettingsScript := preload("res://scripts/autoload/settings.gd")

var failures: Array[String] = []
var checks: int = 0
var _tmp_dirs: Array[String] = []
var _nodes: Array[Node] = []

func check(condition: bool, message: String) -> void:
	checks += 1
	if not condition:
		failures.append(message)

func eq(actual: Variant, expected: Variant, message: String) -> void:
	checks += 1
	if typeof(actual) != typeof(expected) or actual != expected:
		failures.append("%s — expected %s, got %s" % [message, str(expected), str(actual)])

## Fresh, unique directory under user:// for save files of one test.
func tmp_dir() -> String:
	var dir := "user://unit_tmp/%d_%d_%d" % [Time.get_ticks_usec(), randi() % 100000, _tmp_dirs.size()]
	DirAccess.make_dir_recursive_absolute(dir)
	_tmp_dirs.append(dir)
	return dir

## New Profile instance (not in the tree) bound to a temp save. `clock_ref` is a 1-element array
## holding the fake local unix time so tests can move the clock.
func new_profile(save_path: String = "", clock_ref: Array = [1_700_000_000.0]) -> Node:
	var p: Node = ProfileScript.new()
	p.clock = func() -> float: return float(clock_ref[0])
	p.setup(save_path if not save_path.is_empty() else tmp_dir() + "/save.json")
	_nodes.append(p)
	return p

func write_text(path: String, text: String) -> void:
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_string(text)
	f.close()

func read_text(path: String) -> String:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		return ""
	var t := f.get_as_text()
	f.close()
	return t

func cleanup() -> void:
	for n: Node in _nodes:
		if is_instance_valid(n):
			n.free()
	_nodes.clear()
	for dir: String in _tmp_dirs:
		var d := DirAccess.open(dir)
		if d != null:
			for file: String in d.get_files():
				d.remove(file)
		DirAccess.remove_absolute(dir)
	_tmp_dirs.clear()
