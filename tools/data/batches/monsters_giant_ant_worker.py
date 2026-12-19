"""The worker giant ant, the creature of the Summon Monster II list (verified on legacy.aonprd.com/bestiary/ant.html,
19-12-2026). The Bestiary block is the soldier (the giant-ant record); the worker is CR 1 and has neither the poison
sting nor grab. Everything else is the soldier's block; with the bite as its only natural attack it adds 1.5 times its
Strength bonus on damage (universal monster rules): 1d6+3. spells_summon_monster.py uses it in the 2nd-level list."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from monster_kit import abilities, atk, monster, new_entry, save  # noqa: E402

new_entry("giant-ant-worker", "Giant Ant (Worker)")
monster("giant-ant-worker", "1", "medium", "vermin", "n", 0, {"darkvision": 12, "scent": True}, 5, (15, 10, 15),
        ("2d8+9", 18), (6, 0, 1), {"land": 10, "climb": 4}, [atk("bite", "melee", 3, "1d6+3")],
        abilities(14, 10, 17, None, 13, 11), 1, 3, 13, ["toughness"], {"climb": 10, "perception": 5, "survival": 5},
        "pack", cmdVs={"trip": 21}, immunities=["mind-affecting"])

if __name__ == "__main__":
    save()
