"""CR 3 monsters, verified on their PRD pages (legacy.aonprd.com/bestiary, 18-12-2026).
Mephits: the PRD gives one generic stat block and a table of the ten types; each type becomes its own entry here.
The 3-round sickened effect of the dust, ice, ooze, salt and steam mephits was confirmed on d20pfsrd."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from monster_kit import (DARKVISION, LOW_LIGHT_SCENT, UNDEAD, abilities, atk, bestiary_feat, monster, new_entry,  # noqa: E402
                         save, sla)

FORT = "fortitude"
ELEMENTAL = {"immunities": ["elemental-traits"]}


def poison(dc, effect, frequency=None, cure="1 save", **extra):
    p = {"save": {"type": FORT, "dc": dc}}
    if frequency:
        p["frequency"] = frequency
    p.update({"effect": effect, "cure": cure})
    p.update(extra)
    return p


bestiary_feat("ability-focus", "Ability Focus", "Capacità focalizzata", ["general"], {"other": "a special attack"},
              "+2 to the DC of one special attack.")

monster("animated-object", "3", "medium", "construct", "n", 0, {"darkvision": 12, "lowLightVision": True}, -5, (14, 10, 12),
        ("3d10+20", 36), (1, 1, -4), {"land": 6}, [atk("slam", "melee", 5, "1d6+3")], abilities(14, 10, None, None, 1, 1),
        3, 5, 15, [], {}, "mindless",
        note="Medium sample; CR by size: Tiny 1/2, Small 2, Medium 3, Large 5, Huge 7, Gargantuan 9, Colossal 11",
        immunities=["construct-traits"], hardness=5,
        constructionPoints={"points": 2, "options": {"additional attack": 1, "additional movement": 1, "constrict": 1,
                                                     "faster": 1, "grab": 1, "stone": 1, "metal": 2, "trample": 2}})
monster("ankheg", "3", "large", "magical-beast", "n", 0, {"darkvision": 12, "lowLightVision": True, "tremorsense": 12}, 8,
        (16, 9, 16), ("3d10+12", 28), (6, 3, 2), {"land": 6, "burrow": 4},
        [atk("bite", "melee", 5, "2d6+4", special="1d4 acid and grab")], abilities(16, 10, 17, 1, 13, 6), 3, 7, 17,
        ["skill-focus:perception", "toughness"], {"climb": 8, "perception": 8}, "predator", cmbGrapple=11, cmdVs={"trip": 25},
        specialAttacks=["spit acid: once every 6 hours, 6-hex line, 4d4 acid, Reflex DC 14 half; "
                        "for the next 6 hours its bite deals no acid damage"])
monster("assassin-vine", "3", "large", "plant", "n", 0, {"blindsight": 6, "lowLightVision": True}, 1, (15, 9, 15),
        ("4d8+12", 30), (7, 1, 2), {"land": 1}, [atk("slam", "melee", 7, "1d8+7", special="grab", reach=2)],
        abilities(20, 10, 16, None, 13, 9), 3, 9, 19, [], {}, "mindless", cmbGrapple=13, cannotBeTripped=True,
        immunities=["electricity", "plant-traits"], resistances={"cold": 10, "fire": 10},
        specialAttacks=["constrict 1d8+7",
                        "entangle: free action, plants within 6 hexes grasp foes as the entangle spell, DC 13, caster level 4"],
        specialAbilities=["camouflage"])
monster("centaur", "3", "large", "monstrous-humanoid", "n", 6, DARKVISION, 7, (20, 11, 18), ("4d10+8", 30), (3, 6, 6),
        {"land": 10, "inArmor": 7},
        [atk("longsword", "melee", 5, "1d8+2", (19, 2)), atk("hoof", "melee", 0, "1d6+1", count=2, secondary=True),
         atk("spear", "ranged", 5, "1d8+2", (20, 3), 4)],
        abilities(15, 14, 15, 11, 14, 12), 4, 7, 19, ["improved-initiative", "run"],
        {"diplomacy": 5, "intimidate": 6, "knowledge-nature": 4, "perception": 7, "survival": 9}, "aggressive",
        cmdVs={"trip": 23}, specialAbilities=["undersized weapons: wields weapons as if one size smaller"],
        equipment=["heavy-steel-shield", "longsword"])
monster("cockatrice", "3", "small", "magical-beast", "n", 3, {"darkvision": 12, "lowLightVision": True}, 10, (15, 15, 11),
        ("5d10", 27), (4, 7, 2), {"land": 4, "fly": 12, "maneuverability": "poor"},
        [atk("bite", "melee", 9, "1d4-2", special="petrification")], abilities(6, 17, 11, 2, 13, 8), 5, 2, 16,
        ["dodge", "skill-focus:perception", "weapon-finesse"], {"fly": 6, "perception": 10}, "predator",
        immunities=["cockatrice-petrification"],
        specialAttacks=["petrification: a creature damaged by the bite makes a Fortitude DC 12 save or takes 1d4 Dex damage; "
                        "at Dex 0 it turns to stone. Each day a new DC 12 save restores it with Dex 1; "
                        "three failures in a row make it permanent"])
monster("deinonychus", "3", "medium", "animal", "n", 6, LOW_LIGHT_SCENT, 14, (15, 12, 13), ("4d8+16", 34), (8, 6, 2),
        {"land": 12},
        [atk("talon", "melee", 5, "1d8+2", count=2), atk("bite", "melee", 5, "1d6+2"),
         atk("foreclaws", "melee", 0, "1d4+1", secondary=True)],
        abilities(15, 15, 19, 2, 12, 14), 3, 5, 17, ["improved-initiative", "run"],
        {"acrobatics": 10, "perception": 14, "stealth": 15}, "pack", specialAttacks=["pounce"])
monster("derro", "3", "small", "humanoid", "ce", 6, DARKVISION, 0, (17, 13, 15), ("3d8+12", 25), (5, 3, 6), {"land": 4},
        [atk("short sword", "melee", 5, "1d4", (19, 2)),
         atk("repeating light crossbow", "ranged", 5, "1d6", (19, 2), 16, special="poison")],
        abilities(11, 15, 18, 10, 5, 16), 2, 1, 13, ["improved-initiative", "weapon-finesse"], {"perception": 0, "stealth": 9},
        "caster", ["derro"], alternateAttacks=[[atk("aklys", "melee", 5, "1d6")]], spellResistance=14,
        immunities=["confusion", "insanity"], weaknesses=["vulnerability-to-sunlight"], specialAttacks=["sneak attack +1d6"],
        spellLikeAbilities=[sla("darkness", "at will", 3), sla("ghost-sound", "at will", 3, 13), sla("daze", "1/day", 3, 13),
                            sla("sound-burst", "1/day", 3, 15)],
        poisons=[poison(14, "1d2 Str damage", "1/round for 4 rounds", id="medium-spider-venom")],
        specialAbilities=["madness: uses Charisma for Will saves", "poison use",
                          "vulnerability to sunlight: 1 Con damage per hour in sunlight"],
        equipment=["leather-armor", "short-sword"])
monster("dire-ape", "3", "large", "animal", "n", 2, LOW_LIGHT_SCENT, 8, (15, 11, 13), ("4d8+12", 30), (7, 6, 4),
        {"land": 6, "climb": 6},
        [atk("bite", "melee", 6, "1d6+4", reach=2), atk("claw", "melee", 6, "1d4+4", count=2, reach=2)],
        abilities(19, 15, 16, 2, 12, 7), 3, 8, 20, ["iron-will", "skill-focus:perception"],
        {"acrobatics": 6, "climb": 16, "perception": 8, "stealth": 2}, "aggressive", specialAttacks=["rend: 2 claws, 1d4+6"])
monster("dire-hyena", "3", "large", "animal", "n", 2, LOW_LIGHT_SCENT, 8, (15, 11, 13), ("4d8+8", 26), (6, 6, 2),
        {"land": 10}, [atk("bite", "melee", 6, "2d6+6", special="trip")], abilities(18, 15, 15, 2, 13, 6), 3, 8, 20,
        ["skill-focus:perception", "skill-focus:stealth"], {"perception": 8, "stealth": 7}, "pack", cmdVs={"trip": 24})
monster("dire-wolf", "3", "large", "animal", "n", 2, LOW_LIGHT_SCENT, 10, (14, 11, 12), ("5d8+15", 37), (7, 6, 2),
        {"land": 10}, [atk("bite", "melee", 7, "1d8+6", special="trip")], abilities(19, 15, 17, 2, 12, 10), 3, 8, 20,
        ["run", "skill-focus:perception", "weapon-focus:bite"], {"perception": 10, "stealth": 3, "survival": 1}, "pack",
        cmdVs={"trip": 24})
monster("doppelganger", "3", "medium", "monstrous-humanoid", "n", 1, DARKVISION, 9, (16, 12, 14), ("4d10+4", 26), (4, 5, 6),
        {"land": 6}, [atk("claw", "melee", 8, "1d8+4", count=2)], abilities(18, 13, 12, 13, 14, 13), 4, 8, 20,
        ["dodge", "great-fortitude"],
        {"bluff": 9, "diplomacy": 4, "disguise": 9, "perception": 9, "sense-motive": 6, "stealth": 5}, "predator",
        ["shapechanger"], immunities=["charm", "sleep"], spellLikeAbilities=[sla("detect-thoughts", "at will", 18, 13)],
        specialAbilities=["change shape: alter self",
                          "mimicry: proficient with all weapons, armor and shields; uses spell trigger and spell completion items",
                          "perfect copy: can take the appearance of a specific individual"])
monster("dryad", "3", "medium", "fey", "cg", 4, {"lowLightVision": True}, 11, (17, 14, 13), ("6d6+6", 27), (5, 9, 7),
        {"land": 6}, [atk("dagger", "melee", 7, "1d4", (19, 2)), atk("longbow", "ranged", 8, "1d8", (20, 3), 20,
                                                                   special="masterwork")],
        abilities(10, 19, 13, 14, 15, 18), 3, 3, 17, ["great-fortitude", "stealthy", "weapon-finesse"],
        {"climb": 9, "craft": 11, "escape-artist": 15, "handle-animal": 10, "knowledge-nature": 11, "perception": 11,
         "stealth": 15, "survival": 8}, "caster", damageReduction="5/cold iron",
        spellLikeAbilities=[sla("speak-with-plants", "constant", 6), sla("entangle", "at will", 6, 15),
                            sla("tree-shape", "at will", 6), sla("wood-shape", "at will", 6, limit="1 lb only"),
                            sla("charm-person", "3/day", 6, 15), sla("deep-slumber", "3/day", 6, 17),
                            sla("tree-stride", "3/day", 6), sla("suggestion", "1/day", 6, 17)],
        specialAbilities=["tree dependent: must stay within 300 yards of her tree, or she sickens and then weakens",
                          "tree meld", "wild empathy (+6 racial)", "woodcraft"],
        equipment=["dagger", "longbow", "arrows"])
monster("ettercap", "3", "medium", "aberration", "ne", 7, {"darkvision": 12, "lowLightVision": True}, 9, (15, 13, 12),
        ("4d8+12", 30), (6, 4, 6), {"land": 6, "climb": 6},
        [atk("bite", "melee", 5, "1d6+2", special="poison"), atk("claw", "melee", 5, "1d4+2", count=2),
         atk("web", "ranged", 6, "entangled", special="DC 15, 4 hp")],
        abilities(14, 17, 17, 6, 15, 8), 3, 5, 18, ["great-fortitude", "improved-initiative"],
        {"climb": 14, "craft": 8, "perception": 9, "stealth": 7}, "predator",
        poisons=[poison(15, "1d2 Dex damage", "1/round for 10 rounds", cure="2 consecutive saves")],
        specialAttacks=["traps"], specialAbilities=["spider empathy +7"])
monster("gelatinous-cube", "3", "large", "ooze", "n", -5, {"blindsight": 12}, -5, (4, 4, 4), ("4d8+32", 50), (9, -4, -4),
        {"land": 3}, [atk("slam", "melee", 2, "1d6", special="1d6 acid and paralysis")], abilities(10, 1, 26, None, 1, 1),
        3, 4, 9, [], {}, "mindless", cannotBeTripped=True, immunities=["electricity", "ooze-traits"],
        paralysis={"save": {"type": FORT, "dc": 20}, "duration": "3d6 rounds"},
        specialAttacks=["engulf: standard action against Large or smaller creatures in its path; Reflex DC 12 to step aside; "
                        "engulfed creatures are paralyzed, pinned and take acid damage",
                        "acid: does not harm metal or stone"],
        specialAbilities=["transparent: DC 15 Perception to notice it when motionless; "
                          "a creature that walks into it is engulfed"])
monster("giant-eagle", "3", "large", "magical-beast", "ng", 3, {"lowLightVision": True}, 15, (15, 12, 12), ("4d10+4", 26),
        (5, 7, 3), {"land": 2, "fly": 16, "maneuverability": "average"},
        [atk("claw", "melee", 7, "1d8+4", count=2), atk("bite", "melee", 7, "1d6+4")], abilities(18, 17, 12, 10, 15, 11),
        4, 9, 22, ["alertness", "flyby-attack"], {"fly": 8, "perception": 15, "sense-motive": 4}, "predator",
        defenses=["evasion"])
monster("giant-mantis", "3", "large", "vermin", "n", 1, DARKVISION, 6, (15, 10, 14), ("4d8+12", 30), (7, 2, 3),
        {"land": 6, "climb": 6, "fly": 8, "maneuverability": "poor"},
        [atk("claw", "melee", 5, "1d6+3", count=2, special="grab", reach=2),
         atk("bite", "melee", 0, "1d6+1", secondary=True, special="only against a grabbed foe")],
        abilities(16, 13, 16, None, 14, 11), 3, 7, 18, [], {"climb": 11, "fly": -5, "perception": 6, "stealth": 1},
        "predator", cmbGrapple=11, cmdVs={"trip": 22}, immunities=["mind-affecting"],
        specialAttacks=["lunge: as a full attack, one claw at double reach with +4 on the roll",
                        "mandibles: bites a grabbed foe", "sudden strike: acts with a full round during a surprise round"])
monster("giant-scorpion", "3", "large", "vermin", "n", 0, {"darkvision": 12, "tremorsense": 12}, 4, (16, 9, 16),
        ("5d8+15", 37), (7, 1, 1), {"land": 10},
        [atk("claw", "melee", 6, "1d6+4", count=2, special="grab", reach=2),
         atk("sting", "melee", 6, "1d6+4", special="poison", reach=2)],
        abilities(19, 10, 16, None, 10, 2), 3, 8, 18, [], {"climb": 8, "perception": 4, "stealth": 0}, "aggressive",
        cmbGrapple=12, cmdVs={"trip": 30}, immunities=["mind-affecting"], specialAttacks=["constrict 1d6+4"],
        poisons=[poison(17, "1d2 Str damage", "1/round for 6 rounds")])
monster("giant-wasp", "3", "large", "vermin", "n", 1, DARKVISION, 9, (14, 10, 13), ("4d8+16", 34), (8, 2, 2),
        {"land": 4, "fly": 12, "maneuverability": "good"}, [atk("sting", "melee", 6, "1d8+6", special="poison")],
        abilities(18, 12, 18, None, 13, 11), 3, 8, 19, [], {"fly": 3, "perception": 9}, "predator",
        immunities=["mind-affecting"], poisons=[poison(18, "1d2 Dex damage", "1/round for 6 rounds")])
monster("wasp-swarm", "3", "diminutive", "vermin", "n", 1, DARKVISION, 9, (15, 15, 14), ("7d8", 31), (5, 3, 3),
        {"land": 1, "fly": 8, "maneuverability": "good"}, [atk("swarm", "swarm", None, "2d6", special="poison and distraction")],
        abilities(1, 13, 10, None, 12, 9), 5, None, None, [], {"fly": 11, "perception": 9}, "mindless", ["swarm"],
        defenses=["swarm-traits"], immunities=["weapon-damage"],
        specialAttacks=["distraction: Fortitude DC 13 or nauseated for 1 round"],
        poisons=[poison(13, "1 Dex damage", "1/round for 4 rounds")])
monster("hell-hound", "3", "medium", "outsider", "le", 5, {"darkvision": 12, "scent": True}, 7, (16, 11, 15), ("4d10+8", 30),
        (6, 5, 1), {"land": 8}, [atk("bite", "melee", 5, "1d8+1", special="1d6 fire")], abilities(13, 13, 15, 6, 10, 6),
        4, 5, 16, ["improved-initiative", "run"], {"acrobatics": 8, "perception": 7, "stealth": 13, "survival": 7}, "pack",
        ["evil", "extraplanar", "fire", "lawful"], cmdVs={"trip": 20}, immunities=["fire"],
        weaknesses=["vulnerability-to-cold"],
        specialAttacks=["breath weapon: 2-hex cone, once every 2d4 rounds, 2d6 fire, Reflex DC 14 half"])
monster("lion", "3", "large", "animal", "n", 7, LOW_LIGHT_SCENT, 9, (15, 12, 12), ("5d8+10", 32), (6, 7, 2), {"land": 8},
        [atk("bite", "melee", 7, "1d8+5", special="grab"), atk("claw", "melee", 7, "1d4+5", count=2)],
        abilities(21, 17, 15, 2, 12, 6), 3, 9, 22, ["improved-initiative", "run", "skill-focus:perception"],
        {"acrobatics": 11, "perception": 9, "stealth": 8}, "predator", cmbGrapple=13, cmdVs={"trip": 26},
        specialAttacks=["pounce", "rake: 2 claws +7, 1d4+5"])
monster("medium-air-elemental", "3", "medium", "outsider", "n", 9, DARKVISION, 7, (19, 16, 13), ("4d10+8", 30), (6, 9, 1),
        {"fly": 20, "maneuverability": "perfect"}, [atk("slam", "melee", 9, "1d6+3")], abilities(14, 21, 14, 4, 11, 11),
        4, 6, 22, ["dodge", "flyby-attack", "improved-initiative", "weapon-finesse"],
        {"acrobatics": 11, "escape-artist": 9, "fly": 17, "knowledge-planes": 1, "perception": 7, "stealth": 10},
        "aggressive", ["air", "elemental", "extraplanar"], **ELEMENTAL,
        specialAttacks=["air mastery", "whirlwind: Reflex DC 14, 2-6 hexes high"])
monster("medium-earth-elemental", "3", "medium", "outsider", "n", -1, {"darkvision": 12, "tremorsense": 12}, 7,
        (18, 9, 18), ("4d10+12", 34), (7, 0, 4), {"land": 4, "burrow": 4}, [atk("slam", "melee", 9, "1d8+7")],
        abilities(20, 8, 17, 4, 11, 11), 4, 9, 18, ["cleave", "improved-bull-rush", "power-attack"],
        {"appraise": 1, "climb": 10, "knowledge-dungeoneering": 2, "knowledge-planes": 2, "perception": 7, "stealth": 3},
        "aggressive", ["earth", "elemental", "extraplanar"], **ELEMENTAL, specialAttacks=["earth mastery", "earth glide"])
monster("medium-fire-elemental", "3", "medium", "outsider", "n", 7, DARKVISION, 7, (17, 14, 13), ("4d10+8", 30), (6, 7, 1),
        {"land": 10}, [atk("slam", "melee", 7, "1d6+1", special="burn")], abilities(12, 17, 14, 4, 11, 11), 4, 5, 19,
        ["dodge", "improved-initiative", "mobility", "weapon-finesse"],
        {"acrobatics": 8, "climb": 5, "escape-artist": 8, "intimidate": 5, "knowledge-planes": 1, "perception": 7},
        "aggressive", ["elemental", "extraplanar", "fire"], immunities=["elemental-traits", "fire"],
        weaknesses=["vulnerability-to-cold"], specialAttacks=["burn: 1d6 fire, Reflex DC 14 or catch fire"])
monster("medium-water-elemental", "3", "medium", "outsider", "n", 1, DARKVISION, 5, (17, 11, 16), ("4d10+8", 30), (6, 5, 1),
        {"land": 4, "swim": 18}, [atk("slam", "melee", 7, "1d8+4")], abilities(16, 12, 15, 4, 11, 11), 4, 7, 18,
        ["cleave", "power-attack"],
        {"acrobatics": 6, "escape-artist": 6, "knowledge-planes": 2, "perception": 5, "stealth": 6, "swim": 16},
        "aggressive", ["elemental", "extraplanar", "water"], **ELEMENTAL,
        specialAttacks=["drench", "vortex: Reflex DC 15, 2-6 hexes high", "water mastery"])
monster("ogre", "3", "large", "humanoid", "ce", -1, {"darkvision": 12, "lowLightVision": True}, 5, (17, 8, 17), ("4d8+12", 30),
        (6, 0, 3), {"land": 8, "inArmor": 6},
        [atk("greatclub", "melee", 7, "2d8+7", reach=2), atk("javelin", "ranged", 1, "1d8+5", range_increment=6)],
        abilities(21, 8, 15, 6, 10, 7), 3, 9, 18, ["iron-will", "toughness"], {"climb": 7, "perception": 5}, "aggressive",
        ["giant"], equipment=["hide-armor", "javelin"])
monster("pegasus", "3", "large", "magical-beast", "cg", 2, {"darkvision": 12, "lowLightVision": True, "scent": True}, 11,
        (14, 11, 12), ("4d10+12", 34), (7, 6, 4), {"land": 12, "fly": 24, "maneuverability": "average"},
        [atk("bite", "melee", 7, "1d3+4"), atk("hoof", "melee", 2, "1d6+2", count=2, secondary=True)],
        abilities(18, 15, 16, 10, 13, 13), 4, 9, 21, ["flyby-attack", "iron-will"],
        {"fly": 5, "perception": 11, "sense-motive": 7}, "aggressive", cmdVs={"trip": 25},
        spellLikeAbilities=[sla("detect-evil", "constant", 4, limit="12-hex radius"),
                            sla("detect-good", "constant", 4, limit="12-hex radius")])
monster("pteranodon", "3", "large", "animal", "n", 8, LOW_LIGHT_SCENT, 11, (16, 14, 11), ("5d8+10", 32), (6, 8, 3),
        {"land": 2, "fly": 10, "maneuverability": "clumsy"}, [atk("bite", "melee", 5, "2d6+4", reach=2)],
        abilities(16, 19, 15, 2, 15, 12), 3, 7, 21, ["dodge", "improved-initiative", "skill-focus:perception"],
        {"fly": -1, "perception": 11}, "predator")
monster("rust-monster", "3", "medium", "aberration", "n", 3, {"darkvision": 12, "scentMetals": 18}, 12, (18, 13, 15),
        ("5d8+5", 27), (2, 4, 5), {"land": 8, "climb": 2},
        [atk("bite", "melee", 6, "1d3"), atk("antennae", "touch", 6, "rust")], abilities(10, 17, 13, 2, 13, 8), 3, 3, 16,
        ["ability-focus:rust", "skill-focus:perception", "weapon-finesse"], {"climb": 8, "perception": 12}, "predator",
        cmdVs={"trip": 20},
        specialAttacks=["rust: a metal object touched loses half its maximum hp and is broken, a second hit destroys it; "
                        "metal creatures take 3d6+5; attended or magic objects and metal creatures negate with Reflex DC 15"])
monster("shadow", "3", "medium", "undead", "ce", 2, DARKVISION, 8, (15, 15, 12), ("3d8+6", 19), (3, 3, 4),
        {"fly": 8, "maneuverability": "good"}, [atk("incorporeal touch", "touch", 4, "1d6 Str damage")],
        abilities(None, 14, None, 6, 12, 15), 2, 4, 17, ["dodge", "skill-focus:perception"],
        {"fly": 11, "perception": 8, "stealth": 8}, "predator", ["incorporeal"],
        defenses=["incorporeal", "channel-resistance +2"], **UNDEAD,
        specialAttacks=["strength damage: 1d6 Str to a living creature, which dies if the damage reaches its Strength",
                        "create spawn: a humanoid it kills rises as a shadow under its control in 1d4 rounds"])
monster("unicorn", "3", "large", "magical-beast", "cg", 3, {"darkvision": 12, "lowLightVision": True, "scent": True}, 10,
        (15, 12, 12), ("4d10+12", 34), (7, 7, 6), {"land": 12},
        [atk("gore", "melee", 8, "1d8+4"), atk("hoof", "melee", 5, "1d3+2", count=2, secondary=True)],
        abilities(18, 17, 16, 11, 21, 24), 4, 9, 22, ["multiattack", "weapon-focus:horn"],
        {"acrobatics": 8, "perception": 10, "stealth": 8, "survival": 7}, "aggressive", cmdVs={"trip": 26},
        immunities=["charm", "compulsion", "poison"],
        auras=[{"id": "magic-circle-against-evil", "radius": 2,
                "effect": "+2 deflection to AC and +2 resistance on saves against evil"}],
        specialAttacks=["powerful charge: gore 2d8+8"],
        spellLikeAbilities=[sla("detect-evil", "at will", 9), sla("light", "at will", 9),
                            sla("cure-light-wounds", "3/day", 9), sla("cure-moderate-wounds", "1/day", 9),
                            sla("teleport-greater", "1/day", 9, limit="within its forest"),
                            sla("neutralize-poison", "1/day", 9, 21)],
        specialAbilities=["magical strike", "wild empathy +17"])
monster("violet-fungus", "3", "medium", "plant", "n", -1, {"lowLightVision": True}, 0, (15, 9, 15), ("4d8+12", 30), (7, 0, 1),
        {"land": 2}, [atk("tentacle", "melee", 4, "1d4+1", count=4, special="rot", reach=2)],
        abilities(12, 8, 16, None, 11, 9), 3, 4, 13, [], {}, "mindless", immunities=["plant-traits"],
        poisons=[poison(15, "1d4 Str and 1d4 Con damage", id="rot")],
        specialAttacks=["rot: a creature hit by a tentacle makes a Fortitude DC 15 save or its flesh rots"])
monster("wight", "3", "medium", "undead", "le", 1, DARKVISION, 11, (15, 11, 14), ("4d8+8", 26), (3, 2, 5), {"land": 6},
        [atk("slam", "melee", 4, "1d4+1", special="energy drain")], abilities(12, 12, None, 11, 13, 15), 3, 4, 15,
        ["blind-fight", "skill-focus:perception"],
        {"intimidate": 9, "knowledge-religion": 7, "perception": 11, "stealth": 16}, "aggressive", **UNDEAD,
        weaknesses=["resurrection-vulnerability"],
        specialAttacks=["energy drain: 1 negative level, Fortitude DC 14", "create spawn"])
monster("yeth-hound", "3", "medium", "outsider", "ne", 6, {"darkvision": 12, "scent": True}, 9, (15, 12, 13), ("4d10+8", 30),
        (3, 6, 6), {"land": 8, "fly": 12, "maneuverability": "good"},
        [atk("bite", "melee", 7, "2d6+4", special="sinister bite and trip")], abilities(17, 15, 15, 6, 14, 10), 4, 7, 19,
        ["improved-initiative", "skill-focus:fly"], {"fly": 16, "perception": 9, "stealth": 9, "survival": 9}, "pack",
        ["evil", "extraplanar"], cmdVs={"trip": 23}, damageReduction="5/silver",
        specialAttacks=["bay: creatures other than evil outsiders within 60 hexes, Will DC 12 or panicked for 2d4 rounds; "
                        "sonic, mind-affecting fear; immune to that hound's bay for 24 hours afterwards",
                        "sinister bite: counts as evil-aligned against damage reduction; a good creature bitten makes a "
                        "Will DC 14 save or is shaken for 1 round, or cowers for 1 round if already afraid"],
        specialAbilities=["flight: starts or stops flying as a free action"])

# ---------------------------------------------------------------- mephits: one generic stat block, ten types
MEPHITS = [
    # id, name, subtypes, speed, breath, fast healing works only..., spell-like abilities, immunities, weaknesses, extra
    ("air", ["air"], {"land": 6, "fly": 12, "maneuverability": "perfect"}, "1d8 slashing", "in gusty or windy areas",
     [sla("blur", "1/hour", 6), sla("gust-of-wind", "1/day", 6)], [], [], []),
    ("dust", ["air"], {"land": 6, "fly": 10, "maneuverability": "perfect"}, "1d4 slashing plus sickened for 3 rounds",
     "in dusty areas", [sla("blur", "1/hour", 6), sla("wind-wall", "1/day", 6)], [], [], []),
    ("earth", ["earth"], None, "1d8 bludgeoning", "underground", [sla("soften-earth-and-stone", "1/day", 6)], [], [],
     ["change size: once per day, enlarge person on itself"]),
    ("fire", ["fire"], None, "1d8 fire", "while in contact with fire",
     [sla("scorching-ray", "1/hour", 6), sla("heat-metal", "1/day", 6, 14)], ["fire"], ["vulnerability-to-cold"], []),
    ("ice", ["air", "cold"], None, "1d4 cold plus sickened for 3 rounds", "below freezing",
     [sla("magic-missile", "1/hour", 6), sla("chill-metal", "1/day", 6, 14)], ["cold"], ["vulnerability-to-fire"], []),
    ("magma", ["fire"], None, "1d8 fire", "while in contact with magma or lava", [sla("pyrotechnics", "1/day", 6)],
     ["fire"], ["vulnerability-to-cold"],
     ["magma form: once per hour for up to 10 minutes, DR 20/magic, cannot attack, moves 2 hexes per round; "
      "touching it deals 1d6 fire"]),
    ("ooze", ["water"], {"land": 6, "swim": 6}, "1d4 acid plus sickened for 3 rounds", "in wet or muddy areas",
     [sla("acid-arrow", "1/hour", 6), sla("stinking-cloud", "1/day", 6, 15)], [], [], []),
    ("salt", ["earth"], None, "1d4 slashing plus sickened for 3 rounds", "in arid areas", [sla("glitterdust", "1/hour", 6)],
     [], [], ["dehydrate: once per day, 4-hex radius, 2d8, Fortitude DC 14 half; worse against plants and water creatures"]),
    ("steam", ["fire"], None, "1d4 fire plus sickened for 3 rounds", "in boiling water or steam", [sla("blur", "1/hour", 6)],
     ["fire"], ["vulnerability-to-cold"], ["boiling rain: once per day, 4x4-hex area, 2d6 fire, Fortitude DC 14 half"]),
    ("water", ["water"], {"land": 6, "swim": 6}, "1d8 acid", "underwater",
     [sla("acid-arrow", "1/hour", 6), sla("stinking-cloud", "1/day", 6, 15)], [], [], []),
]
for kind, subtypes, speed, breath, healing, slas, immune, weak, extra in MEPHITS:
    mid = f"{kind}-mephit"
    new_entry(mid, f"{kind.capitalize()} Mephit", replaces="mephit")
    sickened = "sickened" in breath
    monster(mid, "3", "small", "outsider", "n", 6, DARKVISION, 6, (17, 14, 14), ("3d10+3", 19), (2, 5, 3),
            speed or {"land": 6, "fly": 8, "maneuverability": "average"}, [atk("claw", "melee", 5, "1d3+1", count=2)],
            abilities(13, 15, 12, 6, 11, 14), 3, 3, 15, ["dodge", "improved-initiative"],
            {"bluff": 8, "fly": 10, "perception": 6, "stealth": 12}, "caster", subtypes,
            note="generic mephit stat block from the PRD plus the differences of its type",
            defenses=[f"fast healing 2 (only {healing})"], damageReduction="5/magic",
            **({"immunities": immune} if immune else {}), **({"weaknesses": weak} if weak else {}),
            specialAttacks=[f"breath weapon: standard action every 4 rounds, 3-hex cone, {breath}, Reflex DC 13 half"
                            + (" and negates sickened" if sickened else "")] + extra,
            spellLikeAbilities=slas,
            specialAbilities=[f"summon (level 2): 1 {kind} mephit, 25%, once per day"])

if __name__ == "__main__":
    save()
