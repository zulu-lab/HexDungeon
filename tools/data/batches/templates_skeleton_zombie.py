"""Adds the skeleton and zombie acquired templates to data/templates.json (the undead of Animate Dead), verified on
legacy.aonprd.com/bestiary/skeleton.html and zombie.html, with claw and slam damage from the Natural Attacks table of
the universal monster rules (19-12-2026). The bloody, burning, fast and plague variants are left out: Animate Dead
makes only the plain ones.

An acquired template ("simple": false) is applied to a monster record: class Hit Dice are dropped (at least 1 Hit Die
stays), racial Hit Dice become d8, the zombie gains Hit Dice by size, and the CR comes from the template's own table
of total Hit Dice. Saves and base attack are formulas of the new Hit Dice; as undead the creature uses Charisma in
place of Constitution (bonus hit points, Fortitude). check() rebuilds the Bestiary human skeleton and human zombie
from a human (Str 15, Dex 12, 1 class Hit Die) and compares them with their records in monsters.json."""
import json
import math
import os

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "data")
PATH = os.path.join(D, "templates.json")
SIZES = ["fine", "diminutive", "tiny", "small", "medium", "large", "huge", "gargantuan", "colossal"]
# Natural Attacks by Size: claw and slam have the same row (null: no attack of that size)
CLAW_SLAM = dict(zip(SIZES, [None, 1, "1d2", "1d3", "1d4", "1d6", "1d8", "2d6", "2d8"]))
NOTE = ("Templates applied on top of a monster record. Simple templates (celestial, fiendish) add to the base creature: "
        "crIncrease, spellResistance and effect values are formulas where hitDice and the ability modifiers are the "
        "base creature's and cr is the CR after the template; a sense keeps the larger range when the base creature "
        "already has it. Acquired templates (skeleton, zombie) rebuild it: the CR comes from crByHitDice, saves and "
        "bab are formulas of the new hitDice, abilityScores.add is added and abilityScores.set replaces "
        "(null: no score).")


def cr_rows(rows):
    xp = {"1/8": 50, "1/6": 65, "1/4": 100, "1/3": 135, "1/2": 200, "1": 400, "2": 600, "3": 800, "4": 1200,
          "5": 1600, "6": 2400, "7": 3200, "8": 4800, "9": 6400}
    return [{"minHitDice": lo, "maxHitDice": hi, "cr": cr, "xp": xp[cr]} for lo, hi, cr in rows]


COMMON = {"source": "pf1-bestiary", "simple": False, "usableWithSummons": False, "alignment": "ne", "type": "undead",
          "subtypes": {"drop": ["alignment", "kind"], "addAugmented": False},
          "hitDice": {"classHitDice": "dropped", "minimum": 1, "die": 8, "bonusHitPointsFrom": "cha"},
          "saves": {"fortitude": "floor(hitDice / 3)", "reflex": "floor(hitDice / 3)", "will": "floor(hitDice / 2) + 2"},
          "senses": {"darkvision": 12}, "bab": "floor(hitDice * 3 / 4)",
          "loses": ["defensive-abilities", "special-attacks", "skill-ranks", "feats", "special-qualities"],
          "keepsSpecialQualities": "extraordinary qualities that improve melee or ranged attacks",
          "keepsAttacks": "natural weapons, manufactured weapons and weapon proficiencies (not attacks that need flesh)"}

TEMPLATES = [
    dict({"id": "skeleton", "name": {"en": "Skeleton", "it": None}}, **COMMON,
         appliesTo={"corporeal": True, "needs": "skeletal-system", "notTypes": ["undead"]}, maxHitDice=20,
         crByHitDice=cr_rows([(0.5, 0.5, "1/6"), (1, 1, "1/3"), (2, 3, "1"), (4, 5, "2"), (6, 7, "3"), (8, 9, "4"),
                              (10, 11, "5"), (12, 14, "6"), (15, 17, "7"), (18, 20, "8")]),
         naturalArmorBySize=dict(zip(SIZES, [0, 0, 0, 1, 2, 2, 3, 6, 10])), bonusHitDiceBySize=None,
         damageReduction="5/bludgeoning", immunities=["cold", "undead-traits"],
         speed={"wingedFlight": "lost", "magicalFlight": "kept"},
         attacks=[{"name": "claw", "type": "melee", "perHand": 1, "damageBySize": CLAW_SLAM, "sizeShift": 0,
                   "damageTypes": ["bludgeoning", "slashing"], "fullAttackBonus": True,
                   "note": "replaces claws on the hands only if better"}],
         abilityScores={"add": {"dex": 2}, "set": {"con": None, "int": None, "wis": 10, "cha": 10}},
         bonusFeats=["improved-initiative"], permanentConditions=[],
         text="Animated bones: DR 5/bludgeoning, immune to cold, a claw for each hand, Dex +2, Improved Initiative."),
    dict({"id": "zombie", "name": {"en": "Zombie", "it": None}}, **COMMON,
         appliesTo={"corporeal": True, "needs": "physical-anatomy", "notTypes": ["undead"]}, maxHitDice=None,
         crByHitDice=cr_rows([(0.5, 0.5, "1/8"), (1, 1, "1/4"), (2, 2, "1/2"), (3, 4, "1"), (5, 6, "2"), (7, 8, "3"),
                              (9, 10, "4"), (11, 12, "5"), (13, 16, "6"), (17, 20, "7"), (21, 24, "8"),
                              (25, 28, "9")]),
         naturalArmorBySize=dict(zip(SIZES, [0, 0, 0, 1, 2, 3, 4, 7, 11])),
         bonusHitDiceBySize=dict(zip(SIZES, [0, 0, 0, 1, 1, 2, 4, 6, 10])),
         damageReduction="5/slashing", immunities=["undead-traits"],
         speed={"wingedFlight": "clumsy", "magicalFlight": "kept"},
         attacks=[{"name": "slam", "type": "melee", "count": 1, "damageBySize": CLAW_SLAM, "sizeShift": 1,
                   "damageTypes": ["bludgeoning"], "note": "damage of one size larger"}],
         abilityScores={"add": {"str": 2, "dex": -2}, "set": {"con": None, "int": None, "wis": 10, "cha": 10}},
         bonusFeats=["toughness"], permanentConditions=["staggered"],
         text="A walking corpse: DR 5/slashing, a slam, Str +2, Dex -2, Toughness, staggered (one action a round)."),
]


def mod(score):
    return 0 if score is None else (score - 10) // 2


def apply(t, size, racial_hd, base_str, base_dex):
    """Hit Dice, CR, hit dice string, saves, bab and first natural attack of the template on a base creature."""
    hd = max(t["hitDice"]["minimum"], racial_hd) + ((t["bonusHitDiceBySize"] or {}).get(size, 0))
    row = next(r for r in t["crByHitDice"] if r["minHitDice"] <= hd <= r["maxHitDice"])
    scores = {"str": base_str, "dex": base_dex, **t["abilityScores"]["set"]}
    for k, v in t["abilityScores"]["add"].items():
        scores[k] += v
    toughness = max(3, hd) if "toughness" in t["bonusFeats"] else 0
    bonus_hp = hd * mod(scores["cha"]) + toughness
    hp = f"{hd}d8" + (f"+{bonus_hp}" if bonus_hp else "")
    env = {"hitDice": hd, "floor": math.floor}
    saves = {k: eval(f, env) for k, f in t["saves"].items()}  # noqa: S307 (our own formulas)
    saves = {"fortitude": saves["fortitude"] + mod(scores["cha"]), "reflex": saves["reflex"] + mod(scores["dex"]),
             "will": saves["will"] + mod(scores["wis"])}
    attack = t["attacks"][0]
    dice = attack["damageBySize"][SIZES[SIZES.index(size) + attack["sizeShift"]]]
    return {"hd": hd, "cr": row["cr"], "xp": row["xp"], "hp": hp, "saves": saves,
            "bab": eval(t["bab"], env), "attackDice": dice, "str": scores["str"], "dex": scores["dex"]}  # noqa: S307


def check():
    with open(os.path.join(D, "monsters.json"), encoding="utf-8") as f:
        by_id = {m["id"]: m for m in json.load(f)["monsters"]}
    for tid, mid in (("skeleton", "human-skeleton"), ("zombie", "human-zombie")):
        t, m = next(x for x in TEMPLATES if x["id"] == tid), by_id[mid]
        got = apply(t, "medium", 0, 15, 12)
        claw = next(a for a in m["attacks"] + sum(m.get("alternateAttacks", []), []) if a["name"] == t["attacks"][0]["name"])
        found = {"cr": m["cr"], "xp": m["xp"], "hp": m["hp"]["dice"], "saves": m["saves"], "bab": m["bab"],
                 "attackDice": claw["damage"].split("+")[0], "str": m["abilityScores"]["str"],
                 "dex": m["abilityScores"]["dex"]}
        wanted = {k: got[k] for k in found}
        if wanted != found:
            raise SystemExit(f"{tid}: template gives {wanted}, {mid} has {found}")


if __name__ == "__main__":
    check()
    with open(PATH, encoding="utf-8") as f:
        data = json.load(f)
    data["note"] = NOTE
    ids = {t["id"] for t in TEMPLATES}
    data["templates"] = [t for t in data["templates"] if t["id"] not in ids] + TEMPLATES
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"templates: {len(data['templates'])} ({', '.join(t['id'] for t in data['templates'])})")
