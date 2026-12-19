"""Effects of the feats the engine plays (December 2026): the rules that until now lived only in code, and the
combat options of the combat screen. Idempotent: run it again and data/feats.json does not change.

Rule ids used here:
- combat-option: a free choice at the start of a turn, until the next turn: attack (penalty), damage,
  twoHandedDamage, ac (dodge); modes lists the attacks it applies to (melee, ranged, thrown).
- cleave: after a hit, one more attack on another adjacent foe; ac is the penalty until the next turn; chain keeps
  going while the attacks hit (Great Cleave).
- extra-attack: a full-round action with one more attack of the listed modes, all at attack.
- extra-attacks-of-opportunity: value more attacks of opportunity per round.
- weapon-finesse, no-shooting-into-melee-penalty: rules of Weapon Finesse and Precise Shot.
"""
import json
import os
import sys

D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "..", "..", "data")
PATH = os.path.join(D, "feats.json")
LEVEL = "floor(bab / 4)"

EFFECTS = {
    "weapon-finesse": [{"type": "rule", "id": "weapon-finesse"}],
    "precise-shot": [{"type": "rule", "id": "no-shooting-into-melee-penalty"}],
    "power-attack": [{"type": "rule", "id": "combat-option", "modes": ["melee"], "attack": f"-1 - {LEVEL}",
                      "damage": f"2 + 2 * {LEVEL}", "twoHandedDamage": f"3 + 3 * {LEVEL}"}],
    "combat-expertise": [{"type": "rule", "id": "combat-option", "modes": ["melee"], "attack": f"-1 - {LEVEL}",
                          "ac": f"1 + {LEVEL}"}],
    "deadly-aim": [{"type": "rule", "id": "combat-option", "modes": ["ranged", "thrown"], "attack": f"-1 - {LEVEL}",
                    "damage": f"2 + 2 * {LEVEL}"}],
    "arcane-strike": [{"type": "rule", "id": "combat-option", "modes": ["melee", "ranged", "thrown"],
                       "damage": "1 + floor(casterLevel / 5)"}],
    "cleave": [{"type": "rule", "id": "cleave", "ac": -2}],
    "great-cleave": [{"type": "rule", "id": "cleave", "ac": -2, "chain": True}],
    "rapid-shot": [{"type": "rule", "id": "extra-attack", "modes": ["ranged", "thrown"], "attacks": 1, "attack": -2}],
    "mobility": [{"type": "modifier", "stat": "ac", "value": 4, "bonusType": "dodge", "when": "provoked-by-moving"}],
    "combat-reflexes": [{"type": "rule", "id": "extra-attacks-of-opportunity", "value": "dexMod"}],
}

with open(PATH, encoding="utf-8") as f:
    feats = json.load(f)
by_id = {x["id"]: x for x in feats}
for fid, effects in EFFECTS.items():
    by_id[fid]["effects"] = effects
with open(PATH, "w", encoding="utf-8") as f:
    f.write(json.dumps(feats, indent=2, ensure_ascii=False) + "\n")
print(f"{len(EFFECTS)} feats with engine effects")
