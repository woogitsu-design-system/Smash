extends RefCounted
## Reference pure functions, not yet connected to storage or prototype UI.
## The caller must atomically persist the returned copy before publishing UI events.

static func reward_preview(level_id: int, previous_stars: int, awarded_stars: int, first_clear: bool, rules: Dictionary) -> int:
    assert(level_id >= 1)
    assert(previous_stars >= 0 and previous_stars <= 3)
    assert(awarded_stars >= 1 and awarded_stars <= 3)
    var r: Dictionary = rules["level_reward"]
    var earned := maxi(0,awarded_stars-previous_stars)*int(r["per_new_star"])
    if first_clear:
        var base := mini(int(r["maximum_base"]),int(r["base"])+floori(float(level_id-1)/10.0)*int(r["increment_per_10_levels"]))
        earned += base
        if level_id % int(r["milestone_interval"]) == 0:
            earned += int(r["milestone_reward"])
    return earned

static func commit_level(old_save: Dictionary, level_id: int, stars: int, rules: Dictionary) -> Dictionary:
    if level_id < 1 or level_id > int(old_save["highest_unlocked_level"]) or stars < 1 or stars > 3:
        return {"ok":false,"reason":"invalid_level_or_stars"}
    var s: Dictionary = old_save.duplicate(true)
    var key := str(level_id)
    var old: Dictionary = s["levels"].get(key,{"completed":false,"best_stars":0})
    var prev := int(old["best_stars"])
    var reward := reward_preview(level_id,prev,stars,not bool(old["completed"]),rules)
    s["levels"][key] = {"completed":true,"best_stars":maxi(prev,stars)}
    s["coins"] = int(s["coins"])+reward
    s["highest_unlocked_level"] = maxi(int(s["highest_unlocked_level"]),level_id+1)
    return {"ok":true,"reward":reward,"save":s}

static func buy_upgrade(old_save: Dictionary, upgrade: String, rules: Dictionary) -> Dictionary:
    if not rules["upgrades"].has(upgrade) or not old_save["upgrades"].has(upgrade):
        return {"ok":false,"reason":"unknown_upgrade"}
    var current := int(old_save["upgrades"][upgrade])
    var tiers: Array = rules["upgrades"][upgrade]
    if current < 0 or current >= tiers.size():
        return {"ok":false,"reason":"max_or_invalid"}
    var tier: Dictionary = tiers[current]
    var price := int(tier["cost"])
    if price < 0 or int(old_save["coins"]) < price:
        return {"ok":false,"reason":"insufficient_balance"}
    var s: Dictionary = old_save.duplicate(true)
    s["coins"] = int(s["coins"])-price
    s["upgrades"][upgrade] = current+1
    return {"ok":true,"cost":price,"save":s}
