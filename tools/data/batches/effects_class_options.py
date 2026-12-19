"""Effects for the class options available by 4th level: domain powers, bloodline powers and arcana, arcane school
powers, rage powers, rogue talents (not advanced), oracle revelations and curses (1st-level step), witch hexes,
alchemist discoveries and magus arcana. The numbers come from the texts and values already in the option files (Core
Rulebook, Advanced Player's Guide, Ultimate Magic, verified when those records were made); an option that grows later
carries its scaling formula. Effects at 5th level and beyond that only add new powers stay in the text.
Distances in hexes (1 hex = 5 ft)."""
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


def cond(cid, rounds, **kw):
    return dict({"type": "condition", "id": cid, "duration": {"unit": "rounds", "value": rounds}}, **kw)


def uses(ability):
    return f"3 + {ability}Mod"


HALF = "floor(level / 2)"
HALF_MIN1 = "max(1, floor(level / 2))"
PER5 = "1 + floor(level / 5)"


def bolt(energy, ability, dice="1d6", ranged=True, **kw):
    d = {"type": "damage", "dice": dice, "bonus": HALF, "attack": "ranged-touch" if ranged else "melee-touch",
         "uses": uses(ability), "action": "standard"}
    if energy:
        d["damageType"] = energy
    if ranged:
        d["rangeHexes"] = 6
    d.update(kw)
    return [d]


def touch_condition(cid, rounds, ability, **kw):
    return [cond(cid, rounds, attack="melee-touch", uses=uses(ability), action="standard", **kw)]


def granted(stats, value, bonus_type, rounds, ability, **kw):
    return [rule("granted-bonus", stats=stats, value=value, bonusType=bonus_type, rounds=rounds,
                 attack="melee-touch", uses=uses(ability), action="standard", **kw)]


def sla(spells, use=None, **kw):
    r = rule("spell-like-abilities", spells=spells, **kw)
    if use:
        r["uses"] = use
    return r


def resist(energy, value, at9=None, **kw):
    r = {energy: value}
    out = rule("energy-resistance", resistances=r, **kw)
    if at9:
        out["byLevel"] = {"9": {energy: at9}}
    return out


def natural_claws(byLevel, rounds, **kw):
    return [rule("natural-attack", attack={"name": "claw", "count": 2, "damageByLevel": byLevel,
                                           "damageTypes": ["slashing"]}, rounds=rounds, **kw)]


ALL_CHECKS = ["attack", "skill-checks", "ability-checks", "saves"]

DOMAIN_POWERS = {
    "lightning-arc": bolt("electricity", "wis"),
    "speak-with-animals": [sla(["speak-with-animals"], roundsPerDay="3 + level")],
    "animal-companion": [rule("animal-companion", effectiveDruidLevel="level - 3")],
    "artificers-touch": [sla(["mending"], "at-will"),
                         {"type": "damage", "dice": "1d6", "bonus": HALF, "attack": "melee-touch",
                          "targets": "objects-and-constructs", "ignoreHardnessAndDrUpTo": "level", "uses": uses("wis"),
                          "action": "standard"}],
    "touch-of-chaos": [rule("roll-twice-take-worse", rounds=1, attack="melee-touch", uses=uses("wis"))],
    "dazing-touch": touch_condition("dazed", 1, "wis", maxHitDice="level"),
    "calming-touch": [{"type": "heal", "dice": "1d6", "bonus": "level", "healsNonlethalOnly": True,
                       "uses": uses("wis"), "action": "standard"},
                      rule("remove-conditions", conditions=["fatigued", "shaken", "sickened"])],
    "touch-of-darkness": [rule("miss-chance", value=20, rounds=HALF_MIN1, attack="melee-touch", uses=uses("wis")),
                          rule("bonus-feat", feat="blind-fight")],
    "bleeding-touch": [{"type": "damage", "dice": "1d6", "attack": "melee-touch", "repeats": "every-round",
                        "rounds": HALF_MIN1, "targets": "living", "uses": uses("wis"), "action": "standard"}],
    "destructive-smite": [mod("weapon-damage", HALF_MIN1, "morale", when="one-declared-melee-attack"),
                          rule("uses-per-day", uses=uses("wis"))],
    "acid-dart": bolt("acid", "wis"),
    "touch-of-evil": touch_condition("sickened", HALF_MIN1, "wis"),
    "fire-bolt": bolt("fire", "wis"),
    "touch-of-glory": [rule("granted-bonus", stats=["cha-based-check"], value="level", bonusType="untyped",
                            within={"unit": "hours", "value": 1}, attack="melee-touch", uses=uses("wis"))],
    "touch-of-good": granted(ALL_CHECKS, HALF_MIN1, "sacred", 1, "wis"),
    "rebuke-death": [{"type": "heal", "dice": "1d4", "bonus": HALF, "targets": "below-0-hp", "uses": uses("wis"),
                      "action": "standard"}],
    "lore-keeper": [rule("touch-identify", check="15 + level + wisMod")],
    "touch-of-law": [rule("rolls-as-natural-11", rounds=1, willingOnly=True, uses=uses("wis"))],
    "liberation": [rule("freedom-of-movement", roundsPerDay="level")],
    "bit-of-luck": [rule("roll-twice-take-better", rounds=1, willingOnly=True, uses=uses("wis"))],
    "vision-of-madness": [rule("vision-of-madness", value=HALF_MIN1, rounds=3, attack="melee-touch",
                               uses=uses("wis"))],
    "hand-of-the-acolyte": [rule("throw-melee-weapon", rangeHexes=6, attackAbility="wis", returns=True,
                                 uses=uses("wis"))],
    "inspiring-word": [rule("granted-bonus", stats=ALL_CHECKS, value=2, bonusType="morale", rounds=HALF_MIN1,
                            rangeHexes=6, uses=uses("wis"), action="standard")],
    "wooden-fist": [rule("wooden-fist", roundsPerDay=uses("wis"), damageBonus=HALF_MIN1, lethal=True,
                         armedWhenUnarmed=True)],
    "resistant-touch": [mod("saves", PER5, "resistance"),
                        rule("transfer-bonus", attack="melee-touch", duration={"unit": "minutes", "value": 1},
                             uses=uses("wis"))],
    "gentle-rest": touch_condition("staggered", 1, "wis", undeadRounds="wisMod"),
    "blast-rune": [{"type": "damage", "dice": "1d6", "bonus": HALF, "damageTypeChoice": ["acid", "cold",
                                                                                         "electricity", "fire",
                                                                                         "sonic"],
                    "trap": "adjacent-hex", "duration": {"unit": "rounds", "value": "level"}, "uses": uses("wis"),
                    "action": "standard"}, rule("bonus-feat", feat="scribe-scroll")],
    "strength-surge": granted(["melee-attack", "combat-maneuver", "str-checks", "str-skills"], HALF_MIN1,
                              "enhancement", 1, "wis"),
    "suns-blessing": [rule("channel-bonus-vs-undead", damage="level", ignoreChannelResistance=True)],
    "agile-feet": [rule("ignore-difficult-terrain", rounds=1, uses=uses("wis"), action="free"),
                   mod("speed", 2, when="agile-feet-active")],
    "copycat": [sla(["mirror-image"], uses("wis"), duration={"unit": "rounds", "value": "level"}, images=1,
                    action="move")],
    "battle-rage": granted(["weapon-damage"], HALF_MIN1, "untyped", 1, "wis"),
    "icicle": bolt("cold", "wis"),
    "storm-burst": bolt("nonlethal", "wis", afterHit=mod("attack", -2, "penalty", when="for-1-round")),
}

BLOODLINE_POWERS = {
    ("aberrant", "acidic-ray"): bolt("acid", "cha"),
    ("aberrant", "long-limbs"): [rule("melee-touch-reach-bonus", byLevel={"3": 1, "11": 2, "17": 3})],
    ("abyssal", "claws"): natural_claws({"1": "1d4", "7": "1d6", "11": "1d6 + 1d6 fire"}, uses("cha"),
                                        small={"1": "1d3", "7": "1d4"}),
    ("abyssal", "demon-resistances"): [resist("electricity", 5, 10),
                                       mod("saves", "2 + 2 * min(1, floor(level / 9))", when="vs-poison")],
    ("arcane", "arcane-bond"): [rule("arcane-bond", wizardLevel="level")],
    ("arcane", "metamagic-adept"): [rule("metamagic-without-extra-time", uses="1 + floor((level - 3) / 4)")],
    ("celestial", "heavenly-fire"): [{"type": "damage", "dice": "1d4", "bonus": HALF, "attack": "ranged-touch",
                                      "rangeHexes": 6, "targets": "evil", "uses": uses("cha"), "action": "standard"},
                                     {"type": "heal", "dice": "1d4", "bonus": HALF, "targets": "good",
                                      "oncePerDayPerTarget": True}],
    ("celestial", "celestial-resistances"): [rule("energy-resistance", resistances={"acid": 5, "cold": 5},
                                                  byLevel={"9": {"acid": 10, "cold": 10}})],
    ("destined", "touch-of-destiny"): granted(ALL_CHECKS, HALF_MIN1, "insight", 1, "cha"),
    ("destined", "fated"): [mod("saves", "1 + floor((level - 3) / 4)", "luck", when="surprise-round"),
                            mod("ac", "1 + floor((level - 3) / 4)", "luck", when="surprise-round")],
    ("draconic", "claws"): natural_claws({"1": "1d4", "7": "1d6", "11": "1d6 + 1d6 energy"}, uses("cha"),
                                         small={"1": "1d3", "7": "1d4"}),
    ("draconic", "dragon-resistances"): [rule("energy-resistance", energy="dragon-type", value=5,
                                              byLevel={"9": 10}),
                                         mod("ac", "1 + min(1, floor(level / 9)) + 2 * min(1, floor(level / 15))",
                                             "natural-armor")],
    ("elemental", "elemental-ray"): bolt(None, "cha", damageTypeFrom="bloodline-element"),
    ("elemental", "elemental-resistance"): [rule("energy-resistance", energy="bloodline-element", value=10,
                                                 byLevel={"9": 20})],
    ("fey", "laughing-touch"): [rule("only-move-actions", rounds=1, attack="melee-touch", uses=uses("cha"),
                                     immuneAfter={"unit": "hours", "value": 24})],
    ("fey", "woodland-stride"): [rule("ignore-natural-undergrowth"), rule("immune-to-thorns-and-briars")],
    ("infernal", "corrupting-touch"): touch_condition("shaken", HALF_MIN1, "cha"),
    ("infernal", "infernal-resistances"): [resist("fire", 5, 10),
                                           mod("saves", "2 + 2 * min(1, floor(level / 9))", when="vs-poison")],
    ("undead", "grave-touch"): touch_condition("shaken", HALF_MIN1, "cha", targets="living"),
    ("undead", "deaths-gift"): [resist("cold", 5, 10),
                                rule("damage-reduction-vs-nonlethal", value="5 + 5 * min(1, floor(level / 9))")],
}
BLOODLINE_ARCANA = {
    "aberrant": [rule("polymorph-duration-multiplier", value=1.5)],
    "abyssal": [rule("summoned-creatures-dr", bypass="good", value=HALF_MIN1)],
    "arcane": [rule("metamagic-dc-bonus", value=1, when="slot-raised")],
    "celestial": [rule("summoned-creatures-dr", bypass="evil", value=HALF_MIN1)],
    "destined": [rule("personal-spell-save-bonus", value="spellLevel", bonusType="luck", rounds=1)],
    "draconic": [rule("energy-spell-damage-per-die", value=1, energy="dragon-type")],
    "elemental": [rule("change-energy-type", to="bloodline-element")],
    "fey": [rule("spell-dc-bonus", subschool="compulsion", value=2)],
    "infernal": [rule("spell-dc-bonus", subschool="charm", value=2)],
    "undead": [rule("mind-affecting-affects-undead", maxHitDice="level", excluded=["mindless"])],
}

SCHOOL_POWERS = {
    ("abjuration", "resistance"): [rule("energy-resistance", choose=1, value=5, byLevel={"11": 10, "20": "immunity"},
                                        swapAction="prepare-spells")],
    ("abjuration", "protective-ward"): [rule("ward", areaHexes=2, bonus="1 + floor(level / 5)", bonusType="deflection",
                                             rounds="intMod", uses=uses("int"), action="standard")],
    ("conjuration", "summoners-charm"): [rule("summon-duration-bonus", rounds=HALF_MIN1)],
    ("conjuration", "acid-dart"): bolt("acid", "int", ignoresSpellResistance=True),
    ("divination", "forewarned"): [rule("always-act-in-surprise-round"), mod("initiative", HALF_MIN1)],
    ("divination", "diviners-fortune"): granted(ALL_CHECKS, HALF_MIN1, "insight", 1, "int"),
    ("enchantment", "enchanting-smile"): [mod(s, "2 + floor(level / 5)", "enhancement")
                                          for s in ("bluff", "diplomacy", "intimidate")],
    ("enchantment", "dazing-touch"): touch_condition("dazed", 1, "int", maxHitDice="level - 1"),
    ("evocation", "intense-spells"): [rule("evocation-damage-bonus", value=HALF_MIN1)],
    ("evocation", "force-missile"): [{"type": "damage", "dice": "1d4", "bonus": HALF_MIN1, "damageType": "force",
                                      "alwaysHits": True, "rangeHexes": 6, "uses": uses("int"), "action": "standard"}],
    ("illusion", "extended-illusions"): [rule("concentration-illusion-extra-rounds", rounds=HALF_MIN1)],
    ("illusion", "blinding-ray"): [cond("blinded", 1, attack="ranged-touch", rangeHexes=6, uses=uses("int"),
                                        ifHitDiceAtLeastLevel="dazzled")],
    ("necromancy", "power-over-undead"): [rule("bonus-feat", choose=["command-undead", "turn-undead"]),
                                          rule("channel-for-feat-only", uses=uses("int"))],
    ("necromancy", "grave-touch"): touch_condition("shaken", HALF_MIN1, "int", targets="living"),
    ("transmutation", "physical-enhancement"): [rule("ability-enhancement", choose=["str", "dex", "con"],
                                                     value="1 + floor(level / 5)")],
    ("transmutation", "telekinetic-fist"): bolt("bludgeoning", "int", dice="1d4"),
    ("universalist", "hand-of-the-apprentice"): [rule("throw-melee-weapon", rangeHexes=6, attackAbility="int",
                                                      returns=True, uses=uses("int"))],
}

RAGING = "raging"
RAGE_POWERS = {
    "animal-fury": [rule("natural-attack", attack={"name": "bite", "damage": "1d4", "damageSmall": "1d3",
                                                   "damageTypes": ["piercing", "slashing", "bludgeoning"],
                                                   "strMultiplier": 0.5, "secondaryWithWeapons": True}, when=RAGING)],
    "guarded-stance": [mod("ac", "1 + floor(level / 6)", "dodge", when="vs-melee-during-guarded-stance"),
                       rule("stance", rounds="max(1, conMod)", action="move")],
    "intimidating-glare": [rule("demoralize", action="move", rangeHexes=1, rounds="1d4", extraRoundsPer5=1)],
    "knockback": [rule("bull-rush-instead-of-attack", perRound=1, damage="strMod")],
    "low-light-vision": [rule("low-light-vision", when=RAGING)],
    "moment-of-clarity": [rule("suspend-rage", rounds=1, action="swift", perRage=1)],
    "night-vision": [rule("darkvision", rangeHexes=12, when=RAGING)],
    "no-escape": [rule("follow-withdrawing-foe", speedMultiplier=2, perRage=1)],
    "powerful-blow": [mod("weapon-damage", "1 + floor(level / 4)", when="one-hit-per-rage")],
    "quick-reflexes": [rule("extra-attacks-of-opportunity", value=1, when=RAGING)],
    "raging-climber": [mod("climb", "level", "enhancement", when=RAGING)],
    "raging-leaper": [mod("acrobatics", "level", "enhancement", when="jump-while-raging"),
                      rule("always-running-start", when=RAGING)],
    "raging-swimmer": [mod("swim", "level", "enhancement", when=RAGING)],
    "renewed-vigor": [{"type": "heal", "dice": "1d8", "diceCount": "min(5, 1 + floor((level - 4) / 4))",
                       "bonus": "conMod", "uses": "1/day", "action": "standard", "when": RAGING}],
    "rolling-dodge": [mod("ac", "1 + floor(level / 6)", "dodge", when="vs-ranged-during-rolling-dodge"),
                      rule("stance", rounds="max(1, conMod)", action="move")],
    "roused-anger": [rule("rage-while-fatigued", afterwards="exhausted")],
    "scent": [rule("special-ability", ability="scent", when=RAGING)],
    "strength-surge": [rule("add-level-to-roll", rolls=["str-check", "combat-maneuver", "cmd"], perRage=1)],
    "superstition": [mod("saves", "2 + floor(level / 4)", "morale", when="vs-spells-and-supernatural-while-raging"),
                     rule("cannot-accept-spells", when=RAGING)],
    "surprise-accuracy": [mod("attack", "1 + floor(level / 4)", "morale", when="one-attack-per-rage")],
    "swift-foot": [mod("speed", 1, "enhancement", when=RAGING), rule("repeatable", max=3)],
}

ROGUE_TALENTS = {
    "bleeding-attack": [rule("sneak-attack-bleed", value="floor((level + 1) / 2)")],
    "combat-trick": [rule("bonus-feat", types=["combat"])],
    "fast-stealth": [rule("stealth-full-speed")],
    "finesse-rogue": [rule("bonus-feat", feat="weapon-finesse")],
    "ledge-walker": [rule("balance-at-full-speed"), rule("not-flat-footed-while-balancing")],
    "major-magic": [rule("chosen-spell-like", spellList="sorcerer-wizard", spellLevel=1, uses="2/day", casterLevel="level",
                          dc="11 + intMod")],
    "minor-magic": [rule("chosen-spell-like", spellList="sorcerer-wizard", spellLevel=0, uses="3/day", casterLevel="level",
                          dc="10 + intMod")],
    "quick-disable": [rule("disable-device-time", multiplier=0.5)],
    "resiliency": [{"type": "temp-hp", "value": "level", "uses": "1/day", "when": "brought-below-0-hp",
                    "duration": {"unit": "minutes", "value": 1}}],
    "rogue-crawl": [rule("crawl", speedMultiplier=0.5, stepWhileProne=True)],
    "slow-reactions": [rule("no-attacks-of-opportunity-after-sneak-attack", rounds=1)],
    "stand-up": [rule("stand-up", action="free")],
    "surprise-attack": [rule("foes-flat-footed-in-surprise-round")],
    "trap-spotter": [rule("automatic-perception-check", vs="traps", withinHexes=2)],
    "weapon-training": [rule("bonus-feat", feat="weapon-focus")],
}

TOUCH_ORACLE = {"type": "damage", "dice": "1d6", "bonus": HALF, "attack": "melee-touch", "uses": "3 + chaMod",
                "action": "standard"}


def oracle_touch(energy):
    return [dict(TOUCH_ORACLE, damageType=energy)]


def oracle_armor(dr):
    return [mod("ac", "4 + 2 * max(0, floor((level - 3) / 4))", "armor"),
            rule("hours-per-day", hours="level", blocks=1, drFrom13=dr)]


def oracle_skin(energy):
    return [rule("energy-resistance", resistances={energy: 5},
                 byLevel={"5": {energy: 10}, "11": {energy: 20}, "17": {energy: "immunity"}})]


def blast(dice, count, area, save="reflex-half", **kw):
    return [dict({"type": "damage", "dice": dice, "diceCount": count, "save": save, "dc": "10 + floor(level / 2) + chaMod",
                  "uses": "1 + floor(level / 5)"}, **area, **kw)]


REVELATIONS = {
    "battlecry": [rule("granted-bonus", stats=["attack", "skill-checks", "saves"],
                       value="1 + min(1, floor(level / 10))", bonusType="morale", rounds="chaMod", rangeHexes=20,
                       uses="1 + floor(level / 5)", action="standard")],
    "battlefield-clarity": [rule("reroll-save", bonus=4, bonusType="insight", action="immediate",
                                 vs=["blinded", "deafened", "frightened", "panicked", "paralyzed", "shaken", "stunned"],
                                 uses="1 + floor((level + 1) / 8)")],
    "maneuver-mastery": [rule("cmb-uses-level-as-bab", maneuver="chosen"),
                         rule("bonus-feat-by-level", byLevel={"7": "improved-maneuver", "11": "greater-maneuver"})],
    "resiliency": [rule("not-disabled-at-0-hp"), rule("bonus-feat-by-level", byLevel={"7": "diehard"})],
    "skill-at-arms": [rule("proficiency", category="weapon", group="martial"),
                      rule("proficiency", category="armor", group="heavy")],
    "surprising-charge": [rule("move", speed="full", action="immediate", uses="1 + floor((level + 1) / 8)")],
    "war-sight": [rule("roll-initiative-twice")],
    "weapon-mastery": [rule("bonus-feat", feat="weapon-focus"),
                       rule("bonus-feat-by-level", byLevel={"8": "improved-critical", "12": "greater-weapon-focus"})],
    "armor-of-bones": oracle_armor("5/bludgeoning"),
    "bleeding-wounds": [rule("negative-energy-bleed", value="1 + floor(level / 5)", stopHealDc=15)],
    "deaths-touch": [dict(TOUCH_ORACLE, damageType="negative-energy"),
                     rule("heals-undead", channelResistance=2, duration={"unit": "minutes", "value": 1})],
    "near-death": [mod("saves", "2 + 2 * min(1, floor(level / 11))", "insight",
                       when="vs-disease-mind-affecting-or-poison")],
    "raise-the-dead": [{"type": "summon", "templates": ["skeleton", "zombie"], "hitDice": "level",
                        "duration": {"unit": "rounds", "value": "chaMod"}, "uses": "1 + min(1, floor(level / 10))",
                        "action": "standard"}],
    "resist-life": [rule("treated-as-undead-for-energy"), rule("immune-to-turn-and-command-undead")],
    "undead-servitude": [rule("bonus-feat", feat="command-undead"), rule("channel-for-feat-only", uses="3 + chaMod")],
    "voice-of-the-grave": [sla(["speak-with-dead"], roundsPerDay="level",
                               targetSavePenalty="-2 * floor(level / 5)")],
    "burning-magic": [rule("catch-fire-on-failed-save", damagePerRound="spellLevel", rounds="1d4")],
    "cinder-dance": [mod("speed", 2, "enhancement"),
                     rule("bonus-feat-by-level", byLevel={"5": "nimble-moves", "10": "acrobatic-steps"})],
    "fire-breath": blast("1d4", "level", {"coneHexes": 3}, damageType="fire", action="standard"),
    "gaze-of-flames": [rule("see-through", obstacles=["fire", "fog", "smoke"])],
    "heat-aura": blast("1d4", HALF_MIN1, {"areaHexes": 2}, damageType="fire", action="swift",
                       concealment=20),
    "molten-skin": oracle_skin("fire"),
    "touch-of-flame": oracle_touch("fire"),
    "awesome-display": [rule("pattern-illusion-hit-dice-reduction", value="chaMod")],
    "coat-of-many-stars": oracle_armor("5/slashing"),
    "guiding-star": [rule("night-sky-benefits", wisdomCheckBonus="chaMod",
                          freeMetamagic=["empower-spell", "extend-spell", "silent-spell", "still-spell"],
                          uses="1/day")],
    "interstellar-void": [{"type": "damage", "dice": "1d6", "diceCount": "level", "damageType": "cold",
                           "rangeHexes": 6, "save": "fortitude-half", "dc": "10 + floor(level / 2) + chaMod",
                           "uses": "1 + min(1, floor(level / 10))", "action": "standard"}],
    "lure-of-the-heavens": [rule("leave-no-tracks")],
    "mantle-of-moonlight": [{"type": "immunity", "stat": "disease", "only": "lycanthropy"},
                            rule("force-humanoid-form", attack="melee-touch", rounds="level")],
    "moonlight-bridge": [rule("bridge", widthHexes=2, lengthHexes="2 * level", uses="max(1, chaMod)")],
    "spray-of-shooting-stars": blast("1d4", "level", {"rangeHexes": 12, "areaHexes": 1}, damageType="fire",
                                     action="standard"),
    "channel": [rule("channel-energy", energy="positive", clericLevel="level", uses="1 + chaMod")],
    "delay-affliction": [rule("delay-affliction", vs=["disease", "poison"], hours="level", action="immediate",
                              uses="1 + floor((level + 1) / 8)")],
    "energy-body": [rule("energy-body", roundsPerDay="level", undeadDamage="1d6 + level", allyHeal="1d6 + level",
                         action="standard")],
    "enhanced-cures": [rule("cure-bonus-cap", value="level")],
    "healing-hands": [mod("heal", 4), rule("heal-two-creatures", uses=["first-aid", "treat-poison"]),
                      rule("long-term-care-self")],
    "life-link": [rule("life-link", bonds="level", heal=5, threshold=5, action="standard")],
    "safe-curing": [rule("cure-spells-no-attack-of-opportunity")],
    "spirit-boost": [{"type": "temp-hp", "value": "excess-healing", "max": "level",
                      "duration": {"unit": "rounds", "value": "level"}}],
    "automatic-writing": [sla(["augury"], "1/day", castingTime="1-hour", successChance=90)],
    "brain-drain": [{"type": "damage", "dice": "1d4", "diceCount": "level", "rangeHexes": 20,
                     "save": "will-negates", "dc": "10 + floor(level / 2) + chaMod", "mindAffecting": True,
                     "uses": "1 + floor(level / 5)", "action": "standard"},
                    rule("borrow-knowledge-bonus")],
    "focused-trance": [rule("trance", rounds="1d6", saveBonus="level", vs=["sonic", "gaze"],
                            intSkillBonus=20, uses="chaMod")],
    "lore-keeper": [rule("knowledge-ability", ability="cha")],
    "sidestep-secret": [rule("ac-and-reflex-ability", ability="cha", maxDexAppliesToCha=True)],
    "think-on-it": [rule("retry-knowledge", bonus=10, uses="1/day")],
    "whirlwind-lesson": [rule("study-magic-tome", hours=8)],
    "erosion-touch": [{"type": "damage", "dice": "1d6", "diceCount": "level", "attack": "melee-touch",
                       "targets": "objects-and-constructs", "uses": "1 + floor(level / 3)", "action": "standard"}],
    "friend-to-the-animals": [rule("add-to-spell-list", spells="summon-natures-ally-all"),
                              rule("animal-save-bonus", value="chaMod", rangeHexes=6)],
    "natural-divination": [rule("natural-divination", options={"save": "chaMod", "skill": 10, "initiative": 4},
                                bonusType="insight", uses="1 + floor(level / 4)")],
    "natures-whispers": [rule("ac-and-cmd-ability", ability="cha")],
    "speak-with-animals": [sla(["speak-with-animals"], "constant", kinds="1 + floor(level / 3)")],
    "spirit-of-nature": [rule("auto-stabilize", where="natural-surroundings")],
    "transcendental-bond": [rule("telepathic-bond", allies="chaMod", roundsPerDay="level")],
    "acid-skin": oracle_skin("acid"),
    "clobbering-strike": [rule("trip-after-spell-critical", action="swift", provokes=False)],
    "crystal-sight": [rule("see-through-stone", feet="level", roundsPerDay="level")],
    "mighty-pebble": [{"type": "damage", "dice": "1d6", "diceCount": HALF_MIN1, "damageType": "bludgeoning",
                       "attack": "ranged", "rangeIncrementHexes": 4, "enhancement": "floor(level / 4)",
                       "uses": "1 + floor(level / 5)", "action": "standard"},
                      rule("splash", damage="half", save="reflex-negates", dc="10 + floor(level / 2) + chaMod")],
    "rock-throwing": [mod("attack", 1, "racial", when="thrown-rocks"),
                      rule("rock-throwing", rangeIncrementHexes=4, increments=5, damage="2d4", damageSmall="2d3",
                           strMultiplier=1.5)],
    "shard-explosion": blast("1d6", HALF_MIN1, {"areaHexes": 2}, damageType="piercing", action="swift",
                             difficultTerrain=True),
    "stone-stability": [mod("cmd", 4, when="vs-bull-rush-or-trip-on-ground"),
                        rule("bonus-feat-by-level", byLevel={"5": "improved-trip", "10": "greater-trip"})],
    "touch-of-acid": oracle_touch("acid"),
    "fluid-nature": [mod("cmd", 4, when="vs-bull-rush-drag-grapple-reposition-trip"),
                     rule("critical-confirmation-penalty-against-you", value=-4),
                     rule("bonus-feat-by-level", byLevel={"5": "dodge"})],
    "fluid-travel": [rule("walk-on-liquids", hoursPerDay="level")],
    "freezing-spells": [rule("slow-effect", rounds=1, byLevel={"11": "1d4"}, when="failed-save-vs-your-cold-spell")],
    "ice-armor": oracle_armor("5/piercing") + [rule("climate-adjustment", cold=2, heat=-2)],
    "icy-skin": oracle_skin("cold"),
    "water-sight": [rule("see-through", obstacles=["fog", "mist"])],
    "wintry-touch": oracle_touch("cold"),
    "air-barrier": oracle_armor(None),
    "invisibility": [sla(["invisibility"], minutesPerDay="level", action="standard")],
    "lightning-breath": blast("1d4", "level", {"lineHexes": 6}, damageType="electricity", action="standard"),
    "spark-skin": oracle_skin("electricity"),
    "touch-of-electricity": oracle_touch("electricity"),
    "vortex-spells": [cond("staggered", 1, when="critical-hit-with-attack-spell")],
    "wind-sight": [rule("ignore-perception-penalties", sources=["wind"], distanceHexes=20)],
}
CURSES = {
    "clouded-vision": [rule("sight-limit", rangeHexes=6, byLevel={"5": 12}), rule("darkvision", rangeHexes=6,
                                                                                    byLevel={"5": 12})],
    "deaf": [{"type": "condition", "id": "deafened", "permanent": True}, rule("free-metamagic", feat="silent-spell")],
    "haunted": [rule("retrieve-stored-item", action="standard"), rule("dropped-items-scatter", hexes=2)],
    "lame": [mod("speed", -2, "penalty"), rule("load-never-reduces-speed")],
    "tongues": [rule("combat-language-only", choices="languageChoices")],
    "wasting": [mod("skill-checks", -4, "penalty", when="cha-based-except-intimidate"),
                mod("saves", 4, "competence", when="vs-disease")],
}

HEXES = {
    "blight": [rule("blight", radiusHexes="2 * level", conDamagePerDay=1, save="will-negates",
                    dc="10 + floor(level / 2) + intMod", oneAtATime=True)],
    "cackle": [rule("extend-hexes", hexes=["agony", "charm", "evil-eye", "fortune", "misfortune"], rounds=1,
                    rangeHexes=6, action="move")],
    "cauldron": [rule("bonus-feat", feat="brew-potion"), mod("craft", 4, "insight", when="alchemy")],
    "charm": [rule("improve-attitude", steps="1 + min(1, floor(level / 8))", rounds="intMod", rangeHexes=6,
                   save="will-negates", dc="10 + floor(level / 2) + intMod", targets=["animal", "humanoid"])],
    "disguise": [sla(["disguise-self"], hoursPerDay="level")],
    "evil-eye": [rule("evil-eye", penalty="2 + 2 * min(1, floor(level / 8))",
                      options=["ac", "ability-checks", "attack", "saves", "skill-checks"], rounds="3 + intMod",
                      roundsOnSave=1, rangeHexes=6, mindAffecting=True, dc="10 + floor(level / 2) + intMod")],
    "flight": [sla(["feather-fall"], "at-will", personal=True), mod("swim", 4),
               rule("spell-like-by-level", byLevel={"3": {"spell": "levitate", "uses": "1/day"},
                                                    "5": {"spell": "fly", "minutesPerDay": "level"}})],
    "fortune": [rule("roll-twice-take-better", rounds="1 + floor(level / 8)", rangeHexes=6, oncePerRound=True,
                     immuneAfter={"unit": "days", "value": 1})],
    "healing": [rule("touch-spell", spells=["cure-light-wounds"], byLevel={"5": "cure-moderate-wounds"},
                     casterLevel="level", immuneAfter={"unit": "days", "value": 1})],
    "misfortune": [rule("roll-twice-take-worse", rounds="1 + floor(level / 8)", rangeHexes=6, save="will-negates",
                        dc="10 + floor(level / 2) + intMod", immuneAfter={"unit": "days", "value": 1})],
    "slumber": [cond("asleep", "level", rangeHexes=6, save="will-negates", dc="10 + floor(level / 2) + intMod",
                     ignoresHitDice=True, immuneAfter={"unit": "days", "value": 1})],
    "tongues": [sla(["comprehend-languages"], minutesPerDay="level", byLevel={"5": "tongues"})],
    "ward": [mod("ac", "2 + floor(level / 8)", "deflection", when="warded"),
             mod("saves", "2 + floor(level / 8)", "resistance", when="warded"),
             rule("ward-ends", on=["hit", "failed-save"], oneAtATime=True)],
}

DISCOVERIES = {
    "acid-bomb": [rule("bomb-damage-type", damageType="acid"),
                  {"type": "damage", "dice": "1d6", "damageType": "acid", "when": "direct-hit-next-round"}],
    "enhance-potion": [rule("potion-caster-level", value="level", uses="intMod")],
    "explosive-bomb": [rule("bomb-splash-radius", hexes=2),
                       {"type": "damage", "dice": "1d6", "damageType": "fire", "repeats": "every-round",
                        "when": "direct-hit-until-extinguished"}],
    "extend-potion": [rule("potion-duration-multiplier", value=2, uses="intMod")],
    "feral-mutagen": [rule("natural-attack", attack={"name": "claw", "count": 2, "damage": "1d6", "damageSmall": "1d4",
                                                     "damageTypes": ["slashing"], "primary": True},
                           when="mutagen-active"),
                      rule("natural-attack", attack={"name": "bite", "damage": "1d8", "damageSmall": "1d6",
                                                     "damageTypes": ["piercing", "slashing", "bludgeoning"],
                                                     "primary": True}, when="mutagen-active"),
                      mod("intimidate", 2, when="mutagen-active")],
    "frost-bomb": [rule("bomb-damage-type", damageType="cold"),
                   cond("staggered", 1, when="direct-hit", save="fortitude-negates")],
    "infuse-mutagen": [rule("keep-mutagen", costCp=100000, intDamage=2)],
    "infusion": [rule("extracts-usable-by-others")],
    "precise-bombs": [rule("splash-exclusions", hexes="intMod")],
    "shock-bomb": [rule("bomb-damage-type", damageType="electricity"), cond("dazzled", "1d4", when="direct-hit")],
    "smoke-bomb": [rule("bomb-spell-effect", spell="fog-cloud", radius="2x-splash",
                        duration={"unit": "rounds", "value": "level"})],
    "stink-bomb": [rule("bomb-spell-effect", spell="stinking-cloud", radius="2x-splash",
                        duration={"unit": "rounds", "value": 1})],
}
ARCANA = {
    "arcane-accuracy": [mod("attack", "max(0, intMod)", "insight", when="until-end-of-turn"),
                        rule("pool-cost", points=1, action="swift")],
    "close-range": [rule("ray-as-melee-touch", withSpellstrike=True)],
    "concentrate": [rule("reroll-concentration", bonus=4, uses="1/day")],
    "familiar": [rule("familiar", file="familiars.json", masterLevel="level")],
    "maneuver-mastery": [rule("cmb-uses-level-as-bab", maneuver="chosen"), rule("repeatable")],
    "pool-strike": [{"type": "damage", "dice": "1d6", "diceCount": "2 + max(0, floor(level / 3) - 1)",
                     "damageTypeChoice": ["acid", "cold", "electricity", "fire"], "attack": "melee-touch",
                     "holdCharge": {"unit": "minutes", "value": 1}, "action": "standard"},
                    rule("pool-cost", points=1)],
    "silent-magic": [rule("free-metamagic", feat="silent-spell", uses="1/day")],
    "spell-blending": [rule("add-spells-to-spellbook", fromList="sorcerer-wizard", count=1, orTwoLower=True),
                       rule("repeatable")],
    "spell-shield": [mod("ac", "max(0, intMod)", "shield", when="until-end-of-next-turn"),
                     rule("pool-cost", points=1, action="immediate")],
    "still-magic": [rule("free-metamagic", feat="still-spell", uses="1/day")],
    "wand-mastery": [rule("wand-dc-ability", ability="int")],
    "wand-wielder": [rule("spell-combat-with-wand-or-staff")],
}


if __name__ == "__main__":
    domains = load("domains.json")
    for d in domains["domains"]:
        for p in d["powers"]:
            if p["level"] <= 4:
                p["effects"] = DOMAIN_POWERS[p["id"]]
    dump("domains.json", domains)
    bloodlines = load("bloodlines.json")
    for b in bloodlines:
        for p in b["powers"]:
            if p["level"] <= 4:
                p["effects"] = BLOODLINE_POWERS[(b["id"], p["id"])]
        b["arcanaEffects"] = BLOODLINE_ARCANA[b["id"]]
    dump("bloodlines.json", bloodlines)
    schools = load("arcane-schools.json")
    for s in schools:
        for p in s["powers"]:
            if p["level"] <= 4:
                p["effects"] = SCHOOL_POWERS[(s["id"], p["id"])]
    dump("arcane-schools.json", schools)
    for fn, table in (("rage-powers.json", RAGE_POWERS), ("rogue-talents.json", ROGUE_TALENTS)):
        recs = load(fn)
        for r in recs:
            if r["id"] in table:
                r["effects"] = table[r["id"]]
        dump(fn, recs)
    myst = load("mysteries.json")
    for m in myst["mysteries"]:
        for r in m["revelations"]:
            if r.get("minLevel", 1) <= 4:
                r["effects"] = REVELATIONS[r["id"]]
    for c in myst["curses"]:
        c["effects"] = CURSES[c["id"]]
    dump("mysteries.json", myst)
    witch = load("witch-options.json")
    for h in witch["hexes"]:
        h["effects"] = HEXES[h["id"]]
    dump("witch-options.json", witch)
    disc = load("alchemist-discoveries.json")
    for d in disc["discoveries"]:
        if d.get("minLevel", 1) <= 4:
            d["effects"] = DISCOVERIES[d["id"]]
    dump("alchemist-discoveries.json", disc)
    arc = load("magus-arcana.json")
    for a in arc["arcana"]:
        if a.get("minLevel", 1) <= 4:
            a["effects"] = ARCANA[a["id"]]
    dump("magus-arcana.json", arc)
    n = (len(DOMAIN_POWERS) + len(BLOODLINE_POWERS) + len(BLOODLINE_ARCANA) + len(SCHOOL_POWERS) + len(RAGE_POWERS)
         + len(ROGUE_TALENTS) + len(REVELATIONS) + len(CURSES) + len(HEXES) + len(DISCOVERIES) + len(ARCANA))
    print(f"class options: effects for {n} powers, talents, revelations, curses, hexes, discoveries and arcana "
          f"available by 4th level")
