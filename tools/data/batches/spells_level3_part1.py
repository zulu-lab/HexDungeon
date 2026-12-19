"""Block I-C, part 1: full records for 25 Core Rulebook spells whose lowest level is 3rd, verified 18-12-2026 on
legacy.aonprd.com/corerulebook/spells/<name>.html. Same rules as the MVP records: ranges in hexes, level scaling
only as formulas, effects only with the primitives, an area turned into the number of enemies it usually catches
(a 3-hex cone 2, a 2- to 4-hex radius or a line 3, a burst centred on the caster or around the party: all).
A "functions like" spell takes the missing lines from the spell it names (cure/inflict light wounds, sleep,
magic weapon, protection from evil). name.it stays null: no source of the official Italian names was found."""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "data", "spells.json")
CLOSE = {"type": "close", "hexes": "5 + floor(level / 2)"}
MEDIUM = {"type": "medium", "hexes": "20 + 2 * level"}
LONG = {"type": "long", "hexes": "80 + 8 * level"}
TOUCH = {"type": "touch"}
INSTANT = {"unit": "instantaneous"}
ONE = {"type": "creature", "count": 1}


def rounds(v="level", **k):
    return dict({"unit": "rounds", "value": v}, **k)


def minutes(v="level", **k):
    return dict({"unit": "minutes", "value": v}, **k)


def hours(v="level", **k):
    return dict({"unit": "hours", "value": v}, **k)


def save(type_, outcome, **k):
    return dict({"type": type_, "outcome": outcome}, **k)


def rule(id_, text=None, **k):
    r = {"type": "rule", "id": id_}
    if text:
        r["text"] = text
    r.update(k)
    return r


def mod(stat, value, bonus_type, **k):
    return dict({"type": "modifier", "stat": stat, "value": value, "bonusType": bonus_type}, **k)


def record(components, range_, targets, duration, saving, sr, effects, text, descriptors=(), casting="standard", **k):
    r = {"castingTime": casting, "components": list(components), "range": range_, "targets": targets,
         "duration": duration, "savingThrow": saving, "spellResistance": sr, "effects": effects, "text": text,
         "descriptors": list(descriptors), "detail": "full"}
    r.update(k)
    return r


PROTECTION_FROM_EVIL = [mod("ac", 2, "deflection", when="vs-evil-creatures"),
                        mod("saves", 2, "resistance", when="vs-evil-creatures"),
                        rule("protection-from-mental-control"), rule("wards-off-evil-summoned")]

RECORDS = {
    "fireball": record(
        "VSM", LONG, {"type": "area", "who": "enemies", "count": 3, "originalForm": "4-hex-radius spread"}, INSTANT,
        save("reflex", "half"), True,
        [{"type": "damage", "dice": "1d6", "damageType": "fire", "diceCount": "min(10, level)"},
         rule("ignites-combustibles", "Sets combustibles alight and damages unattended objects in the area")],
        "1d6 fire damage per caster level (max 10d6) to every creature in the blast; Reflex half.", ["fire"]),
    "lightning-bolt": record(
        "VSM", {"type": "fixed", "hexes": 24}, {"type": "area", "who": "enemies", "count": 3,
                                               "originalForm": "24-hex line"}, INSTANT,
        save("reflex", "half"), True,
        [{"type": "damage", "dice": "1d6", "damageType": "electricity", "diceCount": "min(10, level)"},
         rule("ignites-combustibles", "Sets combustibles alight and damages objects in its path")],
        "1d6 electricity damage per caster level (max 10d6) along a line; Reflex half.", ["electricity"]),
    "haste": record(
        "VSM", CLOSE, {"type": "creatures", "max": "level", "maxDistanceBetweenTargets": 6}, rounds(),
        save("fortitude", "negates", harmless=True), True,
        [rule("extra-attack", "One extra attack at full base attack bonus when making a full attack"),
         mod("attack", 1, "untyped"), mod("ac", 1, "dodge"), mod("reflex", 1, "dodge"),
         mod("speed", 6, "enhancement", note="each movement mode, at most twice the normal speed"),
         rule("counters", spell="slow")],
        "Targets get an extra attack on a full attack, +1 on attacks, +1 dodge to AC and Reflex, +6 hexes of speed."),
    "slow": record(
        "VSM", CLOSE, {"type": "creatures", "max": "level", "maxDistanceBetweenTargets": 6}, rounds(),
        save("will", "negates"), True,
        [{"type": "condition", "id": "staggered"}, mod("attack", -1, "penalty"), mod("ac", -1, "penalty"),
         mod("reflex", -1, "penalty"), rule("half-speed", "Speed halved"), rule("counters", spell="haste")],
        "Targets are staggered, take -1 on attacks, AC and Reflex, and move at half speed."),
    "dispel-magic": record(
        "VS", MEDIUM, {"type": "creature-or-object", "count": 1}, INSTANT, None, False,
        [rule("targeted-dispel", "Dispel check 1d20 + caster level against DC 11 + each spell's caster level, "
                                 "highest first: the first spell beaten ends"),
         rule("suppresses-magic-item", "A magic item beaten by the check is nonmagical for the duration",
              duration={"unit": "rounds", "value": "1d4"}),
         rule("counterspell", "Can counter a spell being cast with a dispel check")],
        "Ends one spell on a target with a dispel check, or suppresses a magic item for 1d4 rounds."),
    "fly": record(
        "VSF", TOUCH, ONE, minutes(), save("will", "negates", harmless=True), True,
        [rule("fly-speed", hexes=12, hexesEncumbered=8, maneuverability="good",
              text="8 hexes in medium or heavy armor or with a medium or heavy load"),
         mod("fly", "floor(level / 2)", "untyped"),
         rule("safe-descent", "If the spell ends in the air, the subject floats down 12 hexes per round for 1d6 rounds")],
        "The subject flies at 12 hexes (good maneuverability) and adds half your caster level on Fly checks."),
    "cure-serious-wounds": record(
        "VS", TOUCH, ONE, INSTANT, save("will", "half", harmless=True), True,
        [{"type": "heal", "dice": "3d8", "bonus": "min(15, level)"},
         rule("reversed-on-undead", "Damages undead, Will half")],
        "Heals 3d8 + caster level (max +15); damages undead instead.", subschool="healing"),
    "inflict-serious-wounds": record(
        "VS", TOUCH, ONE, INSTANT, save("will", "half"), True,
        [{"type": "damage", "dice": "3d8", "damageType": "negative-energy", "attack": "melee-touch",
          "bonus": "min(15, level)"},
         rule("reversed-on-undead", "Heals undead instead of harming them")],
        "Melee touch: 3d8 + caster level (max +15) negative energy; Will half; heals undead."),
    "prayer": record(
        ["V", "S", "DF"], {"type": "fixed", "hexes": 8},
        {"type": "area", "who": "all", "count": "all", "originalForm": "8-hex-radius burst centered on you"},
        rounds(), None, True,
        [mod(s, 1, "luck", appliesTo="allies") for s in ("attack", "weapon-damage", "saves", "skill-checks")]
        + [mod(s, -1, "penalty", appliesTo="enemies") for s in ("attack", "weapon-damage", "saves", "skill-checks")],
        "You and your allies gain +1 luck on attacks, weapon damage, saves and skill checks; foes take -1.",
        ["mind-affecting"], subschool="compulsion"),
    "searing-light": record(
        "VS", MEDIUM, {"type": "effect", "name": "ray"}, INSTANT, None, True,
        [{"type": "damage", "dice": "1d8", "diceCount": "min(5, floor(level / 2))", "attack": "ranged-touch",
          "exceptVs": ["undead", "construct"]},
         {"type": "damage", "dice": "1d6", "diceCount": "min(10, level)", "attack": "ranged-touch", "onlyVs": "undead"},
         {"type": "damage", "dice": "1d8", "diceCount": "min(10, level)", "attack": "ranged-touch",
          "onlyVs": "undead-vulnerable-to-bright-light"},
         {"type": "damage", "dice": "1d6", "diceCount": "min(5, floor(level / 2))", "attack": "ranged-touch",
          "onlyVs": "construct"}],
        "Ray: 1d8 per two levels (max 5d8); undead 1d6 per level (max 10d6); constructs 1d6 per two levels."),
    "magic-circle-against-evil": record(
        ["V", "S", "M/DF"], TOUCH,
        {"type": "area", "who": "allies", "count": "all", "originalForm": "2-hex-radius emanation from the creature touched"},
        minutes("10 * level"), save("will", "negates", harmless=True), False,
        PROTECTION_FROM_EVIL + [rule("evil-summoned-cannot-enter", "Evil summoned creatures cannot enter the area")],
        "Everyone within 2 hexes of the creature touched gets protection from evil; evil summoned creatures stay out.",
        ["good"]),
    "stinking-cloud": record(
        "VSM", MEDIUM, {"type": "area", "who": "enemies", "count": 3, "originalForm": "4-hex-radius spread"}, rounds(),
        save("fortitude", "negates"), False,
        [{"type": "condition", "id": "nauseated", "onlyOnFailedSave": True},
         rule("lingers", "Nausea lasts while inside and 1d4+1 rounds after leaving; a creature inside saves again "
                         "each round", duration={"unit": "rounds", "value": "1d4+1"}),
         rule("concealment", "Fog: concealment within 1 hex, total concealment beyond", chance=20)],
        "A cloud nauseates living creatures that fail a Fortitude save, until 1d4+1 rounds after they leave it.",
        ["poison"], subschool="creation"),
    "deep-slumber": record(
        "VSM", CLOSE, {"type": "area", "who": "enemies", "count": 3, "totalHitDice": 10, "order": "lowest HD first",
                       "filter": "living", "originalForm": "2-hex-radius burst"},
        minutes(), save("will", "negates"), True,
        [{"type": "condition", "id": "asleep"}, rule("waking", "A hit or an ally's standard action wakes it")],
        "Like sleep, but up to 10 HD of creatures fall asleep, lowest HD first.", ["mind-affecting"],
        casting="1-round", subschool="compulsion"),
    "vampiric-touch": record(
        "VS", TOUCH, {"type": "creature", "count": 1, "filter": "living"}, INSTANT, None, True,
        [{"type": "damage", "dice": "1d6", "diceCount": "min(10, floor(level / 2))", "attack": "melee-touch"},
         {"type": "temp-hp", "equalTo": "damage-dealt", "duration": {"unit": "hours", "value": 1}},
         rule("temp-hp-limit", "No more than the target's current hit points plus its Constitution score")],
        "Melee touch: 1d6 per two levels (max 10d6); you gain that much as temporary hp for 1 hour."),
    "ray-of-exhaustion": record(
        "VSM", CLOSE, {"type": "effect", "name": "ray"}, minutes(), save("fortitude", "partial"), True,
        [{"type": "condition", "id": "exhausted", "attack": "ranged-touch", "onlyOnFailedSave": True},
         {"type": "condition", "id": "fatigued", "onlyOnSuccessfulSave": True},
         rule("already-fatigued", "A fatigued target becomes exhausted even if it saves; an exhausted one is unaffected"),
         rule("ends-with-spell", "The fatigue or exhaustion ends when the spell does")],
        "Ray: the target is exhausted, or fatigued on a Fortitude save; it ends with the spell."),
    "displacement": record(
        ["V", "M"], TOUCH, ONE, rounds(dismissible=True), save("will", "negates", harmless=True), True,
        [rule("concealment", "As total concealment, but enemies can still target the subject; true seeing negates it",
              chance=50)],
        "Attacks against the subject have a 50% miss chance.", subschool="glamer"),
    "magic-weapon-greater": record(
        ["V", "S", "M/DF"], CLOSE, {"type": "object", "count": 1, "note": "one weapon or 50 projectiles of one kind"},
        hours(), save("will", "negates", harmless=True, object=True), True,
        [mod("chosen-weapon-attack", "min(5, floor(level / 4))", "enhancement"),
         mod("chosen-weapon-damage", "min(5, floor(level / 4))", "enhancement"),
         rule("bypasses-magic-dr-only", "Overcomes only damage reduction bypassed by magic")],
        "A weapon gets +1 enhancement on attack and damage rolls per four caster levels (max +5)."),
    "magic-vestment": record(
        ["V", "S", "DF"], TOUCH, {"type": "object", "count": 1, "note": "armor or shield; clothing counts as armor"},
        hours(), save("will", "negates", harmless=True, object=True), True,
        [mod("ac", "min(5, floor(level / 4))", "enhancement", note="enhancement of the armor or shield touched")],
        "Armor or a shield gets +1 enhancement per four caster levels (max +5)."),
    "keen-edge": record(
        "VS", CLOSE, {"type": "object", "count": 1, "note": "one piercing or slashing weapon, or 50 projectiles"},
        minutes("10 * level"), save("will", "negates", harmless=True, object=True), True,
        [rule("doubles-threat-range", "Threat range doubled; does not stack with keen or Improved Critical; "
                                      "a projectile loses it after one use")],
        "Doubles the threat range of a piercing or slashing weapon."),
    "daylight": record(
        "VS", TOUCH, {"type": "object", "count": 1}, minutes("10 * level", dismissible=True), None, False,
        [rule("light", radius=12, raisedRadius=12, bright=True,
              note="bright light; one step brighter in the next 12 hexes; counters darkness of equal or lower level"),
         rule("light-sensitivity", "Creatures hurt by bright light suffer its penalties inside the radius")],
        "An object sheds bright light 12 hexes around it and raises the light one step 12 hexes farther.", ["light"]),
    "remove-curse": record(
        "VS", TOUCH, {"type": "creature-or-object", "count": 1}, INSTANT, save("will", "negates", harmless=True), True,
        [rule("removes-curses", "Caster level check (1d20 + caster level) against the DC of each curse; each success "
                                "removes it; a cursed weapon, shield or armor can then be discarded"),
         rule("counters", spell="bestow-curse")],
        "A caster level check against each curse's DC removes it."),
    "remove-disease": record(
        "VS", TOUCH, ONE, INSTANT, save("fortitude", "negates", harmless=True), True,
        [rule("cures-disease", "Caster level check (1d20 + caster level) against the DC of each disease; each success "
                               "cures it; no protection against new infection")],
        "A caster level check against each disease's DC cures it.", subschool="healing"),
    "remove-blindness-deafness": record(
        "VS", TOUCH, ONE, INSTANT, save("fortitude", "negates", harmless=True), True,
        [rule("cures", "Cures blindness or deafness (your choice), normal or magical",
              conditions=["blinded", "deafened"]),
         rule("counters", spell="blindness-deafness")],
        "Cures blindness or deafness, your choice.", subschool="healing"),
    "neutralize-poison": record(
        ["V", "S", "M/DF"], TOUCH, {"type": "creature-or-object", "count": 1}, INSTANT,
        save("will", "negates", harmless=True, object=True), True,
        [rule("neutralizes-poison", "Caster level check (1d20 + caster level) against the DC of each poison; each "
                                    "success ends it; damage already dealt stays"),
         rule("poisonous-creature", "Or a poisonous creature's or object's poison is neutralized; a creature gets a "
                                    "Will save", duration={"unit": "minutes", "value": "10 * level"})],
        "A caster level check against each poison's DC ends it, or neutralizes a creature's poison for a while.",
        subschool="healing"),
    "bestow-curse": record(
        "VS", TOUCH, ONE, {"unit": "permanent"}, save("will", "negates"), True,
        [rule("curse", attack="melee-touch",
              options={"ability-penalty": "-6 to one ability score (minimum 1)",
                       "general-penalty": "-4 on attack rolls, saves, ability checks and skill checks",
                       "lost-actions": "each turn a 50% chance to act normally, otherwise no action"}),
         rule("cannot-be-dispelled", "Only break enchantment, limited wish, miracle, remove curse or wish end it")],
        "Melee touch: a permanent curse, -6 to one ability, -4 on most rolls, or 50% chance to lose each turn."),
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
