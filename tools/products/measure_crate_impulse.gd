extends SceneTree
## Dev tool (not a CI test): measures the contact impulses (N*s, summed per collider exactly like
## ProductBody._integrate_forces) that wooden crates receive in the real Gameplay scene, to choose `break_impulse`.
##   tools/sandbox.sh products run --fixed-fps 60 -s res://tools/products/measure_crate_impulse.gd [-- step]
## Phase 1: all levels, no shot -> max impulse while spawning/settling and while resting (READY, damage enabled).
## Phase 2: every `step`-th level, one shot (normal / heavy) straight at each of up to 3 crates ->
##          (env SS_MCR=24 overrides ProductBody.max_contacts_reported there)
##          ball impulse on the target, impulses from landing on the deck (with drop height), other knock-on hits.

const LevelSim := preload("res://tests/gameplay/support/level_sim.gd")
const CRATES := ["wood_crate_small", "wood_crate", "wood_crate_long"]
const BATCH := 12


class FakeProfile extends RefCounted:
	func get_booster_count(_id: String) -> int:
		return 99
	func consume_booster(_id: String) -> void:
		pass


class Probe extends RefCounted:
	var body: ProductBody
	var pid: String
	var peak_y: float
	var settle := 0.0
	var rest := 0.0
	var ball := 0.0
	var deck := 0.0
	var deck_drop := 0.0
	var other := 0.0
	var _ids := PackedInt64Array()
	var _imp := PackedVector3Array()

	func sample(ready: bool, shot: bool) -> void:
		if not is_instance_valid(body) or body.is_destroyed:
			return
		var y := body.global_position.y
		peak_y = maxf(peak_y, y) if shot else y
		var st := PhysicsServer3D.body_get_direct_state(body.get_rid())
		if st == null:
			return
		_ids.resize(0)
		_imp.resize(0)
		for i in st.get_contact_count():
			var imp := st.get_contact_impulse(i)
			var cid := st.get_contact_collider_id(i)
			var g := _ids.find(cid)
			if g == -1:
				_ids.append(cid)
				_imp.append(imp)
			else:
				_imp[g] += imp
		for g in _ids.size():
			var m := _imp[g].length()
			var col := instance_from_id(_ids[g])
			if not shot:
				if ready:
					rest = maxf(rest, m)
				else:
					settle = maxf(settle, m)
			elif col is Projectile:
				ball = maxf(ball, m)
			elif col is StaticBody3D and y < 0.55:
				if m > deck:
					deck = m
					deck_drop = peak_y - y
			else:
				other = maxf(other, m)


var _stats := {}   # key -> Array[float]


func _add(key: String, v: float) -> void:
	if not _stats.has(key):
		_stats[key] = []
	(_stats[key] as Array).append(v)


func _line(key: String) -> String:
	var a: Array = _stats.get(key, [])
	if a.is_empty():
		return "%-40s n=0" % key
	a.sort()
	var n := a.size()
	return "%-40s n=%3d  min %.2f  p10 %.2f  median %.2f  p90 %.2f  max %.2f" % [key, n, a[0], a[int(n * 0.1)], a[n / 2], a[int(n * 0.9)], a[n - 1]]


func _probes(g: Node) -> Array:
	var out: Array = []
	for b: ProductBody in g.bodies:
		if CRATES.has(b.product_id):
			var p := Probe.new()
			p.body = b
			p.pid = b.product_id
			p.peak_y = b.global_position.y
			out.append(p)
	return out


func _initialize() -> void:
	await process_frame   # nodes added in _initialize only become ready once the tree runs
	var args := OS.get_cmdline_user_args()
	var step := int(args[0]) if args.size() > 0 else 4
	var mcr := int(OS.get_environment("SS_MCR")) if OS.get_environment("SS_MCR") != "" else 0   # override max_contacts_reported in phase 2
	var ls := LevelSim.new(self)
	var ids: Array[int] = []
	for id in range(1, 61):
		if LevelLoader.level_exists(id):
			ids.append(id)

	if OS.get_environment("SS_OUTCOME") != "":
		await _outcomes(ls, ids, step, mcr)
		quit(0)
		return

	# ---------------- phase 1: settle + rest ----------------
	var worst := {}
	var i := 0
	while i < ids.size():
		var sims: Array = []
		for j in range(i, mini(i + BATCH, ids.size())):
			var s := ls.create(ids[j])
			s.tag = {"id": ids[j], "probes": _probes(s.game)}
			sims.append(s)
		for t in 240:
			await physics_frame
			for s: LevelSim.Sim in sims:
				var ready: bool = s.game.is_ready_to_shoot()
				for p: Probe in s.tag["probes"]:
					p.sample(ready, false)
		for s: LevelSim.Sim in sims:
			for p: Probe in s.tag["probes"]:
				_add("settle (before READY) " + p.pid, p.settle)
				_add("rest (READY, 4 s) " + p.pid, p.rest)
				if p.rest > float(worst.get(p.pid, [0.0])[0]):
					worst[p.pid] = [p.rest, s.tag["id"], p.body.item_id]
			s.free_sim()
		i += BATCH
		await process_frame
	print("== phase 1: no shot, %d levels ==" % ids.size())
	for pid: String in CRATES:
		print(_line("settle (before READY) " + pid))
		print(_line("rest (READY, 4 s) " + pid), "   worst: ", worst.get(pid, []))

	# ---------------- phase 2: direct hits ----------------
	var jobs: Array = []
	for k in range(0, ids.size(), step):
		var probe_sim := ls.create(ids[k])
		var crates: Array = []
		for b: ProductBody in probe_sim.game.bodies:
			if CRATES.has(b.product_id):
				crates.append([b.item_id, b.global_position, b.product_id])
		probe_sim.free_sim()
		crates.sort_custom(func(a: Array, b: Array) -> bool: return a[1].z + a[1].y * 0.3 > b[1].z + b[1].y * 0.3)
		for c: Array in crates.slice(0, 3):
			for variant: String in ["normal", "heavy"]:
				jobs.append({"level": ids[k], "item": c[0], "pos": c[1], "pid": c[2], "variant": variant})
	i = 0
	while i < jobs.size():
		var sims: Array = []
		for j in range(i, mini(i + BATCH, jobs.size())):
			var job: Dictionary = jobs[j]
			var s := ls.create(job["level"], {}, {"profile": FakeProfile.new()})
			if mcr > 0:
				for b: ProductBody in s.game.bodies:
					b.max_contacts_reported = mcr
			s.tag = {"job": job, "probes": _probes(s.game), "fired": false, "ticks": 0, "done": false}
			sims.append(s)
		var pending := sims.size()
		while pending > 0:
			await physics_frame
			pending = 0
			for s: LevelSim.Sim in sims:
				var tag: Dictionary = s.tag
				if tag["done"]:
					continue
				var g := s.game
				if not tag["fired"]:
					tag["wait"] = int(tag.get("wait", 0)) + 1
					if tag["wait"] > 600:
						tag["done"] = true
						continue
					if g.is_ready_to_shoot():
						var job: Dictionary = tag["job"]
						var ok: bool = g.fire_at(job["pos"], "heavy" if job["variant"] == "heavy" else "")
						tag["fired"] = true
						if not ok:
							tag["done"] = true
							continue
				else:
					tag["ticks"] += 1
					for p: Probe in tag["probes"]:
						p.sample(true, true)
					if tag["ticks"] > 420 or (tag["ticks"] > 30 and (g.is_ready_to_shoot() or g.is_finished())):
						tag["done"] = true
						continue
				pending += 1
		for s: LevelSim.Sim in sims:
			var job: Dictionary = s.tag["job"]
			for p: Probe in s.tag["probes"]:
				var v: String = job["variant"]
				# < 2 N*s is the ball rolling against / resting on a crate after the real impact elsewhere
				if p.ball >= 2.0:
					_add("in-game %s ball hit on %s" % [v, p.pid], p.ball)
				if p.deck > 0.0:
					var bucket := "drop<0.9m" if p.deck_drop < 0.9 else ("drop 0.9-1.6m" if p.deck_drop < 1.6 else "drop>1.6m")
					_add("deck landing %s %s" % [bucket, p.pid], p.deck)
				if p.other > 0.0:
					_add("knock-on (products/table) after %s shot %s" % [v, p.pid], p.other)
			s.free_sim()
		i += BATCH
		await process_frame
	print("== phase 2: %d shots ==" % jobs.size())
	var keys := _stats.keys()
	keys.sort()
	for key: String in keys:
		if not key.begins_with("settle") and not key.begins_with("rest"):
			print(_line(key))
	await _bench()
	quit(0)


## SS_OUTCOME=1: what actually happens to the targeted crate with the thresholds in data/products.json:
## one normal shot, two normal shots (second aimed at where the crate is then), one heavy shot.
func _outcomes(ls: LevelSim, ids: Array[int], step: int, mcr: int) -> void:
	await process_frame   # nodes added in _initialize only become ready once the tree runs
	var jobs: Array = []
	for k in range(0, ids.size(), step):
		var probe_sim := ls.create(ids[k])
		var crates: Array = []
		for b: ProductBody in probe_sim.game.bodies:
			if CRATES.has(b.product_id):
				crates.append([b.item_id, b.global_position, b.product_id])
		probe_sim.free_sim()
		crates.sort_custom(func(a: Array, b: Array) -> bool: return a[1].z + a[1].y * 0.3 > b[1].z + b[1].y * 0.3)
		for c: Array in crates.slice(0, 3):
			for sc: Array in [["1 normal", 1, ""], ["2 normal", 2, ""], ["1 heavy", 1, "heavy"]]:
				jobs.append({"level": ids[k], "item": c[0], "pos": c[1], "pid": c[2], "name": sc[0], "shots": sc[1], "booster": sc[2]})
	var tally := {}
	var i := 0
	while i < jobs.size():
		var sims: Array = []
		for j in range(i, mini(i + BATCH, jobs.size())):
			var job: Dictionary = jobs[j]
			var s := ls.create(job["level"], {}, {"profile": FakeProfile.new(), "bonus_shots": 3})
			if mcr > 0:
				for b: ProductBody in s.game.bodies:
					b.max_contacts_reported = mcr
			s.tag = {"job": job, "fired": 0, "ticks": 0, "done": false, "body": s.game.bodies_by_id.get(job["item"]), "after1": ""}
			sims.append(s)
		var pending := sims.size()
		while pending > 0:
			await physics_frame
			pending = 0
			for s: LevelSim.Sim in sims:
				var tag: Dictionary = s.tag
				if tag["done"]:
					continue
				tag["ticks"] += 1
				var g := s.game
				var job: Dictionary = tag["job"]
				if tag["ticks"] > 1500 or g.is_finished():
					tag["done"] = true
					continue
				if g.is_ready_to_shoot():
					var body: Variant = tag["body"]
					var alive: bool = is_instance_valid(body) and not (body as ProductBody).is_destroyed
					if tag["fired"] >= job["shots"] or not alive:
						tag["done"] = true
						continue
					var target: Vector3 = (body as ProductBody).global_position
					if not g.fire_at(target, job["booster"]):
						tag["done"] = true
						continue
					tag["fired"] += 1
				pending += 1
		for s: LevelSim.Sim in sims:
			var job: Dictionary = s.tag["job"]
			var body: Variant = s.tag["body"]
			var state := "destroyed"
			if is_instance_valid(body) and not (body as ProductBody).is_destroyed:
				state = "cracked" if (body as ProductBody).is_damaged else "intact"
			var key := "%-17s %-9s" % [job["pid"], job["name"]]
			if not tally.has(key):
				tally[key] = {"intact": 0, "cracked": 0, "destroyed": 0}
			tally[key][state] += 1
			s.free_sim()
		i += BATCH
		await process_frame
	print("== outcomes for the targeted crate (max_contacts_reported = %s, %d sims) ==" % ["default" if mcr <= 0 else str(mcr), jobs.size()])
	var keys := tally.keys()
	keys.sort()
	for key: String in keys:
		print(key, "  ", tally[key])


## Phase 3: controlled bench in a private physics world (same bodies, no level around them).
func _bench() -> void:
	var vp := SubViewport.new()
	vp.own_world_3d = true
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	root.add_child(vp)
	var catalog := ProductCatalog.load_default()
	var cfg := ProjectileFactory.load_config()
	var x := -60.0
	var runs: Array = []
	for pid: String in CRATES:
		var prof := catalog.get_profile(pid)
		var dims: Vector3 = prof["dimensions"]
		# ball hits: crate on a 0.8 m table, free or with a 4 kg load on top
		for variant: String in ["normal", "heavy"]:
			for mode: int in [0, 1, 2]:   # 0 free, 1 = 4 kg on top, 2 = 4 kg on top + 24 reported contacts
				var loaded := mode > 0
				_static_box(vp, Vector3(x, 0.4, 0.0), Vector3(2.0, 0.8, 2.0))
				var b := _crate_body(vp, prof, Vector3(x, 0.8 + dims.y * 0.5, 0.0), Basis.IDENTITY)
				if loaded:
					var load_prof := prof.duplicate()
					load_prof["mass"] = 4.0
					_crate_body(vp, load_prof, Vector3(x, 0.8 + dims.y * 1.5, 0.0), Basis.IDENTITY)
				if mode == 2:
					b.max_contacts_reported = 24
				var ball := Projectile.new()
				ball.setup(cfg, variant, float(cfg.get("radius", 0.12)), null)
				vp.add_child(ball)
				ball.global_position = Vector3(x, 0.8 + dims.y * 0.5 + 0.02, 1.2)
				ball.freeze = true
				runs.append({"key": "bench %s ball 15 m/s on %s%s" % [variant, pid, ["", " (+4 kg on top)", " (+4 kg on top, 24 contacts reported)"][mode]], "probe": _probe(b), "ball": ball})
				x += 4.0
		# drops onto the deck: flat and tumbling, from the table (0.8 m) and from 2.0 m
		for drop: float in [0.8, 2.0]:
			for k in 5:
				_static_box(vp, Vector3(x, -0.5, 0.0), Vector3(3.0, 1.0, 3.0))
				var basis := Basis.IDENTITY if k == 0 else Basis.from_euler(Vector3(0.5 * k, 0.9 * k, 0.3 * k))
				var b := _crate_body(vp, prof, Vector3(x, drop + dims.length() * 0.5, 0.0), basis)
				runs.append({"key": "bench drop %.1f m %s" % [drop, pid], "probe": _probe(b)})
				x += 4.0
	for t in 150:
		await physics_frame
		for r: Dictionary in runs:
			if not r.has("ball"):
				(r["probe"] as Probe).sample(true, true)
	for r: Dictionary in runs:
		if r.has("ball"):
			var ball: Projectile = r["ball"]
			ball.freeze = false
			ball.linear_velocity = Vector3(0.0, 0.6, -15.0)
	for t in 120:
		await physics_frame
		for r: Dictionary in runs:
			(r["probe"] as Probe).sample(true, true)
	_stats.clear()
	for r: Dictionary in runs:
		var p: Probe = r["probe"]
		_add(r["key"], p.ball if r.has("ball") else maxf(p.deck, p.other))
	print("== phase 3: bench ==")
	var keys := _stats.keys()
	keys.sort()
	for key: String in keys:
		print(_line(key))
	vp.queue_free()


func _probe(b: ProductBody) -> Probe:
	var p := Probe.new()
	p.body = b
	p.pid = b.product_id
	p.peak_y = b.global_position.y
	return p


func _static_box(parent: Node, pos: Vector3, size: Vector3) -> void:
	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = size
	cs.shape = bs
	sb.add_child(cs)
	sb.collision_layer = ProductBody.LAYER_WORLD
	parent.add_child(sb)
	sb.global_position = pos


func _crate_body(parent: Node, prof: Dictionary, pos: Vector3, basis: Basis) -> ProductBody:
	var b := ProductBody.new()
	b.setup("bench", prof, false)
	parent.add_child(b)
	b.global_transform = Transform3D(basis, pos)
	return b
