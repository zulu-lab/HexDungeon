"""Block I-C, part 2: full records for 25 more Core Rulebook spells whose lowest level is 3rd, verified 19-12-2026 on
legacy.aonprd.com/corerulebook/spells/<name>.html. Same conventions as spells_level3_part1.py, whose helpers it uses.
A "functions like" spell takes the missing lines from the spell it names: charm person (charm monster), darkness
(deeper darkness), invisibility (invisibility sphere), magic fang (greater), magic circle against evil (the other
three circles, with the alignments swapped). A touch spell against an unwilling creature needs a melee touch attack.
Summon Monster III: one 3rd-level creature, 1d3 of one kind from the 2nd-level list or 1d4+1 from the 1st-level list;
"ape" is the gorilla and "giant ant (soldier)" is the giant-ant record (the Bestiary block is the soldier)."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spells_level3_part1 import (CLOSE, INSTANT, LONG, MEDIUM, ONE, PATH, TOUCH, minutes, mod, record,  # noqa: E402
                                 rounds, rule, save, hours)
from spells_summon_monster import (COMMON, DESCRIPTOR, FIRST, LEVEL_2, LIMITS, TEMPLATE, TEMPLATES,  # noqa: E402
                                   creatures)

SELF = {"type": "self"}
PERSONAL = {"type": "personal"}
LEVEL_3 = [("giant-ant", TEMPLATE), ("gorilla", TEMPLATE), ("aurochs", TEMPLATE), ("boar", TEMPLATE),
           ("cheetah", TEMPLATE), ("constrictor-snake", TEMPLATE), ("crocodile", TEMPLATE), ("dire-bat", TEMPLATE),
           ("dretch", None), ("electric-eel", TEMPLATE), ("lantern-archon", None), ("leopard", TEMPLATE),
           ("monitor-lizard", TEMPLATE), ("shark", TEMPLATE), ("wolverine", TEMPLATE)]
PENALTIES = ("attack", "saves", "ability-checks", "skill-checks", "weapon-damage")


def circle(alignment, foe, descriptor):
    return record(
        ["V", "S", "M/DF"], TOUCH,
        {"type": "area", "who": "allies", "count": "all", "originalForm": "2-hex-radius emanation from the creature touched"},
        minutes("10 * level"), save("will", "negates", harmless=True), False,
        [mod("ac", 2, "deflection", when=f"vs-{foe}-creatures"), mod("saves", 2, "resistance", when=f"vs-{foe}-creatures"),
         rule("protection-from-mental-control"), rule(f"wards-off-{foe}-summoned"),
         rule(f"{foe}-summoned-cannot-enter", f"{alignment} summoned creatures cannot enter the area")],
        f"Everyone within 2 hexes of the creature touched is protected from {foe} creatures; {foe} summoned creatures "
        f"stay out.", [descriptor])


RECORDS = {
    "blink": record(
        "VS", PERSONAL, SELF, rounds(dismissible=True), None, False,
        [rule("concealment", "Attacks against you miss 50% of the time (20% if the attacker sees invisible or strikes "
                             "ethereal creatures; none if both)", chance=50),
         rule("own-miss-chance", "Your attacks miss 20% of the time", chance=20),
         rule("targeted-spells-fail", "A spell targeted at you fails 50% of the time", chance=50),
         rule("area-half-damage", "Area attacks and falling deal half damage")],
        "You blink between planes: attacks and spells against you miss half the time, your attacks 20%."),
    "call-lightning": record(
        "VS", MEDIUM, {"type": "area", "who": "enemies", "count": 1,
                       "originalForm": "vertical bolt 1 hex wide and 6 hexes long, one per round"},
        minutes(), save("reflex", "half"), True,
        [{"type": "damage", "dice": "3d6", "damageType": "electricity"},
         rule("bolts", "One bolt when cast, then one per round as a standard action", maxBolts="min(10, level)"),
         rule("storm", "Each bolt deals 3d10 outdoors in a storm; it works indoors and underground, not underwater")],
        "Call one 3d6 electricity bolt per round, up to one per caster level (max 10); Reflex half.",
        ["electricity"], casting="1-round"),
    "charm-monster": record(
        "VS", CLOSE, {"type": "creature", "count": 1, "filter": "living"}, {"unit": "days", "value": "level"},
        save("will", "negates"), True,
        [rule("charmed", "Regards you as a trusted friend and ally; +5 on the save if you or your allies threaten it")],
        "Any one living creature regards you as a trusted friend for 1 day per level.", ["mind-affecting"],
        subschool="charm"),
    "confusion": record(
        ["V", "S", "M/DF"], MEDIUM, {"type": "area", "who": "enemies", "count": 3, "originalForm": "3-hex-radius burst"},
        rounds(), save("will", "negates"), True, [{"type": "condition", "id": "confused"}],
        "Creatures in the burst are confused for 1 round per level.", ["mind-affecting"], subschool="compulsion"),
    "contagion": record(
        "VS", TOUCH, {"type": "creature", "count": 1, "filter": "living"}, INSTANT, save("fortitude", "negates"), True,
        [rule("disease", "Contracts the disease at once, with no onset; it then follows its own frequency and DC",
              attack="melee-touch",
              options=["blinding-sickness", "bubonic-plague", "cackle-fever", "filth-fever", "leprosy", "mindfire",
                       "red-ache", "shakes", "slimy-doom"])],
        "Melee touch: the target contracts one of nine diseases at once.", ["evil"]),
    "crushing-despair": record(
        "VSM", {"type": "fixed", "hexes": 6}, {"type": "area", "who": "enemies", "count": 3,
                                              "originalForm": "6-hex cone"},
        minutes(), save("will", "negates"), True,
        [mod(s, -2, "penalty") for s in PENALTIES] + [rule("counters", spell="good-hope")],
        "Creatures in the cone take -2 on attacks, saves, ability and skill checks and weapon damage.",
        ["mind-affecting"], subschool="compulsion"),
    "deeper-darkness": record(
        ["V", "M/DF"], TOUCH, {"type": "object", "count": 1}, minutes("10 * level", dismissible=True), None, False,
        [rule("darkness", radius=12, lowersBy=2,
              note="dim light and darkness become supernatural darkness that darkvision cannot see through; counters "
                   "light spells of equal or lower level")],
        "An object radiates darkness 12 hexes around it, two steps darker; darkvision does not help.", ["darkness"]),
    "fear": record(
        "VSM", {"type": "fixed", "hexes": 6}, {"type": "area", "who": "enemies", "count": 3, "filter": "living",
                                              "originalForm": "6-hex cone"},
        rounds(), save("will", "partial"), True,
        [{"type": "condition", "id": "panicked", "onlyOnFailedSave": True},
         {"type": "condition", "id": "shaken", "duration": {"unit": "rounds", "value": 1}, "onlyOnSuccessfulSave": True},
         rule("cornered", "A panicked creature that is cornered cowers")],
        "Living creatures in the cone are panicked, or shaken for 1 round on a Will save.", ["fear", "mind-affecting"]),
    "flame-arrow": record(
        "VSM", CLOSE, {"type": "object", "count": 1, "note": "50 projectiles together"}, minutes("10 * level"), None,
        False,
        [{"type": "damage", "dice": "1d6", "damageType": "fire", "trigger": "projectile-hit"},
         rule("ignites-objects", "Ignites flammable objects, never a creature it hits")],
        "50 arrows or bolts deal +1d6 fire damage on a hit.", ["fire"]),
    "gaseous-form": record(
        ["S", "M/DF"], TOUCH, {"type": "creature", "count": 1, "filter": "willing-corporeal"},
        minutes("2 * level", dismissible=True), None, False,
        [rule("damage-reduction", value="10/magic"),
         {"type": "immunity", "stat": "poison", "temporary": True},
         {"type": "immunity", "stat": "precision", "temporary": True},
         {"type": "immunity", "stat": "critical-hits", "temporary": True},
         rule("armor-worthless", "Armor and natural armor give no AC; size, Dex, deflection and force bonuses stay"),
         rule("fly-speed", hexes=2, maneuverability="perfect", text="Succeeds on every Fly check; cannot run"),
         rule("cannot-act", "Cannot attack, cast spells with components, use supernatural abilities or handle objects"),
         rule("seeps-through-cracks", "Passes through small holes; blown by wind; cannot enter liquids")],
        "A willing creature becomes mist: DR 10/magic, flight at 2 hexes, but it cannot attack or cast."),
    "good-hope": record(
        "VS", MEDIUM, {"type": "creatures", "max": "level", "filter": "living", "maxDistanceBetweenTargets": 6},
        minutes(), save("will", "negates", harmless=True), True,
        [mod(s, 2, "morale") for s in PENALTIES] + [rule("counters", spell="crushing-despair")],
        "Targets gain +2 morale on attacks, saves, ability and skill checks and weapon damage.", ["mind-affecting"],
        subschool="compulsion"),
    "halt-undead": record(
        "VSM", MEDIUM, {"type": "creatures", "max": 3, "filter": "undead", "maxDistanceBetweenTargets": 6}, rounds(),
        save("will", "negates"), True,
        [{"type": "condition", "id": "paralyzed"},
         rule("mindless-no-save", "Undead without Intelligence get no save"),
         rule("ends-if-attacked", "Attacking or damaging a halted creature ends the effect on it")],
        "Up to three undead are held in place; mindless undead get no save."),
    "invisibility-purge": record(
        "VS", PERSONAL, {"type": "area", "who": "all", "count": "all",
                         "originalForm": "radius of 1 hex per caster level centered on you"},
        minutes(dismissible=True), None, False,
        [rule("negates-invisibility", "Every form of invisibility ends inside the area", radius="level")],
        "Invisible creatures within 1 hex per caster level of you become visible."),
    "invisibility-sphere": record(
        "VSM", TOUCH, {"type": "area", "who": "allies", "count": "all",
                       "originalForm": "2-hex-radius emanation around the creature touched"},
        minutes(dismissible=True), save("will", "negates", harmless=True), True,
        [{"type": "condition", "id": "invisible"},
         rule("leaving-area", "A creature that leaves the area, or attacks, becomes visible; those entering later do not "
                              "turn invisible"),
         rule("ends-if-recipient-attacks", "The whole spell ends if the creature touched attacks")],
        "Everyone within 2 hexes of the creature touched turns invisible.", subschool="glamer"),
    "magic-circle-against-chaos": circle("Chaotic", "chaotic", "lawful"),
    "magic-circle-against-good": circle("Good", "good", "evil"),
    "magic-circle-against-law": circle("Lawful", "lawful", "chaotic"),
    "magic-fang-greater": record(
        ["V", "S", "DF"], CLOSE, {"type": "creature", "count": 1, "filter": "living"}, hours(),
        save("will", "negates", harmless=True), True,
        [mod("chosen-weapon-attack", "min(5, floor(level / 4))", "enhancement", note="one natural weapon"),
         mod("chosen-weapon-damage", "min(5, floor(level / 4))", "enhancement", note="one natural weapon"),
         rule("all-natural-weapons", "Or +1 enhancement to all its natural weapons, whatever your caster level")],
        "One natural weapon gets +1 enhancement on attack and damage per four caster levels (max +5)."),
    "poison": record(
        ["V", "S", "DF"], TOUCH, {"type": "creature", "count": 1, "filter": "living"}, INSTANT,
        save("fortitude", "negates"), True,
        [{"type": "ability-damage", "stat": "con", "value": "1d3", "attack": "melee-touch", "repeats": "every-round",
          "duration": {"unit": "rounds", "value": 6}},
         rule("save-each-round", "A Fortitude save each round negates that round's damage and ends the poison")],
        "Melee touch: 1d3 Con damage each round for 6 rounds; a Fortitude save each round ends it."),
    "sleet-storm": record(
        ["V", "S", "M/DF"], LONG, {"type": "area", "who": "all", "count": "all",
                                   "originalForm": "8-hex-radius cylinder, 4 hexes high"},
        rounds(), None, False,
        [rule("blocks-sight", "No sight, darkvision included, within the area"),
         rule("icy-ground", "Acrobatics DC 10 to move at half speed; failure: no movement; failure by 5 or more: falls",
              dc=10),
         rule("extinguishes-flames", "Puts out torches and small fires")],
        "Sleet blocks all sight in a wide area and makes the ground icy (Acrobatics DC 10 to move).", ["cold"],
        subschool="creation"),
    "water-breathing": record(
        ["V", "S", "M/DF"], TOUCH, {"type": "creatures", "max": "level", "filter": "living",
                                    "note": "any number touched; the duration is divided among them"},
        hours("2 * level"), save("will", "negates", harmless=True), True,
        [rule("water-breathing", "Breathes water freely and can still breathe air")],
        "Creatures touched breathe water; 2 hours per level shared among them."),
    "dominate-animal": record(
        "VS", CLOSE, {"type": "creature", "count": 1, "filter": "animal"}, rounds(), save("will", "negates"), True,
        [rule("dominated", "Obeys simple mental commands (attack, run, fetch); a new command is a move action; refuses "
                           "self-destructive orders, such as attacking a creature two sizes larger")],
        "One animal obeys your simple silent commands.", ["mind-affecting"], casting="1-round",
        subschool="compulsion"),
    "arcane-sight": record(
        "VS", PERSONAL, SELF, minutes(dismissible=True), None, False,
        [rule("sees-magic", "Sees magical auras within 24 hexes and their power, without concentrating", radius=24),
         rule("identifies-school", "Spellcraft DC 15 + spell level (15 + half caster level for other effects) names "
                                   "the school of an aura in sight"),
         rule("reads-casters", "A standard action reveals whether a creature casts spells, arcane or divine, and its "
                               "strongest one")],
        "You see magical auras within 24 hexes and can identify their schools."),
    "summon-monster-iii": dict(
        COMMON, targets={"type": "effect", "name": "one or more summoned creatures"},
        effects=[{"type": "summon", "options": [{"count": 1, "creatures": creatures(LEVEL_3)},
                                                {"count": "1d3", "creatures": creatures(LEVEL_2)},
                                                {"count": "1d4+1", "creatures": FIRST}]},
                 TEMPLATES, LIMITS, DESCRIPTOR],
        text="Summons one 3rd-level creature, 1d3 of one kind from the 2nd-level list, or 1d4+1 from the 1st-level "
             "list, for 1 round per level."),
    "glyph-of-warding": record(
        "VSM", TOUCH, {"type": "object", "count": 1, "note": "an object, or an area of up to 5 square feet per level"},
        {"unit": "permanent", "dischargeable": True}, save("reflex", "half"), True,
        [{"type": "damage", "dice": "1d8", "diceCount": "min(5, floor(level / 2))",
          "damageTypeChoice": ["acid", "cold", "electricity", "fire", "sonic"],
          "area": "the intruder and everything within 1 hex"},
         rule("spell-glyph", "Or stores a harmful spell of 3rd level or lower that you know, triggered by the intruder"),
         rule("trigger", "Set off by a creature that does not meet the conditions you set (password, creature type, "
                         "alignment...); not by class, Hit Dice or level"),
         rule("found-and-disabled", "Anyone can find it with Perception; only trapfinding can disable it")],
        "A warded object blasts an intruder for 1d8 per two levels (max 5d8) of a chosen energy, or casts a stored "
        "spell.", casting="10-minute", materialComponentCp=20000),
}

if __name__ == "__main__":
    with open(PATH, encoding="utf-8") as f:
        data = json.load(f)
    by_id = {s["id"]: s for s in data["spells"]}
    for sid, rec in RECORDS.items():
        by_id[sid].update(rec)
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"spells: {sum(s.get('detail') == 'full' for s in data['spells'])} full records (+{len(RECORDS)} in this batch)")
