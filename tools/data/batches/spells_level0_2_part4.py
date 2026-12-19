"""Block I-D, part 4: full records for the last 20 1st-level spells (mask dweomer to ventriloquism), verified
19-12-2026 on legacy.aonprd.com/coreRulebook/spells/<name>.html and advancedPlayersGuide/spells/<name>.html.
"Functions like" spells take the missing lines from the spell they name: protection from evil (protection from chaos,
good, law), invisibility (vanish). Distances in hexes: 20 ft. = 4, 30 ft. = 6, 120 ft. = 24, 10-ft. cube = 2 hexes on
a side, 15 ft. speed = 3."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spells_level3_part1 import (CLOSE, LONG, PATH, TOUCH, hours, minutes, mod, record, rounds, rule,  # noqa: E402
                                 save)

SELF = {"type": "self"}
PERSONAL = {"type": "personal"}
HARMLESS = save("will", "negates", harmless=True)
ONE_TOUCHED = {"type": "creature", "count": 1}


def protection(alignment, against, descriptor):
    return record(
        ["V", "S", "M/DF"], TOUCH, ONE_TOUCHED, minutes(dismissible=True), HARMLESS, False,
        [mod("ac", 2, "deflection", when=f"vs-{against}-creatures"),
         mod("saves", 2, "resistance", when=f"vs-{against}-creatures"),
         rule("protection-from-mental-control", f"A new save against control by {against} creatures"),
         rule(f"wards-off-{against}-summoned", f"{against.capitalize()} summoned creatures cannot touch the target")],
        f"+2 deflection AC and +2 resistance on saves against {against} creatures; blocks their mental control and "
        f"summons.", descriptors=[descriptor])


RECORDS = {
    "mask-dweomer": record(
        ["V", "S", "M"], TOUCH, {"type": "creature-or-object", "count": 1}, {"unit": "days", "value": "level",
                                                                           "dismissible": True}, None, False,
        [rule("hide-spell", "One spell effect on the target that you cast or perceived, and this spell, are hidden from "
                            "detect magic; arcane sight needs a Will save to see them; analyze dweomer reveals both")],
        "Hides one spell effect on a creature or object from detect magic.", subschool="glamer"),
    "mount": record(
        ["V", "S", "M"], CLOSE, {"type": "effect", "name": "one light horse or pony with bit, bridle and saddle"},
        hours("2 * level", dismissible=True), None, False,
        [{"type": "summon", "options": [{"count": 1, "creatures": [{"id": "horse"}, {"id": "pony"}]}],
          "note": "a light horse (horse) or a pony, serving willingly"}],
        "Summons a light horse or pony with saddle and bridle for 2 hours per level.",
        casting="1-round", subschool="summoning"),
    "negate-aroma": record(
        ["V", "S", "M/DF"], CLOSE, {"type": "creature-or-object", "count": "level"}, hours(dismissible=True),
        save("fortitude", "negates"), True,
        [rule("no-scent", "Targets have no odor: they cannot be tracked or pinpointed by scent and lose stench and "
                          "similar abilities; dousing in a pungent substance suppresses it")],
        "One creature or object per level loses its smell and cannot be tracked by scent."),
    "obscure-object": record(
        ["V", "S", "M/DF"], TOUCH, {"type": "object", "count": 1, "maxWeightLb": "100 * level"},
        {"unit": "hours", "value": 8, "dismissible": True}, save("will", "negates", object=True), True,
        [rule("anti-scrying", "Scrying aimed at the object fails; scrying of its surroundings does not perceive it")],
        "Hides an object of up to 100 lb. per level from scrying for 8 hours."),
    "obscuring-mist": record(
        ["V", "S"], {"type": "fixed", "hexes": 4}, {"type": "effect", "name": "4-hex-radius cloud around you, 4 hexes "
                                                                          "high"},
        minutes(dismissible=True), None, False,
        [rule("fog", "Blocks sight beyond 1 hex: concealment at 1 hex, total concealment farther"),
         rule("dispersal", "Moderate wind disperses it in 4 rounds, strong wind in 1; fire spells burn it away in their "
                           "area; no effect underwater")],
        "A 4-hex cloud around you: concealment at 1 hex, total concealment beyond.", subschool="creation"),
    "pass-without-trace": record(
        ["V", "S", "DF"], TOUCH, {"type": "creatures", "count": "level"}, hours(dismissible=True), HARMLESS, True,
        [rule("no-trail", "No footprints or scent: nonmagical tracking is impossible")],
        "One creature per level leaves no tracks or scent."),
    "produce-flame": record(
        ["V", "S"], {"type": "fixed", "hexes": 0}, {"type": "effect", "name": "flame in your palm"},
        minutes(dismissible=True), None, True,
        [{"type": "damage", "dice": "1d6", "bonus": "min(5, level)", "damageType": "fire", "attack": "melee-touch"},
         rule("thrown", "Or a ranged touch up to 24 hexes, no range penalty, same damage; a new flame appears",
              rangeHexes=24),
         rule("duration-cost", "Each attack takes 1 minute off the duration"),
         rule("light", "Sheds torch light; no effect underwater")],
        "A flame in your hand: touch or throw up to 24 hexes for 1d6 + level fire (max +5).", descriptors=["fire"]),
    "protection-from-chaos": protection("chaotic", "chaotic", "lawful"),
    "protection-from-good": protection("good", "good", "evil"),
    "protection-from-law": protection("lawful", "lawful", "chaotic"),
    "reduce-person": record(
        ["V", "S", "M"], CLOSE, {"type": "creature", "count": 1, "filter": "humanoid"}, minutes(dismissible=True),
        save("fortitude", "negates"), True,
        [rule("size-change", "One size category smaller, gear included; weapons deal smaller damage", sizeSteps=-1),
         mod("dex", 2, "size"), mod("str", -2, "size"), mod("attack", 1, "size"), mod("ac", 1, "size"),
         rule("counters", spell="enlarge-person")],
        "A humanoid shrinks one size: +2 Dex, -2 Str, +1 attack and AC.", casting="1-round"),
    "shillelagh": record(
        ["V", "S", "DF"], TOUCH, {"type": "object", "count": 1, "filter": "nonmagical oak club or quarterstaff"},
        minutes(), save("will", "negates", object=True), True,
        [mod("attack", 1, "enhancement", when="you-wield-it"), mod("weapon-damage", 1, "enhancement", when="you-wield-it"),
         rule("bigger-damage", "Damage as two sizes larger: Small 1d8, Medium 2d6, Large 3d6 (plus the +1); both ends of "
                               "a quarterstaff", damageBySize={"small": "1d8", "medium": "2d6", "large": "3d6"})],
        "An oak club or staff gains +1 and deals damage as two sizes larger (2d6 for Medium)."),
    "silent-image": record(
        ["V", "S", "F"], LONG, {"type": "effect", "name": "visual figment", "cubes": "4 + level", "cubeHexes": 2},
        {"unit": "concentration"}, save("will", "disbelief", onlyIfInteracted=True), False,
        [rule("figment", "A visual illusion of an object, creature or force, without sound, smell, texture or "
                         "temperature; you can move it within the area")],
        "A moving visual illusion, without sound or smell, as long as you concentrate.", subschool="figment"),
    "speak-with-animals": record(
        ["V", "S"], PERSONAL, SELF, minutes(), None, False,
        [rule("speak", "You question animals and understand them; it does not make them friendlier")],
        "You can talk with animals; they are no friendlier than usual."),
    "stone-fist": record(
        ["V", "S", "M"], PERSONAL, SELF, minutes(dismissible=True), None, False,
        [rule("stone-fists", "Unarmed strikes do not provoke, deal 1d6 lethal bludgeoning (1d4 if Small) and ignore "
                             "hardness below 8", damage="1d6", damageSmall="1d4", ignoreHardnessBelow=8),
         rule("vulnerable", "Stone to flesh ends it; transmute rock to mud ends it and deals 4d6")],
        "Your fists turn to stone: 1d6 lethal unarmed strikes that do not provoke.", descriptors=["earth"]),
    "touch-of-the-sea": record(
        ["V", "S", "M"], TOUCH, ONE_TOUCHED, minutes(), save("fortitude", "negates", harmless=True), True,
        [rule("swim-speed", "Swim speed 6 hexes; can take 10 on Swim and run while swimming straight; no water "
                            "breathing", hexes=6),
         mod("swim", 8, "racial")],
        "Swim speed 6 hexes and +8 on Swim checks."),
    "undetectable-alignment": record(
        ["V", "S"], CLOSE, {"type": "creature-or-object", "count": 1}, {"unit": "hours", "value": 24},
        save("will", "negates", onlyFor="object"), True,
        [rule("hidden-alignment", "Its alignment is hidden from all divinations")],
        "Hides a creature's or object's alignment from divination for 24 hours."),
    "unseen-servant": record(
        ["V", "S", "M"], CLOSE, {"type": "effect", "name": "invisible, mindless, shapeless servant"}, hours(), None,
        False,
        [rule("servant", "Does one simple task at a time (fetch, open, clean, mend); Strength 2: lifts 20 lb., drags "
                         "100 lb.; speed 3 hexes; no attacks; no skill check above DC 10",
              strength=2, speedHexes=3),
         rule("dissipates", "6 damage from area attacks ends it; it vanishes outside your range")],
        "An invisible servant does simple chores; it lifts 20 lb. and cannot fight."),
    "vanish": record(
        ["V", "S"], TOUCH, ONE_TOUCHED, rounds("min(5, level)", dismissible=True), HARMLESS, True,
        [{"type": "condition", "id": "invisible"},
         rule("ends-if-it-attacks", "Ends if the target attacks a creature")],
        "The target turns invisible for 1 round per level (max 5) or until it attacks.", subschool="glamer"),
    "ventriloquism": record(
        ["V", "F"], CLOSE, {"type": "effect", "name": "intelligible sound, usually speech"}, minutes(dismissible=True),
        save("will", "disbelief", onlyIfInteracted=True), False,
        [rule("throw-voice", "Your voice or vocal sounds seem to come from another place, in any language you know")],
        "Your voice seems to come from somewhere else.", subschool="figment"),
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
