"""Nine new playable races from the Advanced Race Guide, with their standard racial traits only (no alternate traits,
favored class options or heritages), verified 19-12-2026 on legacy.aonprd.com/advancedRaceGuide/featuredRaces/
(aasimars, tieflings, goblins, hobgoblins, kobolds, orcs, catfolk, ratfolk, tengus .html). Adds the source pf1-arg
(Section 15 text from legacy.aonprd.com/openGameLicense.html) and the languages Catfolk and Tengu to rules.json.
Left out: the dhampir (positive energy harms it and negative energy heals it, so the companion's cure spells would
hurt it) and, for now, ifrit, oread, sylph and undine.
Distances in hexes (30 ft. = 6). Featured races are not balanced like the core ones: ability modifiers are as printed.
Aasimars and tieflings are native outsiders: spells that affect only humanoids (charm person, enlarge person, hold
person) do not affect them."""
import json
import os

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "data")
SOURCE = {"id": "pf1-arg", "title": "Pathfinder Roleplaying Game Advanced Race Guide",
          "section15": "Pathfinder Roleplaying Game Advanced Race Guide. \u00a9 2012, Paizo Publishing, LLC; Authors: Dennis "
                       "Baker, Jesse Benner, Benjamin Bruck, Jason Bulmahn, Adam Daigle, Jim Groves, Tim Hitchcock, Hal "
                       "MacLean, Jason Nelson, Stephen Radney-MacFarland, Owen K.C. Stephens, Todd Stewart, and Russ "
                       "Taylor.",
          "readFrom": ["legacy.aonprd.com (official Paizo PRD)"], "readDate": "2026-12-19"}
LANGUAGES = [{"id": "catfolk", "name": {"en": "Catfolk", "it": None}},
             {"id": "tengu", "name": {"en": "Tengu", "it": None}}]


def trait(id_, name, category, text, effects=None):
    t = {"id": id_, "name": {"en": name, "it": None}, "category": category, "text": text}
    if effects:
        t["effects"] = effects
    return t


def mod(stat, value, bonus_type="racial", when=None):
    m = {"type": "modifier", "stat": stat, "value": value, "bonusType": bonus_type}
    if when:
        m["when"] = when
    return m


def rule(id_, **kw):
    return dict({"type": "rule", "id": id_}, **kw)


DARKVISION = trait("darkvision", "Darkvision", "sense", "Sees in the dark up to 12 hexes (60 ft).")
LOW_LIGHT = trait("low-light-vision", "Low-Light Vision", "sense", "Sees twice as far as a human in dim light.")
LIGHT_SENSITIVITY = trait("light-sensitivity", "Light Sensitivity", "weakness",
                          "Dazzled in bright sunlight or within the radius of a daylight spell.",
                          [{"type": "condition", "id": "dazzled", "when": "in-bright-light"}])


def race(id_, name, scores, type_, subtypes, size, speed, senses, starting, bonus, traits, familiarity=None):
    r = {"id": id_, "name": {"en": name, "it": None}, "source": "pf1-arg", "abilityScores": scores, "type": type_,
         "subtypes": subtypes, "size": size, "speed": speed, "senses": senses,
         "languages": {"starting": starting, "bonus": bonus}, "traits": traits}
    if familiarity:
        r["weaponFamiliarity"] = familiarity
    return r


def planar(id_, name, scores, starting, bonus, resist, skills, spell, extra=(), choose_one=None):
    skill_names = " and ".join(s.replace("-", " ").title() for s in skills)
    r = race(id_, name, scores, "outsider", ["native"], "medium", 6, {"darkvision": 12}, starting, bonus, [
        trait("native-outsider", "Native Outsider", "race",
              "Outsider native to the Material Plane: spells that affect only humanoids do not affect it; it eats "
              "and sleeps and can be raised normally."),
        DARKVISION,
        trait(resist[0], resist[1], "defense", f"Resistance 5 to {', '.join(resist[2][:-1])} and {resist[2][-1]}.",
              [rule("energy-resistance", resistances={e: 5 for e in resist[2]})]),
        trait("skilled", "Skilled", "skill", f"+2 racial bonus on {skill_names} checks.", [mod(s, 2) for s in skills]),
        trait("spell-like-ability", "Spell-Like Ability", "magic",
              f"{spell.replace('-', ' ').capitalize()} once per day as a spell-like ability (caster level = your level).",
              [rule("spell-like-abilities", uses="1/day", each=True, spells=[spell], casterLevel="level")]),
        *extra])
    if choose_one:
        r["languages"]["startingChooseOne"] = choose_one
    return r


RACES = [
    planar("aasimar", "Aasimar", {"wis": 2, "cha": 2}, ["common", "celestial"],
           ["draconic", "dwarven", "elven", "gnome", "halfling", "sylvan"],
           ("celestial-resistance", "Celestial Resistance", ["acid", "cold", "electricity"]), ["diplomacy", "perception"], "daylight"),
    planar("tiefling", "Tiefling", {"dex": 2, "int": 2, "cha": -2}, ["common"],
           ["abyssal", "draconic", "dwarven", "elven", "gnome", "goblin", "halfling", "infernal", "orc"],
           ("fiendish-resistance", "Fiendish Resistance", ["cold", "electricity", "fire"]), ["bluff", "stealth"], "darkness",
           [trait("fiendish-sorcery", "Fiendish Sorcery", "class",
                  "A sorcerer with the Abyssal or Infernal bloodline treats her Charisma as 2 points higher for all "
                  "sorcerer class abilities.",
                  [rule("bloodline-charisma-bonus", bloodlines=["abyssal", "infernal"], value=2)])],
           choose_one=["abyssal", "infernal"]),
    race("goblin", "Goblin", {"dex": 4, "str": -2, "cha": -2}, "humanoid", ["goblinoid"], "small", 6,
         {"darkvision": 12}, ["goblin"], ["common", "draconic", "dwarven", "gnoll", "gnome", "halfling", "orc"],
         [trait("fast", "Fast", "movement", "Base speed 6 hexes (30 ft) despite being Small."), DARKVISION,
          trait("skilled", "Skilled", "skill", "+4 racial bonus on Ride and Stealth checks.",
                [mod("ride", 4), mod("stealth", 4)])]),
    race("hobgoblin", "Hobgoblin", {"dex": 2, "con": 2}, "humanoid", ["goblinoid"], "medium", 6, {"darkvision": 12},
         ["common", "goblin"], ["draconic", "dwarven", "infernal", "giant", "orc"],
         [DARKVISION, trait("sneaky", "Sneaky", "skill", "+4 racial bonus on Stealth checks.", [mod("stealth", 4)])]),
    race("kobold", "Kobold", {"dex": 2, "str": -4, "con": -2}, "humanoid", ["reptilian"], "small", 6,
         {"darkvision": 12}, ["draconic"], ["common", "dwarven", "gnome", "undercommon"],
         [DARKVISION,
          trait("armor", "Armor", "defense", "+1 natural armor bonus to AC.", [mod("ac", 1, "natural-armor")]),
          trait("crafty", "Crafty", "skill",
                "+2 racial bonus on Craft (trapmaking), Perception and Profession (miner); Craft (trapmaking) and "
                "Stealth are always class skills.",
                [mod("craft", 2, when="trapmaking"), mod("perception", 2), mod("profession", 2, when="miner"),
                 rule("always-class-skills", skills=["craft", "stealth"], note="craft: trapmaking only")]),
          LIGHT_SENSITIVITY]),
    race("orc", "Orc", {"str": 4, "int": -2, "wis": -2, "cha": -2}, "humanoid", ["orc"], "medium", 6,
         {"darkvision": 12}, ["common", "orc"], ["dwarven", "giant", "gnoll", "goblin", "undercommon"],
         [DARKVISION,
          trait("ferocity", "Ferocity", "defense",
                "Stays conscious and keeps fighting below 0 hit points; still staggered and loses 1 hit point each "
                "round.", [rule("ferocity", condition="staggered", hpLossPerRound=1)]),
          trait("weapon-familiarity", "Weapon Familiarity", "weapons",
                "Proficient with greataxes and falchions; weapons with 'orc' in the name count as martial."),
          LIGHT_SENSITIVITY],
         {"proficiencies": ["greataxe", "falchion"], "treatedAsMartial": "orc"}),
    race("catfolk", "Catfolk", {"dex": 2, "cha": 2, "wis": -2}, "humanoid", ["catfolk"], "medium", 6,
         {"lowLightVision": True}, ["common", "catfolk"],
         ["elven", "gnoll", "gnome", "goblin", "halfling", "orc", "sylvan"],
         [LOW_LIGHT,
          trait("cats-luck", "Cat's Luck", "defense",
                "Once per day, before rolling a Reflex save, roll it twice and take the better result.",
                [rule("roll-twice-take-better", roll="reflex", uses="1/day")]),
          trait("natural-hunter", "Natural Hunter", "skill", "+2 racial bonus on Perception, Stealth and Survival checks.",
                [mod("perception", 2), mod("stealth", 2), mod("survival", 2)]),
          trait("sprinter", "Sprinter", "movement", "+2 hexes (10 ft) of speed when charging, running or withdrawing.",
                [mod("speed", 2, when="charge-run-or-withdraw")])]),
    race("ratfolk", "Ratfolk", {"dex": 2, "int": 2, "str": -2}, "humanoid", ["ratfolk"], "small", 4,
         {"darkvision": 12}, ["common"],
         ["aklo", "draconic", "dwarven", "gnoll", "gnome", "goblin", "halfling", "orc", "undercommon"],
         [trait("slow-speed", "Slow Speed", "movement", "Base speed 4 hexes (20 ft)."), DARKVISION,
          trait("rodent-empathy", "Rodent Empathy", "skill", "+4 racial bonus on Handle Animal checks to influence rodents.",
                [mod("handle-animal", 4, when="influence-rodents")]),
          trait("swarming", "Swarming", "attack",
                "Two ratfolk can share one hex; if both attack the same foe, they flank it as if on opposite sides.",
                [rule("share-hex-with-same-race", max=2, flanking=True)]),
          trait("tinker", "Tinker", "skill", "+2 racial bonus on Craft (alchemy), Perception and Use Magic Device checks.",
                [mod("craft", 2, when="alchemy"), mod("perception", 2), mod("use-magic-device", 2)])]),
    race("tengu", "Tengu", {"dex": 2, "wis": 2, "con": -2}, "humanoid", ["tengu"], "medium", 6,
         {"lowLightVision": True}, ["common", "tengu"], "any-except-secret",
         [LOW_LIGHT,
          trait("sneaky", "Sneaky", "skill", "+2 racial bonus on Perception and Stealth checks.",
                [mod("perception", 2), mod("stealth", 2)]),
          trait("gifted-linguist", "Gifted Linguist", "skill",
                "+4 racial bonus on Linguistics checks; learns 2 languages for each rank in Linguistics.",
                [mod("linguistics", 4), rule("languages-per-linguistics-rank", value=2)]),
          trait("swordtrained", "Swordtrained", "weapons", "Proficient with sword-like weapons (see weaponFamiliarity)."),
          trait("natural-weapon", "Natural Weapon", "attack",
                "A bite that deals 1d3 damage (primary when used alone, secondary alongside weapons).",
                [rule("natural-attack", attack={"name": "bite", "damage": "1d3",
                                                "damageTypes": ["bludgeoning", "piercing", "slashing"]})])],
         {"proficiencies": ["bastard-sword", "dagger", "elven-curve-blade", "falchion", "greatsword", "kukri",
                            "longsword", "punching-dagger", "rapier", "scimitar", "short-sword", "two-bladed-sword"],
          "treatedAsMartial": None}),
]


def load(name):
    with open(os.path.join(D, name), encoding="utf-8") as f:
        return json.load(f)


def dump(name, data):
    with open(os.path.join(D, name), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


if __name__ == "__main__":
    races = load("races.json")
    ids = {r["id"] for r in RACES}
    dump("races.json", [r for r in races if r["id"] not in ids] + RACES)
    rules = load("rules.json")
    have = {lang["id"] for lang in rules["languages"]}
    rules["languages"] += [lang for lang in LANGUAGES if lang["id"] not in have]
    dump("rules.json", rules)
    sources = load("sources.json")
    sources["sources"] = [s for s in sources["sources"] if s["id"] != SOURCE["id"]] + [SOURCE]
    dump("sources.json", sources)
    print(f"races: {len(races) - len(ids & {r['id'] for r in races}) + len(RACES)} ({len(RACES)} from the Advanced Race Guide)")
