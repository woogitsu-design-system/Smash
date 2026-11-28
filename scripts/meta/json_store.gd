class_name JsonStore
extends RefCounted
## Small, dependency-free JSON file helper used by the save system and settings.
## Writes are atomic: data goes to "<path>.tmp", is verified by re-reading, the previous
## good file is copied to "<path>.bak", and only then the tmp file replaces the main file.

const TMP_SUFFIX := ".tmp"
const BAK_SUFFIX := ".bak"

## Returns { ok: bool, data: Dictionary, error: String }.
## error: "" | "missing" | "unreadable" | "empty" | "parse" | "not_object"
static func read(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {"ok": false, "data": {}, "error": "missing"}
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		return {"ok": false, "data": {}, "error": "unreadable"}
	var text := f.get_as_text()
	f.close()
	if text.strip_edges().is_empty():
		return {"ok": false, "data": {}, "error": "empty"}
	var json := JSON.new()
	if json.parse(text) != OK:
		return {"ok": false, "data": {}, "error": "parse"}
	if typeof(json.data) != TYPE_DICTIONARY:
		return {"ok": false, "data": {}, "error": "not_object"}
	return {"ok": true, "data": normalize_numbers(json.data), "error": ""}

## JSON has only floats; our files only store whole numbers, so turn 3.0 back into 3
## (keeps dictionaries comparable before/after a round trip).
static func normalize_numbers(value: Variant) -> Variant:
	match typeof(value):
		TYPE_FLOAT:
			var fl: float = value
			if is_finite(fl) and fl == floorf(fl) and absf(fl) < 9.0e15:
				return int(fl)
			return fl
		TYPE_DICTIONARY:
			var d: Dictionary = value
			var out := {}
			for k: Variant in d:
				out[k] = normalize_numbers(d[k])
			return out
		TYPE_ARRAY:
			var a: Array = value
			var out_a: Array = []
			for v: Variant in a:
				out_a.append(normalize_numbers(v))
			return out_a
	return value

## Atomic write. Returns true when the main file now holds `data`.
static func write_atomic(path: String, data: Dictionary, keep_backup: bool = true) -> bool:
	var dir := path.get_base_dir()
	if not DirAccess.dir_exists_absolute(dir):
		if DirAccess.make_dir_recursive_absolute(dir) != OK:
			return false
	var tmp := path + TMP_SUFFIX
	var text := JSON.stringify(data, "\t")
	var f := FileAccess.open(tmp, FileAccess.WRITE)
	if f == null:
		return false
	f.store_string(text)
	f.flush()
	var write_error := f.get_error()
	f.close()
	if write_error != OK:
		DirAccess.remove_absolute(tmp)
		return false
	# Verify what actually reached the disk before touching the real save.
	var check := read(tmp)
	if not check.ok:
		DirAccess.remove_absolute(tmp)
		return false
	# Keep the previous *valid* file as a backup (never overwrite a good backup with garbage).
	if keep_backup and FileAccess.file_exists(path) and bool(read(path).ok):
		DirAccess.copy_absolute(path, path + BAK_SUFFIX)
	var err := DirAccess.rename_absolute(tmp, path)
	if err != OK:
		# Some platforms refuse to rename over an existing file.
		DirAccess.remove_absolute(path)
		err = DirAccess.rename_absolute(tmp, path)
	return err == OK
