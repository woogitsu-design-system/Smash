extends SceneTree
## Headless unit tests for economy, save, progression, inventory, bonuses and settings.
##   tools/sandbox.sh ui run -s res://tests/unit/run_all.gd
## Prints one PASS/FAIL line per test, a summary, and exits 0 (all green) or 1.

const SUITES: Array[String] = [
	"res://tests/unit/test_economy.gd",
	"res://tests/unit/test_save.gd",
	"res://tests/unit/test_progression.gd",
	"res://tests/unit/test_inventory.gd",
	"res://tests/unit/test_bonus.gd",
	"res://tests/unit/test_settings.gd",
	"res://tests/unit/test_data.gd",
]

func _initialize() -> void:
	var total := 0
	var failed := 0
	var checks := 0
	var started := Time.get_ticks_msec()
	for path: String in SUITES:
		var script: GDScript = load(path)
		if script == null:
			print("FAIL %s (cannot load suite)" % path)
			failed += 1
			total += 1
			continue
		var suite_name := path.get_file().get_basename()
		var names: Array[String] = []
		for m: Dictionary in script.get_script_method_list():
			var method_name := str(m.name)
			if method_name.begins_with("test_") and not names.has(method_name):
				names.append(method_name)
		names.sort()
		for method_name: String in names:
			var suite: RefCounted = script.new()
			suite.call(method_name)
			total += 1
			checks += int(suite.checks)
			var problems: Array[String] = suite.failures
			if problems.is_empty() and int(suite.checks) == 0:
				problems = ["test made no assertions"]
			if problems.is_empty():
				print("PASS %s.%s" % [suite_name, method_name])
			else:
				failed += 1
				print("FAIL %s.%s" % [suite_name, method_name])
				for p: String in problems:
					print("       - %s" % p)
			suite.call("cleanup")
	DirAccess.remove_absolute("user://unit_tmp")
	print("")
	print("unit tests: %d run, %d passed, %d not passed, %d assertions, %d ms" % [total, total - failed, failed, checks,
		Time.get_ticks_msec() - started])
	print("RESULT: %s" % ("ALL GREEN" if failed == 0 else "RED"))
	quit(1 if failed > 0 else 0)
