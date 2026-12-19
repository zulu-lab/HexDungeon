"""Block I-D, part 2: full records for 28 1st-level spells (alarm to detect undead) that were still index records,
verified 19-12-2026 on legacy.aonprd.com/coreRulebook/spells/<name>.html, advancedPlayersGuide/spells/<name>.html and
ultimateMagic/spells/corrosiveTouch.html. Lesser confusion is on confusion.html. "Functions like" spells take the
missing lines from the spell they name: charm person (charm animal), detect evil (detect chaos, good, law). Distances in
hexes: 5 ft. = 1, 20 ft. = 4, 30 ft. = 6, 60 ft. = 12, 180 ft. = 36, long range as spells_level3_part1.py."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spells_level3_part1 import (CLOSE, INSTANT, LONG, MEDIUM, PATH, TOUCH, hours, minutes, mod, record,  # noqa: E402
                                 rounds, rule, save)

SELF = {"type": "self"}
PERSONAL = {"type": "personal"}
CONE_12 = {"type": "fixed", "hexes": 12}
CONE_AREA = {"type": "area", "originalForm": "12-hex cone"}
BLOCKED = "1 ft. of stone, 1 in. of common metal, a thin sheet of lead or 3 ft. of wood or dirt block it"
OBJECT_SAVE = save("will", "negates", object=True)


def concentration(max_):
    return {"unit": "concentration", "max": max_, "dismissible": True}


def study(rounds_):
    return rule("study", "Information by rounds of study: " + "; ".join(rounds_) + "; you can turn to a new area each "
                                                                                    "round; " + BLOCKED)


AURA_TABLE = {"creature": {"faint": "5-10", "moderate": "11-25", "strong": "26-50", "overwhelming": "51+"},
              "undead": {"faint": "2 or lower", "moderate": "3-8", "strong": "9-20", "overwhelming": "21+"},
              "outsider": {"faint": "1 or lower", "moderate": "2-4", "strong": "5-10", "overwhelming": "11+"},
              "cleric-or-paladin-levels": {"faint": "1", "moderate": "2-4", "strong": "5-10", "overwhelming": "11+"},
              "magic-item-or-spell-caster-level": {"faint": "6-10", "moderate": "11-15", "strong": "16-20",
                                                   "overwhelming": "21+"}}


def detect_alignment(alignment, opposite):
    return record(
        ["V", "S", "DF"], CONE_12, CONE_AREA, concentration(minutes("10 * level")), None, False,
        [study(["1st presence", "2nd number of auras and the strongest", "3rd power and location of each"]),
         rule("aura-power", f"Aura power of {alignment} creatures, clerics or paladins of {alignment} deities, "
                            f"{alignment} spells and items", table=AURA_TABLE),
         {"type": "condition", "id": "stunned", "duration": {"unit": "rounds", "value": 1},
          "when": f"you-are-{opposite}-and-the-aura-is-overwhelming-with-hd-at-least-twice-your-level"}],
        f"Senses {alignment} auras in a 12-hex cone: presence, number and strongest, then each one's power and place.")


CHARM_RULES = [rule("friendly", "The target sees you as a trusted friend (attitude friendly); +5 on its save if you or "
                                "your allies threaten or attack it", saveBonus=5),
               rule("orders", "To make it do what it wouldn't, win an opposed Charisma check (no retry); never suicidal "
                              "or obviously harmful orders; a threat from you or your allies ends the spell")]

RECORDS = {
    "alarm": record(
        ["V", "S", "F/DF"], CLOSE, {"type": "area", "originalForm": "4-hex-radius emanation centered on a point"},
        hours("2 * level", dismissible=True), None, False,
        [rule("ward", "A Tiny or larger creature entering or touching the area sets it off unless it speaks the "
                      "password; ethereal and astral creatures do not"),
         rule("mental-or-audible", "Mental: a ping wakes you within 1 mile; audible: a hand bell heard within 12 hexes "
                                   "(36 in quiet, -2 per closed door, -4 per wall) for 1 round",
              mentalRangeMiles=1, audibleHexes=12)],
        "Wards a 4-hex radius: anyone entering without the password sets off a mental or audible alarm."),
    "alter-winds": record(
        ["V", "S"], TOUCH, {"type": "area", "originalForm": "2-hex-radius immobile emanation"}, hours(),
        save("will", "negates"), True,
        [rule("wind-step", "Natural winds in the area grow or drop one step; no effect on magical wind",
              maxWindByLevel={"1": "light", "4": "moderate", "10": "strong", "16": "severe"})],
        "Raises or lowers natural wind one step in a 2-hex radius, up to light (moderate at 4th).",
        descriptors=["air"], casting="1-minute"),
    "animal-messenger": record(
        ["V", "S", "M"], CLOSE, {"type": "creature", "count": 1, "filter": "Tiny animal, not tamed or trained"},
        {"unit": "days", "value": "level"}, None, True,
        [rule("messenger", "The animal carries a small item or note to a well-known place or landmark you name and waits "
                           "there until the spell ends; anyone can take what it carries")],
        "A Tiny animal carries a note to a place you know and waits there for a day per level.",
        descriptors=["mind-affecting"], casting="1-minute", subschool="compulsion"),
    "animate-rope": record(
        ["V", "S"], MEDIUM, {"type": "object", "count": 1, "filter": "rope-like, nonliving, not carried",
                             "maxLengthFeet": "50 + 5 * level"}, rounds(), None, False,
        [rule("commands", "Move action: coil, loop, tie and knot or the reverse; it must be thrown within 1 ft. of the "
                          "target (ranged touch, range increment 2 hexes)", action="move"),
         {"type": "condition", "id": "entangled", "save": "reflex-negates",
          "escape": {"escapeArtistDc": 20, "burstStrDc": 23}},
         rule("bound-caster", "An entangled caster needs concentration DC 15 + spell level")],
        "A rope obeys simple commands: thrown within 1 ft. of a foe, it entangles it (Reflex negates)."),
    "ant-haul": record(
        ["V", "S", "M/DF"], TOUCH, {"type": "creature", "count": 1}, hours("2 * level"),
        save("fortitude", "negates", harmless=True), True,
        [rule("carrying-capacity", "Carrying capacity triples; armor penalties unchanged", multiplier=3)],
        "Triples a creature's carrying capacity for 2 hours per level."),
    "beguiling-gift": record(
        ["V", "S", "F"], {"type": "fixed", "hexes": 1}, {"type": "creature", "count": 1, "filter": "adjacent"},
        rounds(1), save("will", "negates"), True,
        [rule("accept-gift", "The target takes the offered object at once, dropping something if needed, and on its next "
                             "turn eats, drinks, wears or wields it")],
        "An adjacent creature takes your gift and uses it on its next turn (eats, drinks, wears or wields it).",
        descriptors=["mind-affecting"], subschool="compulsion"),
    "bless-water": record(
        ["V", "S", "M"], TOUCH, {"type": "object", "count": 1, "filter": "flask of water"}, INSTANT, OBJECT_SAVE, True,
        [rule("holy-water", "The flask becomes holy water", materialCostCp=2500)],
        "Turns a flask of water into holy water (25 gp of silver).", descriptors=["good"], casting="1-minute"),
    "bless-weapon": record(
        ["V", "S"], TOUCH, {"type": "object", "count": 1, "filter": "weapon (or individual arrows or bolts)"},
        minutes(), None, False,
        [rule("good-aligned", "The weapon is good-aligned and counts as +1 against evil creatures' DR and evil "
                              "incorporeal creatures"),
         rule("auto-critical", "Against evil foes every threat is a critical hit (not with keen or similar)")],
        "A weapon becomes good-aligned; against evil foes every threat is a critical hit."),
    "bombers-eye": record(
        ["S"], PERSONAL, SELF, rounds(), None, False,
        [rule("thrown-range", "Thrown weapons gain 2 hexes of range", hexes=2),
         mod("attack", 1, "insight", when="thrown-weapon")],
        "Thrown weapons gain 2 hexes of range and +1 insight on attacks."),
    "calm-animals": record(
        ["V", "S"], CLOSE, {"type": "creatures", "totalHitDice": "2d4 + level", "filter": "animals of one kind, Int 1-2",
                            "maxDistanceBetweenTargets": 6}, minutes(), save("will", "negates"), True,
        [rule("calm", "They stay where they are and neither attack nor flee, defending normally; any threat ends it")],
        "Up to 2d4 + level HD of animals of one kind stay calm, neither attacking nor fleeing.",
        descriptors=["mind-affecting"], subschool="compulsion"),
    "cause-fear": record(
        ["V", "S"], CLOSE, {"type": "creature", "count": 1, "filter": "living, 5 HD or fewer"},
        rounds("1d4", note="1 round on a successful save"), save("will", "partial"), True,
        [{"type": "condition", "id": "frightened"},
         {"type": "condition", "id": "shaken", "duration": {"unit": "rounds", "value": 1}, "when": "successful-save"},
         rule("counters", spell="remove-fear")],
        "A living creature of 5 HD or less is frightened for 1d4 rounds (shaken 1 round on a save).",
        descriptors=["fear", "mind-affecting"]),
    "charm-animal": record(
        ["V", "S"], CLOSE, {"type": "creature", "count": 1, "filter": "animal"}, hours(), save("will", "negates"),
        True, CHARM_RULES, "An animal regards you as a trusted friend; orders against its nature need a Charisma check.",
        descriptors=["mind-affecting"], subschool="charm"),
    "charm-person": record(
        ["V", "S"], CLOSE, {"type": "creature", "count": 1, "filter": "humanoid"}, hours(), save("will", "negates"),
        True, CHARM_RULES,
        "A humanoid regards you as a trusted friend; orders against its nature need a Charisma check.",
        descriptors=["mind-affecting"], subschool="charm"),
    "comprehend-languages": record(
        ["V", "S", "M/DF"], PERSONAL, SELF, minutes("10 * level"), None, False,
        [rule("understand", "Understand spoken languages and read writing (one page a minute), without speaking or "
                            "writing them; not magical writing, codes or warded text")],
        "You understand spoken words and read unknown writing, one page a minute."),
    "confusion-lesser": record(
        ["V", "S", "DF"], CLOSE, {"type": "creature", "count": 1, "filter": "living"}, rounds(1),
        save("will", "negates"), True, [{"type": "condition", "id": "confused"}],
        "One living creature is confused for 1 round.", descriptors=["mind-affecting"], subschool="compulsion"),
    "corrosive-touch": record(
        ["V", "S"], TOUCH, {"type": "creature-or-object", "count": 1}, INSTANT, None, True,
        [{"type": "damage", "dice": "1d4", "diceCount": "min(5, level)", "damageType": "acid", "attack": "melee-touch"}],
        "Melee touch: 1d4 acid per level (max 5d4).", descriptors=["acid"], subschool="creation"),
    "crafters-fortune": record(
        ["V", "S", "F"], CLOSE, {"type": "creature", "count": 1}, {"unit": "days", "value": "level",
                                                                   "untilDischarged": True},
        save("will", "negates", harmless=True), True,
        [mod("craft", 5, "luck", when="next-check")],
        "The target gets +5 luck on its next Craft check."),
    "curse-water": record(
        ["V", "S", "M"], TOUCH, {"type": "object", "count": 1, "filter": "flask of water"}, INSTANT, OBJECT_SAVE, True,
        [rule("unholy-water", "The flask becomes unholy water, harming good outsiders as holy water harms undead",
              materialCostCp=2500)],
        "Turns a flask of water into unholy water (25 gp of silver).", descriptors=["evil"], casting="1-minute"),
    "dancing-lantern": record(
        ["V", "S", "F"], TOUCH, {"type": "effect", "name": "one lantern"}, hours(dismissible=True), None, False,
        [rule("floating-lantern", "The lantern floats at your shoulder within 1 hex of you and gives its light without "
                                  "oil; it counts as in your possession", followHexes=1)],
        "A lantern floats beside you and shines without oil for an hour per level.",
        descriptors=["fire", "light"]),
    "deathwatch": record(
        ["V", "S"], {"type": "fixed", "hexes": 6}, {"type": "area", "originalForm": "6-hex cone"},
        minutes("10 * level"), None, False,
        [rule("condition-sense", "You know each creature's state: dead, fragile (3 hp or fewer), fighting off death "
                                 "(4 hp or more), healthy, undead or neither alive nor dead; sees through feigned death")],
        "You see the state of each creature in a 6-hex cone: dead, fragile, healthy, undead and so on."),
    "detect-animals-or-plants": record(
        ["V", "S"], LONG, {"type": "area", "originalForm": "cone in the direction you face"},
        concentration(minutes("10 * level")), None, False,
        [study(["1st presence of the named kind", "2nd number and the healthiest one's condition",
                "3rd condition and location of each"]),
         rule("conditions", "Normal (90% hp or more), fair (30-90%), poor (under 30%, diseased or debilitated), weak "
                            "(0 hp or fewer, crippled, or an ability at 5 or less from disease)")],
        "Finds a named kind of animal or plant in a long cone: presence, number, then each one's place."),
    "detect-chaos": detect_alignment("chaotic", "lawful"),
    "detect-evil": detect_alignment("evil", "good"),
    "detect-good": detect_alignment("good", "evil"),
    "detect-law": detect_alignment("lawful", "chaotic"),
    "detect-secret-doors": record(
        ["V", "S"], CONE_12, CONE_AREA, concentration(minutes()), None, False,
        [study(["1st presence of secret doors, compartments or caches", "2nd number and location of each",
                "each further round the mechanism or trigger of one"])],
        "Finds secret doors and caches in a 12-hex cone, then their location and trigger."),
    "detect-snares-and-pits": record(
        ["V", "S"], CONE_12, CONE_AREA, concentration(minutes("10 * level")), None, False,
        [study(["1st presence of simple pits, deadfalls, snares and natural hazards", "2nd number and location",
                "each further round the type and trigger of one"]),
         rule("limits", "Not complex or magic traps (except snare-type ones from snare) nor disarmed traps")],
        "Finds simple pits, snares, deadfalls and natural hazards in a 12-hex cone."),
    "detect-undead": record(
        ["V", "S", "M/DF"], CONE_12, CONE_AREA, concentration(minutes()), None, False,
        [study(["1st presence of undead auras", "2nd number and the strongest", "3rd strength and location of each"]),
         rule("aura-strength", "By Hit Dice: 1 or lower faint, 2-4 moderate, 5-10 strong, 11+ overwhelming; a destroyed "
                               "undead leaves a dim aura (1d6 rounds to 1d6 days)",
              table={"faint": "1 or lower", "moderate": "2-4", "strong": "5-10", "overwhelming": "11+"}),
         {"type": "condition", "id": "stunned", "duration": {"unit": "rounds", "value": 1},
          "when": "you-are-good-and-the-aura-is-overwhelming-with-hd-at-least-twice-your-level"}],
        "Senses undead in a 12-hex cone: presence, number and strongest, then each one's strength and place."),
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
