"""CR 4 monsters, verified on their PRD pages (legacy.aonprd.com/bestiary, 18-12-2026).
Iterative attacks (for example the harpy's morningstar +8/+3) are not listed: the engine derives them from bab."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from monster_kit import DARKVISION, LOW_LIGHT_SCENT, abilities, atk, bestiary_feat, monster, plus, save, sla  # noqa: E402

FORT = "fortitude"
SWARM = {"defenses": ["swarm-traits"]}
EVIL_WARD = "+2 deflection to AC and +2 resistance on saves against evil"


def poison(dc, effect, frequency=None, cure="1 save", **extra):
    p = {"save": {"type": FORT, "dc": dc}}
    if frequency:
        p["frequency"] = frequency
    p.update({"effect": effect, "cure": cure})
    p.update(extra)
    return p


def rage():
    return "rage: after taking damage, +4 Str and Con and -2 AC until it or its foe is dead"


bestiary_feat("hover", "Hover", "Volo stazionario", ["general"], {"other": "fly speed"},
              "Hovers without a Fly check. Large or larger, within 4 hexes of loose debris: a 12-hex cloud puts out small "
              "open flames; concealment from 3 hexes, total concealment from 5 hexes.")

monster("barghest", "4", "medium", "outsider", "le", 6, {"darkvision": 12, "scent": True}, 11, (17, 12, 15), ("6d10+12", 45),
        (6, 7, 7), {"land": 6}, [atk("bite", "melee", 10, "1d6+4"), atk("claw", "melee", 10, "1d4+4", count=2)],
        abilities(19, 15, 15, 14, 14, 14), 6, 10, 22, ["combat-reflexes", "improved-initiative", "great-fortitude"],
        {"acrobatics": 11, "bluff": 11, "diplomacy": 11, "intimidate": 11, "perception": 11, "sense-motive": 11, "stealth": 11,
         "survival": 11}, "aggressive", ["evil", "extraplanar", "lawful", "shapechanger"], cmdVs={"trip": 24},
        damageReduction="5/magic",
        specialAttacks=["feed: once per month it eats the corpse of a nonevil humanoid for a growth point "
                        "(+1 on attacks, CMB, saves and skills, +5 maximum hp); 4 points make it a greater barghest"],
        spellLikeAbilities=[sla("blink", "at will", 6), sla("levitate", "at will", 6), sla("misdirection", "at will", 6),
                            sla("charm-monster", "1/day", 6, 16), sla("crushing-despair", "1/day", 6, 16),
                            sla("dimension-door", "1/day", 6)],
        specialAbilities=["change shape: goblin or wolf (polymorph)"])
monster("bison", "4", "large", "animal", "n", 0, LOW_LIGHT_SCENT, 8, (17, 9, 17), ("5d8+20", 42), (8, 4, 1), {"land": 8},
        [atk("gore", "melee", 10, "2d6+12")], abilities(27, 10, 19, 2, 11, 4), 3, 12, 22,
        ["endurance", "improved-bull-rush", "power-attack"], {"perception": 8}, "aggressive", cmdVs={"trip": 26},
        specialAttacks=["stampede: three or more adjacent creatures with stampede trample together; they can trample foes "
                        "of their size or smaller and the DC rises by 2", "trample: 2d6+12, Reflex DC 20 for half"])
monster("centipede-swarm", "4", "diminutive", "vermin", "n", 4, {"darkvision": 12, "tremorsense": 6}, 4, (18, 18, 14),
        ("9d8-9", 31), (5, 7, 3), {"land": 6, "climb": 6}, [atk("swarm", "swarm", None, "2d6", special="poison and distraction")],
        abilities(1, 19, 8, None, 10, 2), 6, None, None, ["weapon-finesse"], {"climb": 12, "perception": 4}, "mindless",
        ["swarm"], **SWARM, immunities=["weapon-damage"],
        specialAttacks=["distraction: Fortitude DC 13 or nauseated for 1 round"],
        poisons=[poison(13, "1d4 Dex damage", "1/round for 6 rounds")])
monster("crab-swarm", "4", "diminutive", "vermin", "n", 2, DARKVISION, 0, (18, 16, 16), ("7d8+7", 38), (6, 4, 2),
        {"land": 6, "swim": 4}, [atk("swarm", "swarm", None, "2d6", special="distraction")], abilities(1, 14, 13, None, 10, 2),
        5, None, None, [], {"swim": 10}, "mindless", ["aquatic", "swarm"], **SWARM,
        immunities=["mind-affecting", "weapon-damage"], specialAttacks=["distraction: Fortitude DC 14 or nauseated for 1 round"])
monster("dark-stalker", "4", "medium", "humanoid", "cn", 4, {"seeInDarkness": True}, 8, (18, 14, 14), ("6d8+12", 39), (4, 9, 2),
        {"land": 6}, [atk("short sword", "melee", 6, "1d6+2", (19, 2), count=2, special="poison")],
        abilities(14, 18, 14, 9, 11, 13), 4, 6, 20, ["double-slice", "two-weapon-fighting", "weapon-finesse"],
        {"climb": 10, "perception": 8, "sleight-of-hand": 5, "stealth": 8}, "predator", ["dark-folk"],
        weaknesses=["light-blindness"],
        specialAttacks=["sneak attack +3d6", "death throes: when slain, 4-hex burst, 3d6 fire, Reflex DC 15 half"],
        spellLikeAbilities=[sla("deeper-darkness", "at will", 6), sla("detect-magic", "at will", 6),
                            sla("fog-cloud", "at will", 6)],
        poisons=[poison(15, "1d2 Str damage", "1/round for 6 rounds", id="black-smear")], specialAbilities=["poison use"],
        equipment=["leather-armor", "short-sword"])
monster("dire-boar", "4", "large", "animal", "n", 4, LOW_LIGHT_SCENT, 12, (15, 9, 15), ("5d8+20", 42), (7, 4, 2), {"land": 8},
        [atk("gore", "melee", 8, "2d6+9")], abilities(23, 10, 17, 2, 13, 8), 3, 10, 20,
        ["improved-initiative", "skill-focus:perception", "toughness"], {"perception": 12}, "aggressive", defenses=["ferocity"])
monster("dire-wolverine", "4", "large", "animal", "n", 7, LOW_LIGHT_SCENT, 12, (16, 12, 13), ("5d8+20", 42), (7, 7, 2),
        {"land": 6, "climb": 2}, [atk("claw", "melee", 6, "1d8+4", count=2), atk("bite", "melee", 6, "1d6+4")],
        abilities(19, 17, 17, 2, 12, 10), 3, 8, 21, ["improved-initiative", "skill-focus:perception", "toughness"],
        {"climb": 12, "perception": 12}, "aggressive", cmdVs={"trip": 25}, specialAttacks=[rage()])
monster("gargoyle", "4", "medium", "monstrous-humanoid", "ce", 6, DARKVISION, 5, (16, 12, 14), ("5d10+15", 42), (4, 6, 4),
        {"land": 8, "fly": 12},
        [atk("claw", "melee", 7, "1d6+2", count=2), atk("bite", "melee", 7, "1d4+2"), atk("gore", "melee", 7, "1d4+2")],
        abilities(15, 14, 16, 6, 11, 7), 5, 7, 19, ["hover", "improved-initiative", "skill-focus:fly"],
        {"fly": 12, "perception": 5, "stealth": 11}, "predator", ["earth"], damageReduction="10/magic",
        specialAbilities=["freeze: stands still as a statue and takes 20 on Stealth to hide in plain sight"],
        flyManeuverability="average")
monster("giant-stag-beetle", "4", "large", "vermin", "n", 0, DARKVISION, 0, (17, 9, 17), ("7d8+14", 45), (7, 2, 2),
        {"land": 4, "fly": 4}, [atk("bite", "melee", 8, "2d8+6")], abilities(19, 10, 15, None, 10, 9),
        5, 10, 20, [], {"fly": -6}, "aggressive", cmdVs={"trip": 28}, immunities=["mind-affecting"],
        specialAttacks=["trample: 1d6+6, Reflex DC 17 for half"], flyManeuverability="poor")
monster("gray-ooze", "4", "medium", "ooze", "n", -5, {"blindsight": 12}, -5, (5, 5, 5), ("4d8+32", 50), (9, -4, -4),
        {"land": 2}, [atk("slam", "melee", 6, "1d6+4", special="grab", extraDamage=[plus("1d6", "acid")])], abilities(16, 1, 26, None, 1, 1),
        3, 6, 11, [], {}, "mindless", cmbGrapple=10, cannotBeTripped=True, immunities=["cold", "fire", "ooze-traits"],
        specialAttacks=["constrict 1d6+1 plus 1d6 acid",
                        "acid: the armor or clothing of a grappled creature takes the acid damage unless Reflex DC 20; "
                        "a wooden or metal weapon that hits it takes 1d6 acid unless Reflex DC 20; "
                        "12 acid per round to wooden or metal objects it touches for a full round"],
        specialAbilities=["transparent: DC 15 Perception to notice it; a creature that walks into it takes slam damage "
                          "and is grabbed"])
monster("griffon", "4", "large", "magical-beast", "n", 2, {"darkvision": 12, "lowLightVision": True, "scent": True}, 12,
        (17, 11, 15), ("5d10+15", 42), (7, 6, 4), {"land": 6, "fly": 16},
        [atk("bite", "melee", 8, "1d6+3"), atk("talon", "melee", 7, "1d6+3", count=2)], abilities(16, 15, 16, 5, 13, 8),
        5, 9, 21, ["iron-will", "skill-focus:perception", "weapon-focus:bite"], {"acrobatics": 10, "fly": 6, "perception": 12},
        "predator", cmdVs={"trip": 25}, specialAttacks=["pounce", "rake: 2 claws +7, 1d4+3"],
        flyManeuverability="average")
monster("grizzly-bear", "4", "large", "animal", "n", 1, LOW_LIGHT_SCENT, 6, (16, 10, 15), ("5d8+20", 42), (8, 5, 2),
        {"land": 8}, [atk("claw", "melee", 7, "1d6+5", count=2, special="grab"), atk("bite", "melee", 7, "1d6+5")],
        abilities(21, 13, 19, 2, 12, 6), 3, 9, 20, ["endurance", "run", "skill-focus:survival"],
        {"perception": 6, "survival": 5, "swim": 14}, "aggressive", cmbGrapple=13, cmdVs={"trip": 24})
monster("harpy", "4", "medium", "monstrous-humanoid", "ce", 2, DARKVISION, 7, (16, 13, 13), ("7d10", 38), (4, 7, 6),
        {"land": 4, "fly": 16},
        [atk("morningstar", "melee", 8, "1d8+1"), atk("talon", "melee", 3, "1d6", count=2, secondary=True)],
        abilities(12, 15, 10, 7, 12, 17), 7, 8, 21, ["dodge", "flyby-attack", "great-fortitude", "skill-focus:bluff"],
        {"bluff": 7, "fly": 12, "intimidate": 7, "perception": 7, "perform": 5}, "caster",
        specialAttacks=["captivating song: creatures within 60 hexes (except harpies), Will DC 16 or captivated: they move "
                        "toward the harpy and only defend themselves, while she sings and 1 round more; "
                        "a success grants immunity for 24 hours"],
        equipment=["leather-armor"], flyManeuverability="average")
monster("hound-archon", "4", "medium", "outsider", "lg", 4, {"darkvision": 12, "lowLightVision": True, "scent": True}, 10,
        (19, 10, 19), ("6d10+6", 39), (6, 5, 5), {"land": 8},
        [atk("bite", "melee", 8, "1d8+3"), atk("slam", "melee", 8, "1d4+1")], abilities(15, 10, 13, 10, 13, 12), 6, 8, 18,
        ["improved-initiative", "iron-will", "power-attack"],
        {"acrobatics": 9, "intimidate": 10, "perception": 10, "sense-motive": 10, "stealth": 13, "survival": 14},
        "aggressive", ["archon", "extraplanar", "good", "lawful"],
        alternateAttacks=[[atk("greatsword", "melee", 9, "2d6+3", (19, 2), special="masterwork"),
                           atk("bite", "melee", 3, "1d8+2", secondary=True)]],
        damageReduction="10/evil", immunities=["electricity", "petrification"], spellResistance=15, savesVs={"poison": 4},
        defenses=["protection-from-evil"],
        auras=[{"id": "aura-of-menace", "radius": 4, "save": {"type": "will", "dc": 16},
                "effect": "-2 on attacks, AC and saves for 24 hours or until it hits the archon"},
               {"id": "magic-circle-against-evil", "radius": 2, "effect": EVIL_WARD}],
        spellLikeAbilities=[sla("detect-evil", "constant", 6), sla("magic-circle-against-evil", "constant", 6),
                            sla("aid", "at will", 6), sla("continual-flame", "at will", 6),
                            sla("teleport-greater", "at will", 6, limit="self plus 50 lb of objects"),
                            sla("message", "at will", 6)],
        specialAbilities=["change shape: any canine form from Small to Large (beast shape II)", "truespeech"])
monster("hydra", "4", "huge", "magical-beast", "n", 1, {"darkvision": 12, "lowLightVision": True, "scent": True}, 10,
        (15, 9, 14), ("5d10+20", 47), (8, 7, 3), {"land": 4, "swim": 4},
        [atk("bite", "melee", 6, "1d8+3", count=5, reach=2)], abilities(17, 12, 18, 2, 11, 9), 5, 10, 21,
        ["combat-reflexes", "iron-will", "lightning-reflexes"], {"perception": 10, "swim": 11}, "aggressive",
        note="five heads", heads=5, cannotBeTripped=True,
        defenses=["fast-healing:5"], specialAttacks=["pounce"],
        specialAbilities=["fast healing: equal to its number of heads, body damage only",
                          "hydra traits: dies when all heads are severed or the body is slain; only sunder attempts with "
                          "slashing weapons target heads; a severed head deals damage to the body equal to its HD",
                          "regenerate head: a destroyed head regrows as two in 1d4 rounds (at most twice the original "
                          "number) unless the stump takes 5 acid or fire damage"])
monster("leech-swarm", "4", "diminutive", "vermin", "n", 4, {"blindsight": 6}, 0, (18, 18, 14), ("6d8+12", 39), (7, 6, 2),
        {"land": 1, "swim": 6}, [atk("swarm", "swarm", None, "2d6", special="poison")], abilities(1, 18, 15, None, 10, 2),
        4, None, None, [], {"stealth": 16, "swim": 12}, "mindless", ["aquatic", "swarm"], **SWARM,
        immunities=["mind-affecting", "weapon-damage"], weaknesses=["salt: 1d6 damage per handful"],
        specialAttacks=["blood drain: a living creature that starts its turn in the swarm takes 1d3 Str and 1d3 Con damage",
                        "distraction: Fortitude DC 15 or nauseated for 1 round"],
        poisons=[poison(15, "1d4 Dex drain", "1/round for 2 rounds")])
monster("mimic", "4", "medium", "aberration", "n", 5, DARKVISION, 14, (16, 11, 15), ("7d8+21", 52), (5, 5, 6), {"land": 2},
        [atk("slam", "melee", 10, "1d8+6", special="adhesive")], abilities(19, 12, 17, 10, 13, 10), 5, 9, 20,
        ["improved-initiative", "lightning-reflexes", "skill-focus:perception", "weapon-focus:slam"],
        {"climb": 14, "disguise": 10, "knowledge-dungeoneering": 10, "perception": 14}, "predator", ["shapechanger"],
        cannotBeTripped=True, immunities=["acid"],
        specialAttacks=["constrict 1d8+6",
                        "adhesive: a creature hit by the slam is grappled and cannot escape while the mimic lives; a weapon "
                        "that hits it sticks unless Reflex DC 17 (Strength DC 17 to pull it free); strong alcohol or "
                        "universal solvent dissolves the glue"],
        specialAbilities=["mimic object: takes the shape of a Medium object such as a chest or a door, "
                          "+20 on Disguise while doing so"])
monster("minotaur", "4", "large", "monstrous-humanoid", "ce", 0, DARKVISION, 10, (14, 9, 14), ("6d10+12", 45), (6, 5, 5),
        {"land": 6}, [atk("greataxe", "melee", 9, "3d6+6", (20, 3), reach=2),
                      atk("gore", "melee", 4, "1d6+2", secondary=True, reach=2)],
        abilities(19, 10, 15, 7, 10, 8), 6, 11, 21, ["great-fortitude", "improved-bull-rush", "power-attack"],
        {"intimidate": 5, "perception": 10, "stealth": 2, "survival": 10}, "aggressive",
        defenses=["natural-cunning"],
        specialAbilities=["natural cunning: immune to maze, never lost, never flat-footed"],
        specialAttacks=["powerful charge: gore +11, 2d6+6"], equipment=["greataxe"])
monster("otyugh", "4", "large", "aberration", "n", 0, {"darkvision": 12, "scent": True}, 9, (17, 9, 17), ("6d8+12", 39),
        (3, 2, 6), {"land": 4},
        [atk("bite", "melee", 7, "1d8+4", special="disease", reach=2),
         atk("tentacle", "melee", 3, "1d6+2", count=2, special="grab", secondary=True, reach=3)],
        abilities(18, 10, 13, 5, 13, 6), 4, 9, 19, ["alertness", "toughness", "weapon-focus:tentacle"],
        {"perception": 9, "stealth": 2}, "predator", cmbGrapple=13, cmdVs={"trip": 21}, immunities=["disease"],
        specialAttacks=["constrict: tentacle, 1d6+2"],
        diseases=[{"id": "filth-fever", "save": {"type": FORT, "dc": 14}, "onset": "1d3 days", "frequency": "1/day",
                   "effect": "1d3 Dex and 1d3 Con damage", "cure": "2 consecutive saves"}])
monster("owlbear", "4", "large", "magical-beast", "n", 5, {"darkvision": 12, "lowLightVision": True, "scent": True}, 12,
        (15, 10, 14), ("5d10+20", 47), (10, 5, 2), {"land": 6},
        [atk("claw", "melee", 8, "1d6+4", count=2, special="grab"), atk("bite", "melee", 8, "1d6+4")],
        abilities(19, 12, 18, 2, 12, 10), 5, 10, 21, ["improved-initiative", "great-fortitude", "skill-focus:perception"],
        {"perception": 12}, "aggressive", cmbGrapple=14, cmdVs={"trip": 25})
monster("pixie", "4", "small", "fey", "ng", 5, {"lowLightVision": True}, 9, (18, 17, 12), ("4d6+4", 18), (2, 9, 6),
        {"land": 4, "fly": 12},
        [atk("short sword", "melee", 8, "1d4-2", (19, 2)), atk("longbow", "ranged", 8, "1d6-2", (20, 3), 20)],
        abilities(7, 21, 12, 16, 15, 16), 2, -1, 15, ["dodge", "weapon-finesse"],
        {"acrobatics": 12, "bluff": 10, "escape-artist": 12, "fly": 18, "knowledge-nature": 10, "perception": 9,
         "sense-motive": 9, "stealth": 16, "use-magic-device": 10}, "archer",
        defenses=["invisibility"], damageReduction="10/cold iron", spellResistance=15,
        specialAttacks=["special arrows: free action, 16 uses per day; the arrow deals no damage and applies one effect: "
                        "charm (Will DC 15, charm monster for 10 minutes), memory loss (Will DC 15, modify memory of the "
                        "last 5 minutes) or sleep (Will DC 15, asleep for 5 minutes)"],
        spellLikeAbilities=[sla("detect-chaos", "constant", 8), sla("detect-evil", "constant", 8),
                            sla("detect-good", "constant", 8), sla("detect-law", "constant", 8),
                            sla("dancing-lights", "1/day", 8), sla("detect-thoughts", "1/day", 8, 15),
                            sla("dispel-magic", "1/day", 8), sla("entangle", "1/day", 8, 14),
                            sla("confusion-lesser", "1/day", 8, 14), sla("permanent-image", "1/day", 8, 19),
                            sla("shield", "1/day", 8)], flyManeuverability="good")
monster("rhinoceros", "4", "large", "animal", "n", 0, {"scent": True}, 12, (16, 9, 16), ("5d8+20", 42), (10, 4, 2),
        {"land": 8}, [atk("gore", "melee", 8, "2d6+9")], abilities(22, 10, 19, 2, 13, 5), 3, 10, 20,
        ["endurance", "great-fortitude", "skill-focus:perception"], {"perception": 12}, "aggressive", cmdVs={"trip": 24},
        specialAttacks=["powerful charge: gore 4d6+12"])
monster("satyr", "4", "medium", "fey", "cn", 2, {"lowLightVision": True}, 18, (18, 13, 15), ("8d6+16", 44), (4, 8, 8),
        {"land": 8},
        [atk("dagger", "melee", 6, "1d4+2", (19, 2)), atk("horns", "melee", 1, "1d6+1", secondary=True),
         atk("shortbow", "ranged", 6, "1d6", (20, 3), 12)],
        abilities(14, 15, 15, 12, 14, 19), 4, 6, 18, ["dodge", "mobility", "skill-focus:perception", "weapon-finesse"],
        {"bluff": 15, "diplomacy": 15, "disguise": 9, "intimidate": 9, "knowledge-nature": 10, "perception": 18,
         "perform": 19, "stealth": 17, "survival": 7}, "caster", damageReduction="5/cold iron",
        specialAttacks=["pipes: creatures within 12 hexes, Will DC 18 or charm person, fear, sleep or suggestion (its "
                        "choice); a success grants immunity to those pipes for 24 hours"],
        spellLikeAbilities=[sla("charm-person", "at will", 8, 15), sla("dancing-lights", "at will", 8),
                            sla("ghost-sound", "at will", 8, 14), sla("sleep", "at will", 8, 15),
                            sla("suggestion", "at will", 8, 17), sla("fear", "1/day", 8, 18),
                            sla("summon-natures-ally-iii", "1/day", 8)],
        equipment=["dagger", "shortbow", "arrows"])
monster("sea-hag", "4", "medium", "monstrous-humanoid", "ce", 3, DARKVISION, 11, (16, 13, 13), ("4d10+16", 38), (5, 7, 5),
        {"land": 6, "swim": 8}, [atk("claw", "melee", 8, "1d6+4", count=2)], abilities(19, 16, 18, 12, 13, 15), 4, 8, 21,
        ["skill-focus:bluff", "skill-focus:perception"], {"bluff": 9, "perception": 11, "stealth": 10, "swim": 19}, "caster",
        ["aquatic"], spellResistance=15,
        auras=[{"id": "horrific-appearance", "radius": 12, "save": {"type": FORT, "dc": 14},
                "effect": "1d6 Str damage; immune to that hag for 24 hours afterwards"}],
        specialAttacks=["evil eye: 3/day, one creature within 6 hexes, Will DC 14 or staggered; a creature already cursed "
                        "makes a Fortitude DC 14 save or falls comatose for 3 days, then a Fortitude DC 14 save each day "
                        "or dies"],
        specialAbilities=["amphibious"])
monster("tiger", "4", "large", "animal", "n", 6, LOW_LIGHT_SCENT, 8, (14, 11, 12), ("6d8+18", 45), (8, 7, 3), {"land": 8},
        [atk("claw", "melee", 10, "1d8+6", count=2, special="grab"), atk("bite", "melee", 9, "2d6+6", special="grab")],
        abilities(23, 15, 17, 2, 12, 6), 4, 11, 23, ["improved-initiative", "skill-focus:perception", "weapon-focus:claw"],
        {"acrobatics": 10, "perception": 8, "stealth": 7, "swim": 11}, "predator", cmbGrapple=15, cmdVs={"trip": 27},
        specialAttacks=["pounce", "rake: 2 claws +10, 1d8+6"])
monster("yeti", "4", "large", "monstrous-humanoid", "n", 1, {"darkvision": 12, "scent": True}, 10, (17, 10, 16),
        ("6d10+12", 45), (6, 6, 6), {"land": 8, "climb": 6},
        [atk("claw", "melee", 9, "1d6+4", count=2, reach=2, extraDamage=[plus("1d6", "cold")])], abilities(19, 12, 15, 9, 12, 10), 6, 11, 22,
        ["cleave", "great-fortitude", "power-attack"], {"climb": 21, "intimidate": 9, "perception": 10, "stealth": 1},
        "aggressive", ["cold"], immunities=["cold"], weaknesses=["vulnerability-to-fire"],
        specialAttacks=["frightful gaze: 6 hexes, Will DC 13 or paralyzed with fear for 1 round; a success grants "
                        "immunity for 1 day", "rend: 2 claws, 1d6+6 plus 1d6 cold",
                        "cold: a creature touching it with a natural attack or unarmed strike takes 1d6 cold"])

if __name__ == "__main__":
    save()
