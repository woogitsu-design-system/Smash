class_name InventoryService
extends RefCounted
## Permanent upgrades (sequential tiers), consumable boosters and cannon skins.
## Every method mutates the passed save dictionary only when the purchase is valid and
## never lets the balance go negative. Callers persist the dictionary afterwards.

var economy: EconomyService

func _init(economy_service: EconomyService) -> void:
	economy = economy_service

static func _coins(data: Dictionary) -> int:
	return maxi(0, int(data.get("coins", 0)))

static func _inv(data: Dictionary) -> Dictionary:
	if typeof(data.get("inventory")) != TYPE_DICTIONARY:
		data["inventory"] = {"boosters": {}, "skins": ["default"]}
	var inv: Dictionary = data["inventory"]
	if typeof(inv.get("boosters")) != TYPE_DICTIONARY:
		inv["boosters"] = {}
	if typeof(inv.get("skins")) != TYPE_ARRAY:
		inv["skins"] = ["default"]
	return inv

# ---- upgrades ----------------------------------------------------------------------------------
func upgrade_level(data: Dictionary, kind: String) -> int:
	var up: Dictionary = data.get("upgrades", {})
	return clampi(int(up.get(kind, 0)), 0, economy.max_upgrade_level(kind))

## { ok, reason ("" | "insufficient" | "max" | "unknown"), level, cost, missing, balance }
func buy_upgrade(data: Dictionary, kind: String) -> Dictionary:
	if not economy.is_upgrade(kind):
		return {"ok": false, "reason": "unknown", "level": 0, "cost": 0, "missing": 0, "balance": _coins(data)}
	var level := upgrade_level(data, kind)
	if level >= economy.max_upgrade_level(kind):
		return {"ok": false, "reason": "max", "level": level, "cost": 0, "missing": 0, "balance": _coins(data)}
	var cost := economy.upgrade_cost(kind, level + 1)
	var coins := _coins(data)
	if cost < 0 or coins < cost:
		return {"ok": false, "reason": "insufficient", "level": level, "cost": cost,
			"missing": maxi(0, cost - coins), "balance": coins}
	data["coins"] = coins - cost
	if typeof(data.get("upgrades")) != TYPE_DICTIONARY:
		data["upgrades"] = {"power": 0, "ammo": 0}
	(data["upgrades"] as Dictionary)[kind] = level + 1
	return {"ok": true, "reason": "", "level": level + 1, "cost": cost, "missing": 0, "balance": coins - cost}

# ---- boosters ----------------------------------------------------------------------------------
func booster_count(data: Dictionary, id: String) -> int:
	var boosters: Dictionary = _inv(data)["boosters"]
	return maxi(0, int(boosters.get(id, 0)))

## { ok, reason ("" | "insufficient" | "max" | "unknown"), id, count, cost, missing, balance }
func buy_booster(data: Dictionary, id: String) -> Dictionary:
	var coins := _coins(data)
	if not economy.has_booster(id):
		return {"ok": false, "reason": "unknown", "id": id, "count": 0, "cost": 0, "missing": 0, "balance": coins}
	var count := booster_count(data, id)
	var cost := economy.booster_cost(id)
	if count >= economy.booster_max_owned(id):
		return {"ok": false, "reason": "max", "id": id, "count": count, "cost": cost, "missing": 0, "balance": coins}
	if coins < cost:
		return {"ok": false, "reason": "insufficient", "id": id, "count": count, "cost": cost,
			"missing": cost - coins, "balance": coins}
	data["coins"] = coins - cost
	(_inv(data)["boosters"] as Dictionary)[id] = count + 1
	return {"ok": true, "reason": "", "id": id, "count": count + 1, "cost": cost, "missing": 0, "balance": coins - cost}

## Removes one owned booster. Returns false (and changes nothing) when none is owned.
func consume_booster(data: Dictionary, id: String) -> bool:
	var count := booster_count(data, id)
	if count <= 0:
		return false
	var boosters: Dictionary = _inv(data)["boosters"]
	if count == 1:
		boosters.erase(id)
	else:
		boosters[id] = count - 1
	return true

# ---- skins -------------------------------------------------------------------------------------
## Purchased skins + "default" + star-reward skins whose star requirement is met.
func owned_skins(data: Dictionary, total_stars: int) -> Array[String]:
	var bought: Array = _inv(data)["skins"]
	var out: Array[String] = []
	for id: String in economy.skin_ids():
		var info := economy.skin_info(id)
		var star_skin: bool = int(info["stars_required"]) > 0
		if id == "default" or bought.has(id) or (star_skin and total_stars >= int(info["stars_required"])):
			out.append(id)
	return out

func is_skin_owned(data: Dictionary, id: String, total_stars: int) -> bool:
	return owned_skins(data, total_stars).has(id)

## { ok, reason ("" | "insufficient" | "owned" | "stars_required" | "unknown"), id, cost, missing,
##   stars_required, balance }
func buy_skin(data: Dictionary, id: String, total_stars: int) -> Dictionary:
	var coins := _coins(data)
	var res := {"ok": false, "reason": "unknown", "id": id, "cost": 0, "missing": 0, "stars_required": 0, "balance": coins}
	if not economy.has_skin(id):
		return res
	var info := economy.skin_info(id)
	res["cost"] = info["cost"]
	res["stars_required"] = info["stars_required"]
	if is_skin_owned(data, id, total_stars):
		res["reason"] = "owned"
		return res
	if int(info["stars_required"]) > 0:
		# Star-reward skins cannot be bought; they unlock by themselves.
		res["reason"] = "stars_required"
		res["missing"] = maxi(0, int(info["stars_required"]) - total_stars)
		return res
	var cost: int = info["cost"]
	if coins < cost:
		res["reason"] = "insufficient"
		res["missing"] = cost - coins
		return res
	data["coins"] = coins - cost
	(_inv(data)["skins"] as Array).append(id)
	res["ok"] = true
	res["reason"] = ""
	res["balance"] = coins - cost
	return res

func equipped_skin(data: Dictionary, total_stars: int) -> String:
	var id := str(data.get("equipped_skin", "default"))
	return id if is_skin_owned(data, id, total_stars) else "default"

func equip_skin(data: Dictionary, id: String, total_stars: int) -> bool:
	if not is_skin_owned(data, id, total_stars):
		return false
	data["equipped_skin"] = id
	return true
