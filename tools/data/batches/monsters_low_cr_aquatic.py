"""The last index entries up to CR 1 that had no full record (familiars aside): dolphin, eagle, merfolk, octopus, squid.
Verified on their PRD pages (legacy.aonprd.com/bestiary, 18-12-2026). The merfolk page corrects the index:
CR 1/3 humanoid (aquatic), not CR 1/2 monstrous humanoid. Dolphin, eagle, octopus and squid are also Summon Monster
I and II creatures."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from monster_kit import abilities, atk, monster, save  # noqa: E402

LOW_LIGHT = {"lowLightVision": True}

monster("dolphin", "1/2", "medium", "animal", "n", 2, {"blindsight": 24, "lowLightVision": True}, 9, (13, 12, 11),
        ("2d8+2", 11), (4, 5, 1), {"swim": 16}, [atk("slam", "melee", 3, "1d4+1")], abilities(12, 15, 13, 2, 13, 6), 1, 2, 14,
        ["weapon-finesse"], {"perception": 9, "swim": 13}, "aggressive",
        specialAbilities=["hold breath: 6 x Con minutes"])
monster("eagle", "1/2", "small", "animal", "n", 2, LOW_LIGHT, 10, (14, 13, 12), ("1d8+1", 5), (3, 4, 2),
        {"land": 2, "fly": 16}, [atk("talon", "melee", 3, "1d4", count=2), atk("bite", "melee", 3, "1d4")],
        abilities(10, 15, 12, 2, 15, 7), 0, -1, 11, ["weapon-finesse"], {"fly": 8, "perception": 10}, "predator",
        flyManeuverability="average")
monster("merfolk", "1/3", "medium", "humanoid", "n", 1, LOW_LIGHT, 3, (13, 11, 12), ("1d10+2", 7), (4, 1, -1),
        {"land": 1, "swim": 10},
        [atk("trident", "melee", 2, "1d8+1"), atk("heavy crossbow", "ranged", 2, "1d10", (19, 2), 24)],
        abilities(13, 13, 14, 10, 9, 10), 1, 2, 13, ["skill-focus:perception"], {"perception": 3, "swim": 13}, "archer",
        ["aquatic"], index_cr="1/2", index_type="monstrous-humanoid", cannotBeTripped=True,
        specialAbilities=["amphibious"])
monster("octopus", "1", "small", "animal", "n", 3, LOW_LIGHT, 1, (15, 14, 12), ("2d8+4", 13), (5, 6, 1),
        {"land": 4, "swim": 6},
        [atk("bite", "melee", 5, "1d3+1", special="poison"),
         atk("tentacles", "melee", 3, None, special="grab", secondary=True)],
        abilities(12, 17, 14, 2, 13, 3), 1, 1, 14, ["multiattack", "weapon-finesse"],
        {"escape-artist": 13, "stealth": 20, "swim": 9}, "coward", ["aquatic"], cmbGrapple=5, cannotBeTripped=True,
        defenses=["ink-cloud"],
        specialAbilities=["ink cloud: once per minute, free action, a 2-hex-radius sphere of ink",
                          "jet: full-round action, moves 40 hexes backward in a straight line without provoking"],
        poisons=[{"save": {"type": "fortitude", "dc": 13}, "frequency": "1/round for 6 rounds", "effect": "1 Str damage",
                  "cure": "1 save"}])
monster("squid", "1", "medium", "animal", "n", 6, LOW_LIGHT, 7, (13, 12, 11), ("3d8", 13), (3, 7, 2), {"swim": 12},
        [atk("bite", "melee", 4, "1d3+2"), atk("tentacles", "melee", 2, "1d4+1", special="grab", secondary=True)],
        abilities(15, 15, 11, 2, 12, 2), 2, 4, 16, ["improved-initiative", "lightning-reflexes", "multiattack"],
        {"perception": 7, "swim": 10}, "coward", ["aquatic"], cmbGrapple=8, defenses=["ink-cloud"],
        specialAbilities=["ink cloud: once per minute underwater, free action, a 1-hex-radius cloud of total concealment "
                          "for 1 minute", "jet: full-round action, moves 48 hexes in a straight line without provoking"])

if __name__ == "__main__":
    save()
