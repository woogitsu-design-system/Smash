extends SceneTree
## Rasterises the app-icon SVG sources (tools/ui/app_icon/*.svg, written by make_app_icon.py)
## into PNGs under assets/ui/app_icon/. Run in the sandbox, then copy the PNGs back to the repo:
##   python3 tools/ui/make_app_icon.py
##   tools/sandbox.sh ui run -s res://tools/ui/build_app_icon.gd
##   cp /tmp/ssbox/ui/assets/ui/app_icon/*.png assets/ui/app_icon/

const JOBS: Array[Array] = [
	["res://tools/ui/app_icon/icon.svg", "res://assets/ui/app_icon/icon_1024.png", 1024],
	["res://tools/ui/app_icon/icon.svg", "res://assets/ui/app_icon/icon_512.png", 512],
	["res://tools/ui/app_icon/icon.svg", "res://assets/ui/app_icon/icon_192.png", 192],
	["res://tools/ui/app_icon/adaptive_foreground.svg", "res://assets/ui/app_icon/adaptive_foreground_432.png", 432],
	["res://tools/ui/app_icon/adaptive_background.svg", "res://assets/ui/app_icon/adaptive_background_432.png", 432],
]

func _initialize() -> void:
	var failed := 0
	DirAccess.make_dir_recursive_absolute("res://assets/ui/app_icon")
	for job: Array in JOBS:
		var text := FileAccess.get_file_as_string(job[0])
		if text.is_empty():
			print("FAIL cannot read %s" % job[0])
			failed += 1
			continue
		var probe := Image.new()
		if probe.load_svg_from_string(text, 1.0) != OK or probe.get_width() <= 0:
			print("FAIL cannot rasterise %s" % job[0])
			failed += 1
			continue
		var img := Image.new()
		img.load_svg_from_string(text, float(job[2]) / float(probe.get_width()))
		if img.get_width() != int(job[2]):
			img.resize(int(job[2]), int(job[2]), Image.INTERPOLATE_LANCZOS)
		var err := img.save_png(job[1])
		print(("PASS " if err == OK else "FAIL ") + "%s (%dx%d)" % [job[1], img.get_width(), img.get_height()])
		if err != OK:
			failed += 1
	quit(1 if failed > 0 else 0)
