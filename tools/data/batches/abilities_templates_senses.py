"""Supernatural and special abilities the new classes name, verified 19-12-2026 on legacy.aonprd.com/bestiary/
(monsterAdvancement.html, skeleton.html, zombie.html, universalMonsterRules.html):
- the advanced creature simple template (raise the dead at 15th level: an advanced skeleton or zombie);
- the skeleton variants bloody and burning, the zombie variants fast and plague (raise the dead at 7th level: a
  bloody skeleton or fast zombie), as "variants" of the acquired templates;
- the special senses of the oracle curses and of many monsters (blindsense, blindsight, scent, tremorsense) and fast
  healing (bloody skeleton, the alchemist's grand discovery), as rules.json "specialAbilities".
Formulas use the creature's new hitDice and chaMod. The zombie page gives the variants no CR change."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from class_kit import dump, load  # noqa: E402

ADVANCED = {
    "id": "advanced", "name": {"en": "Advanced Creature", "it": None}, "source": "pf1-bestiary", "simple": True,
    "usableWithSummons": False, "crIncrease": 1, "senses": {}, "spellResistance": 0,
    "byHitDice": [{"minHitDice": 1, "maxHitDice": None, "resistances": {}, "damageReduction": None}],
    "specialAttacks": [], "naturalArmor": 2, "abilityScores": {"add": {"str": 4, "dex": 4, "con": 4, "int": 4,
                                                                         "wis": 4, "cha": 4}},
    "rules": ["Int scores of 2 or less do not change."],
    "quickRules": "+2 on all rolls (damage included) and special ability DCs; +4 to AC and CMD; +2 hp per Hit Die.",
    "text": "A tougher specimen: +2 natural armor and +4 to every ability score (not Int 2 or less)."}


def ability(id_, name, text, **values):
    a = {"id": id_, "name": {"en": name, "it": None}, "text": text}
    if values:
        a["values"] = values
    return a


def variant(id_, name, cr, text, changes, abilities):
    return {"id": id_, "name": {"en": name, "it": None}, "crIncrease": cr, "text": text, "changes": changes,
            "abilities": abilities}


SKELETON_VARIANTS = [
    variant("bloody", "Bloody Skeleton", 1, "Comes back an hour after it is destroyed, heals itself.",
            {"fastHealing": "max(1, floor(hitDice / 2))", "channelResistance": 4, "abilityScores": {"set": {"cha": 14}}},
            [ability("deathless", "Deathless", "Destroyed at 0 hit points, it returns at 1 hit point an hour later, "
                                               "unless destroyed by positive energy, at 0 hit points in a bless or "
                                               "hallow area, or its remains are sprinkled with holy water.")]),
    variant("burning", "Burning Skeleton", 1, "Wreathed in fire: burns those next to it and explodes when destroyed.",
            {"immunities": {"add": ["fire"], "remove": ["cold"]}, "vulnerabilities": ["cold"],
             "extraDamage": {"dice": "1d6", "damageType": "fire", "attacks": "melee"},
             "abilityScores": {"set": {"cha": 12}}},
            [ability("fiery-aura", "Fiery Aura", "Creatures adjacent to it take 1d6 fire at the start of their turn; "
                                                 "hitting it with an unarmed strike or natural attack deals 1d6 fire "
                                                 "to the attacker.", dice="1d6", damageType="fire"),
             ability("fiery-death", "Fiery Death", "When destroyed it explodes: adjacent creatures take 1d6 fire per 2 "
                                                   "Hit Dice (min 1d6), Reflex half.", dice="1d6",
                     diceCount="max(1, floor(hitDice / 2))", damageType="fire",
                     dc="10 + floor(hitDice / 2) + chaMod")]),
]
ZOMBIE_VARIANTS = [
    variant("fast", "Fast Zombie", 0, "Quick instead of slow: faster, extra slam, no damage reduction.",
            {"speedHexes": 2, "damageReduction": None, "abilityScores": {"add": {"str": 2, "dex": 2}},
             "permanentConditions": []},
            [ability("quick-strikes", "Quick Strikes", "In a full attack it makes one more slam at its highest base "
                                                       "attack bonus.")]),
    variant("plague", "Plague Zombie", 0, "Spreads zombie rot with its slam and when it dies.",
            {"damageReduction": None},
            [ability("zombie-rot", "Disease: Zombie Rot", "Slam (and other natural attacks): Fortitude save or "
                                                          "zombie rot; onset 1d4 days, once a day 1d2 Con damage that "
                                                          "cannot be healed while infected; cured by 2 saves in a "
                                                          "row; a creature that dies infected rises as a plague "
                                                          "zombie 2d6 hours later.",
                     dc="10 + floor(hitDice / 2) + chaMod", onset="1d4 days", frequency="1/day",
                     abilityDamage={"stat": "con", "value": "1d2", "drain": False}, consecutiveSaves=2),
             ability("death-burst", "Death Burst", "When it dies, adjacent creatures are exposed to zombie rot as if "
                                                   "hit by its slam.")]),
]
SPECIAL_ABILITIES = {
    "blindsense": {"kind": "sense", "text": "Notices and pinpoints creatures within range with line of effect "
                                            "without Perception checks; ones it cannot see still have total "
                                            "concealment against it."},
    "blindsight": {"kind": "sense", "text": "Fights as well as a sighted creature within range: invisibility, "
                                            "darkness and most concealment do not matter; needs line of effect."},
    "scent": {"kind": "sense", "text": "Detects opponents within 6 hexes (12 upwind, 3 downwind) without pinpointing "
                                       "them; a move action shows the direction; pinpoints a source within 1 hex.",
              "rangeHexes": {"normal": 6, "upwind": 12, "downwind": 3}},
    "tremorsense": {"kind": "sense", "text": "Automatically pinpoints anything within range in contact with the "
                                             "ground (in water, if aquatic)."},
    "fast-healing": {"kind": "healing", "text": "Regains the given hit points every round, even below 0 until "
                                                "dead; not damage from starvation, thirst or suffocation, nor lost "
                                                "body parts."},
}

if __name__ == "__main__":
    data = load("templates.json")
    data["templates"] = [t for t in data["templates"] if t["id"] != "advanced"]
    data["templates"].insert(2, ADVANCED)
    for t in data["templates"]:
        if t["id"] == "skeleton":
            t["variants"] = SKELETON_VARIANTS
        elif t["id"] == "zombie":
            t["variants"] = ZOMBIE_VARIANTS
    dump("templates.json", data)
    rules = load("rules.json")
    rules["specialAbilities"] = SPECIAL_ABILITIES
    dump("rules.json", rules)
    print(f"templates: advanced added, {len(SKELETON_VARIANTS) + len(ZOMBIE_VARIANTS)} undead variants; "
          f"rules: {len(SPECIAL_ABILITIES)} special abilities")
