"""Fields of classes.json that the engine reads (December 2026), written by the Master. Idempotent.

- cleric spells.spontaneous: the spell of each level a prepared spell can be lost for, by energy.
- channel-energy: uses, saveDc and mvpTargets (the MVP line without a grid).
"""
import json
import os
import sys

D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "..", "..", "data")
PATH = os.path.join(D, "classes.json")

SPONTANEOUS = {
    "note": "Spontaneous casting: a prepared spell (not the domain slot) can be lost to cast the spell of the same level "
            "listed here. Positive energy (cures) for a good cleric, negative (inflict spells) for an evil one; a neutral "
            "cleric chooses once, at creation, and keeps the choice for channel energy too (Core Rulebook)",
    "positive": {"1": "cure-light-wounds", "2": "cure-moderate-wounds", "3": "cure-serious-wounds", "4": "cure-critical-wounds"},
    "negative": {"1": "inflict-light-wounds", "2": "inflict-moderate-wounds", "3": "inflict-serious-wounds",
                 "4": "inflict-critical-wounds"},
}
CHANNEL = {
    "uses": "3 + chaMod",
    "saveDc": "10 + floor(level / 2) + chaMod",
    "mvpTargets": "Single line without a grid: the burst reaches every ally (healing) or every foe it harms",
}

with open(PATH, encoding="utf-8") as f:
    classes = json.load(f)
cleric = next(c for c in classes if c["id"] == "cleric")
cleric["spells"]["spontaneous"] = SPONTANEOUS
for c in classes:
    for feat in c["features"]:
        if feat["id"] == "channel-energy":
            feat.update(CHANNEL)
with open(PATH, "w", encoding="utf-8") as f:
    f.write(json.dumps(classes, indent=2, ensure_ascii=False) + "\n")
print("cleric spontaneous casting and channel energy fields written")
