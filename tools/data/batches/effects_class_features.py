"""Effects for every class feature gained by 4th level, for the 15 classes and their archetypes, and for the racial
traits that still had none. The numbers come from the feature texts and values already in classes.json and races.json (Core Rulebook,
Advanced Player's Guide, Ultimate Magic, Advanced Race Guide, verified when those records were made); a feature that
grows later carries its full scaling formula. Distances in hexes (1 hex = 5 ft)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from class_kit import load, dump  # noqa: E402


def mod(stat, value, bonus_type="untyped", when=None):
    m = {"type": "modifier", "stat": stat, "value": value, "bonusType": bonus_type}
    if when:
        m["when"] = when
    return m


def rule(id_, **kw):
    return dict({"type": "rule", "id": id_}, **kw)


def feat(fid):
    return [rule("bonus-feat", feat=fid)]


CANTRIPS_KNOWN = [rule("cantrips-at-will", prepared=False)]
CANTRIPS_PREPARED = [rule("cantrips-at-will", prepared=True)]
EVASION = [rule("evasion", armor=["none", "light"])]
UNCANNY = [rule("uncanny-dodge")]
TRAP_SENSE = [mod("reflex", "floor(level / 3)", when="vs-traps"), mod("ac", "floor(level / 3)", "dodge",
                                                                          when="vs-trap-attacks")]
WILD_EMPATHY = [rule("wild-empathy", check="1d20 + level + chaMod", magicalBeastPenalty=-4)]
SPELL_SWAP = [rule("spell-swap", everyEvenLevelFrom=4)]
SNEAK_DICE = "floor((level + 1) / 2)"
CHANNEL = [{"type": "heal", "dice": "1d6", "diceCount": SNEAK_DICE, "areaHexes": 6, "uses": "3 + chaMod",
            "action": "standard"},
           {"type": "damage", "dice": "1d6", "diceCount": SNEAK_DICE, "damageType": "positive-energy", "areaHexes": 6,
            "save": "will-half", "dc": "10 + floor(level / 2) + chaMod", "targets": "undead"},
           rule("channel-energy-choice", positive="heal-living-or-harm-undead",
                negative="heal-undead-or-harm-living (damage type negative-energy)")]

FEATURES = {
    "barbarian": {
        "fast-movement": [mod("speed", 2, when="no-heavy-armor-or-heavy-load")],
        "rage": [rule("rage", rounds="4 + conMod + 2 * (level - 1)", action="free", fatigueAfter="2x-rounds"),
                 mod("str", 4, "morale", when="raging"), mod("con", 4, "morale", when="raging"),
                 mod("will", 2, "morale", when="raging"), mod("ac", -2, "penalty", when="raging"),
                 rule("raging-restrictions", noConcentrationSkills=True, noSpellcasting=True)],
        "rage-power": [rule("choose-option", file="rage-powers.json", count=1)],
        "uncanny-dodge": UNCANNY,
        "trap-sense": TRAP_SENSE,
    },
    "bard": {
        "bardic-knowledge": [mod("skill-checks", "max(1, floor(level / 2))", when="knowledge"),
                             rule("untrained-skill-use", skill="knowledge:any")],
        "bardic-performance": [rule("performance-rounds", rounds="4 + chaMod + 2 * (level - 1)", action="standard",
                                    oneAtATime=True)],
        "cantrips": CANTRIPS_KNOWN,
        "countersong": [rule("performance", performance="countersong", rangeHexes=6,
                             effect="allies use your Perform result instead of saves vs sonic or language-dependent magic")],
        "distraction": [rule("performance", performance="distraction", rangeHexes=6,
                             effect="allies use your Perform result instead of saves vs pattern or figment illusions")],
        "fascinate": [rule("performance", performance="fascinate", rangeHexes=18, save="will",
                           dc="10 + floor(level / 2) + chaMod", targets="1 + floor((level - 1) / 3)",
                           condition="fascinated")],
        "inspire-courage": [mod("saves", "1 + floor((level + 1) / 6)", "morale", when="allies-vs-charm-or-fear"),
                            mod("attack", "1 + floor((level + 1) / 6)", "competence", when="allies-inspired"),
                            mod("weapon-damage", "1 + floor((level + 1) / 6)", "competence", when="allies-inspired")],
        "versatile-performance": [rule("versatile-performance", count="1 + floor((level - 2) / 4)")],
        "well-versed": [mod("saves", 4, when="vs-bardic-performance-sonic-or-language-dependent")],
        "inspire-competence": [mod("chosen-skill", "2 + floor((level - 3) / 4)", "competence",
                                   when="one-ally-within-6-hexes")],
    },
    "cleric": {
        "aura": [rule("alignment-aura", strength="level")],
        "channel-energy": CHANNEL,
        "domains": [rule("choose-option", file="domains.json", count=2), rule("domain-spell-slot", perLevel=1)],
        "orisons": CANTRIPS_PREPARED,
        "spontaneous-casting": [rule("spontaneous-casting", spells="cure-or-inflict")],
    },
    "druid": {
        "nature-bond": [rule("choose", options=["animal-companion", "domain"], domains=["air", "animal", "earth",
                                                                                         "fire", "plant", "water",
                                                                                         "weather"],
                             companionLevel="level")],
        "nature-sense": [mod("knowledge-nature", 2), mod("survival", 2)],
        "orisons": CANTRIPS_PREPARED,
        "wild-empathy": WILD_EMPATHY,
        "woodland-stride": [rule("ignore-natural-undergrowth"), rule("immune-to-thorns-and-briars")],
        "trackless-step": [rule("cannot-be-tracked", where="natural-surroundings")],
        "resist-natures-lure": [mod("saves", 4, when="vs-fey-spell-like-or-supernatural-or-plant-effects")],
        "wild-shape": [rule("wild-shape", uses="1 + floor((level - 4) / 2)", durationHoursPerLevel=1,
                            forms="values.forms", spell="beast-shape-i")],
    },
    "fighter": {
        "bonus-feat": [rule("bonus-feat", types=["combat"], swapEvery4LevelsFrom=4)],
        "bravery": [mod("will", "floor((level + 2) / 4)", when="vs-fear")],
        "armor-training": [rule("armor-training", step="min(4, 1 + floor((level - 3) / 4))",
                                checkPenaltyReduction="step", maxDexIncrease="step",
                                fullSpeedIn={"3": "medium", "7": "heavy"})],
    },
    "monk": {
        "ac-bonus": [mod("ac", "max(0, wisMod) + floor(level / 4)", when="unarmored-unencumbered"),
                     mod("cmd", "max(0, wisMod) + floor(level / 4)", when="unarmored-unencumbered")],
        "flurry-of-blows": [rule("flurry-of-blows", bab="level", extraAttacks="extraTable", penalty=-2)],
        "unarmed-strike": feat("improved-unarmed-strike") + [rule("unarmed-damage", table="extraTable")],
        "stunning-fist": feat("stunning-fist") + [rule("stunning-fist-uses", uses="level"),
                                                  rule("stunning-fist-conditions",
                                                       byLevel={"4": "fatigued", "8": "sickened", "12": "staggered",
                                                                "16": "blinded-or-deafened", "20": "paralyzed"})],
        "bonus-feat": [rule("bonus-feat", fromList="values.list", ignorePrerequisites=True)],
        "evasion": EVASION,
        "fast-movement": [mod("speed", "2 * floor(level / 3)", when="unarmored-unencumbered")],
        "maneuver-training": [rule("cmb-uses-level-as-bab")],
        "still-mind": [mod("saves", 2, when="vs-enchantment")],
        "ki-pool": [rule("ki-pool", points="floor(level / 2) + wisMod",
                         spend={"extra-flurry-attack": 1, "dodge-ac-4": 1, "speed-plus-4-hexes": 1}),
                    rule("unarmed-strikes-count-as", byLevel={"4": "magic", "7": "cold-iron-and-silver",
                                                              "10": "lawful", "16": "adamantine"})],
        "slow-fall": [rule("slow-fall", hexes="2 * floor(level / 2)", needsWallWithinHexes=1)],
    },
    "paladin": {
        "code-of-conduct": [rule("code-of-conduct", alignment="lg", loseFeaturesUntil="atonement")],
        "aura-of-good": [rule("alignment-aura", strength="level", alignment="good")],
        "detect-evil": [rule("spell-like-abilities", uses="at-will", spells=["detect-evil"])],
        "smite-evil": [rule("smite", uses="1 + floor((level - 1) / 3)", action="swift",
                            attackBonus="chaMod", damageBonus="level", acBonus="chaMod", bonusType="deflection",
                            doubleFirstHitVs=["evil-outsider", "evil-dragon", "undead"], bypassDr=True)],
        "divine-grace": [mod("saves", "max(0, chaMod)")],
        "lay-on-hands": [{"type": "heal", "dice": "1d6", "diceCount": "floor(level / 2)",
                          "uses": "floor(level / 2) + chaMod", "action": "standard"},
                         rule("lay-on-hands-self", action="swift"),
                         rule("harms-undead", attack="melee-touch", save="will-half")],
        "aura-of-courage": [{"type": "immunity", "stat": "fear"},
                            mod("saves", 4, "morale", when="allies-within-2-hexes-vs-fear")],
        "divine-health": [{"type": "immunity", "stat": "disease"}],
        "mercy": [rule("choose-option", feature="mercy", fromList="values.list", count=1)],
        "channel-positive-energy": [rule("channel-energy", costLayOnHands=2, clericLevel="level")],
    },
    "ranger": {
        "favored-enemy": [mod("attack", 2, when="vs-favored-enemy"), mod("weapon-damage", 2, when="vs-favored-enemy"),
                          rule("favored-enemy-skills", value=2,
                               skills=["bluff", "knowledge:any", "perception", "sense-motive", "survival"]),
                          rule("favored-enemy-progression", newTypeAt=[5, 10, 15, 20], bonusIncrease=2)],
        "track": [mod("survival", "max(1, floor(level / 2))", when="follow-tracks")],
        "wild-empathy": WILD_EMPATHY,
        "combat-style-feat": [rule("bonus-feat", fromList="values.styles", ignorePrerequisites=True,
                                   armor=["none", "light", "medium"])],
        "endurance": feat("endurance"),
        "favored-terrain": [mod("initiative", 2, when="in-favored-terrain"),
                            rule("favored-terrain-skills", value=2,
                                 skills=["knowledge-geography", "perception", "stealth", "survival"]),
                            rule("leave-no-trail", where="favored-terrain"),
                            rule("favored-terrain-progression", newTerrainAt=[8, 13, 18], bonusIncrease=2)],
        "hunters-bond": [rule("choose", options=["companions", "animal-companion"],
                              companions={"share": "half-favored-enemy-bonus", "rangeHexes": 6, "action": "move",
                                          "rounds": "wisMod"},
                              companionLevel="level - 3")],
    },
    "rogue": {
        "sneak-attack": [{"type": "damage", "dice": "1d6", "diceCount": SNEAK_DICE, "damageType": "precision",
                          "when": "target-denied-dex-or-flanked", "rangedMaxHexes": 6, "notOnCritical": True}],
        "trapfinding": [mod("perception", "max(1, floor(level / 2))", when="find-traps"),
                        mod("disable-device", "max(1, floor(level / 2))"), rule("disarm-magic-traps")],
        "evasion": EVASION,
        "rogue-talent": [rule("choose-option", file="rogue-talents.json", count=1)],
        "trap-sense": TRAP_SENSE,
        "uncanny-dodge": UNCANNY,
    },
    "sorcerer": {
        "bloodline": [rule("choose-option", file="bloodlines.json", count=1, permanent=True)],
        "bloodline-power": [rule("gain-option-powers", file="bloodlines.json", atLevels=[1, 3, 9, 15, 20])],
        "bloodline-spell": [rule("gain-option-spells", file="bloodlines.json")],
        "cantrips": CANTRIPS_KNOWN,
        "eschew-materials": feat("eschew-materials"),
        "spell-swap": SPELL_SWAP,
    },
    "wizard": {
        "arcane-bond": [rule("choose", options=["familiar", "bonded-object"],
                             objects=["amulet", "ring", "staff", "wand", "weapon"],
                             bondedObject={"castSpellbookSpell": "1/day", "concentrationWithoutIt": "dc 20 + spellLevel"})],
        "arcane-school": [rule("choose-option", file="arcane-schools.json", count=1, oppositionSchools=2,
                               extraSlotPerLevel=1)],
        "cantrips": CANTRIPS_PREPARED,
        "scribe-scroll": feat("scribe-scroll"),
    },
    "oracle": {
        "mystery": [rule("choose-option", file="mysteries.json", count=1, permanent=True)],
        "oracles-curse": [rule("choose-option", file="mysteries.json", list="curses", count=1, permanent=True)],
        "orisons": CANTRIPS_KNOWN,
        "cure-or-inflict-spells": [rule("bonus-spells-known", choose=["cure", "inflict"], fromList="values")],
        "revelation": [rule("choose-option", file="mysteries.json", list="revelations", count=1)],
        "mystery-spell": [rule("gain-option-spells", file="mysteries.json")],
        "spell-swap": SPELL_SWAP + [rule("spell-swap-excludes", kinds=["cure", "inflict", "mystery"])],
    },
    "magus": {
        "arcane-pool": [rule("arcane-pool", points="max(1, floor(level / 2)) + intMod", action="swift",
                             enhancement="min(5, 1 + floor((level - 1) / 4))", duration={"unit": "minutes",
                                                                                        "value": 1},
                             propertiesFromLevel=5)],
        "cantrips": CANTRIPS_PREPARED,
        "spell-combat": [rule("spell-combat", action="full-round", attackPenalty=-2,
                              concentrationBonusFrom8=2, weapon="light-or-one-handed", otherHandFree=True)],
        "spellstrike": [rule("spellstrike", deliverTouchWith="free-melee-attack", criticalDoublesSpell=True)],
        "magus-arcana": [rule("choose-option", file="magus-arcana.json", count=1)],
        "spell-recall": [rule("spell-recall", action="swift", cost="max(1, spellLevel)")],
    },
    "witch": {
        "cantrips": CANTRIPS_PREPARED,
        "hex": [rule("choose-option", file="witch-options.json", list="hexes", count=1),
                rule("hex-rules", action="standard", provokes=False, dc="10 + floor(level / 2) + intMod")],
        "witchs-familiar": [rule("familiar", file="familiars.json", masterLevel="level", storesSpells=True,
                                 deliversTouchFromLevel=3, replacementCostCpPerLevel=50000)],
        "patron-spells": [rule("gain-option-spells", file="witch-options.json", list="patrons")],
    },
    "alchemist": {
        "alchemy": [rule("extracts", prepareMinutes=1, drinkAction="standard", startingFormulae="2 + intMod"),
                    mod("craft", "level", when="alchemy")],
        "bomb": [{"type": "damage", "dice": "1d6", "diceCount": "floor((level + 1) / 2)", "bonus": "intMod",
                  "damageType": "fire", "attack": "ranged-touch", "rangeHexes": 4, "uses": "level + intMod",
                  "action": "standard"},
                 rule("splash", damage="minimum-of-direct-hit", save="reflex-half", dc="10 + floor(level / 2) + intMod")],
        "brew-potion": feat("brew-potion"),
        "mutagen": [rule("mutagen", brewHours=1, drinkAction="standard", naturalArmor=2, abilityBonus=4,
                         abilityPenalty=-2, pairs={"str": "int", "dex": "wis", "con": "cha"},
                         duration={"unit": "minutes", "value": "10 * level"}, othersSave="fortitude",
                         othersCondition="nauseated")],
        "throw-anything": feat("throw-anything") + [rule("splash-weapon-damage-bonus", value="intMod")],
        "discovery": [rule("choose-option", file="alchemist-discoveries.json", count=1)],
        "poison-resistance": [mod("saves", "2 * min(3, 1 + floor((level - 2) / 3))", when="vs-poison"),
                              rule("immunity-from-level", to="poison", level=10)],
        "poison-use": [rule("no-accidental-poisoning")],
        "swift-alchemy": [rule("alchemical-crafting-time", multiplier=0.5), rule("apply-poison", action="move")],
    },
}

ARCHETYPE_FEATURES = {
    ("invulnerable-rager", "invulnerability"): [rule("damage-reduction", value="floor(level / 2)", bypass="-",
                                                     nonlethalMultiplier=2)],
    ("invulnerable-rager", "extreme-endurance"): [rule("endure-elements", climate="hot-or-cold"),
                                                  rule("energy-resistance", choose=["fire", "cold"],
                                                       value="floor((level - 3) / 3)")],
    ("savage-barbarian", "naked-courage"): [mod("ac", "1 + floor((level - 3) / 6)", "dodge", when="no-armor"),
                                            mod("saves", "1 + floor((level - 3) / 6)", "morale",
                                                when="no-armor-vs-fear")],
    ("arcane-duelist", "arcane-strike"): feat("arcane-strike"),
    ("arcane-duelist", "rallying-cry"): [rule("performance", performance="rallying-cry", rangeHexes=6,
                                              effect="allies use your Intimidate result instead of saves vs fear and "
                                                     "despair, retrying each round")],
    ("arcane-duelist", "duelist-bonus-feats"): [rule("bonus-feat-by-level", byLevel="values.feats",
                                                     ignorePrerequisites=True), rule("bonus-feat",
                                                                                     feat="combat-casting")],
    ("archivist", "naturalist"): [rule("performance", performance="naturalist", rangeHexes=6,
                                       bonus="1 + floor((level + 1) / 6)", bonusType="insight",
                                       stats=["ac", "attack", "saves"], when="vs-identified-creature-kind")],
    ("archivist", "archivist-lore-master"): [rule("take-20-knowledge", uses="1 + floor((level - 2) / 6)")],
    ("archivist", "magic-lore"): [mod("spellcraft", "floor(level / 2)", when="identify-items-or-read-scrolls"),
                                  rule("disarm-magic-traps"),
                                  mod("saves", 4, when="vs-magic-traps-language-dependent-or-magic-writing")],
    ("cave-druid", "cavesense"): [mod("knowledge-dungeoneering", 2), mod("survival", 2)],
    ("cave-druid", "tunnelrunner"): [rule("squeeze-and-rubble-at-full-speed")],
    ("cave-druid", "lightfoot"): [rule("undetectable-by", sense="tremorsense")],
    ("cave-druid", "resist-subterranean-corruption"): [mod("saves", 2, when="vs-ooze-or-aberration-abilities")],
    ("two-handed-fighter", "shattering-strike"): [rule("maneuver-bonus", maneuver="sunder",
                                                       cmb="1 + floor((level - 2) / 4)",
                                                       cmd="1 + floor((level - 2) / 4)"),
                                                  rule("object-damage-bonus", value="1 + floor((level - 2) / 4)")],
    ("two-handed-fighter", "overhand-chop"): [rule("strength-damage-multiplier", value=2,
                                                   when="single-attack-two-handed")],
    ("archer", "hawkeye"): [mod("perception", "1 + floor((level - 2) / 4)"),
                            rule("bow-range-increment-bonus", hexes="1 + floor((level - 2) / 4)")],
    ("archer", "trick-shot"): [rule("ranged-maneuver", maneuvers=["disarm", "feint", "sunder"], rangeHexes=6,
                                    cmbPenalty=-4)],
    ("monk-of-the-sacred-mountain", "iron-monk"): feat("toughness") + [mod("ac", 1, "natural-armor")],
    ("monk-of-the-sacred-mountain", "bastion-stance"): [rule("immovable-if-stationary")],
    ("hospitaler", "hospitaler-channel-positive-energy"): [rule("channel-energy", energy="positive",
                                                                clericLevel="level - 3", uses="3 + chaMod")],
    ("guide", "rangers-focus"): [rule("focus-target", action="swift", attackBonus="2 + 2 * floor(level / 5)",
                                      damageBonus="2 + 2 * floor(level / 5)", uses="1 + floor((level - 1) / 3)")],
    ("guide", "terrain-bond"): [rule("share-favored-terrain-bonus", value=2,
                                     stats=["initiative", "perception", "stealth", "survival"]),
                                rule("group-leaves-no-trail")],
    ("scout", "scouts-charge"): [rule("charge-target-flat-footed-for-sneak-attack")],
    ("trapsmith", "careful-disarm"): [rule("trap-sets-off-only-if-fail-by", value=10),
                                      rule("trap-sense-doubled", when="trap-set-off-by-disarm")],
}

DARKVISION = [rule("darkvision", rangeHexes=12)]
LOW_LIGHT = [rule("low-light-vision")]
TRAITS = {
    ("dwarf", "darkvision"): DARKVISION, ("half-orc", "darkvision"): DARKVISION, ("aasimar", "darkvision"): DARKVISION,
    ("tiefling", "darkvision"): DARKVISION, ("goblin", "darkvision"): DARKVISION,
    ("hobgoblin", "darkvision"): DARKVISION, ("kobold", "darkvision"): DARKVISION, ("orc", "darkvision"): DARKVISION,
    ("ratfolk", "darkvision"): DARKVISION,
    ("elf", "low-light-vision"): LOW_LIGHT, ("gnome", "low-light-vision"): LOW_LIGHT,
    ("half-elf", "low-light-vision"): LOW_LIGHT, ("catfolk", "low-light-vision"): LOW_LIGHT,
    ("tengu", "low-light-vision"): LOW_LIGHT,
    ("half-elf", "elf-blood"): [rule("counts-as-race", races=["elf", "human"])],
    ("half-orc", "orc-blood"): [rule("counts-as-race", races=["orc", "human"])],
    ("aasimar", "native-outsider"): [rule("creature-type", creatureType="outsider", subtype="native")],
    ("tiefling", "native-outsider"): [rule("creature-type", creatureType="outsider", subtype="native")],
    ("goblin", "fast"): [rule("base-speed", hexes=6)],
    ("ratfolk", "slow-speed"): [rule("base-speed", hexes=4)],
}

if __name__ == "__main__":
    classes = load("classes.json")
    for c in classes:
        for f in c["features"]:
            if f["id"] in FEATURES.get(c["id"], {}):
                f["effects"] = FEATURES[c["id"]][f["id"]]
    dump("classes.json", classes)
    archetypes = load("archetypes.json")
    for a in archetypes["archetypes"] if isinstance(archetypes, dict) else archetypes:
        for f in a["features"]:
            if (a["id"], f["id"]) in ARCHETYPE_FEATURES:
                f["effects"] = ARCHETYPE_FEATURES[(a["id"], f["id"])]
    dump("archetypes.json", archetypes)
    races = load("races.json")
    for r in races:
        for t in r["traits"]:
            if (r["id"], t["id"]) in TRAITS:
                t["effects"] = TRAITS[(r["id"], t["id"])]
            elif t["id"] in ("weapon-familiarity", "swordtrained"):
                t["effects"] = [rule("weapon-familiarity", list="weaponFamiliarity")]
    dump("races.json", races)
    n = sum(len(v) for v in FEATURES.values())
    print(f"classes: effects for {n} class features and {len(ARCHETYPE_FEATURES)} archetype features up to 4th level; races: effects for {len(TRAITS)} traits and the "
          f"weapon familiarities")
