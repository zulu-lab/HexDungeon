"""CR 2 monsters, verified on their PRD pages (legacy.aonprd.com/bestiary, 18-12-2026).
The ghast has no stat block in the PRD (it is a ghoul with the advanced template): values as on d20pfsrd."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from monster_kit import DARKVISION, LOW_LIGHT_SCENT, UNDEAD, abilities, atk, monster, save, sla  # noqa: E402

FORT = "fortitude"


def poison(dc, effect, frequency=None, cure="1 save", **extra):
    p = {"save": {"type": FORT, "dc": dc}}
    if frequency:
        p["frequency"] = frequency
    p.update({"effect": effect, "cure": cure})
    p.update(extra)
    return p


DEMON = ["chaotic", "demon", "evil", "extraplanar"]
DEVIL = ["devil", "evil", "extraplanar", "lawful"]

monster("aurochs", "2", "large", "animal", "n", 0, LOW_LIGHT_SCENT, 9, (13, 9, 13), ("3d8+9", 22), (6, 3, 1), {"land": 8},
        [atk("gore", "melee", 7, "1d8+9")], abilities(23, 10, 17, 2, 11, 4), 2, 9, 19, ["endurance", "skill-focus:perception"],
        {"perception": 9}, "aggressive", cmdVs={"trip": 23},
        specialAttacks=["stampede", "trample: 2d6+9, Reflex DC 17 for half"])
monster("bat-swarm", "2", "diminutive", "animal", "n", 2, {"blindsense": 4, "lowLightVision": True}, 15, (16, 16, 14),
        ("3d8", 13), (3, 7, 3), {"land": 1, "fly": 8, "maneuverability": "good"},
        [atk("swarm", "swarm", None, "1d6", special="distraction and wounding")], abilities(3, 15, 11, 2, 14, 4), 2, None, None,
        ["lightning-reflexes", "skill-focus:perception"], {"fly": 12, "perception": 15}, "mindless", ["swarm"],
        defenses=["swarm-traits"], immunities=["weapon-damage"],
        specialAttacks=["distraction: Fortitude DC 11 or nauseated for 1 round",
                        "wounding: the target bleeds 1 hp per round until a DC 10 Heal check or any magical healing"])
monster("dire-bat", "2", "large", "animal", "n", 2, {"blindsense": 8}, 12, (14, 11, 12), ("4d8+4", 22), (5, 6, 3),
        {"land": 4, "fly": 8, "maneuverability": "good"}, [atk("bite", "melee", 5, "1d8+4")], abilities(17, 15, 13, 2, 14, 6),
        3, 7, 19, ["alertness", "stealthy"], {"fly": 9, "perception": 12, "stealth": 4}, "predator")
monster("boar", "2", "medium", "animal", "n", 0, LOW_LIGHT_SCENT, 6, (14, 10, 14), ("2d8+9", 18), (6, 3, 1), {"land": 8},
        [atk("gore", "melee", 4, "1d8+4")], abilities(17, 10, 17, 2, 13, 4), 1, 4, 14, ["toughness"], {"perception": 6},
        "aggressive", defenses=["ferocity"])
monster("bugbear", "2", "medium", "humanoid", "ce", 1, {"darkvision": 12, "scent": True}, 8, (17, 11, 16), ("3d8+3", 16),
        (2, 4, 1), {"land": 6}, [atk("morningstar", "melee", 5, "1d8+3"), atk("javelin", "ranged", 3, "1d6+3", range_increment=6)],
        abilities(16, 13, 13, 10, 10, 9), 2, 5, 16, ["intimidating-prowess", "skill-focus:perception"],
        {"intimidate": 7, "perception": 8, "stealth": 10}, "predator", ["goblinoid"],
        specialAbilities=["stalker: Perception and Stealth are always class skills"],
        equipment=["leather-armor", "light-wooden-shield", "javelin"])
monster("cave-fisher", "2", "medium", "vermin", "n", 1, DARKVISION, 0, (15, 11, 14), ("3d8+9", 22), (6, 2, 1),
        {"land": 4, "climb": 4}, [atk("claw", "melee", 5, "1d4+3", count=2),
                                  atk("filament", "ranged-touch", 3, "none", special="pull", maxRange=12)],
        abilities(17, 12, 17, None, 10, 4), 2, 5, 16, [], {"climb": 11}, "predator", immunities=["mind-affecting"],
        cmdVs={"trip": 28},
        specialAttacks=["pull: draws a creature hit by the filament 2 hexes closer, +4 on the CMB check",
                        "filament: Strength DC 20 or Escape Artist DC 25 to break free; it has AC 14, 5 hp and DR 15/slashing"])
monster("cheetah", "2", "medium", "animal", "n", 8, LOW_LIGHT_SCENT, 5, (15, 14, 11), ("3d8+6", 19), (5, 7, 2), {"land": 10},
        [atk("bite", "melee", 6, "1d6+3", special="trip"), atk("claw", "melee", 6, "1d3+3", count=2)],
        abilities(17, 19, 15, 2, 12, 6), 2, 5, 19, ["improved-initiative", "weapon-finesse"],
        {"acrobatics": 8, "perception": 5, "stealth": 8}, "predator", cmdVs={"trip": 23},
        specialAbilities=["sprint: once per hour, 10 times its speed when it charges"])
monster("choker", "2", "small", "aberration", "ce", 6, DARKVISION, 1, (17, 13, 15), ("3d8+3", 16), (2, 3, 4),
        {"land": 4, "climb": 2}, [atk("tentacle", "melee", 6, "1d4+3", count=2, special="grab", reach=2)],
        abilities(16, 14, 13, 4, 13, 7), 2, 4, 16, ["improved-initiative", "skill-focus:stealth"], {"climb": 16, "stealth": 13},
        "predator", cmbGrapple=8,
        specialAttacks=["constrict 1d4+3", "grab (up to Large)",
                        "strangle: a grappled creature cannot speak or cast spells with verbal components"],
        specialAbilities=["quickness: one extra move action each turn"])
monster("constrictor-snake", "2", "medium", "animal", "n", 3, {"scent": True}, 12, (15, 13, 12), ("3d8+6", 19), (4, 6, 2),
        {"land": 4, "climb": 4, "swim": 4}, [atk("bite", "melee", 5, "1d4+4", special="grab")], abilities(17, 17, 12, 1, 12, 2),
        2, 5, 18, ["skill-focus:perception", "toughness"],
        {"acrobatics": 15, "climb": 11, "perception": 12, "stealth": 11, "swim": 11}, "predator", cmbGrapple=9,
        cannotBeTripped=True, specialAttacks=["constrict 1d4+4"])
monster("crocodile", "2", "large", "animal", "n", 1, {"lowLightVision": True}, 8, (14, 10, 13), ("3d8+9", 22), (6, 4, 2),
        {"land": 4, "swim": 6}, [atk("bite", "melee", 5, "1d8+4", special="grab"),
                                 atk("tail slap", "melee", 0, "1d12+2", secondary=True)],
        abilities(19, 12, 17, 1, 12, 2), 2, 7, 18, ["skill-focus:perception", "skill-focus:stealth"],
        {"perception": 8, "stealth": 5, "swim": 12}, "predator", cmbGrapple=11, cmdVs={"trip": 22},
        specialAttacks=["death roll: 1d8+6 plus trip against a grappled foe of its size or smaller"],
        specialAbilities=["sprint: once per minute, land speed 8 hexes for 1 round", "hold breath: 4 x Con rounds"])
monster("dark-creeper", "2", "small", "humanoid", "cn", 3, {"seeInDarkness": True}, 4, (16, 14, 13), ("3d8+6", 19), (3, 6, 1),
        {"land": 6}, [atk("dagger", "melee", 6, "1d3", (19, 2), special="poison")], abilities(11, 17, 14, 9, 10, 8), 2, 1, 14,
        ["skill-focus:sleight-of-hand", "weapon-finesse"], {"climb": 8, "perception": 4, "sleight-of-hand": 7, "stealth": 12},
        "coward", ["dark-folk"], weaknesses=["light-blindness"],
        specialAttacks=["sneak attack +1d6",
                        "death throes: when slain, a 2-hex burst of light, Fortitude DC 13 or blinded for 1d6 rounds"],
        spellLikeAbilities=[sla("darkness", "at will", 3), sla("detect-magic", "at will", 3)],
        poisons=[poison(15, "1d2 Str damage", "1/round for 6 rounds")], specialAbilities=["poison use", "rag armor"],
        equipment=["dagger"])
monster("dretch", "2", "small", "outsider", "ce", 0, DARKVISION, 5, (14, 11, 14), ("2d10+7", 18), (5, 0, 3), {"land": 4},
        [atk("claw", "melee", 4, "1d4+1", count=2), atk("bite", "melee", 4, "1d4+1")], abilities(12, 10, 14, 5, 11, 11), 2, 2, 12,
        ["toughness"], {"escape-artist": 5, "perception": 5, "stealth": 9}, "aggressive", DEMON,
        damageReduction="5/cold-iron or good", immunities=["electricity", "poison"], resistances={"acid": 10, "cold": 10, "fire": 10},
        spellLikeAbilities=[sla("cause-fear", "1/day", 2, 11), sla("stinking-cloud", "1/day", 2, 13)],
        specialAbilities=["summon (level 1): 1 dretch, 35%", "telepathy 20 hexes, only with creatures that speak Abyssal"])
monster("electric-eel", "2", "small", "animal", "n", 6, {"lowLightVision": True}, 4, (15, 13, 13), ("2d8+8", 17), (7, 5, 0),
        {"land": 1, "swim": 6}, [atk("bite", "melee", 3, "1d6+1"), atk("tail", "touch", -2, "1d6 electricity", secondary=True)],
        abilities(13, 14, 19, 1, 10, 6), 1, 1, 13, ["improved-initiative"],
        {"escape-artist": 10, "perception": 4, "stealth": 10, "swim": 9}, "predator", cannotBeTripped=True,
        resistances={"electricity": 10},
        specialAttacks=["electricity: on a critical hit with the tail, Fortitude DC 15 or stunned for 1d4 rounds"])
monster("ghast", "2", "medium", "undead", "ce", 4, DARKVISION, 9, (18, 14, 14), ("2d8+8", 17), (4, 4, 7), {"land": 6},
        [atk("bite", "melee", 5, "1d6+3", special="disease and paralysis"),
         atk("claw", "melee", 5, "1d6+3", count=2, special="paralysis")],
        abilities(17, 19, None, 17, 18, 18), 1, 4, 18, ["weapon-finesse"],
        {"acrobatics": 6, "climb": 8, "perception": 9, "stealth": 9, "swim": 4}, "pack",
        note="ghoul with the advanced template; the PRD gives no stat block, values as on d20pfsrd",
        defenses=["channel-resistance +2"], **UNDEAD,
        paralysis={"save": {"type": FORT, "dc": 15}, "duration": "1d4+1 rounds"},
        diseases=[{"id": "ghoul-fever", "save": {"type": FORT, "dc": 15}, "onset": "1 day", "frequency": "1/day",
                   "effect": "1d3 Con and 1d3 Dex damage", "cure": "2 consecutive saves"}],
        auras=[{"id": "stench", "radius": 2, "save": {"type": FORT, "dc": 15}, "effect": "sickened for 1d6+4 minutes"}])
monster("giant-ant", "2", "medium", "vermin", "n", 0, {"darkvision": 12, "scent": True}, 5, (15, 10, 15), ("2d8+9", 18),
        (6, 0, 1), {"land": 10, "climb": 4},
        [atk("bite", "melee", 3, "1d6+2", special="grab"), atk("sting", "melee", 3, "1d4+2", special="poison")],
        abilities(14, 10, 17, None, 13, 11), 1, 3, 13, ["toughness"], {"climb": 10, "perception": 5, "survival": 5}, "pack",
        cmbGrapple=7, cmdVs={"trip": 21}, immunities=["mind-affecting"],
        poisons=[poison(14, "1d2 Str damage", "1/round for 4 rounds")])
monster("giant-crab", "2", "medium", "vermin", "n", 1, DARKVISION, 4, (16, 11, 15), ("3d8+6", 19), (5, 2, 1),
        {"land": 6, "swim": 4}, [atk("claw", "melee", 4, "1d4+2", count=2, special="grab")], abilities(15, 13, 14, None, 10, 2),
        2, 4, 15, [], {"perception": 4, "swim": 10}, "aggressive", ["aquatic"], cmbGrapple=8, cmdVs={"trip": 27},
        immunities=["mind-affecting"], specialAttacks=["constrict 1d4+2"], specialAbilities=["water dependency"])
monster("gorilla", "2", "large", "animal", "n", 2, LOW_LIGHT_SCENT, 8, (14, 11, 12), ("3d8+6", 19), (7, 5, 2),
        {"land": 6, "climb": 6}, [atk("slam", "melee", 3, "1d6+2", count=2, reach=2)], abilities(15, 15, 14, 2, 12, 7), 2, 5, 17,
        ["great-fortitude", "skill-focus:perception"], {"acrobatics": 6, "climb": 14, "perception": 8}, "aggressive")
monster("imp", "2", "tiny", "outsider", "le", 3, {"darkvision": 12, "seeInDarkness": True}, 7, (17, 16, 13), ("3d10", 16),
        (1, 6, 4), {"land": 4, "fly": 10, "maneuverability": "perfect"}, [atk("sting", "melee", 8, "1d4", special="poison")],
        abilities(10, 17, 10, 13, 12, 14), 3, 1, 15, ["dodge", "weapon-finesse"],
        {"acrobatics": 9, "bluff": 8, "fly": 21, "knowledge-arcana": 7, "knowledge-planes": 7, "perception": 7, "spellcraft": 7},
        "caster", DEVIL, defenses=["fast healing 2"], damageReduction="5/good or silver", immunities=["fire", "poison"],
        resistances={"acid": 10, "cold": 10},
        spellLikeAbilities=[sla("detect-good", "constant", 6), sla("detect-magic", "constant", 6),
                            sla("invisibility", "at will", 6, limit="self only"), sla("augury", "1/day", 6),
                            sla("suggestion", "1/day", 6, 15), sla("commune", "1/week", 12, limit="6 questions")],
        poisons=[poison(13, "1d2 Dex damage", "1/round for 6 rounds")],
        specialAbilities=["change shape: boar, giant spider, rat or raven (beast shape I)"])
monster("iron-cobra", "2", "small", "construct", "n", 2, {"darkvision": 12, "lowLightVision": True}, 0, (20, 13, 18),
        ("1d10+10", 15), (0, 2, 0), {"land": 8}, [atk("bite", "melee", 3, "1d6+1", special="poison")],
        abilities(12, 15, None, None, 11, 1), 1, 1, 13, [], {"stealth": 12}, "aggressive", cannotBeTripped=True,
        damageReduction="5/-", immunities=["construct-traits"], spellResistance=13,
        poisons=[poison(11, "1d2 Con damage", "1/round for 6 rounds", doses=3)],
        specialAbilities=["find target: once per day its creator can send it to find and kill one creature within 1 mile"])
monster("lantern-archon", "2", "small", "outsider", "lg", 4, {"darkvision": 12, "lowLightVision": True}, 4, (15, 11, 15),
        ("2d10+2", 13), (4, 3, 0), {"fly": 12, "maneuverability": "perfect"},
        [atk("light ray", "ranged-touch", 3, "1d6", count=2, special="overcomes any damage reduction", maxRange=6)],
        abilities(1, 11, 12, 6, 11, 10), 2, -4, 6, ["improved-initiative"],
        {"diplomacy": 5, "fly": 14, "knowledge-planes": 3, "perception": 4, "sense-motive": 5}, "archer",
        ["archon", "extraplanar", "good", "lawful"], damageReduction="10/evil", immunities=["electricity", "petrification"],
        savesVs={"poison": 4}, defenses=["+2 deflection to AC and +2 resistance on saves against evil"],
        auras=[{"id": "aura-of-menace", "radius": 4, "save": {"type": "will", "dc": 13},
                "effect": "-2 on attacks, AC and saves for 24 hours or until it hits the archon"}],
        spellLikeAbilities=[sla("aid", "at will", 3), sla("continual-flame", "at will", 3), sla("detect-evil", "at will", 3),
                            sla("teleport-greater", "at will", 3, limit="self plus 50 lb of objects")],
        specialAbilities=["gestalt: nine lantern archons fuse into one Large creature for 2d4 rounds", "truespeech"])
monster("leopard", "2", "medium", "animal", "n", 4, LOW_LIGHT_SCENT, 5, (15, 14, 11), ("3d8+6", 19), (5, 7, 2),
        {"land": 6, "climb": 4}, [atk("bite", "melee", 6, "1d6+3", special="grab"), atk("claw", "melee", 6, "1d3+3", count=2)],
        abilities(16, 19, 15, 2, 13, 6), 2, 5, 19, ["skill-focus:stealth", "weapon-finesse"],
        {"acrobatics": 8, "climb": 11, "perception": 5, "stealth": 11}, "predator", cmbGrapple=9, cmdVs={"trip": 23},
        specialAttacks=["pounce", "rake: 2 claws +6, 1d3+3"])
monster("monitor-lizard", "2", "medium", "animal", "n", 2, LOW_LIGHT_SCENT, 8, (15, 12, 13), ("3d8+9", 22), (8, 5, 2),
        {"land": 6, "swim": 6}, [atk("bite", "melee", 5, "1d8+4", special="grab and poison")], abilities(17, 15, 17, 2, 12, 6),
        2, 5, 17, ["great-fortitude", "skill-focus:perception"], {"climb": 7, "perception": 8, "stealth": 10, "swim": 11},
        "predator", cmbGrapple=9, cmdVs={"trip": 21},
        poisons=[poison(14, "1d2 Dex damage", "1/hour for 6 hours", onset="1 minute")])
monster("morlock", "2", "medium", "monstrous-humanoid", "ce", 8, {"darkvision": 24, "scent": True}, 2, (15, 14, 11),
        ("3d10+6", 22), (3, 9, 5), {"land": 8, "climb": 6},
        [atk("club", "melee", 5, "1d6+2"), atk("bite", "melee", 0, "1d4+1", secondary=True)], abilities(14, 19, 15, 5, 14, 6),
        3, 5, 19, ["improved-initiative", "lightning-reflexes"], {"acrobatics": 13, "climb": 22, "stealth": 8}, "pack",
        immunities=["disease", "poison"], weaknesses=["light-blindness"],
        specialAttacks=["leap attack: one attack at any point of a jump, without provoking for leaving threatened hexes",
                        "sneak attack +1d6", "swarming: two morlocks can share a hex and flank a foe they both attack"],
        specialAbilities=["expert climber"], equipment=["club"])
monster("quasit", "2", "tiny", "outsider", "ce", 6, DARKVISION, 7, (16, 14, 14), ("3d10", 16), (1, 5, 4),
        {"land": 4, "fly": 10, "maneuverability": "perfect"},
        [atk("claw", "melee", 7, "1d3-1", count=2, special="poison"), atk("bite", "melee", 7, "1d4-1")],
        abilities(8, 14, 11, 11, 12, 11), 3, 0, 12, ["improved-initiative", "weapon-finesse"],
        {"bluff": 6, "fly": 20, "intimidate": 6, "knowledge-planes": 6, "perception": 7, "stealth": 16}, "caster", DEMON,
        defenses=["fast healing 2"], damageReduction="5/cold-iron or good", immunities=["electricity", "poison"],
        resistances={"acid": 10, "cold": 10, "fire": 10},
        spellLikeAbilities=[sla("detect-good", "at will", 6), sla("detect-magic", "at will", 6),
                            sla("invisibility", "at will", 6, limit="self only"),
                            sla("cause-fear", "1/day", 6, 11, limit="6-hex radius"),
                            sla("commune", "1/week", 6, limit="6 questions")],
        poisons=[poison(13, "1d2 Dex damage", "1/round for 6 rounds", cure="2 consecutive saves")],
        specialAbilities=["change shape: two of bat, Small centipede, toad or wolf (polymorph)", "telepathy by touch"])
monster("rat-swarm", "2", "tiny", "animal", "n", 6, LOW_LIGHT_SCENT, 8, (14, 14, 12), ("3d8+3", 16), (4, 5, 2),
        {"land": 3, "climb": 3, "swim": 3}, [atk("swarm", "swarm", None, "1d6", special="disease")],
        abilities(2, 15, 13, 2, 13, 2), 2, None, None, ["improved-initiative", "skill-focus:perception"],
        {"acrobatics": 6, "climb": 10, "perception": 8, "stealth": 14, "swim": 10}, "mindless", ["swarm"],
        defenses=["swarm-traits"], specialAttacks=["distraction: Fortitude DC 12 or nauseated for 1 round"],
        diseases=[{"id": "filth-fever", "save": {"type": FORT, "dc": 12}, "onset": "1d3 days", "frequency": "1/day",
                   "effect": "1d3 Dex and 1d3 Con damage", "cure": "2 consecutive saves"}])
monster("sahuagin", "2", "medium", "monstrous-humanoid", "le", 1, {"blindsense": 6, "darkvision": 12}, 6, (16, 11, 15),
        ("2d10+4", 15), (4, 4, 4), {"land": 6, "swim": 12},
        [atk("trident", "melee", 4, "1d8+3"), atk("bite", "melee", -1, "1d4+1", secondary=True),
         atk("heavy crossbow", "ranged", 3, "1d10", (19, 2), 24)],
        abilities(14, 13, 14, 14, 13, 9), 2, 4, 15, ["great-fortitude"],
        {"handle-animal": 1, "perception": 6, "ride": 6, "stealth": 6, "survival": 6, "swim": 15}, "pack", ["aquatic"],
        alternateAttacks=[[atk("claw", "melee", 4, "1d4+2", count=2), atk("bite", "melee", 4, "1d4+2")]],
        weaknesses=["light-blindness"],
        specialAttacks=["blood frenzy: once per day, after taking damage, +2 Str and Con and -2 AC until the fight ends or for 1 minute"],
        specialAbilities=["speak with sharks"])
monster("shark", "2", "large", "animal", "n", 5, {"blindsense": 6, "keenScent": True}, 8, (14, 10, 13), ("4d8+4", 22),
        (7, 5, 2), {"swim": 12}, [atk("bite", "melee", 5, "1d8+4")], abilities(17, 12, 13, 1, 12, 2), 3, 7, 18,
        ["great-fortitude", "improved-initiative"], {"perception": 8, "swim": 11}, "predator", ["aquatic"],
        specialAbilities=["keen scent: smells creatures within 36 hexes underwater and blood up to 1 mile away"])
monster("shocker-lizard", "2", "small", "magical-beast", "n", 6,
        {"darkvision": 12, "lowLightVision": True, "electricitySense": 20}, 8, (16, 13, 14), ("3d10+3", 19), (4, 5, 2),
        {"land": 8, "climb": 4, "swim": 4}, [atk("bite", "melee", 4, "1d4")], abilities(10, 15, 13, 2, 13, 6), 3, 2, 14,
        ["improved-initiative", "skill-focus:stealth"], {"climb": 8, "perception": 8, "stealth": 17, "swim": 8}, "pack",
        cmdVs={"trip": 18}, immunities=["electricity"],
        specialAttacks=["shock: one living creature within 1 hex, 1d8 nonlethal electricity, Reflex DC 12 half",
                        "lethal shock: two or more lizards within 4 hexes, once every 1d4 rounds, 4-hex radius, "
                        "2d8 electricity per lizard (max 12d8), Reflex DC 10 + number of lizards for half"])
monster("skeletal-champion", "2", "medium", "undead", "ne", 5, DARKVISION, 6, (21, 12, 19), ("2d8+1d10+3", 17), (3, 1, 3),
        {"land": 6}, [atk("longsword", "melee", 7, "1d8+3", (19, 2), special="masterwork")], abilities(17, 13, None, 9, 10, 12),
        2, 5, 16, ["cleave", "improved-initiative", "power-attack", "weapon-focus:longsword"],
        {"intimidate": 7, "perception": 6, "stealth": -1}, "aggressive", note="human skeletal champion warrior 1",
        defenses=["channel-resistance +4"], damageReduction="5/bludgeoning", immunities=["cold", "undead-traits"],
        equipment=["heavy-steel-shield", "longsword"])
monster("skum", "2", "medium", "monstrous-humanoid", "le", 1, DARKVISION, 5, (13, 11, 12), ("2d10+9", 20), (3, 4, 3),
        {"land": 4, "swim": 8},
        [atk("trident", "melee", 4, "1d8+2"), atk("claw", "melee", 2, "1d4+1", secondary=True),
         atk("bite", "melee", 2, "1d6+1", secondary=True), atk("thrown trident", "ranged", 3, "1d8+2", range_increment=2)],
        abilities(15, 13, 17, 10, 10, 6), 2, 4, 15, ["multiattack", "toughness"],
        {"intimidate": 3, "perception": 5, "stealth": 6, "swim": 15}, "aggressive", ["aquatic"], specialAbilities=["amphibious"])
monster("vargouille", "2", "small", "outsider", "ne", 1, DARKVISION, 7, (15, 12, 14), ("3d10+3", 19), (4, 4, 2),
        {"fly": 6, "maneuverability": "good"}, [atk("bite", "melee", 5, "1d4", special="poison")],
        abilities(10, 13, 13, 5, 12, 8), 3, 2, 13, ["skill-focus:stealth", "weapon-finesse"],
        {"fly": 13, "intimidate": 5, "perception": 7, "stealth": 8}, "predator", ["evil", "extraplanar"],
        poisons=[poison(12, "bite damage can be healed by magic only with a DC 20 caster level check",
                       effects=[{"type": "rule", "id": "magical-healing-needs-caster-level-check", "dc": 20}])],
        specialAttacks=["shriek: creatures within 12 hexes that hear and see it, Fortitude DC 12 or paralyzed for 2d4 rounds; "
                        "a success grants immunity for 24 hours",
                        "kiss: melee touch against a helpless target, Fortitude DC 16 or it turns into a vargouille within 24 hours (disease)"])
monster("wererat", "2", "medium", "humanoid", "le", 2, LOW_LIGHT_SCENT, 8, (16, 13, 13), ("2d8+6", 18), (2, 5, 3), {"land": 6},
        [atk("short sword", "melee", 3, "1d6+1", (19, 2)), atk("light crossbow", "ranged", 3, "1d8", (19, 2), 16)],
        abilities(13, 15, 14, 10, 16, 6), 1, 2, 15, ["dodge", "weapon-finesse"],
        {"acrobatics": 7, "bluff": 3, "climb": 6, "intimidate": 3, "knowledge-local": 5, "perception": 8, "sense-motive": 8,
         "stealth": 7, "swim": 6}, "coward", ["human", "shapechanger"], **{"class": {"id": "rogue", "level": 2}},
        defenses=["evasion"], specialAttacks=["sneak attack +1d6"],
        specialAbilities=["change shape: human, hybrid or dire rat (polymorph)", "lycanthropic empathy: rats and dire rats",
                          "rogue talent: fast stealth", "trapfinding"],
        hybridForm={"ac": {"normal": 19, "touch": 14, "flatFooted": 15}, "damageReduction": "10/silver",
                    "attacks": [atk("bite", "melee", -1, "1d4+1", special="disease and curse of lycanthropy")]},
        curseOfLycanthropy={"save": {"type": FORT, "dc": 15}},
        equipment=["studded-leather", "short-sword", "light-crossbow", "crossbow-bolts"])
monster("werewolf", "2", "medium", "humanoid", "ce", 5, LOW_LIGHT_SCENT, 4, (17, 11, 16), ("2d10+4", 19), (5, 1, 2),
        {"land": 6, "inArmor": 4},
        [atk("longsword", "melee", 5, "1d8+4", (19, 2)), atk("light crossbow", "ranged", 3, "1d8", (19, 2), 16)],
        abilities(17, 13, 14, 8, 14, 8), 2, 5, 16, ["cleave", "combat-reflexes", "improved-initiative", "power-attack"],
        {"climb": 3, "intimidate": 4, "perception": 4}, "aggressive", ["human", "shapechanger"],
        **{"class": {"id": "fighter", "level": 2}}, defenses=["bravery +1"], savesVs={"fear": 1},
        specialAbilities=["change shape: human, hybrid or wolf (polymorph)", "lycanthropic empathy: wolves and dire wolves"],
        hybridForm={"ac": {"normal": 22, "touch": 12, "flatFooted": 20}, "damageReduction": "10/silver",
                    "attacks": [atk("bite", "melee", 1, "1d6+1", special="trip and curse of lycanthropy")]},
        curseOfLycanthropy={"save": {"type": FORT, "dc": 15}},
        equipment=["longsword", "light-crossbow", "crossbow-bolts"])
monster("wolverine", "2", "medium", "animal", "n", 2, LOW_LIGHT_SCENT, 10, (14, 12, 12), ("3d8+9", 22), (5, 5, 2),
        {"land": 6, "burrow": 2, "climb": 2}, [atk("claw", "melee", 4, "1d6+2", count=2), atk("bite", "melee", 4, "1d4+2")],
        abilities(15, 15, 15, 2, 12, 10), 2, 4, 16, ["skill-focus:perception", "toughness"], {"climb": 10, "perception": 10},
        "aggressive", cmdVs={"trip": 20},
        specialAttacks=["rage: after taking damage, +4 Str and Con and -2 AC until it or its foe is dead"])
monster("worg", "2", "medium", "magical-beast", "ne", 2, {"darkvision": 12, "lowLightVision": True, "scent": True}, 11,
        (14, 12, 12), ("4d10+4", 26), (5, 6, 3), {"land": 10}, [atk("bite", "melee", 7, "1d6+4", special="trip")],
        abilities(17, 15, 13, 6, 14, 10), 4, 7, 19, ["run", "skill-focus:perception"],
        {"perception": 11, "stealth": 9, "survival": 5}, "pack", cmdVs={"trip": 23})
monster("yellow-musk-creeper", "2", "medium", "plant", "n", 2, {"tremorsense": 6}, 0, (14, 12, 12), ("3d8+9", 22), (6, 3, 1),
        {"land": 1}, [atk("tendril", "melee", 5, "1d4+4", reach=2)], abilities(17, 15, 16, None, 11, 8), 2, 5, 17, [], {},
        "mindless", cannotBeTripped=True, immunities=["plant-traits"],
        specialAttacks=["pollen spray: +4 ranged touch within 6 hexes, Will DC 14 or entranced for 1d6 rounds",
                        "create yellow musk zombie: full-round action on a helpless creature in reach, 1d4 Int damage per round; "
                        "at 0 Int it dies and rises as a yellow musk zombie 1 hour later"])

if __name__ == "__main__":
    save()
