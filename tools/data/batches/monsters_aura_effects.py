"""Effects of the monster auras the engine plays (December 2026). An aura keeps its text in "effect"; "effects" are
the primitives that a hero suffers when it starts its turn within the radius and fails the save, once per monster
and fight (a hero who saves is immune to that monster for the day, as the Bestiary says). "descriptors" names the
kind of effect for the save bonuses that depend on it (fear: a fighter's bravery, a halfling's fearlessness).
Auras that only matter outside the line of the fight (the unicorn's and the archon's magic circle against evil, the
wraith's unnatural aura) keep the text only. Idempotent: run it again and data/monsters.json does not change.
"""
import json
import os
import sys

D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "..", "..", "data")
PATH = os.path.join(D, "monsters.json")

MENACE = [{"type": "modifier", "stat": s, "value": -2, "bonusType": "morale"} for s in ("attack", "ac", "saves")]
EFFECTS = {
    ("troglodyte", "stench"): {"effects": [{"type": "condition", "id": "sickened", "duration": {"unit": "rounds", "value": 10}}]},
    ("ghast", "stench"): {"effects": [{"type": "condition", "id": "sickened", "duration": {"unit": "minutes", "value": "1d6+4"}}]},
    ("lantern-archon", "aura-of-menace"): {"effects": MENACE},
    ("hound-archon", "aura-of-menace"): {"effects": MENACE},
    ("sea-hag", "horrific-appearance"): {"effects": [{"type": "ability-damage", "stat": "str", "value": "1d6"}]},
    ("mummy", "despair"): {"effects": [{"type": "condition", "id": "paralyzed", "duration": {"unit": "rounds", "value": "1d4"}}],
                           "descriptors": ["fear", "mind-affecting"]},
}

with open(PATH, encoding="utf-8") as f:
    data = json.load(f)
seen = set()
for m in data["monsters"]:
    for a in m.get("auras") or []:
        spec = EFFECTS.get((m["id"], a["id"]))
        if spec:
            a.pop("effects", None)
            a.pop("descriptors", None)
            a.update(spec)
            seen.add((m["id"], a["id"]))
missing = set(EFFECTS) - seen
assert not missing, f"unknown auras: {missing}"
with open(PATH, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
    f.write("\n")
print(f"auras with effects: {len(EFFECTS)}")
