"""CR 5 monsters, verified on their PRD pages (legacy.aonprd.com/bestiary, 18-12-2026).
Iterative attacks are not listed: the engine derives them from bab."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from monster_kit import (DARKVISION, LOW_LIGHT_SCENT, UNDEAD, abilities, ability_damage, atk, monster, plus,  # noqa: E402
                         save, sla)

FORT = "fortitude"
ELEMENTAL = ["elemental-traits"]


def poison(dc, effect, frequency=None, cure="1 save", **extra):
    p = {"save": {"type": FORT, "dc": dc}}
    if frequency:
        p["frequency"] = frequency
    p.update({"effect": effect, "cure": cure})
    p.update(extra)
    return p


def disease(id_, dc, effect, cure, onset=None, frequency="1/day"):
    d = {"id": id_, "save": {"type": FORT, "dc": dc}}
    if onset:
        d["onset"] = onset
    d.update({"frequency": frequency, "effect": effect, "cure": cure})
    return d


monster("army-ant-swarm", "5", "fine", "vermin", "n", 2, {"darkvision": 12, "scent": True}, 4, (20, 20, 18), ("11d8", 49),
        (7, 5, 3), {"land": 6, "climb": 6}, [atk("swarm", "swarm", None, "3d6", special="distraction")],
        abilities(1, 15, 10, None, 10, 2), 8, None, None, [], {"climb": 10, "perception": 4}, "mindless", ["swarm"],
        defenses=["swarm-traits"], immunities=["weapon-damage"],
        specialAttacks=["cling: a creature leaving the swarm's hex deals 1d6 damage to the swarm and carries ants away; "
                        "they deal 3d6 at the end of each of its turns until a full-round action and a Reflex DC 17 save "
                        "remove them; high wind or any area damage destroys them",
                        "consume: 6d6 damage against helpless or nauseated creatures",
                        "distraction: Fortitude DC 15 or nauseated for 1 round"])
monster("basidirond", "5", "medium", "plant", "n", 1, {"lowLightVision": True, "tremorsense": True}, 0, (18, 11, 17),
        ("7d8+21", 52), (8, 3, 2), {"land": 4}, [atk("slam", "melee", 10, "1d8+7", special="spores")],
        abilities(20, 13, 16, None, 11, 1), 5, 10, 21, [], {}, "mindless", cmdVs={"trip": 25},
        immunities=["cold", "plant-traits"],
        weaknesses=["cold-lethargy"],
        specialAttacks=["hallucination cloud: once per minute, 4-hex radius for 5 rounds, Fortitude DC 16 or it "
                        "hallucinates while inside and for 1d4 rounds after; each round roll 1d6: falls prone, attacks "
                        "the floor, drops what it holds and flees, holds its breath, or takes no actions (5-6)",
                        "spores: a creature hit makes a Fortitude DC 16 save or is infected"],
        diseases=[disease("basidirond-spores", 16, "1d2 Con damage", "1 save", frequency="1/round for 6 rounds")],
        specialAbilities=["cold lethargy: any cold effect slows it for 1d4 rounds, and meanwhile it cannot use "
                          "hallucination cloud or spores"])
monster("basilisk", "5", "medium", "magical-beast", "n", -1, {"darkvision": 12, "lowLightVision": True}, 10, (17, 9, 17),
        ("7d10+14", 52), (9, 4, 5), {"land": 4}, [atk("bite", "melee", 10, "1d8+4")], abilities(16, 8, 15, 2, 13, 11),
        7, 10, 19, ["blind-fight", "great-fortitude", "iron-will", "skill-focus:perception"], {"perception": 10, "stealth": 10},
        "predator", cmdVs={"trip": 31},
        specialAttacks=["petrifying gaze: 6 hexes, Fortitude DC 15 or turned to stone permanently; fresh basilisk blood "
                        "restores the victim"])
monster("bearded-devil", "5", "medium", "outsider", "le", 6, {"darkvision": 12, "seeInDarkness": True}, 10, (19, 12, 17),
        ("6d10+24", 57), (9, 7, 3), {"land": 8}, [atk("glaive", "melee", 11, "1d10+6", (20, 3), special="infernal wound",
                                                       reach=2)],
        abilities(19, 15, 19, 6, 12, 10), 6, 10, 22, ["improved-initiative", "power-attack", "weapon-focus:glaive"],
        {"climb": 13, "intimidate": 7, "perception": 10, "sense-motive": 6, "stealth": 11}, "aggressive",
        ["devil", "evil", "extraplanar", "lawful"], alternateAttacks=[[atk("claw", "melee", 10, "1d6+4", count=2)]],
        damageReduction="5/good or silver", immunities=["fire", "poison"], resistances={"acid": 10, "cold": 10},
        spellResistance=16,
        specialAttacks=["beard: when both claws hit one foe, the beard deals 1d8+2 and the foe makes a Fortitude DC 17 save "
                        "or contracts devil chills",
                        "infernal wound: glaive damage causes 2 bleed; a DC 17 Heal check stops it; healing the creature "
                        "needs a DC 16 caster level check"],
        diseases=[disease("devil-chills", 17, "1d4 Str damage", "3 consecutive saves", onset="1d4 days")],
        spellLikeAbilities=[sla("teleport-greater", "at will", 12, limit="self plus 50 lb of objects")],
        specialAbilities=["summon (level 3): 1 bearded devil or 6 lemures, 50%, once per day", "telepathy 20 hexes"],
        equipment=[])
monster("cloaker", "5", "large", "aberration", "cn", 7, DARKVISION, 14, (19, 12, 16), ("6d8+24", 51), (6, 5, 7),
        {"land": 2, "fly": 8},
        [atk("bite", "melee", 8, "1d6+5"), atk("tail slap", "melee", 3, "1d8+2", secondary=True, reach=2)],
        abilities(21, 16, 19, 14, 15, 14), 4, 10, 23, ["combat-reflexes", "improved-initiative", "skill-focus:perception"],
        {"disguise": 8, "fly": 10, "knowledge-religion": 11, "perception": 14, "sense-motive": 8, "stealth": 8}, "predator",
        cannotBeTripped=True,
        defenses=["shadow-shift"],
        specialAbilities=["shadow shift: in dim light, free action: blur on itself for 1d4 rounds, mirror image or "
                          "silent image (DC 15), caster level 6"],
        specialAttacks=["engulf: standard action against a Medium or smaller creature, without provoking; it bites the "
                        "engulfed creature at +4 and can still use its tail; attacks that hit it deal half damage to the victim",
                        "moan: standard action, DC 15, one effect: fear (6-hex spread, Will negates, panicked for 2 rounds), "
                        "nausea (6-hex cone, Fortitude negates, prone and nauseated for 1d4+1 rounds), stupor (one creature "
                        "within 6 hexes, Will negates, as hold monster for 5 rounds) or unnerve (12-hex spread, -2 on attack "
                        "and damage rolls; after 6 rounds Will negates or helpless trance); a success grants immunity for 24 hours"],
        flyManeuverability="average")
monster("cyclops", "5", "large", "humanoid", "ne", -1, {"lowLightVision": True}, 11, (19, 8, 19), ("10d8+20", 65), (9, 2, 4),
        {"land": 6}, [atk("greataxe", "melee", 11, "3d6+7", (20, 3), reach=2),
                      atk("heavy crossbow", "ranged", 5, "2d8", (19, 2), 24)],
        abilities(21, 8, 15, 10, 13, 8), 7, 13, 22, ["alertness", "cleave", "great-cleave", "improved-bull-rush", "power-attack"],
        {"intimidate": 9, "perception": 11, "profession": 10, "sense-motive": 5, "survival": 6}, "aggressive", ["giant"],
        defenses=["ferocity"],
        specialAbilities=["flash of insight: once per day, immediate action, it chooses the result of one of its own die "
                          "rolls before rolling"],
        equipment=["hide-armor", "greataxe"])
monster("dire-lion", "5", "large", "animal", "n", 6, LOW_LIGHT_SCENT, 11, (15, 11, 13), ("8d8+24", 60), (9, 8, 3), {"land": 8},
        [atk("bite", "melee", 12, "1d8+7", special="grab"), atk("claw", "melee", 13, "1d6+7", count=2)],
        abilities(25, 15, 17, 2, 12, 10), 6, 14, 26, ["improved-initiative", "run", "skill-focus:perception", "weapon-focus:claw"],
        {"acrobatics": 11, "perception": 11, "stealth": 7}, "predator", cmbGrapple=18, cmdVs={"trip": 30},
        specialAttacks=["pounce", "rake: 2 claws +13, 1d6+7"])
monster("giant-frilled-lizard", "5", "large", "animal", "n", 5, LOW_LIGHT_SCENT, 11, (18, 10, 17), ("7d8+28", 59), (11, 8, 4),
        {"land": 6, "climb": 6}, [atk("bite", "melee", 9, "2d6+5"), atk("tail", "melee", 4, "1d8+2", secondary=True)],
        abilities(21, 13, 19, 2, 14, 10), 5, 11, 22,
        ["great-fortitude", "improved-initiative", "lightning-reflexes", "skill-focus:perception"],
        {"climb": 13, "perception": 11, "stealth": 8}, "aggressive", cmdVs={"trip": 26},
        specialAttacks=["intimidating charge: when it charges its speed is 10 hexes for that round and the target makes "
                        "a Will DC 13 save or is shaken for 1d6 rounds"])
monster("giant-moray-eel", "5", "large", "animal", "n", 6, LOW_LIGHT_SCENT, 7, (19, 11, 17), ("7d8+21", 52), (8, 9, 3),
        {"swim": 6}, [atk("bite", "melee", 11, "2d6+9", special="grab", reach=2)], abilities(22, 14, 16, 1, 12, 8), 5, 12, 24,
        ["improved-initiative", "lightning-reflexes", "skill-focus:stealth", "weapon-focus:bite"],
        {"escape-artist": 10, "perception": 7, "stealth": 8, "swim": 14}, "predator", ["aquatic"], cmbGrapple=16,
        cannotBeTripped=True,
        specialAttacks=["gnaw: if it starts its turn grappling a foe, it deals bite damage automatically and can bite it "
                        "a second time (+11, 1d6+3)"])
monster("gibbering-mouther", "5", "medium", "aberration", "n", 3, {"allAroundVision": True, "darkvision": 12}, 12,
        (19, 13, 16), ("4d8+28", 46), (8, 4, 5), {"land": 2, "swim": 4},
        [atk("bite", "melee", 7, "1d4", count=6, special="grab"),
         atk("spittle", "ranged-touch", 6, None, special="spittle", maxRange=6)],
        abilities(10, 17, 24, 4, 13, 12), 3, 3, 16, ["weapon-finesse", "weapon-focus:bite"], {"perception": 12, "swim": 8},
        "aggressive", cmbGrapple=7, cannotBeTripped=True, defenses=["amorphous"], damageReduction="5/bludgeoning",
        immunities=["critical-hits", "precision"],
        specialAttacks=["blood drain: each round it keeps a grapple, 1d4 bite damage and 1 Con damage",
                        "engulf: one foe of its size or smaller, 6d4 damage plus 2 Con damage, AC 13, 4 hp to cut free",
                        "gibbering: free action, 12-hex radius, Will DC 13 or confused for 1 round; a success grants "
                        "immunity for 24 hours",
                        "ground manipulation: at will, the ground under it turns to mud (difficult terrain) for 1 minute",
                        "spittle: free action, ranged touch within 6 hexes, Fortitude DC 18 or blinded for 1d4 rounds"])
monster("green-hag", "5", "medium", "monstrous-humanoid", "ce", 1, {"darkvision": 18}, 15, (19, 11, 18), ("9d10+9", 58),
        (6, 7, 7), {"land": 6, "swim": 6}, [atk("claw", "melee", 13, "1d4+4", count=2, special="weakness")],
        abilities(19, 12, 12, 15, 13, 14), 9, 13, 24,
        ["alertness", "blind-fight", "combat-casting", "deceitful", "great-fortitude"],
        {"bluff": 13, "disguise": 13, "knowledge-arcana": 11, "perception": 15, "sense-motive": 9, "stealth": 13, "swim": 18},
        "caster", spellResistance=16,
        specialAttacks=["weakness: each claw hit deals 2 Str damage unless Fortitude DC 16; as a standard action instead "
                        "of claws, a touch deals 2d4 Str damage unless Fortitude DC 16"],
        spellLikeAbilities=[sla("pass-without-trace", "constant", 9), sla("tongues", "constant", 9),
                            sla("water-breathing", "constant", 9), sla("alter-self", "at will", 9),
                            sla("dancing-lights", "at will", 9), sla("ghost-sound", "at will", 9, 12),
                            sla("invisibility", "at will", 9), sla("pyrotechnics", "at will", 9, 14),
                            sla("tree-shape", "at will", 9), sla("whispering-wind", "at will", 9)],
        specialAbilities=["mimicry: imitates the sounds of animals near its lair",
                          "coven spell-like abilities (three hags within 2 hexes, full-round action): animate dead, "
                          "baleful polymorph (DC 18), blight (DC 17), bestow curse (DC 17), clairaudience/clairvoyance, "
                          "charm monster (DC 17), commune, control weather, dream, forcecage, mind blank, mirage arcana "
                          "(DC 18), reincarnate, speak with dead, veil (DC 19), vision"])
monster("large-air-elemental", "5", "large", "outsider", "n", 11, DARKVISION, 11, (21, 17, 13), ("8d10+24", 68), (9, 13, 2),
        {"fly": 20}, [atk("slam", "melee", 14, "1d8+4", count=2, reach=2)],
        abilities(18, 25, 16, 6, 11, 11), 8, 13, 31,
        ["combat-reflexes", "dodge", "flyby-attack", "improved-initiative", "mobility", "weapon-finesse"],
        {"acrobatics": 15, "escape-artist": 15, "fly": 21, "knowledge-planes": 5, "perception": 11, "stealth": 11},
        "aggressive", ["air", "elemental", "extraplanar"], damageReduction="5/-", immunities=ELEMENTAL,
        specialAttacks=["air mastery", "whirlwind: Reflex DC 18, 2-8 hexes high"], flyManeuverability="perfect")
monster("large-earth-elemental", "5", "large", "outsider", "n", -1, {"darkvision": 12, "tremorsense": 12}, 11, (18, 8, 18),
        ("8d10+24", 68), (9, 1, 6), {"land": 4, "burrow": 4}, [atk("slam", "melee", 14, "2d6+7", count=2, reach=2)],
        abilities(24, 8, 17, 6, 11, 11), 8, 16, 25,
        ["cleave", "greater-bull-rush", "improved-bull-rush", "improved-overrun", "power-attack"],
        {"appraise": 6, "climb": 15, "knowledge-dungeoneering": 3, "knowledge-planes": 6, "perception": 11, "stealth": 5},
        "aggressive", ["earth", "elemental", "extraplanar"], damageReduction="5/-", immunities=ELEMENTAL,
        specialAttacks=["earth mastery", "earth glide"])
monster("large-fire-elemental", "5", "large", "outsider", "n", 9, DARKVISION, 11, (19, 15, 13), ("8d10+16", 60), (8, 11, 4),
        {"land": 10}, [atk("slam", "melee", 12, "1d8+2", count=2, special="burn", reach=2)], abilities(14, 21, 14, 6, 11, 11),
        8, 11, 27, ["dodge", "improved-initiative", "iron-will", "mobility", "spring-attack", "weapon-finesse"],
        {"acrobatics": 14, "climb": 9, "escape-artist": 12, "intimidate": 9, "knowledge-planes": 5, "perception": 11},
        "aggressive", ["elemental", "extraplanar", "fire"], damageReduction="5/-", immunities=ELEMENTAL + ["fire"],
        weaknesses=["vulnerability-to-cold"], specialAttacks=["burn: 1d8 fire, Reflex DC 16 or catch fire"])
monster("large-water-elemental", "5", "large", "outsider", "n", 2, DARKVISION, 9, (18, 12, 15), ("8d10+24", 68), (9, 8, 2),
        {"land": 4, "swim": 18}, [atk("slam", "melee", 12, "1d8+5", count=2, reach=2)], abilities(20, 14, 17, 6, 11, 11),
        8, 14, 27, ["cleave", "dodge", "great-cleave", "power-attack"],
        {"acrobatics": 9, "escape-artist": 11, "knowledge-planes": 5, "perception": 9, "stealth": 5, "swim": 24},
        "aggressive", ["elemental", "extraplanar", "water"], damageReduction="5/-", immunities=ELEMENTAL,
        specialAttacks=["drench", "vortex: Reflex DC 19, 2-8 hexes high", "water mastery"])
monster("manticore", "5", "large", "magical-beast", "le", 2, {"darkvision": 12, "lowLightVision": True, "scent": True}, 9,
        (17, 11, 15), ("6d10+24", 57), (9, 7, 3), {"land": 6, "fly": 10},
        [atk("bite", "melee", 10, "1d8+5"), atk("claw", "melee", 10, "2d4+5", count=2),
         atk("spikes", "ranged", 8, "1d6+5", count=4, maxRange=36)],
        abilities(20, 15, 18, 7, 12, 9), 6, 12, 24, ["flyby-attack", "hover", "weapon-focus:spikes"],
        {"fly": -3, "perception": 9, "survival": 4}, "archer", cmdVs={"trip": 28},
        specialAttacks=["spikes: standard action, a volley of 4 spikes up to 36 hexes with no range increment, all targets "
                        "within 6 hexes of each other; 24 spikes per day"], flyManeuverability="clumsy")
monster("mummy", "5", "medium", "undead", "le", 0, DARKVISION, 16, (20, 10, 20), ("8d8+24", 60), (4, 2, 8), {"land": 4},
        [atk("slam", "melee", 14, "1d8+10", special="mummy rot")], abilities(24, 10, None, 6, 15, 15), 6, 13, 23,
        ["power-attack", "toughness", "skill-focus:perception", "weapon-focus:slam"], {"perception": 16, "stealth": 11},
        "aggressive", damageReduction="5/-", **UNDEAD, weaknesses=["vulnerability-to-fire"],
        auras=[{"id": "despair", "radius": 6, "save": {"type": "will", "dc": 16},
                "effect": "paralyzed by fear for 1d4 rounds; immune to that mummy's despair for 24 hours afterwards"}],
        diseases=[disease("mummy-rot", 16, "1d6 Con and 1d6 Cha damage", "cannot be cured until the curse is removed",
                          onset="1 minute")])
monster("nightmare", "5", "large", "outsider", "ne", 6, DARKVISION, 12, (19, 11, 17), ("6d10+18", 51), (8, 7, 3),
        {"land": 8, "fly": 18},
        [atk("bite", "melee", 9, "1d4+4"), atk("hoof", "melee", 4, "1d6+2", count=2, secondary=True, extraDamage=[plus("1d4", "fire")])],
        abilities(18, 15, 16, 13, 13, 12), 6, 11, 23, ["alertness", "improved-initiative", "run"],
        {"fly": 13, "intimidate": 10, "knowledge-planes": 10, "perception": 12, "sense-motive": 12, "stealth": 7,
         "survival": 10}, "aggressive", ["evil", "extraplanar"], cmdVs={"trip": 27},
        specialAttacks=["smoke: free action each round, 3-hex cone, Fortitude DC 16 or sickened until 1d6 minutes after "
                        "leaving it; the smoke grants concealment like obscuring mist for 1 round"],
        spellLikeAbilities=[sla("plane-shift", "1/day", 6, limit="self and 1 rider")], flyManeuverability="good")
monster("ochre-jelly", "5", "large", "ooze", "n", -5, {"blindsight": 12}, -5, (4, 4, 4), ("6d8+36", 63), (8, -3, -3),
        {"land": 2, "climb": 2}, [atk("slam", "melee", 5, "2d4+3", special="grab", extraDamage=[plus("1d4", "acid")])],
        abilities(14, 1, 22, None, 1, 1), 4, 7, 12, [], {}, "mindless", cmbGrapple=11, cannotBeTripped=True,
        immunities=["electricity", "mind-affecting", "ooze-traits", "piercing", "slashing"], defenses=["split"],
        specialAbilities=["split: slashing or piercing weapons and electricity deal no damage and split it into two "
                          "jellies with half its hp each; a jelly with 10 hp or less cannot split"],
        specialAttacks=["constrict 2d4+3 plus 1d4 acid", "acid: dissolves flesh only; creatures not made of flesh are immune"])
monster("orca", "5", "huge", "animal", "n", 6, {"blindsight": 24, "lowLightVision": True}, 19, (16, 10, 14), ("9d8+27", 67),
        (9, 8, 5), {"swim": 16}, [atk("bite", "melee", 13, "2d6+12", reach=2)], abilities(27, 15, 16, 2, 15, 6), 6, 16, 28,
        ["endurance", "improved-initiative", "skill-focus:perception", "skill-focus:swim", "weapon-focus:bite"],
        {"perception": 19, "swim": 28}, "predator", specialAbilities=["hold breath"])
monster("phase-spider", "5", "large", "magical-beast", "n", 7, {"darkvision": 12, "lowLightVision": True}, 6, (17, 12, 14),
        ("6d10+18", 51), (8, 8, 3), {"land": 8, "climb": 4}, [atk("bite", "melee", 10, "2d6+7", special="poison and grab")],
        abilities(20, 17, 16, 7, 13, 10), 6, 12, 25, ["ability-focus:poison", "improved-initiative", "skill-focus:stealth"],
        {"climb": 18, "perception": 6, "stealth": 7}, "predator", cmbGrapple=16, cmdVs={"trip": 37},
        defenses=["ethereal-jaunt"],
        specialAbilities=["ethereal jaunt: shifts to the Material Plane as a free action and back as a move action "
                          "(ethereal jaunt, caster level 15)"],
        specialAttacks=["ethereal ambush: if it starts combat by phasing in, it acts with a full round in the surprise round"],
        poisons=[poison(18, "1d2 Con damage", "1/round for 8 rounds", cure="2 consecutive saves")])
monster("troll", "5", "large", "humanoid", "ce", 2, {"darkvision": 12, "lowLightVision": True, "scent": True}, 8, (16, 11, 14),
        ("6d8+36", 63), (11, 4, 3), {"land": 6},
        [atk("bite", "melee", 8, "1d8+5", reach=2), atk("claw", "melee", 8, "1d6+5", count=2, reach=2)],
        abilities(21, 14, 23, 6, 9, 6), 4, 10, 22, ["intimidating-prowess", "iron-will", "skill-focus:perception"],
        {"intimidate": 9, "perception": 8}, "aggressive", ["giant"], defenses=["regeneration:5"],
        specialAbilities=["regeneration: acid or fire damage stops it for 1 round"],
        specialAttacks=["rend: 2 claws, 1d6+7"])
monster("winter-wolf", "5", "large", "magical-beast", "ne", 5, {"darkvision": 12, "lowLightVision": True, "scent": True}, 11,
        (17, 10, 16), ("6d10+24", 57), (9, 6, 3), {"land": 10}, [atk("bite", "melee", 10, "1d8+7", special="trip", extraDamage=[plus("1d6", "cold")])],
        abilities(20, 13, 18, 9, 13, 10), 6, 12, 23, ["improved-initiative", "run", "skill-focus:perception"],
        {"perception": 11, "stealth": 4, "survival": 5}, "pack", ["cold"], cmdVs={"trip": 27}, immunities=["cold"],
        weaknesses=["vulnerability-to-fire"],
        specialAttacks=["breath weapon: every 1d4 rounds, 3-hex cone, 6d6 cold, Reflex DC 17 half"])
monster("wraith", "5", "medium", "undead", "le", 7, {"darkvision": 12, "lifesense": True}, 10, (18, 18, 14), ("5d8+25", 47),
        (6, 4, 6), {"fly": 12},
        [atk("incorporeal touch", "melee-touch", 6, "1d6", damageType="negative-energy",
             abilityDamage=[ability_damage("1d6", "con", drain=True)])],
        abilities(None, 16, None, 14, 14, 21), 3, 6, 21, ["blind-fight", "combat-reflexes", "improved-initiative"],
        {"diplomacy": 10, "fly": 7, "intimidate": 13, "knowledge-planes": 7, "perception": 10, "sense-motive": 10,
         "stealth": 11}, "predator", ["incorporeal"], defenses=["channel-resistance:2", "incorporeal"], **UNDEAD,
        weaknesses=["sunlight-powerlessness"],
        auras=[{"id": "unnatural-aura", "radius": 6, "effect": "animals do not willingly come closer"}],
        specialAttacks=["con drain: Fortitude DC 17 negates", "create spawn"],
        specialAbilities=["sunlight powerlessness: in sunlight it cannot attack and is staggered"],
        flyManeuverability="good")

if __name__ == "__main__":
    save()
