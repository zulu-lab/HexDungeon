"""Block I-D, part 6: full records for 21 2nd-level spells (detect thoughts to hypnotic pattern) that were still index
records, verified 19-12-2026 on legacy.aonprd.com/coreRulebook/spells/<name>.html, advancedPlayersGuide/spells/<name>.html
and ultimateMagic/spells/frigidTouch.html. Hold animal works as hold person (paralyzed, a new save each round as a
full-round action) on an animal, with verbal and somatic components only. Heat metal uses the chill metal helper of
part 5. Distances in hexes: 3 = 15 ft., 12 = 60 ft., 2-hex radius = 10 ft., 4-hex radius = 20 ft."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spells_level3_part1 import (CLOSE, INSTANT, MEDIUM, PATH, TOUCH, minutes, mod, record, rounds, rule,  # noqa: E402
                                 save)
from spells_level0_2_part5 import metal  # noqa: E402

SELF = {"type": "self"}
PERSONAL = {"type": "personal"}
ONE_TOUCHED = {"type": "creature", "count": 1}
HARMLESS = save("will", "negates", harmless=True)
BLOCKED = "1 ft. of stone, 1 in. of common metal, a thin sheet of lead or 3 ft. of wood or dirt block it"


def ability_boost(stat, name):
    return record(
        ["V", "S", "M/DF"], TOUCH, ONE_TOUCHED, minutes(), HARMLESS, True,
        [mod(stat, 4, "enhancement"),
         rule("no-bonus-spells", f"Casters relying on {name} gain no bonus spells but their save DCs rise; no extra "
                                 f"skill ranks")],
        f"+4 enhancement bonus to {name}.")


RECORDS = {
    "detect-thoughts": record(
        ["V", "S", "F/DF"], {"type": "fixed", "hexes": 12}, {"type": "area", "originalForm": "12-hex cone"},
        {"unit": "concentration", "max": minutes(), "dismissible": True},
        save("will", "negates", note="only against reading surface thoughts"), False,
        [rule("study", "1st round presence of thoughts (Int 1+); 2nd number of minds and each Int score; 3rd surface "
                       "thoughts of one mind (Will negates); you can turn to a new area each round; " + BLOCKED),
         {"type": "condition", "id": "stunned", "duration": {"unit": "rounds", "value": 1},
          "when": "a-mind-has-int-26-or-more-and-10-above-yours"}],
        "Senses minds in a 12-hex cone: presence, number and Int, then surface thoughts (Will negates).",
        descriptors=["mind-affecting"]),
    "eagles-splendor": ability_boost("cha", "Charisma"),
    "elemental-touch": record(
        ["V", "S", "M"], PERSONAL, SELF, rounds(dismissible=True), save("fortitude", "negates", note="against the "
                                                                                                   "extra effect"),
        False,
        [{"type": "damage", "dice": "1d6", "damageTypeChoice": ["acid", "cold", "electricity", "fire"],
          "attack": "melee-touch", "note": "also on unarmed strikes or one claw or slam"},
         rule("element-effects", "Acid: 1 acid a round for 1 round per 3 levels and sickened (Fortitude negates); cold: "
                                 "fatigued (Fortitude negates); electricity: staggered 1 round (Fortitude negates); "
                                 "fire: torch light and the target may catch fire; effects do not stack")],
        "Your touch deals 1d6 acid, cold, electricity or fire with an extra effect (Fortitude negates).",
        descriptors=["acid", "cold", "electricity", "fire"]),
    "enthrall": record(
        ["V", "S"], MEDIUM, {"type": "creatures", "note": "any number of creatures"}, {"unit": "hours", "value": 1,
                                                                   "note": "while you speak or sing"},
        save("will", "negates"), True,
        [rule("enthralled", "Undivided attention and friendly attitude; no actions while you perform and for 1d3 rounds "
                            "after; +4 on the save for an unfriendly race or religion"),
         rule("aware", "Creatures of 4+ HD or Wis 16+ stay aware and indifferent, and save again against acts they "
                       "oppose"),
         rule("heckle", "Unfriendly onlookers can end it once with a Charisma check that beats yours; an attack on the "
                        "audience ends it")],
        "Your speech holds an audience spellbound and friendly for up to an hour.",
        descriptors=["language-dependent", "mind-affecting", "sonic"], casting="1-round", subschool="charm"),
    "feast-of-ashes": record(
        ["V", "S", "M"], CLOSE, {"type": "creature", "count": 1}, {"unit": "days", "value": "2 * level",
                                                                  "dismissible": True},
        save("fortitude", "negates"), True,
        [rule("starving", "The target starves as if without food (nonlethal damage up to its current hp); eating does "
                          "not help and needs a DC 12 Fortitude save or nauseated 1 round", eatDc=12),
         rule("removal", "Break enchantment, limited wish, miracle, remove curse or wish ends it")],
        "The target starves whatever it eats, for 2 days per level.", subschool=None),
    "fester": record(
        ["V", "S", "M"], CLOSE, {"type": "creature", "count": 1, "filter": "living"},
        rounds(note="1 round on a successful save"), save("fortitude", "partial"), True,
        [rule("healing-resistance", "Spell resistance 12 + caster level against healing and temporary hit points; "
                                    "healing that ignores spell resistance is halved", value="12 + level")],
        "The target resists healing (SR 12 + level) and healing that gets through is halved."),
    "fire-breath": record(
        ["V", "S", "M"], {"type": "fixed", "hexes": 3}, {"type": "area", "originalForm": "3-hex cone"},
        rounds(note="or until discharged"), save("reflex", "half"), True,
        [{"type": "damage", "dice": "4d6", "damageType": "fire", "byUse": {"1": "4d6", "2": "2d6", "3": "1d6"},
          "action": "standard", "uses": 3}],
        "Up to three standard actions: breathe a 3-hex cone of fire for 4d6, then 2d6, then 1d6 (Reflex half).",
        descriptors=["fire"]),
    "fire-trap": record(
        ["V", "S", "M"], TOUCH, {"type": "object", "count": 1, "filter": "object that opens and closes"},
        {"unit": "permanent", "untilDischarged": True}, save("reflex", "half"), True,
        [{"type": "damage", "dice": "1d4", "bonus": "min(20, level)", "damageType": "fire", "areaHexes": 1,
          "when": "someone-else-opens-it"},
         rule("trap", "Perception and Disable Device DC 25 + spell level for trapfinders; you and attuned creatures open "
                      "it safely; knock does not bypass it", dc="25 + spellLevel", materialCostCp=2500)],
        "Opening the object triggers a 1-hex blast of 1d4 + level fire (max +20).",
        descriptors=["fire"], casting="10-minute"),
    "flame-blade": record(
        ["V", "S", "DF"], {"type": "fixed", "hexes": 0}, {"type": "effect", "name": "sword-like beam"},
        minutes(dismissible=True), None, True,
        [{"type": "damage", "dice": "1d8", "bonus": "min(10, floor(level / 2))", "damageType": "fire",
          "attack": "melee-touch", "noStrength": True},
         rule("wield", "Wielded as a scimitar; ignites combustibles")],
        "A fiery scimitar: melee touch for 1d8 + 1 per two levels fire (max +10), no Strength.",
        descriptors=["fire"]),
    "fog-cloud": record(
        ["V", "S"], MEDIUM, {"type": "area", "originalForm": "4-hex-radius spread"}, minutes("10 * level"), None,
        False,
        [rule("fog", "Blocks sight beyond 1 hex: concealment at 1 hex, total concealment farther"),
         rule("dispersal", "Moderate wind disperses it in 4 rounds, strong wind in 1; no effect underwater")],
        "A 4-hex fog: concealment at 1 hex, total concealment beyond.", subschool="creation"),
    "foxs-cunning": ability_boost("int", "Intelligence"),
    "frigid-touch": record(
        ["V", "S"], TOUCH, ONE_TOUCHED, INSTANT, None, True,
        [{"type": "damage", "dice": "4d6", "damageType": "cold", "attack": "melee-touch"},
         {"type": "condition", "id": "staggered", "duration": {"unit": "rounds", "value": 1},
          "onCritical": {"unit": "minutes", "value": 1}}],
        "Melee touch: 4d6 cold and staggered 1 round (1 minute on a critical).", descriptors=["cold"]),
    "gentle-repose": record(
        ["V", "S", "M/DF"], TOUCH, {"type": "object", "count": 1, "filter": "corpse or body part"},
        {"unit": "days", "value": "level"}, save("will", "negates", object=True), True,
        [rule("preserve", "The remains do not decay; those days do not count toward raise dead's time limit")],
        "Keeps a corpse from decaying; the days don't count for raise dead."),
    "ghoul-touch": record(
        ["V", "S", "M"], TOUCH, {"type": "creature", "count": 1, "filter": "living humanoid"}, rounds("1d6+2"),
        save("fortitude", "negates"), True,
        [{"type": "condition", "id": "paralyzed"},
         rule("stench", "While paralyzed it reeks in a 2-hex spread: living creatures but you are sickened (Fortitude "
                        "negates; a poison effect)", radiusHexes=2)],
        "Melee touch paralyzes a humanoid for 1d6+2 rounds; its stench sickens those nearby."),
    "guiding-star": record(
        ["V", "S", "M"], PERSONAL, SELF, {"unit": "days", "value": "level", "dismissible": True}, None, False,
        [rule("bond", "Standard action: learn the distance and direction to the bonded place (same plane); it counts as "
                      "very familiar for teleport; one place at a time")],
        "You always know the way back to one bonded place for a day per level.", casting="1-minute"),
    "gust-of-wind": record(
        ["V", "S"], {"type": "fixed", "hexes": 12}, {"type": "area", "originalForm": "12-hex line of severe wind"},
        rounds(1), save("fortitude", "negates"), True,
        [mod("fly", -4, "penalty"), mod("attack", -4, "penalty", when="ranged"), mod("perception", -4, "penalty"),
         rule("by-size", "Tiny fliers: DC 25 Fly or blown back 2d6 x 2 hexes and 2d6 damage; Small fliers: DC 20 Fly to "
                         "advance; Tiny on the ground: rolled 1d4 x 2 hexes, 1d4 nonlethal per 2 hexes; Small: knocked "
                         "prone; Medium or smaller: DC 15 Strength to advance; Large or larger unaffected"),
         rule("flames", "Puts out unprotected flames; protected ones have a 50% chance to go out")],
        "A 12-hex line of severe wind knocks down or pushes small creatures and puts out flames.",
        descriptors=["air"]),
    "heat-metal": metal("heat", "fire", ["warm", "hot", "searing"]),
    "heroism": record(
        ["V", "S"], TOUCH, ONE_TOUCHED, minutes("10 * level"), HARMLESS, True,
        [mod("attack", 2, "morale"), mod("saves", 2, "morale"), mod("skill-checks", 2, "morale")],
        "+2 morale bonus on attacks, saves and skill checks.", descriptors=["mind-affecting"], subschool="compulsion"),
    "hidden-speech": record(
        ["V", "S", "M/DF"], CLOSE, {"type": "creatures", "count": "1 + level", "note": "you and one creature per level",
                                    "maxDistanceBetweenTargets": 6}, minutes("10 * level", dismissible=True),
        HARMLESS, True,
        [mod("bluff", 10, "competence", when="secret-messages-to-recipients"),
         rule("decipher-penalty", "Others take -5 on Sense Motive to read the messages", value=-5)],
        "You and one creature per level get +10 on Bluff to pass secret messages.",
        descriptors=["language-dependent"]),
    "hold-animal": record(
        ["V", "S"], MEDIUM, {"type": "creature", "count": 1, "filter": "animal"}, rounds(dismissible=True),
        save("will", "negates"), True,
        [{"type": "condition", "id": "paralyzed"},
         rule("new-save-each-round", "The target can retry the save each round as a full-round action")],
        "One animal is paralyzed; it can retry the save each round as a full-round action.",
        descriptors=["mind-affecting"], subschool="compulsion"),
    "hypnotic-pattern": record(
        ["V", "S", "M"], MEDIUM, {"type": "area", "totalHitDice": "2d4 + min(10, level)",
                                  "order": "lowest HD first, nearest first", "filter": "creatures that can see",
                                  "originalForm": "2-hex-radius spread"},
        {"unit": "concentration", "afterConcentration": rounds(2)}, save("will", "negates"), True,
        [{"type": "condition", "id": "fascinated"},
         rule("components", "Verbal only for bards, who must perform")],
        "Swirling lights fascinate 2d4 + level (max 10) HD of creatures in a 2-hex spread.",
        descriptors=["mind-affecting"], subschool="pattern"),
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
