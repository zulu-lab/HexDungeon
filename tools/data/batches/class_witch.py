"""The witch (Advanced Player's Guide), verified 19-12-2026 on legacy.aonprd.com/advancedPlayersGuide/baseClasses/
witch.html (class, hexes, patrons, spell list), starting wealth on advancedBaseClasses.html. Writes the class to
classes.json, its kit to kits.json, the new file witch-options.json (hexes, major hexes, grand hexes, patrons) and
the witch level on every spell of the witch list that spells.json has (levels "witch"); the Advanced Player's Guide
spells of the list are not in spells.json and stay out (WITCH_LIST_NOT_IN_INDEX in the file).
Left out: the coven hex (it needs a coven of hags or witches). Vortex (elements) and slipstream, seamantle, tsunami
(water) are added to spells.json by spells_apg_um_index.py.
The witch's familiar uses familiars.json; it stores her spells as a wizard's spellbook would. Hex DC: 10 + half
witch level + Int modifier. Distances in hexes (30 ft. = 6, 60 ft. = 12)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from class_kit import ADVENTURING_GEAR, check_core_tables, dump, feature, kit, load, table, upsert  # noqa: E402
from class_magus import spell_id  # noqa: E402

WITCH_LIST = {
    0: "arcane mark, bleed, dancing lights, daze, detect magic, detect poison, guidance, light, mending, message, "
       "putrefy food and drink, read magic, resistance, spark, stabilize, touch of fatigue",
    1: "beguiling gift, burning hands, cause fear, charm person, chill touch, command, comprehend languages, cure light "
       "wounds, dancing lantern, detect secret doors, enlarge person, hypnotism, identify, ill omen, inflict light "
       "wounds, mage armor, mask dweomer, mount, obscuring mist, ray of enfeeblement, reduce person, sleep, summon "
       "monster I, unseen servant",
    2: "alter self, augury, blindness/deafness, burning gaze, cure moderate wounds, daze monster, death knell, delay "
       "poison, detect thoughts, enthrall, false life, feast of ashes, fester, find traps, fog cloud, gentle repose, "
       "glide, glitterdust, hidden speech, hold person, inflict moderate wounds, levitate, perceive cues, pox pustules, "
       "scare, see invisibility, spectral hand, status, summon monster II, summon swarm, touch of idiocy, vomit swarm, "
       "web, zone of truth",
    3: "arcane sight, bestow curse, clairaudience/clairvoyance, cup of dust, deep slumber, dispel magic, fly, glyph of "
       "warding, guiding star, heroism, lightning bolt, locate object, nature's exile, pain strike, rage, ray of "
       "exhaustion, remove blindness/deafness, remove curse, remove disease, screech, seek thoughts, sepia snake sigil, "
       "share senses, sleet storm, speak with dead, stinking cloud, suggestion, summon monster III, tongues, twilight "
       "knife, vampiric touch, water walk",
    4: "arcane eye, black tentacles, charm monster, confusion, crushing despair, cure serious wounds, death ward, "
       "detect scrying, dimension door, discern lies, divination, enervation, fear, geas (lesser), ice storm, inflict "
       "serious wounds, locate creature, minor creation, moonstruck, neutralize poison, phantasmal killer, poison, "
       "scrying, secure shelter, sleepwalk, solid fog, spite, summon monster IV, threefold aspect, wandering star motes",
    5: "baleful polymorph, banish seeming, blight, break enchantment, cloudkill, contact other plane, cure critical "
       "wounds, dominate person, feeblemind, hold monster, inflict critical wounds, magic jar, major creation, mark of "
       "justice, mind fog, overland flight, pain strike (mass), prying eyes, reincarnate, rest eternal, secret chest, "
       "suffocation, summon monster V, symbol of pain, symbol of sleep, telepathic bond, teleport, waves of fatigue",
    6: "analyze dweomer, animate objects, cloak of dreams, cone of cold, cure light wounds (mass), dispel magic "
       "(greater), eyebite, fester (mass), find the path, flesh to stone, geas/quest, guards and wards, heroism "
       "(greater), inflict light wounds (mass), legend lore, raise dead, slay living, stone to flesh, suggestion "
       "(mass), summon monster VI, swarm skin, symbol of fear, symbol of persuasion, transformation, true seeing, "
       "unwilling shield",
    7: "arcane sight (greater), chain lightning, control weather, cure moderate wounds (mass), harm, heal, hold person "
       "(mass), inflict moderate wounds (mass), insanity, instant summons, phase door, plane shift, power word blind, "
       "regenerate, scrying (greater), summon monster VII, symbol of stunning, symbol of weakness, teleport (greater), "
       "teleport object, vision, waves of exhaustion",
    8: "antipathy, charm monster (mass), clone, cure serious wounds (mass), demand, destruction, discern location, "
       "horrid wilting, inflict serious wounds (mass), irresistible dance, maze, mind blank, moment of prescience, "
       "power word stun, prying eyes (greater), resurrection, stormbolts, summon monster VIII, symbol of death, symbol "
       "of insanity, sympathy, trap the soul",
    9: "astral projection, cure critical wounds (mass), dominate monster, elemental swarm, foresight, hold monster "
       "(mass), inflict critical wounds (mass), power word kill, refuge, soul bind, storm of vengeance, suffocation "
       "(mass), summon monster IX, teleportation circle, wail of the banshee",
}
SPELLS_PER_DAY = [[3, 1], [4, 2], [4, 2, 1], [4, 3, 2], [4, 3, 2, 1], [4, 3, 3, 2], [4, 4, 3, 2, 1], [4, 4, 3, 3, 2],
                  [4, 4, 4, 3, 2, 1], [4, 4, 4, 3, 3, 2], [4, 4, 4, 4, 3, 2, 1], [4, 4, 4, 4, 3, 3, 2],
                  [4, 4, 4, 4, 4, 3, 2, 1], [4, 4, 4, 4, 4, 3, 3, 2], [4, 4, 4, 4, 4, 4, 3, 2, 1],
                  [4, 4, 4, 4, 4, 4, 3, 3, 2], [4, 4, 4, 4, 4, 4, 4, 3, 2, 1], [4, 4, 4, 4, 4, 4, 4, 3, 3, 2],
                  [4, 4, 4, 4, 4, 4, 4, 4, 3, 3], [4] * 10]
HEX_LEVELS = [1] + list(range(2, 21, 2))
FEATURES = [
    feature("cantrips", "Cantrips", [1], "Prepared 0-level spells can be cast again and again."),
    feature("hex", "Hex", HEX_LEVELS, "Gains a hex (witch-options.json); a hex is a standard action that does not "
                                      "provoke, DC 10 + half witch level + Int modifier; no hex twice.",
            {"dc": "10 + floor(level / 2) + intMod"}),
    feature("witchs-familiar", "Witch's Familiar", [1],
            "A familiar (familiars.json) as a wizard's arcane bond of her witch level; it stores her spells: all "
            "0-level witch spells, three 1st-level spells + Int modifier, then two spells each level. From 3rd it can "
            "deliver her touch spells and hexes. A lost familiar is replaced after a day with an 8-hour ritual "
            "costing 500 gp per witch level.", {"replacementCostCpPerLevel": 50000}),
    feature("patron-spells", "Patron Spells", range(2, 19, 2), "Her patron (witch-options.json) adds its spell for "
                                                               "this level to her list and to her familiar."),
    feature("major-hex", "Major Hex", range(10, 21, 2), "From 10th, a major hex can be chosen instead of a hex."),
    feature("grand-hex", "Grand Hex", range(18, 21, 2), "From 18th, a grand hex can be chosen instead of a hex."),
]
PROGRESSION = {"bab": "poor", "fortitude": "poor", "reflex": "poor", "will": "good"}
WITCH = {
    "id": "witch", "name": {"en": "Witch", "it": None}, "alignment": {"forbidden": []}, "hitDie": 6, "skillRanks": 2,
    "progression": PROGRESSION, "startingWealth": {"dice": "3d6", "multiplier": 10, "averageGp": 105},
    "classSkills": ["craft", "fly", "heal", "intimidate", "knowledge-arcana", "knowledge-history", "knowledge-nature",
                    "knowledge-planes", "profession", "spellcraft", "use-magic-device"],
    "proficiencies": {"weapons": ["simple"], "armor": [], "shields": [],
                      "notes": "Armor gives arcane spell failure to her spells with somatic components"},
    "spells": {"type": "arcane", "ability": "int", "mode": "prepared", "list": "witch", "minLevel": 0,
               "perDay": SPELLS_PER_DAY, "casterLevel": "level",
               "familiar": {"starting": {"cantrips": "all", "firstLevel": "3 + intMod"}, "perLevel": 2}},
    "features": FEATURES, "source": "pf1-apg", "table": table(PROGRESSION, FEATURES)}


def hex_(id_, name, text, **values):
    h = {"id": id_, "name": {"en": name, "it": None}, "source": "pf1-apg", "text": text}
    if values:
        h["values"] = values
    return h


HEXES = [
    hex_("blight", "Blight", "After 1 round of contact: plants within 2 hexes per witch level wither over a week, or "
                             "an animal or plant creature is cursed (Will negates) to take 1 Con damage a day; one "
                             "blight at a time.", radius="2 * level"),
    hex_("cackle", "Cackle", "Move action: her agony, charm, evil eye, fortune and misfortune on creatures within 6 "
                             "hexes last 1 round longer."),
    hex_("cauldron", "Cauldron", "Brew Potion as a bonus feat and +4 insight on Craft (alchemy) checks.",
         feat="brew-potion"),
    hex_("charm", "Charm", "An animal or humanoid within 6 hexes improves its attitude by one step (two at 8th) for "
                           "Int modifier rounds; Will negates; not again on it for a day.", duration="intMod"),
    hex_("disguise", "Disguise", "Disguise self for witch level hours a day, in 1-hour blocks."),
    hex_("evil-eye", "Evil Eye", "A foe within 6 hexes takes -2 (-4 at 8th) to one of AC, ability checks, attacks, "
                                 "saves or skill checks for 3 + Int modifier rounds; a Will save cuts it to 1 round; "
                                 "mind-affecting.", duration="3 + intMod",
         penalty="-2 - 2 * min(1, floor(level / 8))"),
    hex_("flight", "Flight", "Feather fall at will and +4 on Swim; levitate 1/day at 3rd; fly for witch level minutes "
                             "a day at 5th (herself only)."),
    hex_("fortune", "Fortune", "A creature within 6 hexes can roll twice and take the better once per round, for 1 "
                               "round (+1 at 8th and 16th); not again for a day.",
         duration="1 + floor(level / 8)"),
    hex_("healing", "Healing", "Touch: cure light wounds (cure moderate wounds at 5th) at her caster level; not again "
                               "on the same creature for a day.", spells=["cure-light-wounds", "cure-moderate-wounds"]),
    hex_("misfortune", "Misfortune", "A creature within 6 hexes rolls twice and takes the worse on attacks, checks and "
                                     "saves for 1 round (+1 at 8th and 16th); Will negates; not again for a day.",
         duration="1 + floor(level / 8)"),
    hex_("slumber", "Slumber", "A creature within 6 hexes falls asleep for witch level rounds, whatever its Hit Dice; "
                               "Will negates; damage or a standard action wakes it; not again for a day.",
         duration="level", conditions=["asleep"]),
    hex_("tongues", "Tongues", "Comprehend languages for witch level minutes a day; tongues from 5th.",
         spells=["comprehend-languages", "tongues"]),
    hex_("ward", "Ward", "Another creature gains +2 deflection to AC and +2 resistance on saves (+1 each at 8th and "
                         "16th) until it is hit or fails a save; one ward at a time.", bonus="2 + floor(level / 8)"),
]
MAJOR_HEXES = [
    hex_("agony", "Agony", "A creature within 12 hexes is nauseated for witch level rounds; Fortitude negates, and a "
                           "new save each round ends it; not again for a day.", conditions=["nauseated"]),
    hex_("hags-eye", "Hag's Eye", "An invisible sensor as arcane eye, witch level minutes a day.",
         spells=["arcane-eye"]),
    hex_("major-healing", "Major Healing", "Touch: cure serious wounds (cure critical wounds at 15th) at her caster "
                                           "level; not again on the same creature for a day.",
         spells=["cure-serious-wounds", "cure-critical-wounds"]),
    hex_("nightmares", "Nightmares", "A creature within 12 hexes suffers nightmare whenever it rests; Will negates, "
                                     "then a save each night.", spells=["nightmare"]),
    hex_("retribution", "Retribution", "A creature within 12 hexes takes half the melee damage it deals, ignoring "
                                       "resistances and DR, for Int modifier rounds; Will negates.",
         duration="intMod"),
    hex_("vision", "Vision", "After 1 minute of touch, a creature (not herself) glimpses its future within a year; "
                             "unwilling creatures get a Will save."),
    hex_("waxen-image", "Waxen Image", "Full-round action: a wax copy of a creature within 6 hexes (Will negates) lets "
                                       "her control it for Int modifier standard actions (move, hit itself, fall "
                                       "prone, drop items) or sicken and stagger it; a new save each use.",
         uses="intMod"),
    hex_("weather-control", "Weather Control", "Control weather once a day, after an hour of chanting.",
         spells=["control-weather"]),
]
GRAND_HEXES = [
    hex_("death-curse", "Death Curse", "A creature within 6 hexes (Will negates) is fatigued, then exhausted, then dies "
                                       "on the third round unless it makes a Fortitude save (exhausted and 4d6 + witch "
                                       "level damage); not again for a day.", conditions=["fatigued", "exhausted"]),
    hex_("eternal-slumber", "Eternal Slumber", "Touch: sleeps forever (Will negates) until wish or her death; can be "
                                               "put in food or drink; not again for a day.", conditions=["asleep"]),
    hex_("forced-reincarnation", "Forced Reincarnation", "A creature within 6 hexes dies and is reincarnated (Will "
                                                         "negates); not again for a day.", spells=["reincarnate"]),
    hex_("life-giver", "Life Giver", "Once a day, full-round action: touch a dead creature to bring it back as "
                                     "resurrection, with no material component.", spells=["resurrection"]),
    hex_("natural-disaster", "Natural Disaster", "Once a day: storm of vengeance with an earthquake from the second "
                                                 "round, while she concentrates.",
         spells=["storm-of-vengeance", "earthquake"]),
]


def patron(id_, name, ids):
    return {"id": id_, "name": {"en": name, "it": None}, "source": "pf1-apg",
            "spells": {str(lv): ({"id": i} if isinstance(i, str) else i) for lv, i in zip(range(2, 19, 2), ids)}}


PATRONS = [
    patron("agility", "Agility", ["jump", "cats-grace", "haste", "freedom-of-movement", "polymorph", "cats-grace-mass",
                                  "ethereal-jaunt", "animal-shapes", "shapechange"]),
    patron("animals", "Animals", ["charm-animal", "speak-with-animals", "dominate-animal", "summon-natures-ally-iv",
                                  "animal-growth", "antilife-shell", "beast-shape-iv", "animal-shapes",
                                  "summon-natures-ally-ix"]),
    patron("deception", "Deception", ["ventriloquism", "invisibility", "blink", "confusion", "passwall",
                                      "programmed-image", "invisibility-mass", "scintillating-pattern", "time-stop"]),
    patron("elements", "Elements", ["shocking-grasp", "flaming-sphere", "fireball", "wall-of-ice", "flame-strike",
                                    "freezing-sphere", "vortex",
                                    "fire-storm", "meteor-swarm"]),
    patron("endurance", "Endurance", ["endure-elements", "bears-endurance", "protection-from-energy", "spell-immunity",
                                      "spell-resistance", "bears-endurance-mass", "restoration-greater", "iron-body",
                                      "miracle"]),
    patron("plague", "Plague", ["detect-undead", "command-undead", "contagion", "animate-dead", "giant-vermin",
                                "create-undead", "control-undead", "create-greater-undead", "energy-drain"]),
    patron("shadow", "Shadow", ["silent-image", "darkness", "deeper-darkness", "shadow-conjuration",
                                "shadow-evocation", "shadow-walk", "shadow-conjuration-greater",
                                "shadow-evocation-greater", "shades"]),
    patron("strength", "Strength", ["divine-favor", "bulls-strength", "magic-weapon-greater", "divine-power",
                                    "righteous-might", "bulls-strength-mass", "giant-form-i", "giant-form-ii",
                                    "shapechange"]),
    patron("transformation", "Transformation", ["jump", "bears-endurance", "beast-shape-i", "beast-shape-ii",
                                                "beast-shape-iii", "form-of-the-dragon-i", "form-of-the-dragon-ii",
                                                "form-of-the-dragon-iii", "shapechange"]),
    patron("trickery", "Trickery", ["animate-rope", "mirror-image", "major-image", "hallucinatory-terrain",
                                    "mirage-arcana", "mislead", "reverse-gravity", "screen", "time-stop"]),
    patron("water", "Water", [{"id": "bless-water", "alternative": "curse-water"}, "slipstream", "water-breathing",
                              "control-water", "geyser", {"id": "elemental-body-iii", "limit": "water only"},
                              {"id": "elemental-body-iv", "limit": "water only"}, "seamantle", "tsunami"]),
    patron("wisdom", "Wisdom", ["shield-of-faith", "owls-wisdom", "magic-vestment", "globe-of-invulnerability-lesser",
                                "dream", "globe-of-invulnerability", "spell-turning", "protection-from-spells",
                                "mages-disjunction"]),
]

if __name__ == "__main__":
    check_core_tables()
    data = load("spells.json")
    by_id = {s["id"]: s for s in data["spells"]}
    not_in_index = []
    for lvl, names in WITCH_LIST.items():
        for name in names.split(", "):
            sid = spell_id(name)
            if sid in by_id:
                by_id[sid]["levels"]["witch"] = lvl
            else:
                not_in_index.append(name)
    dump("spells.json", data)
    upsert("classes.json", None, [WITCH])
    upsert("kits.json", None, [kit("witch", 105, [("quarterstaff", 1), ("dagger", 1), ("light-crossbow", 1)], None,
                                   None, [("crossbow-bolts", 1), ("spell-component-pouch", 1)] + ADVENTURING_GEAR)],
           id_key="class")
    dump("witch-options.json", {
        "note": "Witch hexes and patrons (Advanced Player's Guide). Major hexes from 10th level, grand hexes from 18th. "
                "A patron's spells are keyed by the witch level that adds them. Left out: the coven hex.",
        "hexes": HEXES, "majorHexes": MAJOR_HEXES, "grandHexes": GRAND_HEXES, "patrons": PATRONS,
        "witchListNotInIndex": sorted(not_in_index)})
    print(f"witch: {sum('witch' in s['levels'] for s in data['spells'])} witch spells in the index, "
          f"{len(not_in_index)} not in it; {len(HEXES)} + {len(MAJOR_HEXES)} + {len(GRAND_HEXES)} hexes, "
          f"{len(PATRONS)} patrons")
