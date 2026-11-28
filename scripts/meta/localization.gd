class_name Localization
extends RefCounted
## Registers the PL/EN translations at runtime (project.godot is not ours to edit).
## Prefers the imported "strings.<locale>.translation" resources; falls back to parsing
## i18n/strings.csv directly (first column = key, header row = locales).

const CSV_PATH := "res://i18n/strings.csv"
const LOCALES: Array[String] = ["en", "pl"]

static var _registered: bool = false

static func register() -> void:
	if _registered:
		return
	_registered = true
	var loaded := 0
	for locale: String in LOCALES:
		var path := "res://i18n/strings.%s.translation" % locale
		if ResourceLoader.exists(path):
			var res: Resource = load(path)
			if res is Translation:
				TranslationServer.add_translation(res)
				loaded += 1
	if loaded == LOCALES.size():
		return
	for t: Translation in parse_csv(CSV_PATH):
		TranslationServer.add_translation(t)

## Builds Translation objects from a CSV file. Returns [] when the file is unreadable.
static func parse_csv(path: String) -> Array[Translation]:
	var out: Array[Translation] = []
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		push_warning("Localization: cannot open %s" % path)
		return out
	var header := f.get_csv_line()
	for i in range(1, header.size()):
		var t := Translation.new()
		t.locale = header[i].strip_edges()
		out.append(t)
	while not f.eof_reached():
		var row := f.get_csv_line()
		if row.size() < 2 or row[0].strip_edges().is_empty():
			continue
		for i in range(1, mini(row.size(), header.size())):
			out[i - 1].add_message(row[0].strip_edges(), row[i].replace("\\n", "\n"))
	f.close()
	return out
