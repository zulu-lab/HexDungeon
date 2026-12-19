"""The six feats that add uses or choices to the class features of the new classes, verified 19-12-2026 on
legacy.aonprd.com/advancedPlayersGuide/advancedFeats.html (Extra Bombs, Extra Discovery, Extra Hex, Extra
Revelation) and ultimateMagic/ultimateMagicFeats.html (Extra Arcana, Extra Arcane Pool). All can be taken more than
once; the ones that give a choice require meeting that choice's prerequisites."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from class_kit import upsert  # noqa: E402


def feat(id_, name, source, feature, benefit, effect):
    return {"id": id_, "name": {"en": name, "it": None}, "types": ["general"], "source": source,
            "prerequisites": {"features": [feature]}, "benefit": benefit, "repeatable": True, "effects": [effect]}


def choice(feature):
    return {"type": "rule", "id": "extra-choice", "feature": feature, "value": 1}


FEATS = [
    feat("extra-bombs", "Extra Bombs", "pf1-apg", "bomb", "Two more bombs per day; stacks.",
         {"type": "rule", "id": "bomb-uses", "value": 2}),
    feat("extra-discovery", "Extra Discovery", "pf1-apg", "discovery", "One more discovery whose prerequisites you "
                                                                       "meet.", choice("discovery")),
    feat("extra-hex", "Extra Hex", "pf1-apg", "hex", "One more hex whose prerequisites you meet.", choice("hex")),
    feat("extra-revelation", "Extra Revelation", "pf1-apg", "revelation", "One more revelation whose prerequisites "
                                                                          "you meet.", choice("revelation")),
    feat("extra-arcana", "Extra Arcana", "pf1-um", "magus-arcana", "One more magus arcana whose prerequisites you "
                                                                   "meet.", choice("magus-arcana")),
    feat("extra-arcane-pool", "Extra Arcane Pool", "pf1-um", "arcane-pool", "Arcane pool +2 points; stacks.",
         {"type": "rule", "id": "arcane-pool-points", "value": 2}),
]

if __name__ == "__main__":
    upsert("feats.json", None, FEATS)
    print(f"feats: {len(FEATS)} added (Extra Bombs, Discovery, Hex, Revelation, Arcana, Arcane Pool)")
