"""The magus (Ultimate Magic), verified 19-12-2026 on legacy.aonprd.com/ultimateMagic/spellcasters/magus.html (class,
arcana, spell list). Writes the class to classes.json, its kit to kits.json, the new file magus-arcana.json, the
source pf1-um to sources.json, and the magus level on every spell of the magus list that spells.json has
(levels "magus"). The magus list also names spells of later books (corrosive touch, frostbite, force punch...): those
are not in spells.json and stay out until they are added; NOT_IN_INDEX lists them.
Arcane pool weapon properties cost their Core Rulebook base price modifier. Distances in hexes."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from class_kit import ADVENTURING_GEAR, check_core_tables, dump, feature, kit, load, table, upsert  # noqa: E402

UM = {"id": "pf1-um", "title": "Pathfinder Roleplaying Game Ultimate Magic",
      "section15": "Pathfinder Roleplaying Game Ultimate Magic. \u00a9 2011, Paizo Publishing, LLC; Authors: Jason "
                   "Bulmahn, Tim Hitchcock, Colin McComb, Rob McCreary, Jason Nelson, Stephen Radney-MacFarland, Sean "
                   "K Reynolds, Owen K.C. Stephens, and Russ Taylor.",
      "readFrom": ["legacy.aonprd.com (official Paizo PRD)"], "readDate": "2026-12-19"}

MAGUS_LIST = {
    0: "acid splash, arcane mark, dancing lights, daze, detect magic, disrupt undead, flare, ghost sound, light, mage "
       "hand, open/close, prestidigitation, ray of frost, read magic, spark",
    1: "burning hands, chill touch, color spray, corrosive touch, enlarge person, expeditious retreat, feather fall, "
       "flare burst, floating disk, frostbite, grease, hydraulic push, jump, magic missile, magic weapon, mount, "
       "obscuring mist, ray of enfeeblement, reduce person, shield, shocking grasp, silent image, stone fist, true "
       "strike, unseen servant, vanish",
    2: "acid arrow, alter self, bear's endurance, blood transcription, blur, bull's strength, burning gaze, cat's "
       "grace, darkness, defensive shock, elemental touch, fire breath, flaming sphere, fog cloud, frigid touch, "
       "glitterdust, gust of wind, invisibility, levitate, minor image, mirror image, pyrotechnics, scorching ray, "
       "shatter, spider climb, stone call, web",
    3: "aqueous orb, arcane sight, beast shape I, blink, cloak of winds, daylight, dispel magic, displacement, "
       "elemental aura, fireball, flame arrow, fly, force hook charge, force punch, gaseous form, haste, hydraulic "
       "torrent, keen edge, lightning bolt, magic weapon (greater), major image, monstrous physique I, phantom steed, "
       "ray of exhaustion, sleet storm, slow, stinking cloud, undead anatomy I, vampiric touch, versatile weapon, water "
       "breathing, wind wall",
    4: "arcana theft, ball lightning, beast shape II, black tentacles, detonate, dimension door, dragon's breath, "
       "elemental body I, enlarge person (mass), fire shield, firefall, ice storm, invisibility (greater), monstrous "
       "physique II, phantasmal killer, reduce person (mass), river of wind, shout, solid fog, stoneskin, vermin shape "
       "I, wall of fire, wall of ice, wall of sound",
    5: "acidic spray, baleful polymorph, beast shape III, cloudkill, cone of cold, corrosive consumption, elemental "
       "body II, fire snake, geyser, interposing hand, monstrous physique III, overland flight, telekinesis, teleport, "
       "undead anatomy II, vermin shape II, wall of force, wall of stone",
    6: "acid fog, bear's endurance (mass), beast shape IV, bull's strength (mass), cat's grace (mass), chain lightning, "
       "contagious flame, disintegrate, dispel magic (greater), elemental body III, flesh to stone, forceful hand, form "
       "of the dragon I, freezing sphere, mislead, monstrous physique IV, sirocco, stone to flesh, transformation, true "
       "seeing, undead anatomy III, wall of iron",
}
ROMAN = {" i": "-i", " ii": "-ii", " iii": "-iii", " iv": "-iv"}


def spell_id(name):
    n = name.lower().replace("'", "").replace("/", "-")
    for suffix in ("greater", "mass", "lesser"):
        n = n.replace(f" ({suffix})", f"-{suffix}")
    for k, v in ROMAN.items():
        if n.endswith(k):
            n = n[: -len(k)] + v
    return n.replace(" ", "-")


SPELLS_PER_DAY = [[3, 1], [4, 2], [4, 3], [4, 3, 1], [4, 4, 2], [5, 4, 3], [5, 4, 3, 1], [5, 4, 4, 2], [5, 5, 4, 3],
                  [5, 5, 4, 3, 1], [5, 5, 4, 4, 2], [5, 5, 5, 4, 3], [5, 5, 5, 4, 3, 1], [5, 5, 5, 4, 4, 2],
                  [5, 5, 5, 5, 4, 3], [5, 5, 5, 5, 4, 3, 1], [5, 5, 5, 5, 4, 4, 2], [5, 5, 5, 5, 5, 4, 3],
                  [5, 5, 5, 5, 5, 5, 4], [5] * 7]
POOL_PROPERTIES = {"flaming": 1, "frost": 1, "keen": 1, "shock": 1, "flaming-burst": 2, "icy-burst": 2,
                   "shocking-burst": 2, "speed": 3, "dancing": 4, "vorpal": 5}
FEATURES = [
    feature("arcane-pool", "Arcane Pool", [1, 5, 9, 13, 17],
            "Points = half magus level (min 1) + Int modifier, refilled when preparing spells. Swift action, 1 point: "
            "a held weapon gains +1 enhancement for 1 minute (+1 more at 5th, 9th, 13th, 17th; max +5 in total). From "
            "5th the bonus can buy weapon properties at their base price modifier. One weapon at a time.",
            {"points": "max(1, floor(level / 2)) + intMod", "enhancement": "1 + floor((level - 1) / 4)",
             "propertiesFromLevel": 5, "properties": POOL_PROPERTIES}),
    feature("cantrips", "Cantrips", [1], "Prepared 0-level spells can be cast again and again."),
    feature("spell-combat", "Spell Combat", [1, 8, 14],
            "Full-round action with a light or one-handed weapon and the other hand free: all melee attacks at -2 and "
            "one magus spell of 1 standard action (before, between or after the attacks); casting defensively gets "
            "+2 on concentration from 8th, and twice the penalty taken from 14th.", {"attackPenalty": -2}),
    feature("spellstrike", "Spellstrike", [2], "A magus touch spell can be delivered with a free melee weapon attack "
                                               "instead of a touch; on a critical hit the spell damage is only "
                                               "doubled."),
    feature("magus-arcana", "Magus Arcana", [3, 6, 9, 12, 15, 18], "Gains a magus arcana (magus-arcana.json)."),
    feature("spell-recall", "Spell Recall", [4, 11],
            "Swift action: recall a magus spell already cast today for pool points equal to its level (min 1); from "
            "11th half its level (min 1), or prepare a spellbook spell of that level for points equal to its level "
            "(no metamagic).", {"cost": "max(1, spellLevel)"}),
    feature("bonus-feat", "Bonus Feat", [5, 11, 17], "A combat, item creation or metamagic feat whose prerequisites "
                                                     "he meets.", {"types": ["combat", "item-creation", "metamagic"]}),
    feature("knowledge-pool", "Knowledge Pool", [7], "When preparing spells, each pool point (up to Int bonus) "
                                                     "prepares one magus spell that is not in the spellbook, for that "
                                                     "day only."),
    feature("medium-armor", "Medium Armor", [7], "Proficient with medium armor; casts magus spells in it without "
                                                 "arcane spell failure."),
    feature("fighter-training", "Fighter Training", [10], "Half magus level counts as fighter levels for feat "
                                                          "prerequisites."),
    feature("heavy-armor", "Heavy Armor", [13], "Proficient with heavy armor; casts magus spells in it without arcane "
                                                "spell failure."),
    feature("counterstrike", "Counterstrike", [16], "An enemy in reach who casts defensively provokes an attack of "
                                                    "opportunity after the spell (it cannot disrupt the spell)."),
    feature("greater-spell-access", "Greater Spell Access", [19],
            "Adds fourteen sorcerer/wizard spells that are not on the magus list (two of each level from 0 to 6th) "
            "to his list, at their wizard level."),
    feature("true-magus", "True Magus", [20],
            "Spell combat needs no concentration check to cast defensively; when spell and attacks hit the same foe, "
            "choose +2 to the spell's DC, +2 on caster level checks against its spell resistance, or +2 on attacks "
            "against it this turn."),
]
PROGRESSION = {"bab": "medium", "fortitude": "good", "reflex": "poor", "will": "good"}
MAGUS = {
    "id": "magus", "name": {"en": "Magus", "it": None}, "alignment": {"forbidden": []}, "hitDie": 8, "skillRanks": 2,
    "progression": PROGRESSION, "startingWealth": {"dice": "4d6", "multiplier": 10, "averageGp": 140},
    "classSkills": ["climb", "craft", "fly", "intimidate", "knowledge-arcana", "knowledge-dungeoneering",
                    "knowledge-planes", "profession", "ride", "spellcraft", "swim", "use-magic-device"],
    "proficiencies": {"weapons": ["simple", "martial"], "armor": ["light"], "shields": [],
                      "notes": "Casts magus spells without arcane spell failure in light armor (medium from 7th, "
                               "heavy from 13th); a shield still causes it"},
    "spells": {"type": "arcane", "ability": "int", "mode": "prepared", "list": "magus", "minLevel": 0,
               "perDay": SPELLS_PER_DAY, "casterLevel": "level",
               "book": {"starting": {"cantrips": "all", "firstLevel": "3 + intMod"}, "perLevel": 2}},
    "features": FEATURES, "source": "pf1-um", "table": table(PROGRESSION, FEATURES)}


def arcanum(id_, name, text, min_level=1, **values):
    a = {"id": id_, "name": {"en": name, "it": None}, "source": "pf1-um", "minLevel": min_level, "text": text}
    if values:
        a["values"] = values
    return a


ARCANA = [
    arcanum("arcane-accuracy", "Arcane Accuracy", "Swift action, 1 point: insight bonus equal to Int bonus on attack "
                                                  "rolls until the end of the turn.", poolCost=1),
    arcanum("broad-study", "Broad Study", "Spell combat and spellstrike also work with the spells of another "
                                          "spellcasting class he has (needs levels in one).", 6),
    arcanum("close-range", "Close Range", "A ray spell can be delivered as a melee touch attack, also with "
                                          "spellstrike."),
    arcanum("concentrate", "Concentrate", "1/day, reroll a concentration check with +4 and keep the second roll.",
            uses="1"),
    arcanum("critical-strike", "Critical Strike", "1/day, after a melee critical hit, cast a touch spell as a swift "
                                                  "action and make a free touch attack against the same foe.", 12,
            uses="1"),
    arcanum("dispelling-strike", "Dispelling Strike", "Swift action, 1 or more points: the next hit within 1 minute "
                                                      "is a targeted dispel magic (caster level = magus level) that "
                                                      "cannot dispel spells above the points spent.", 9, poolCost=1),
    arcanum("empowered-magic", "Empowered Magic", "1/day, a magus spell as if with Empower Spell, same level and "
                                                  "casting time.", 6, uses="1", metamagic="empower-spell"),
    arcanum("familiar", "Familiar", "A familiar (familiars.json) as a wizard of his magus level."),
    arcanum("hasted-assault", "Hasted Assault", "Swift action, 1 point: haste on himself for Int bonus rounds.", 9,
            poolCost=1),
    arcanum("maneuver-mastery", "Maneuver Mastery", "One combat maneuver uses magus level instead of base attack "
                                                    "bonus; can be taken again for another maneuver."),
    arcanum("maximized-magic", "Maximized Magic", "1/day, a magus spell as if with Maximize Spell, same level and "
                                                  "casting time.", 12, uses="1", metamagic="maximize-spell"),
    arcanum("pool-strike", "Pool Strike", "Standard action, 1 point: the free hand holds a charge for 1 minute; a "
                                          "melee touch deals 2d6 acid, cold, electricity or fire (+1d6 at 6th and "
                                          "every 3 levels).", poolCost=1, damage="1d6", diceCount="2 + max(0, floor(level / 3) - 1)"),
    arcanum("quickened-magic", "Quickened Magic", "1/day, a magus spell as if with Quicken Spell, same level.", 15,
            uses="1", metamagic="quicken-spell"),
    arcanum("reflection", "Reflection", "Immediate action, 1 or more points: spell turning against a spell of a level "
                                        "up to the points spent; otherwise a save bonus equal to the points.", 15,
            poolCost=1),
    arcanum("silent-magic", "Silent Magic", "1/day, a magus spell as if with Silent Spell, same level and casting "
                                            "time.", uses="1", metamagic="silent-spell"),
    arcanum("spell-blending", "Spell Blending", "Adds one sorcerer/wizard spell he can cast to his spellbook as a "
                                                "magus spell, or two spells each at least one level below his highest; "
                                                "can be taken again."),
    arcanum("spell-shield", "Spell Shield", "Immediate action, 1 point: shield bonus to AC equal to Int bonus until "
                                            "the end of his next turn.", poolCost=1),
    arcanum("still-magic", "Still Magic", "1/day, a magus spell as if with Still Spell, same level and casting time.",
            uses="1", metamagic="still-spell"),
    arcanum("wand-mastery", "Wand Mastery", "A wand's save DC uses his Int modifier instead of the minimum for the "
                                            "spell's level."),
    arcanum("wand-wielder", "Wand Wielder", "Spell combat can activate a wand or staff instead of casting a spell."),
]

if __name__ == "__main__":
    check_core_tables()
    data = load("spells.json")
    by_id = {s["id"]: s for s in data["spells"]}
    not_in_index = []
    for lvl, names in MAGUS_LIST.items():
        for name in names.split(", "):
            sid = spell_id(name)
            if sid in by_id:
                by_id[sid]["levels"]["magus"] = lvl
            else:
                not_in_index.append(name)
    dump("spells.json", data)
    upsert("classes.json", None, [MAGUS])
    upsert("kits.json", None, [kit("magus", 140, [("longsword", 1), ("light-crossbow", 1)], "studded-leather", None,
                                   [("crossbow-bolts", 1), ("spellbook", 1), ("spell-component-pouch", 1)]
                                   + ADVENTURING_GEAR)], id_key="class")
    dump("magus-arcana.json", {"note": "Magus arcana (Ultimate Magic). An arcana can be taken from its minLevel; "
                                       "poolCost is the arcane pool cost (1 or more where it says so).",
                               "arcana": ARCANA, "magusListNotInIndex": sorted(not_in_index)})
    upsert("sources.json", "sources", [UM])
    print(f"magus: {sum('magus' in s['levels'] for s in data['spells'])} magus spells in the index, "
          f"{len(not_in_index)} not in it; {len(ARCANA)} arcana")
