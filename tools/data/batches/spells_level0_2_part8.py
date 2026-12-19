"""Block I-D, part 8: full records for the last 20 2nd-level spells (soften earth and stone to zone of truth),
verified 19-12-2026 on legacy.aonprd.com/coreRulebook/spells/<name>.html and advancedPlayersGuide/spells/<name>.html.
With this part every spell whose lowest level is 2nd or lower has a full record. Versatile weapon works as greater
magic weapon (+1 enhancement per four levels, max +5, 1 hour per level in that spell; here 1 minute per level as its own
line says). Distances in hexes: 2 = 10 ft., 4 = 20 ft., 4-hex square = 20 ft., 8-hex radius = 40 ft."""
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
OBJECT_SAVE = save("will", "negates", object=True)
SWARM_RULE = rule("swarm-behavior", "It attacks every other creature in its area; with no one in its area it moves "
                                    "toward the nearest creature")

RECORDS = {
    "soften-earth-and-stone": record(
        ["V", "S", "DF"], CLOSE, {"type": "area", "count": "level", "originalForm": "2-hex squares"}, INSTANT, None,
        False,
        [rule("soften", "Natural earth or stone 1-4 ft. deep turns to mud (wet), loose dirt (dry) or clay (stone); not "
                        "worked or magical stone or earth creatures"),
         rule("mud", "Reflex or stuck 1d2 rounds (no moving, attacking or casting); on a save half speed, no running "
                     "or charging"),
         rule("loose-dirt", "Half speed, no running or charging"),
         rule("ceilings", "On a cave ceiling or cliff face it causes a collapse or landslide (cave-in without a bury "
                          "zone)")],
        "Turns natural earth and stone in 2-hex squares to mud, loose dirt or clay.", descriptors=["earth"]),
    "speak-with-plants": record(
        ["V", "S"], PERSONAL, SELF, minutes(), None, False,
        [rule("speak", "You talk with normal plants (limited awareness) and plant creatures; no friendlier than usual")],
        "You can talk with plants and plant creatures."),
    "spectral-hand": record(
        ["V", "S"], MEDIUM, {"type": "effect", "name": "one spectral hand"}, minutes(dismissible=True), None, False,
        [rule("cost", "Casting costs 1d4 hit points, returned when the spell ends unless the hand is destroyed"),
         rule("deliver-touch", "Deliver touch spells of 4th level or lower through the hand, at +2 on the melee touch "
                               "attack; it cannot flank", attackBonus=2, maxSpellLevel=4),
         rule("hand", "Incorporeal, improved evasion, your saves, AC 22 + your Int modifier, hit points equal to those "
                      "you lost")],
        "A ghostly hand delivers your touch spells up to medium range at +2 to hit."),
    "spider-climb": record(
        ["V", "S", "M"], TOUCH, ONE_TOUCHED, minutes("10 * level"), HARMLESS, True,
        [rule("climb", "Climb speed 4 hexes on walls and ceilings with free hands, no Climb checks, keeps its Dexterity "
                       "bonus to AC; no running", hexes=4),
         mod("climb", 8, "racial")],
        "Climb speed 4 hexes on walls and ceilings, +8 on Climb."),
    "spike-growth": record(
        ["V", "S", "DF"], MEDIUM, {"type": "area", "count": "level", "originalForm": "4-hex squares"},
        hours(dismissible=True), save("reflex", "partial"), True,
        [{"type": "damage", "dice": "1d4", "damageType": "piercing", "per": "hex-moved-through"},
         rule("slowed", "A damaged creature fails a Reflex save: land speed halved for 24 hours (a cure spell or a 10-"
                        "minute Heal check against the DC ends it)"),
         rule("trap", "Rogues find it with Perception DC 25 + spell level; Disable Device cannot disarm it"),
         rule("terrain", "Not on open water, ice, heavy snow, sand or bare stone")],
        "Ground spikes deal 1d4 per hex moved and may halve speed for a day."),
    "status": record(
        ["V", "S"], TOUCH, {"type": "creatures", "count": "max(1, floor(level / 3))", "filter": "living, touched"},
        hours(), HARMLESS, True,
        [rule("monitor", "You know each subject's direction, distance and state (wounded, disabled, staggered, "
                         "unconscious, dying, nauseated, panicked, stunned, poisoned, diseased, confused) on your plane")],
        "You track the position and condition of one touched ally per three levels."),
    "stone-call": record(
        ["V", "S", "DF"], MEDIUM, {"type": "area", "originalForm": "8-hex-radius cylinder, 4 hexes high"}, rounds(),
        None, False,
        [{"type": "damage", "dice": "2d6", "damageType": "bludgeoning", "when": "on-casting"},
         rule("difficult-terrain", "The debris makes the area difficult terrain until the spell ends")],
        "Falling stones deal 2d6 in an 8-hex radius and leave difficult terrain.",
        descriptors=["earth"], subschool="creation"),
    "suggestion": record(
        ["V", "M"], CLOSE, {"type": "creature", "count": 1, "filter": "living"}, hours(note="or until completed"),
        save("will", "negates"), True,
        [rule("suggestion", "The target follows a reasonable-sounding course of action of a sentence or two; an obviously "
                            "harmful request ends it; a very reasonable one gives -1 or -2 on the save")],
        "The target follows a reasonable suggestion for up to an hour per level.",
        descriptors=["language-dependent", "mind-affecting"], subschool="compulsion"),
    "summon-swarm": record(
        ["V", "S", "M/DF"], CLOSE, {"type": "effect", "name": "one swarm of bats, rats or spiders"},
        {"unit": "concentration", "afterConcentration": rounds(2)}, None, False,
        [{"type": "summon", "options": [{"count": 1, "creatures": [{"id": "bat-swarm"}, {"id": "rat-swarm"},
                                                                   {"id": "spider-swarm"}]}]},
         SWARM_RULE, rule("no-control", "You do not control its target or direction")],
        "Summons a swarm of bats, rats or spiders that attacks everyone in its area.",
        casting="1-round", subschool="summoning"),
    "tongues": record(
        ["V", "M/DF"], TOUCH, ONE_TOUCHED, minutes("10 * level"), HARMLESS, False,
        [rule("tongues", "Speaks and understands any intelligent creature's language (one spoken at a time)")],
        "The subject speaks and understands any language."),
    "touch-of-idiocy": record(
        ["V", "S"], TOUCH, {"type": "creature", "count": 1, "filter": "living"}, minutes("10 * level"), None, True,
        [rule("mental-penalty", "-1d6 to Intelligence, Wisdom and Charisma (not below 1); may block spellcasting",
              penalty="1d6", stats=["int", "wis", "cha"], attack="melee-touch")],
        "Melee touch: -1d6 to Int, Wis and Cha.", descriptors=["mind-affecting"], subschool="compulsion"),
    "transmute-potion-to-poison": record(
        ["S"], PERSONAL, SELF, rounds(1, note="the poison stays potent 1 minute per level"), None, False,
        [rule("poison", "A potion drunk this round becomes a dose of injury poison you spit onto a weapon (free action); "
                        "otherwise it affects you",
              byPotionLevel={"0": {"dc": 10, "frequency": "1/round for 2 rounds", "effect": "1 Dex damage"},
                             "1": {"dc": 11, "frequency": "1/round for 4 rounds", "effect": "1d2 Dex damage"},
                             "2": {"dc": 13, "frequency": "1/round for 6 rounds", "effect": "1d4 Str damage"},
                             "3": {"dc": 14, "frequency": "1/round for 6 rounds", "effect": "1d4 Con damage",
                                   "cure": "2 consecutive saves"}})],
        "Turns a potion you drink into injury poison you spit onto a weapon."),
    "tree-shape": record(
        ["V", "S", "DF"], PERSONAL, SELF, hours(dismissible=True, note="dismissed as a free action"), None, False,
        [rule("tree-form", "You become a Large tree, shrub or trunk indistinguishable by inspection; you keep senses, hp "
                           "and saves; Dexterity 0, speed 0, immune to critical hits"),
         mod("ac", 10, "natural-armor")],
        "You become a tree: +10 natural armor, immune to critical hits, but you cannot move."),
    "versatile-weapon": record(
        ["V", "S", "M"], CLOSE, {"type": "object", "count": 1, "filter": "weapon, natural weapon or 50 projectiles"},
        minutes(), save("will", "negates", harmless=True, object=True), True,
        [mod("attack", "min(5, max(1, floor(level / 4)))", "enhancement", when="this-weapon"),
         mod("weapon-damage", "min(5, max(1, floor(level / 4)))", "enhancement", when="this-weapon"),
         rule("bypass", "Overcomes damage reduction of one type: bludgeoning, cold iron, piercing, silver or slashing",
              choose=["bludgeoning", "cold-iron", "piercing", "silver", "slashing"])],
        "A weapon gains +1 per four levels (as greater magic weapon) and bypasses one DR type."),
    "vomit-swarm": record(
        ["S"], PERSONAL, {"type": "effect", "name": "one swarm of spiders"}, rounds(), None, False,
        [{"type": "summon", "options": [{"count": 1, "creatures": [{"id": "spider-swarm"}]}],
          "byLevel": {"7": "wasp-swarm", "13": "army-ant-swarm"}},
         SWARM_RULE,
         rule("direct", "Standard action: change its direction; it starts adjacent to you")],
        "You vomit a spider swarm (wasps at 7th, army ants at 13th) that you can steer.", subschool="summoning"),
    "warp-wood": record(
        ["V", "S"], CLOSE, {"type": "object", "count": "level", "filter": "Small wooden objects within a 4-hex radius",
                            "note": "Medium counts as 2, Large 4, Huge 8, Gargantuan 16, Colossal 32"}, INSTANT,
        OBJECT_SAVE, True,
        [rule("warp", "Doors spring open or stick, boats leak, ranged weapons become useless, melee weapons take -4 on "
                      "attacks; or unwarp instead; make whole cannot fix it")],
        "Warps wooden objects: ranged weapons are ruined, melee weapons take -4, doors stick or open."),
    "whispering-wind": record(
        ["V", "S"], {"type": "fixed", "hexes": "1056 * level", "note": "1 mile per level"},
        {"type": "area", "originalForm": "2-hex-radius spread"}, hours(note="or until it arrives"), None, False,
        [rule("message", "Carries a 25-word message, 1 round of other sounds, or a faint stir of air to a familiar place, "
                         "at 1 mile per hour to 1 mile per 10 minutes")],
        "Sends a 25-word message on the wind to a place you know, up to 1 mile per level.",
        descriptors=["air"]),
    "wind-wall": record(
        ["V", "S", "M/DF"], MEDIUM, {"type": "effect", "name": "vertical wall of wind", "lengthHexes": "2 * level",
                                     "heightHexes": "level"}, rounds(), None, True,
        [rule("wind-wall", "Arrows and bolts miss; other normal ranged weapons have a 30% miss chance (not massive ones); "
                           "Tiny and Small fliers, gases and gaseous creatures cannot pass; incorporeal creatures can"),
         rule("grip", "A Reflex save keeps a grip on carried objects")],
        "A wall of wind stops arrows and bolts, gives 30% miss chance to other missiles and blocks gases.",
        descriptors=["air"]),
    "wood-shape": record(
        ["V", "S", "DF"], TOUCH, {"type": "object", "count": 1, "volumeCubicFeet": "10 + level"}, INSTANT,
        OBJECT_SAVE, True,
        [rule("shape", "Reshapes wood into crude shapes (coffers, doors); moving parts have a 30% chance not to work")],
        "Reshapes a piece of wood into a crude shape."),
    "zone-of-truth": record(
        ["V", "S", "DF"], CLOSE, {"type": "area", "originalForm": "4-hex-radius emanation"}, minutes(),
        save("will", "negates"), True,
        [rule("no-lies", "Affected creatures cannot tell deliberate lies but know it and can stay evasive; a save on "
                         "casting or on first entering")],
        "Creatures in a 4-hex area cannot lie deliberately (Will negates).",
        descriptors=["mind-affecting"], subschool="compulsion"),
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
