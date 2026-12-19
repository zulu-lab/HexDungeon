"""Block I-D, part 5: full records for 21 2nd-level spells (alchemical allocation to desecrate) that were still index
records, verified 19-12-2026 on legacy.aonprd.com/coreRulebook/spells/<name>.html, advancedPlayersGuide/spells/<name>.html
and ultimateMagic/spells/<name>.html. Daze monster works as daze (dazed 1 round, Will negates, then immune 1 minute) on
any living creature of 6 HD or less. Augury's results are weal, woe, weal and woe, or nothing. Distances in hexes:
6 = 30 ft., 4-hex radius = 20 ft., 12 = 60 ft."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spells_level3_part1 import (CLOSE, INSTANT, MEDIUM, PATH, TOUCH, hours, minutes, mod, record, rounds,  # noqa: E402
                                 rule, save)

SELF = {"type": "self"}
PERSONAL = {"type": "personal"}
ONE_TOUCHED = {"type": "creature", "count": 1}
HARMLESS = save("will", "negates", harmless=True)
METAL_TARGETS = {"type": "creatures", "count": "floor(level / 2)", "filter": "their metal equipment",
                 "maxDistanceBetweenTargets": 6, "alternative": "25 lb. of metal per level within a 6-hex circle"}


def metal(kind, energy, steps):
    return record(
        ["V", "S", "DF"], CLOSE, METAL_TARGETS, rounds(7), save("will", "negates", object=True), True,
        [{"type": "damage", "dice": "1d4", "damageType": energy, "byRound": {"1": 0, "2": "1d4", "3": "2d4", "4": "2d4",
                                                                             "5": "2d4", "6": "1d4", "7": 0},
          "note": "full damage if armor, shield or weapon is affected, otherwise minimum damage"},
         rule("temperature", "Round 1 " + steps[0] + ", 2 " + steps[1] + ", 3-5 " + steps[2] + ", 6 " + steps[1] + ", 7 "
              + steps[0]),
         rule("opposed-energy", "Heat and cold cancel each other point for point"),
         rule("counters", spell="heat-metal" if kind == "chill" else "chill-metal")],
        f"Metal gear grows {steps[2]} over 7 rounds: up to 2d4 {energy} damage a round to its wearer.",
        descriptors=[energy])


def consecration(good):
    word, sign, bonus_type = ("positive", -1, "penalty") if good else ("negative", 1, "profane")
    effects = [rule("channel-dc-bonus", f"+3 to the DC of {word} channeled energy in the area (+6 with an altar of your "
                                        f"deity)", value=3, withAltar=6)]
    if good:
        effects += [mod("attack", -1, "penalty", when="undead-in-area"), mod("weapon-damage", -1, "penalty",
                                                                             when="undead-in-area"),
                    mod("saves", -1, "penalty", when="undead-in-area"),
                    rule("no-undead", "Undead cannot be created or summoned in the area"),
                    rule("counters", spell="desecrate")]
    else:
        effects += [mod("attack", 1, "profane", when="undead-in-area"), mod("weapon-damage", 1, "profane",
                                                                            when="undead-in-area"),
                    mod("saves", 1, "profane", when="undead-in-area"),
                    rule("undead-bonus-hp", "Undead created or summoned in the area gain +1 hp per HD; animate dead "
                                            "can raise 4 HD per level"),
                    rule("counters", spell="consecrate")]
    effects.append(rule("altar", "With an altar of your deity the bonuses and penalties double; with another deity's "
                                 "fixture the area is instead cut off from it"))
    return record(
        ["V", "S", "M", "DF"], CLOSE, {"type": "area", "originalForm": "4-hex-radius emanation"}, hours("2 * level"),
        None, not good, effects,
        ("Hallows a 4-hex area: +3 to positive channel DCs, -1 to undead attacks, damage and saves." if good else
         "Profanes a 4-hex area: +3 to negative channel DCs, +1 to undead attacks, damage, saves and hp."),
        descriptors=["good" if good else "evil"])


RECORDS = {
    "alchemical-allocation": record(
        ["S"], PERSONAL, SELF, rounds(1), None, False,
        [rule("spit-back", "A potion or elixir drunk on the next round can be spat back into its container as a free "
                           "action: you get its benefit and it is not used up (one per extract)")],
        "Drink a potion next round and spit it back: you get the effect and keep the potion."),
    "align-weapon": record(
        ["V", "S", "DF"], TOUCH, {"type": "object", "count": 1, "filter": "weapon, or 50 projectiles together"},
        minutes(), save("will", "negates", harmless=True, object=True), True,
        [rule("aligned", "The weapon becomes chaotic, evil, good or lawful (your choice) for damage reduction; not on "
                         "natural weapons or already aligned ones", choose=["chaotic", "evil", "good", "lawful"])],
        "A weapon becomes chaotic, evil, good or lawful to overcome damage reduction."),
    "alter-self": record(
        ["V", "S", "M"], PERSONAL, SELF, minutes(dismissible=True), None, False,
        [rule("polymorph", "You take the form of a Small or Medium humanoid; the polymorph rules (rules.json) apply",
              forms={"types": ["humanoid"], "sizes": ["small", "medium"]}),
         rule("form-abilities", "If the form has them: darkvision 12 hexes, low-light vision, scent, swim 6 hexes",
              speeds={"swim": 6}, senses={"darkvision": 12, "lowLightVision": True, "scent": True}),
         mod("dex", 2, "size", when="small-form"), mod("str", 2, "size", when="medium-form")],
        "You become a Small (+2 Dex) or Medium (+2 Str) humanoid, gaining some of its senses.",
        subschool="polymorph"),
    "animal-trance": record(
        ["V", "S"], CLOSE, {"type": "creatures", "totalHitDice": "2d6", "order": "closest first",
                            "filter": "animals or magical beasts with Int 1 or 2"}, {"unit": "concentration"},
        save("will", "negates"), True,
        [{"type": "condition", "id": "fascinated"}],
        "Fascinates 2d6 HD of animals or magical beasts of Int 1-2 while you concentrate.",
        descriptors=["mind-affecting", "sonic"], subschool="compulsion"),
    "arcane-lock": record(
        ["V", "S", "M"], TOUCH, {"type": "object", "count": 1, "filter": "door, chest or portal, up to 30 sq. ft. per "
                                                                        "level"},
        {"unit": "permanent"}, None, False,
        [rule("lock", "Locks it (you pass freely): an existing lock's Disable Device DC +10, or a new lock at DC 20; "
                      "+10 to break it; knock suppresses it for 10 minutes", disableDeviceBonus=10, newLockDc=20,
              breakDcBonus=10, materialCostCp=2500)],
        "Magically locks a door or chest: +10 to the DC to open or break it (25 gp of gold dust).", subschool=None),
    "augury": record(
        ["V", "S", "M", "F"], PERSONAL, SELF, INSTANT, None, False,
        [rule("omen", "Learn whether an action brings weal, woe, both or nothing in the next half hour; chance "
                      "70% + 1% per level (max 90%), rolled secretly; a repeated question gets the same roll",
              chance="min(90, 70 + level)", materialCostCp=2500, focusCostCp=2500)],
        "Tells whether an action in the next half hour brings weal or woe (70% + 1% per level).",
        casting="1-minute"),
    "barkskin": record(
        ["V", "S", "DF"], TOUCH, {"type": "creature", "count": 1, "filter": "living"}, minutes("10 * level"), None,
        True,
        [mod("ac", "min(5, 2 + max(0, floor((level - 3) / 3)))", "enhancement", when="natural-armor")],
        "+2 enhancement to natural armor (+1 per three levels above 3rd, max +5)."),
    "blood-transcription": record(
        ["V", "S"], TOUCH, {"type": "creature", "count": 1, "filter": "spellcaster dead less than 24 hours"},
        {"unit": "hours", "value": 24}, None, False,
        [rule("learn-spell", "Drink a pint of its blood: learn one spell it knew that is on your list for 24 hours and "
                             "copy it into your spellbook (or teach it to your familiar)")],
        "Drinking a dead caster's blood lets you learn one of its spells for 24 hours.",
        descriptors=["evil"]),
    "bloodhound": record(
        ["V", "S", "M"], PERSONAL, SELF, hours(), None, False,
        [rule("scent", "You gain scent and can track by it; DC 20 Perception smells poison"),
         mod("perception", 8, "competence", when="smell"), mod("survival", 4, "competence", when="track-by-scent"),
         mod("saves", -4, "penalty", when="vs-odor-effects")],
        "You gain scent, +8 on smell-based Perception and +4 to track by scent; -4 against odors."),
    "burning-gaze": record(
        ["V", "S", "M/DF"], PERSONAL, SELF, rounds(), save("fortitude", "negates"), True,
        [{"type": "damage", "dice": "1d6", "damageType": "fire", "rangeHexes": 6, "action": "standard",
          "note": "one creature or object a round; unattended objects get no save"},
         rule("catch-fire", "A damaged creature must save (Reflex) or catch fire: 1d6 fire a round until a Reflex save "
                            "puts it out")],
        "Standard action each round: your gaze deals 1d6 fire to one target within 6 hexes and may set it ablaze.",
        descriptors=["fire"]),
    "calm-emotions": record(
        ["V", "S", "DF"], MEDIUM, {"type": "area", "originalForm": "4-hex-radius spread"},
        {"unit": "concentration", "max": rounds(), "dismissible": True}, save("will", "negates"), True,
        [rule("calm", "No violent or destructive actions (self-defense allowed); any aggression against one ends it for "
                      "all"),
         rule("suppress", "Suppresses morale bonuses (bless, good hope, rage, inspire courage, barbarian rage) and fear; "
                          "ends confusion")],
        "Calms creatures in a 4-hex spread: no violence, morale bonuses and fear suppressed.",
        descriptors=["mind-affecting"], subschool="compulsion"),
    "chill-metal": metal("chill", "cold", ["cold", "icy", "freezing"]),
    "command-undead": record(
        ["V", "S", "M"], CLOSE, {"type": "creature", "count": 1, "filter": "undead"}, {"unit": "days", "value": "level"},
        save("will", "negates", note="mindless undead get no save"), True,
        [rule("command", "Intelligent undead are friendly and need an opposed Charisma check for unusual orders; mindless "
                         "undead obey simple commands, even harmful ones; a threat from you or allies ends it")],
        "One undead obeys you for a day per level; mindless undead get no save."),
    "consecrate": consecration(True),
    "continual-flame": record(
        ["V", "S", "M"], TOUCH, {"type": "object", "count": 1}, {"unit": "permanent"}, None, False,
        [rule("flame", "A heatless torch-bright flame that can be covered but not smothered", materialCostCp=5000),
         rule("counters", "Counters and dispels darkness spells of equal or lower level")],
        "A permanent heatless torch flame on an object (50 gp of ruby dust).", descriptors=["light"]),
    "darkness": record(
        ["V", "M/DF"], TOUCH, {"type": "object", "count": 1}, minutes(dismissible=True), None, False,
        [rule("darkness", "The object radiates darkness in a 4-hex radius: light drops one step (dim gives 20% miss "
                          "chance, darkness 50%); nonmagical light does not help, magical light only of higher level",
              radiusHexes=4),
         rule("counters", "Counters and dispels light spells of equal or lower level")],
        "An object darkens a 4-hex radius by one light step.", descriptors=["darkness"]),
    "darkvision": record(
        ["V", "S", "M"], TOUCH, ONE_TOUCHED, hours(), HARMLESS, True,
        [rule("darkvision", "Sees 12 hexes in total darkness, in black and white", rangeHexes=12)],
        "The subject sees 12 hexes in darkness."),
    "daze-monster": record(
        ["V", "S", "M"], MEDIUM, {"type": "creature", "count": 1, "filter": "living, 6 HD or less"}, rounds(1),
        save("will", "negates"), True,
        [{"type": "condition", "id": "dazed"},
         rule("immunity-after", "Immune to this spell for 1 minute afterwards")],
        "A living creature of 6 HD or less is dazed for 1 round.",
        descriptors=["mind-affecting"], subschool="compulsion"),
    "death-knell": record(
        ["V", "S"], TOUCH, {"type": "creature", "count": 1, "filter": "living, at -1 hit points or fewer"},
        {"unit": "instantaneous", "note": "your bonuses last 10 minutes per HD of the subject"},
        save("will", "negates"), True,
        [rule("slay", "The target dies"),
         {"type": "temp-hp", "dice": "1d8"}, mod("str", 2, "enhancement", when="after-death-knell"),
         rule("caster-level-bonus", "+1 caster level for level-dependent effects", value=1)],
        "A dying creature dies; you gain 1d8 temporary hp, +2 Str and +1 caster level.",
        descriptors=["death", "evil"]),
    "defensive-shock": record(
        ["V", "S", "M"], PERSONAL, SELF, minutes(note="or until discharged"), None, True,
        [{"type": "damage", "dice": "1d6", "diceCount": "min(6, floor(level / 2))", "damageType": "electricity",
          "when": "a-creature-hits-you-with-its-body-or-a-held-weapon"},
         rule("halving", "Each discharge halves the dice (round down); at 0 dice the spell ends")],
        "Creatures that hit you take 1d6 electricity per two levels (max 6d6), halving each time.",
        descriptors=["electricity"]),
    "desecrate": consecration(False),
}

if __name__ == "__main__":
    with open(PATH, encoding="utf-8") as f:
        data = json.load(f)
    by_id = {s["id"]: s for s in data["spells"]}
    for sid, rec in RECORDS.items():
        rec = {k: v for k, v in rec.items() if not (k == "subschool" and v is None)}
        by_id[sid].update(rec)
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"spells: {sum(s.get('detail') == 'full' for s in data['spells'])} full records (+{len(RECORDS)} in this batch)")
