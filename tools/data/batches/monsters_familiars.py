"""The eleven familiar animals of the Bestiary, verified on legacy.aonprd.com/bestiary/familiar.html and on the PSRD
copy (18-12-2026). These are the plain animals; what a familiar gives its master is in familiars.json.
The page corrects three index CRs: monkey 1/4 (not 1/6), owl 1/3 (not 1/4), toad 1/8 (not 1/4).
The raven's Senses line says Perception +6 and its Skills line +3: +6 is kept (Wis +2, Skill Focus +3, 1 rank)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from monster_kit import abilities, atk, monster, save  # noqa: E402

LOW_LIGHT = {"lowLightVision": True}
LOW_LIGHT_SCENT = {"lowLightVision": True, "scent": True}
FINESSE = ["weapon-finesse"]

monster("bat-familiar", "1/8", "diminutive", "animal", "n", 2, {"blindsense": 4, "lowLightVision": True}, 6, (16, 16, 14),
        ("1d8-2", 2), (0, 4, 2), {"land": 1, "fly": 8}, [atk("bite", "melee", 6, "1d3-5")], abilities(1, 15, 6, 2, 14, 5),
        0, -2, 3, FINESSE, {"fly": 16, "perception": 6}, "coward", flyManeuverability="good")
monster("cat-familiar", "1/4", "tiny", "animal", "n", 2, LOW_LIGHT_SCENT, 5, (14, 14, 12), ("1d8-1", 3), (1, 4, 1),
        {"land": 6}, [atk("claw", "melee", 4, "1d2-4", count=2), atk("bite", "melee", 4, "1d3-4")],
        abilities(3, 15, 8, 2, 12, 7), 0, 0, 6, FINESSE, {"climb": 6, "perception": 5, "stealth": 14}, "coward",
        cmdVs={"trip": 10})
monster("hawk-familiar", "1/3", "tiny", "animal", "n", 3, LOW_LIGHT, 14, (15, 15, 12), ("1d8", 4), (2, 5, 2),
        {"land": 2, "fly": 12}, [atk("talon", "melee", 5, "1d4-2", count=2)], abilities(6, 17, 11, 2, 14, 7), 0, 1, 9,
        FINESSE, {"fly": 7, "perception": 14}, "coward", flyManeuverability="average")
monster("lizard-familiar", "1/6", "tiny", "animal", "n", 2, LOW_LIGHT, 1, (14, 14, 12), ("1d8-1", 3), (1, 4, 1),
        {"land": 4, "climb": 4}, [atk("bite", "melee", 4, "1d4-4")], abilities(3, 15, 8, 1, 12, 2), 0, 0, 6, FINESSE,
        {"acrobatics": 10, "climb": 10, "stealth": 14}, "coward", cmdVs={"trip": 10})
monster("monkey-familiar", "1/4", "tiny", "animal", "n", 2, LOW_LIGHT, 5, (14, 14, 12), ("1d8", 4), (2, 4, 1),
        {"land": 6, "climb": 6}, [atk("bite", "melee", 4, "1d3-4")], abilities(3, 15, 10, 2, 12, 5), 0, 0, 6, FINESSE,
        {"acrobatics": 10, "climb": 10, "perception": 5}, "coward", index_cr="1/6")
monster("owl-familiar", "1/3", "tiny", "animal", "n", 3, LOW_LIGHT, 10, (15, 15, 12), ("1d8", 4), (2, 5, 2),
        {"land": 2, "fly": 12}, [atk("talon", "melee", 5, "1d4-2", count=2)], abilities(6, 17, 11, 2, 15, 6), 0, 1, 9,
        FINESSE, {"fly": 7, "perception": 10, "stealth": 15}, "coward", index_cr="1/4", flyManeuverability="average")
monster("rat-familiar", "1/4", "tiny", "animal", "n", 2, LOW_LIGHT_SCENT, 1, (14, 14, 12), ("1d8", 4), (2, 4, 1),
        {"land": 3, "climb": 3, "swim": 3}, [atk("bite", "melee", 4, "1d3-4")], abilities(2, 15, 11, 2, 13, 2), 0, 0, 6,
        FINESSE, {"climb": 10, "stealth": 18, "swim": 10}, "coward", cmdVs={"trip": 10})
monster("raven-familiar", "1/6", "tiny", "animal", "n", 2, LOW_LIGHT, 6, (14, 14, 12), ("1d8-1", 3), (1, 4, 2),
        {"land": 2, "fly": 8}, [atk("bite", "melee", 4, "1d3-4")], abilities(2, 15, 8, 2, 15, 7), 0, 0, 6,
        ["skill-focus:perception", "weapon-finesse"], {"fly": 6, "perception": 6}, "coward", flyManeuverability="average")
monster("toad-familiar", "1/8", "diminutive", "animal", "n", 1, LOW_LIGHT_SCENT, 5, (15, 15, 14), ("1d8-2", 2), (0, 3, 2),
        {"land": 1}, [], abilities(1, 12, 6, 1, 15, 4), 0, -3, 2, ["skill-focus:perception"],
        {"perception": 5, "stealth": 21}, "coward", index_cr="1/4", cmdVs={"trip": 6})
monster("viper-familiar", "1/2", "tiny", "animal", "n", 3, LOW_LIGHT_SCENT, 9, (16, 15, 13), ("1d8-1", 3), (1, 5, 1),
        {"land": 4, "climb": 4, "swim": 4}, [atk("bite", "melee", 5, "1d2-2", special="poison")],
        abilities(4, 17, 8, 1, 13, 2), 0, 1, 8, FINESSE, {"climb": 11, "perception": 9, "stealth": 15, "swim": 11}, "coward",
        cannotBeTripped=True,
        poisons=[{"save": {"type": "fortitude", "dc": 9}, "frequency": "1/round for 6 rounds", "effect": "1d2 Con damage",
                  "cure": "1 save"}])
monster("weasel-familiar", "1/2", "tiny", "animal", "n", 2, LOW_LIGHT_SCENT, 1, (15, 14, 13), ("1d8", 4), (2, 4, 1),
        {"land": 4, "climb": 4}, [atk("bite", "melee", 4, "1d3-4", special="attach")], abilities(3, 15, 10, 2, 12, 5),
        0, 0, 6, FINESSE, {"acrobatics": 10, "climb": 10, "escape-artist": 3, "stealth": 14}, "predator",
        cmdVs={"trip": 10},
        specialAttacks=["attach: when its bite hits, it grapples the foe automatically and deals bite damage each round"])

if __name__ == "__main__":
    save()
