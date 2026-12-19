"""Effects of the cleric domain powers and the wizard school powers (December 2026), written as the spells are:
range, targets, savingThrow, duration and effect primitives, plus

- ability: "sp" (spell-like: cast defensively next to a foe) or "su" (supernatural: it never provokes);
- activation: "standard" (an action of the combat screen), "free" (a free choice at the start of a turn) or
  "passive" (always on: its modifiers go on the sheet, its rules into the engine);
- uses: times per day, a formula ("3 + wisMod"), counted until the next rest.

Formulas read level (the class level), wisMod, intMod. A power left without effects here stays text only: the sheet
shows it in grey ("no effect in the dungeon yet"). Rule ids used here:
- empowered-cure: cure spells heal half again as much (Healer's Blessing);
- intense-spells: evocation spells that deal damage deal value more, once per target (Intense Spells);
- channel-undead-bonus: positive energy channeled against undead deals value more (Sun's Blessing).
Idempotent: run it again and the files do not change.
"""
import json
import os
import sys

D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "..", "..", "data")

HALF = "max(1, floor(level / 2))"
TOUCH = {"type": "touch"}
FOE = {"type": "creature", "count": 1, "who": "enemies"}
ALLY = {"type": "creature", "count": 1}
ONE_ROUND = {"unit": "rounds", "value": 1}
INSTANT = {"unit": "instantaneous"}


def bolt(dice, kind, ability_mod="wisMod"):
    """A ranged touch attack within 6 hexes, 3 + modifier times per day."""
    return {"ability": "sp", "activation": "standard", "uses": f"3 + {ability_mod}", "range": {"type": "fixed", "hexes": 6},
            "targets": FOE, "duration": INSTANT, "savingThrow": None,
            "effects": [{"type": "damage", "dice": dice, "bonus": "floor(level / 2)", "damageType": kind, "attack": "ranged-touch"}]}


def touch_condition(condition, rounds, ability_mod="wisMod", filt=None, ability="sp"):
    targets = dict(FOE, **({"filter": filt} if filt else {}))
    return {"ability": ability, "activation": "standard", "uses": f"3 + {ability_mod}", "range": TOUCH, "targets": targets,
            "duration": {"unit": "rounds", "value": rounds}, "savingThrow": None,
            "effects": [{"type": "condition", "id": condition, "attack": "melee-touch"}]}


def touch_boon(effects, rounds, ability_mod="wisMod", reach=None):
    return {"ability": "sp", "activation": "standard", "uses": f"3 + {ability_mod}",
            "range": reach or TOUCH, "targets": ALLY, "duration": {"unit": "rounds", "value": rounds},
            "savingThrow": None, "effects": effects}


def passive(effects, ability="su"):
    return {"ability": ability, "activation": "passive", "effects": effects}


DOMAIN_POWERS = {
    "lightning-arc": bolt("1d6", "electricity"),
    "acid-dart": bolt("1d6", "acid"),
    "fire-bolt": bolt("1d6", "fire"),
    "icicle": bolt("1d6", "cold"),
    "artificers-touch": {"ability": "sp", "activation": "standard", "uses": "3 + wisMod", "range": TOUCH,
                         "targets": FOE, "duration": INSTANT, "savingThrow": None,
                         "effects": [{"type": "damage", "dice": "1d6", "bonus": "floor(level / 2)", "damageType": "untyped",
                                      "attack": "melee-touch", "onlyVs": "construct"}]},
    "dazing-touch": touch_condition("dazed", 1, filt="living-hd-up-to-level"),
    "touch-of-evil": touch_condition("sickened", HALF),
    "gentle-rest": touch_condition("staggered", 1, filt="living"),
    "destructive-smite": {"ability": "su", "activation": "free", "uses": "3 + wisMod", "range": {"type": "personal"},
                          "targets": {"type": "self"}, "duration": ONE_ROUND, "savingThrow": None,
                          "effects": [{"type": "modifier", "stat": "weapon-damage", "value": HALF, "bonusType": "morale"}]},
    "touch-of-good": touch_boon([{"type": "modifier", "stat": "attack", "value": HALF, "bonusType": "sacred"},
                                 {"type": "modifier", "stat": "saves", "value": HALF, "bonusType": "sacred"}], 1),
    "rebuke-death": {"ability": "sp", "activation": "standard", "uses": "3 + wisMod", "range": TOUCH,
                     "targets": dict(ALLY, filter="below-0-hp"), "duration": INSTANT, "savingThrow": None,
                     "effects": [{"type": "heal", "dice": "1d4", "bonus": "floor(level / 2)"}]},
    "healers-blessing": passive([{"type": "rule", "id": "empowered-cure"}]),
    "inspiring-word": touch_boon([{"type": "modifier", "stat": "attack", "value": 2, "bonusType": "morale"},
                                  {"type": "modifier", "stat": "saves", "value": 2, "bonusType": "morale"}], HALF,
                                 reach={"type": "fixed", "hexes": 6}),
    "resistant-touch": passive([{"type": "modifier", "stat": "saves", "value": "1 + floor(level / 5)", "bonusType": "resistance"}]),
    "strength-surge": touch_boon([{"type": "modifier", "stat": "melee-attack", "value": HALF, "bonusType": "enhancement"}], 1),
    "suns-blessing": passive([{"type": "rule", "id": "channel-undead-bonus", "value": "level"}]),
    "agile-feet": passive([{"type": "modifier", "stat": "speed", "value": 2, "bonusType": "enhancement"}], ability="ex"),
    "battle-rage": touch_boon([{"type": "modifier", "stat": "weapon-damage", "value": HALF, "bonusType": "morale"}], 1),
}

SCHOOL_POWERS = {
    "protective-ward": {"ability": "su", "activation": "standard", "uses": "3 + intMod", "range": {"type": "fixed", "hexes": 2},
                        "targets": {"type": "creatures", "who": "allies"}, "duration": {"unit": "rounds", "value": "max(1, intMod)"},
                        "savingThrow": None,
                        "effects": [{"type": "modifier", "stat": "ac", "value": "1 + floor(level / 5)", "bonusType": "deflection"}]},
    "acid-dart": bolt("1d6", "acid", "intMod"),
    "forewarned": passive([{"type": "modifier", "stat": "initiative", "value": HALF, "bonusType": "untyped"}]),
    "diviners-fortune": touch_boon([{"type": "modifier", "stat": "attack", "value": HALF, "bonusType": "insight"},
                                    {"type": "modifier", "stat": "saves", "value": HALF, "bonusType": "insight"}], 1, "intMod"),
    "enchanting-smile": passive([{"type": "modifier", "stat": s, "value": "2 + floor(level / 5)", "bonusType": "enhancement"}
                                 for s in ("bluff", "diplomacy", "intimidate")]),
    "dazing-touch": touch_condition("dazed", 1, "intMod", "hd-below-level"),
    "intense-spells": passive([{"type": "rule", "id": "intense-spells", "value": HALF}]),
    "force-missile": {"ability": "sp", "activation": "standard", "uses": "3 + intMod", "range": {"type": "fixed", "hexes": 6},
                      "targets": FOE, "duration": INSTANT, "savingThrow": None, "school": "evocation",
                      "effects": [{"type": "damage", "dice": "1d4", "damageType": "force", "alwaysHits": True}]},
    "blinding-ray": {"ability": "sp", "activation": "standard", "uses": "3 + intMod", "range": {"type": "fixed", "hexes": 6},
                     "targets": FOE, "duration": ONE_ROUND, "savingThrow": None,
                     "effects": [{"type": "condition", "id": "blinded", "attack": "ranged-touch"}]},
    "grave-touch": touch_condition("shaken", HALF, "intMod", "living"),
    "telekinetic-fist": bolt("1d4", "bludgeoning", "intMod"),
}

KEYS = ("ability", "activation", "uses", "range", "targets", "duration", "savingThrow", "school", "effects")


def apply(power, spec):
    for k in KEYS:
        power.pop(k, None)
    power.update(spec)


path = os.path.join(D, "domains.json")
with open(path, encoding="utf-8") as f:
    domains = json.load(f)
seen = set()
for d in domains["domains"]:
    for p in d["powers"]:
        if p["id"] in DOMAIN_POWERS:
            apply(p, DOMAIN_POWERS[p["id"]])
            seen.add(p["id"])
missing = set(DOMAIN_POWERS) - seen
assert not missing, f"unknown domain powers: {missing}"
with open(path, "w", encoding="utf-8") as f:
    json.dump(domains, f, ensure_ascii=False, indent=2)
    f.write("\n")

path = os.path.join(D, "arcane-schools.json")
with open(path, encoding="utf-8") as f:
    schools = json.load(f)
seen = set()
for s in schools:
    for p in s.get("powers", []):
        if p["id"] in SCHOOL_POWERS:
            apply(p, SCHOOL_POWERS[p["id"]])
            seen.add(p["id"])
missing = set(SCHOOL_POWERS) - seen
assert not missing, f"unknown school powers: {missing}"
with open(path, "w", encoding="utf-8") as f:
    json.dump(schools, f, ensure_ascii=False, indent=2)
    f.write("\n")
print(f"domain powers with effects: {len(DOMAIN_POWERS)}, school powers with effects: {len(SCHOOL_POWERS)}")
