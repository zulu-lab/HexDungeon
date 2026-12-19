"""Block I-D, part 7: full records for 21 2nd-level spells (levitate to snare) that were still index records,
verified 19-12-2026 on legacy.aonprd.com/coreRulebook/spells/<name>.html and advancedPlayersGuide/spells/<name>.html.
"Functions like" spells take the missing lines from the spell they name: mending (make whole: 10 minutes, V S,
instantaneous, Will negates harmless object, SR yes), silent image (minor image), reduce person (reduce animal), owl's
wisdom as the other ability boosts of part 6. Distances in hexes: 1 = 5 ft., 4 = 20 ft. (20 ft. per round), 6 = 30 ft.,
24 = 120 ft., 10 = 50 ft., 4-hex radius = 20 ft."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spells_level3_part1 import (CLOSE, INSTANT, LONG, MEDIUM, PATH, TOUCH, hours, minutes, mod, record,  # noqa: E402
                                 rounds, rule, save)
from spells_level0_2_part6 import ability_boost  # noqa: E402

SELF = {"type": "self"}
PERSONAL = {"type": "personal"}
ONE_TOUCHED = {"type": "creature", "count": 1}
HARMLESS = save("will", "negates", harmless=True)

RECORDS = {
    "levitate": record(
        ["V", "S", "F"], CLOSE, {"type": "creature-or-object", "count": 1, "maxWeightLb": "100 * level",
                                 "note": "you, a willing creature or an unattended object"},
        minutes(dismissible=True), None, False,
        [rule("levitate", "Move action: move the subject up or down up to 4 hexes a round; sideways only by pushing off "
                          "surfaces (about half speed)", hexesPerRound=4, action="move"),
         rule("attack-penalty", "Attacking while levitating: -1, -2... up to -5 cumulative; a full round of steadying "
                                "resets it to -1")],
        "Moves you, a willing creature or an object up or down 4 hexes a round."),
    "locate-object": record(
        ["V", "S", "F/DF"], LONG, {"type": "area", "originalForm": "circle centered on you, radius = long range"},
        minutes(), None, False,
        [rule("locate", "Direction of a well-known or clearly visualized object (the nearest of a kind, or one unique "
                        "item you have seen); not creatures; blocked by thin lead; fooled by polymorph any object and "
                        "nondetection")],
        "Senses the direction of a known object or the nearest of a kind within long range."),
    "make-whole": record(
        ["V", "S"], CLOSE, {"type": "creature-or-object", "count": 1,
                            "filter": "object up to 10 cu. ft. per level, or a construct of any size"}, INSTANT,
        save("will", "negates", harmless=True, object=True), True,
        [{"type": "heal", "dice": "1d6", "diceCount": "min(5, level)", "targets": "object-or-construct",
          "ignoresMagicImmunity": True},
         rule("magic-items", "Restores a destroyed magic item's magic if your caster level is at least twice its own; "
                             "not items with charges or single-use items")],
        "Repairs 1d6 per level (max 5d6) on an object or construct.", casting="10-minute"),
    "minor-image": record(
        ["V", "S", "F"], LONG, {"type": "effect", "name": "figment with minor sounds", "cubes": "4 + level",
                                "cubeHexes": 2},
        {"unit": "concentration", "afterConcentration": rounds(2)}, save("will", "disbelief", onlyIfInteracted=True),
        False,
        [rule("figment", "A visual illusion with minor sounds but no understandable speech; you can move it")],
        "A moving illusion with minor sounds, as long as you concentrate plus 2 rounds.", subschool="figment"),
    "misdirection": record(
        ["V", "S"], CLOSE, {"type": "creature-or-object", "count": 1, "maxSizeHexes": 2}, hours(),
        save("will", "negates", note="only the caster of a detection spell, to see through it"), False,
        [rule("false-aura", "Detection spells (detect evil, detect magic, discern lies) read the subject as another "
                            "object you choose in range; not augury, detect thoughts or clairaudience")],
        "Detection spells read the subject as another object you choose.", subschool="glamer"),
    "owls-wisdom": ability_boost("wis", "Wisdom"),
    "perceive-cues": record(
        ["V", "S", "M"], PERSONAL, SELF, minutes("10 * level"), None, False,
        [mod("perception", 5, "competence"), mod("sense-motive", 5, "competence")],
        "+5 competence on Perception and Sense Motive."),
    "phantom-trap": record(
        ["V", "S", "M"], TOUCH, {"type": "object", "count": 1, "filter": "lock or small mechanism"},
        {"unit": "permanent", "dismissible": True}, None, False,
        [rule("fake-trap", "The mechanism seems trapped to anyone looking for traps; nothing happens if sprung; fails "
                           "within 10 hexes of another phantom trap", materialCostCp=5000)],
        "Makes a lock look trapped to anyone searching for traps (50 gp of dust).", subschool="glamer"),
    "pox-pustules": record(
        ["V", "S", "M"], CLOSE, {"type": "creature", "count": 1}, minutes(), save("fortitude", "negates"), True,
        [{"type": "condition", "id": "sickened"}, mod("dex", -4, "penalty"),
         rule("scratch", "Move action: no sickened until its next turn (the Dexterity penalty stays)")],
        "The target is sickened and takes -4 Dex; scratching suppresses the sickness for a round."),
    "protection-from-energy": record(
        ["V", "S", "DF"], TOUCH, ONE_TOUCHED, minutes("10 * level", note="or until discharged"),
        save("fortitude", "negates", harmless=True), True,
        [rule("absorb-energy", "Immunity to one energy (acid, cold, electricity, fire or sonic) until it absorbs 12 "
                               "damage per level (max 120); used up before resist energy",
              absorb="min(120, 12 * level)", choose=["acid", "cold", "electricity", "fire", "sonic"])],
        "Absorbs 12 damage per level (max 120) of one energy type."),
    "pyrotechnics": record(
        ["V", "S", "M"], LONG, {"type": "object", "count": 1, "filter": "fire source up to a 4-hex cube"},
        rounds("1d4+1", note="smoke: 1 round per level, its penalties last 1d4+1 rounds after"),
        save("will", "negates", note="fireworks; Fortitude negates the smoke"), True,
        [rule("extinguish", "The fire goes out (not magical fire); a fire creature as source takes 1 damage per level"),
         {"type": "condition", "id": "blinded", "duration": {"unit": "rounds", "value": "1d4+1"},
          "when": "fireworks-within-24-hexes-in-sight", "save": "will-negates"},
         rule("smoke", "Or a 4-hex cloud blocking all sight for 1 round per level: -4 Str and Dex (Fortitude negates; "
                       "no spell resistance)", radiusHexes=4)],
        "Turns a fire into blinding fireworks (Will) or a choking 4-hex smoke cloud (-4 Str and Dex)."),
    "rage": record(
        ["V", "S"], MEDIUM, {"type": "creatures", "count": "max(1, floor(level / 3))", "filter": "willing living",
                             "maxDistanceBetweenTargets": 6},
        {"unit": "concentration", "afterConcentration": rounds(), "dismissible": True}, None, True,
        [mod("str", 2, "morale"), mod("con", 2, "morale"), mod("will", 1, "morale"), mod("ac", -2, "penalty"),
         rule("as-barbarian-rage", "Otherwise as a barbarian's rage, but no fatigue afterwards")],
        "Willing allies rage: +2 Str and Con, +1 Will, -2 AC, without fatigue afterwards.",
        descriptors=["mind-affecting"], subschool="compulsion"),
    "reduce-animal": record(
        ["V", "S"], TOUCH, {"type": "creature", "count": 1, "filter": "willing animal, Small to Huge"},
        hours(dismissible=True), None, False,
        [rule("size-change", "One size category smaller; natural attacks deal smaller damage", sizeSteps=-1),
         mod("dex", 2, "size"), mod("str", -2, "size"), mod("attack", 1, "size"), mod("ac", 1, "size")],
        "A willing animal shrinks one size: +2 Dex, -2 Str, +1 attack and AC."),
    "remove-paralysis": record(
        ["V", "S"], CLOSE, {"type": "creatures", "count": 4, "maxDistanceBetweenTargets": 6}, INSTANT, HARMLESS, True,
        [rule("cure-paralysis", "Ends paralysis and staggering magic: one creature at once; two get a new save at +4; "
                                "three or four a new save at +2", bonusByTargets={"2": 4, "3": 2, "4": 2})],
        "Ends paralysis on one creature, or grants new saves (+4 for two, +2 for up to four).",
        subschool="healing"),
    "rope-trick": record(
        ["V", "S", "M"], TOUCH, {"type": "object", "count": 1, "filter": "rope 5 to 30 ft. long"},
        hours(dismissible=True), None, False,
        [rule("extradimensional-space", "The rope rises to a hidden space for up to 8 creatures, out of reach of spells "
                                        "that do not cross planes; a 3 by 5 ft. window looks out; the rope holds 16,000 "
                                        "lb.; everything drops out when it ends", capacity=8)],
        "A rope leads to a hidden extradimensional space for up to 8 creatures."),
    "see-invisibility": record(
        ["V", "S", "M"], PERSONAL, SELF, minutes("10 * level", dismissible=True), None, False,
        [rule("see-invisible", "You see invisible and ethereal creatures and objects as translucent shapes; not "
                               "illusions or hidden creatures")],
        "You see invisible and ethereal creatures and objects."),
    "shatter": record(
        ["V", "S", "M/DF"], CLOSE, {"type": "area-or-object", "originalForm": "1-hex-radius spread",
                                    "alternative": "one solid object or one crystalline creature"}, INSTANT,
        save("will", "negates", object=True, note="Fortitude half for a crystalline creature"), True,
        [rule("area", "Destroys unattended nonmagical glass, crystal, ceramic or porcelain objects up to 1 lb. per level "
                      "within 1 hex"),
         rule("object", "Or sunders one nonmagical solid object up to 10 lb. per level"),
         {"type": "damage", "dice": "1d6", "diceCount": "min(10, level)", "damageType": "sonic",
          "targets": "crystalline-creature", "save": "fortitude-half"}],
        "Shatters glass objects nearby, one object, or a crystalline creature (1d6 sonic per level).",
        descriptors=["sonic"]),
    "shield-other": record(
        ["V", "S", "F"], CLOSE, {"type": "creature", "count": 1}, hours(dismissible=True), HARMLESS, True,
        [mod("ac", 1, "deflection"), mod("saves", 1, "resistance"),
         rule("share-damage", "The target takes half the hit point damage it suffers and you take the rest; ends if you "
                              "move out of range of each other", focusCostCp=5000)],
        "The target gets +1 AC and saves and takes half damage; you take the other half."),
    "silence": record(
        ["V", "S"], LONG, {"type": "area", "originalForm": "4-hex-radius emanation on a creature, object or point"},
        rounds(dismissible=True), save("will", "negates", note="only an unwilling creature or attended object"), True,
        [rule("silence", "No sound in or through the area: no talking, no spells with verbal components; immunity to "
                         "sonic and language-dependent effects"),
         rule("mobile", "On a creature or mobile object it moves with it")],
        "A 4-hex sphere of silence: no sound, no verbal spells, immune to sonic effects.",
        casting="1-round", subschool="glamer"),
    "slipstream": record(
        ["V", "S", "M/DF"], TOUCH, ONE_TOUCHED, minutes("10 * level", dismissible=True),
        save("reflex", "negates", harmless=True), False,
        [rule("wave", "Speed +2 hexes on level ground, +4 downhill, none uphill; swim speed +4 hexes (or swim 4 hexes)",
              level=2, downhill=4, swim=4)],
        "A wave carries the target: +2 hexes of speed (+4 downhill) and swim 4 hexes.",
        descriptors=["water"], subschool="creation"),
    "snare": record(
        ["V", "S", "DF"], TOUCH, {"type": "object", "count": 1, "filter": "nonmagical vine, rope or thong loop",
                                  "diameterFeet": "2 + 2 * level"},
        {"unit": "permanent", "untilDischarged": True}, None, False,
        [rule("trap", "Perception DC 23 to find (trapfinding); a creature stepping in is caught: lifted by a nearby tree "
                      "for 1d6 damage, or entangled", perceptionDc=23),
         {"type": "condition", "id": "entangled", "escape": {"escapeArtistDc": 23, "strDc": 23,
                                                             "action": "full-round"}},
         rule("cord", "AC 7, 5 hit points; escaping breaks it")],
        "A hidden snare catches a creature (DC 23 to find and to escape).", casting="3-round"),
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
