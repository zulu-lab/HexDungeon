"""Equipment the new races and classes need, verified 19-12-2026 on legacy.aonprd.com/coreRulebook/equipment.html
(weapons table, Special Substances and Items) and coreRulebook/classes/fighter.html (weapon groups):
- the 12 weapons named by racial weapon familiarity that equipment.json lacked (tengu swordtrained; dwarf, elf, orc
  and half-orc familiarity);
- acid and alchemist's fire, the splash weapons of the alchemist's Throw Anything and of Craft (alchemy).
Composite bows cost their +0 Strength rating price; each point of rating adds strengthRatingCostCp. The bastard sword
is exotic one-handed, martial two-handed. Splash weapons: ranged touch attack, range increment 2 hexes, a direct hit
deals the damage, creatures within 1 hex of the impact take the splash damage. The batch also classifies the new items
for Craft in crafting.json. Distances in hexes (110 ft. = 22)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from class_kit import dump, load, upsert  # noqa: E402


def weapon(id_, name, type_, handling, cost_gp, damage, crit_from, crit_x, weight, dtype, groups, **extra):
    return dict({"id": id_, "name": {"en": name, "it": None}, "category": "weapon", "source": "pf1-core",
                 "type": type_, "handling": handling, "costCp": cost_gp * 100, "damage": damage,
                 "critical": {"from": crit_from, "x": crit_x}, "weightLb": weight, "damageType": dtype,
                 "groups": groups}, **extra)


WEAPONS = [
    weapon("battleaxe", "Battleaxe", "martial", "one-handed", 10, "1d8", 20, 3, 6, ["slashing"], ["axes"]),
    weapon("bastard-sword", "Bastard sword", "exotic", "one-handed", 35, "1d10", 19, 2, 6, ["slashing"],
           ["heavy-blades"], martialTwoHanded=True),
    weapon("composite-longbow", "Composite longbow", "martial", "ranged", 100, "1d8", 20, 3, 3, ["piercing"], ["bows"],
           rangeIncrement=22, strengthRating=0, strengthRatingCostCp=10000),
    weapon("composite-shortbow", "Composite shortbow", "martial", "ranged", 75, "1d6", 20, 3, 2, ["piercing"],
           ["bows"], rangeIncrement=14, strengthRating=0, strengthRatingCostCp=7500),
    weapon("elven-curve-blade", "Elven curve blade", "exotic", "two-handed", 80, "1d10", 18, 2, 7, ["slashing"],
           ["heavy-blades"]),
    weapon("falchion", "Falchion", "martial", "two-handed", 75, "2d4", 18, 2, 8, ["slashing"], ["heavy-blades"]),
    weapon("greatsword", "Greatsword", "martial", "two-handed", 50, "2d6", 19, 2, 8, ["slashing"], ["heavy-blades"]),
    weapon("heavy-pick", "Heavy pick", "martial", "one-handed", 8, "1d6", 20, 4, 6, ["piercing"], ["axes"]),
    weapon("kukri", "Kukri", "martial", "light", 8, "1d4", 18, 2, 2, ["slashing"], ["light-blades"]),
    weapon("punching-dagger", "Punching dagger", "simple", "light", 2, "1d4", 20, 3, 1, ["piercing"], ["close"]),
    weapon("two-bladed-sword", "Two-bladed sword", "exotic", "two-handed", 100, "1d8/1d8", 19, 2, 10, ["slashing"],
           ["heavy-blades", "double"], special=["double"]),
    weapon("warhammer", "Warhammer", "martial", "one-handed", 12, "1d8", 20, 3, 5, ["bludgeoning"], ["hammers"]),
]


def splash(id_, name, cost_gp, energy, text, extra_effects=()):
    return {"id": id_, "name": {"en": name, "it": None}, "category": "item", "source": "pf1-core",
            "costCp": cost_gp * 100, "weightLb": 1, "text": text,
            "splashWeapon": {"attack": "ranged-touch", "rangeIncrement": 2, "splashRadius": 1},
            "effects": [{"type": "damage", "dice": "1d6", "damageType": energy, "appliesTo": "direct-hit"},
                        {"type": "damage", "bonus": 1, "damageType": energy, "appliesTo": "splash"},
                        *extra_effects]}


ITEMS = [
    splash("acid", "Acid (flask)", 10, "acid", "Thrown splash weapon: 1d6 acid on a direct hit, 1 acid to creatures "
                                               "within 1 hex."),
    splash("alchemists-fire", "Alchemist's fire (flask)", 20, "fire",
           "Thrown splash weapon: 1d6 fire on a direct hit, 1 fire within 1 hex; the target burns for 1d6 more the "
           "next round unless it spends a full-round action and makes a DC 15 Reflex save (+2 rolling on the ground).",
           [{"type": "rule", "id": "burning", "dice": "1d6", "rounds": 1, "dc": 15}]),
]
CRAFT_ROWS = {"simple": "simple-weapon", "martial": "martial-weapon", "exotic": "exotic-weapon"}

if __name__ == "__main__":
    upsert("equipment.json", None, WEAPONS + ITEMS)
    crafting = load("crafting.json")
    rows = crafting["mundane"]["items"]
    for w in WEAPONS:
        rows[w["id"]] = "composite-bow" if "strengthRating" in w else CRAFT_ROWS[w["type"]]
    rows["acid"], rows["alchemists-fire"] = "acid", "alchemists-fire"
    dump("crafting.json", crafting)
    print(f"equipment: {len(WEAPONS)} weapons and {len(ITEMS)} splash weapons added")
