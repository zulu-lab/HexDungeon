"""Full records for Summon Monster I and II, the two MVP spells that waited for the monster database.
Verified on legacy.aonprd.com/coreRulebook/spells/summonMonster.html (18-12-2026).
New effect primitive "summon": a list of options; each option summons `count` creatures of one kind chosen from
`creatures`. A creature with `templates` gets one of them (templates.json): celestial if the caster is good, fiendish
if evil, the caster's choice if neutral (the summon-template rule). The 2nd-level "giant ant" is the worker
(giant-ant-worker, added by monsters_giant_ant_worker.py); the giant-ant record is the soldier of the 3rd level."""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "data", "spells.json")
TEMPLATE = ["celestial", "fiendish"]

LEVEL_1 = ["dire-rat", "dog", "dolphin", "eagle", "fire-beetle", "poison-frog", "pony", "venomous-snake"]
LEVEL_2 = [("giant-ant-worker", TEMPLATE), ("small-air-elemental", None), ("small-earth-elemental", None),
           ("small-fire-elemental", None), ("small-water-elemental", None), ("giant-centipede", TEMPLATE),
           ("giant-frog", TEMPLATE), ("giant-spider", TEMPLATE), ("goblin-dog", TEMPLATE), ("horse", TEMPLATE),
           ("hyena", TEMPLATE), ("lemure", None), ("octopus", TEMPLATE), ("squid", TEMPLATE), ("wolf", TEMPLATE)]


def creatures(ids):
    return [{"id": i, "templates": t} if t else {"id": i} for i, t in ids]


FIRST = creatures([(i, TEMPLATE) for i in LEVEL_1])
LIMITS = {"type": "rule", "id": "summoned-creature",
          "text": "Appears where you choose and acts at once on your turn, attacking your foes; it cannot summon, "
                  "teleport or travel between planes"}
TEMPLATES = {"type": "rule", "id": "summon-template",
             "text": "A creature with templates gets celestial if you are good, fiendish if evil, your choice if neutral"}
DESCRIPTOR = {"type": "rule", "id": "summon-descriptor",
              "text": "The spell takes the alignment or elemental subtype of the creature summoned"}
COMMON = {"castingTime": "1-round", "components": ["V", "S", "F/DF"], "range": {"type": "close", "hexes": "5 + floor(level / 2)"},
          "duration": {"unit": "rounds", "value": "level", "dismissible": True}, "savingThrow": None,
          "spellResistance": False, "descriptors": [], "detail": "full"}

RECORDS = {
    "summon-monster-i": dict(COMMON, targets={"type": "effect", "name": "one summoned creature"},
                             effects=[{"type": "summon", "options": [{"count": 1, "creatures": FIRST}]}, TEMPLATES, LIMITS,
                                      DESCRIPTOR],
                             text="Summons one creature from the 1st-level list for 1 round per level; it attacks your foes."),
    "summon-monster-ii": dict(COMMON, targets={"type": "effect", "name": "one or more summoned creatures"},
                              effects=[{"type": "summon", "options": [{"count": 1, "creatures": creatures(LEVEL_2)},
                                                                      {"count": "1d3", "creatures": FIRST}]},
                                       TEMPLATES, LIMITS, DESCRIPTOR],
                              text="Summons one 2nd-level creature, or 1d3 of one kind from the 1st-level list, "
                                   "for 1 round per level."),
}

if __name__ == "__main__":
    with open(PATH, encoding="utf-8") as f:
        data = json.load(f)
    by_id = {s["id"]: s for s in data["spells"]}
    for sid, rec in RECORDS.items():
        by_id[sid].update(rec)
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"spells: {sum(s.get('detail') == 'full' for s in data['spells'])} full records")
