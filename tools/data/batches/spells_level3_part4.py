"""Block I-C, part 4: the three 3rd-level spells that waited for other data, verified 19-12-2026 on
legacy.aonprd.com/corerulebook/spells/<name>.html, plus Summon Nature's Ally I and II, whose lists Summon Nature's
Ally III uses. Same conventions as spells_level3_part1.py, whose helpers it uses.
- Animate Dead makes skeletons or zombies with the acquired templates of templates.json
  (templates_skeleton_zombie.py).
- Beast Shape I uses the polymorph rules of rules.json (rules_polymorph.py); its forms are the Small and Medium
  animals of monsters.json.
- Summon Nature's Ally: the creatures are neutral and get no template; "mite (gremlin)" is mite, "pony (horse)" pony,
  "viper (snake)" venomous-snake, "poisonous frog" poison-frog, "giant ant (worker)" giant-ant-worker,
  "giant ant (soldier)" giant-ant, "ape" gorilla, "aurochs (herd animal)" aurochs, "leopard (cat)" leopard."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spells_level3_part1 import CLOSE, INSTANT, PATH, TOUCH, minutes, mod, record, rounds, rule  # noqa: E402

SELF = {"type": "self"}
PERSONAL = {"type": "personal"}
SNA_1 = ["dire-rat", "dog", "dolphin", "eagle", "giant-centipede", "fire-beetle", "mite", "poison-frog", "pony", "stirge",
         "venomous-snake"]
SNA_2 = ["giant-ant-worker", "small-air-elemental", "small-earth-elemental", "small-fire-elemental",
         "small-water-elemental", "giant-frog", "giant-spider", "goblin-dog", "horse", "hyena", "octopus", "squid", "wolf"]
SNA_3 = ["giant-ant", "gorilla", "aurochs", "boar", "cheetah", "constrictor-snake", "crocodile", "dire-bat",
         "electric-eel", "giant-crab", "leopard", "monitor-lizard", "shark", "wolverine"]
SNA_RULES = [
    rule("summoned-creature", "Appears where you choose and acts at once on your turn, attacking your foes; if it "
                              "understands you, you can tell it not to attack or to attack chosen foes; it cannot "
                              "summon, teleport or travel between planes"),
    rule("summon-environment", "It cannot appear where its environment cannot hold it (a shark needs water)"),
    rule("summon-alignment", "A creature with no alignment subtype takes your alignment; summoning an elemental makes "
                             "the spell one of that element")]


def creatures(ids):
    return [{"id": i} for i in ids]


def sna(options, text):
    return record(["V", "S", "DF"], CLOSE, {"type": "effect", "name": "one or more summoned creatures"},
                  rounds(dismissible=True), None, False,
                  [{"type": "summon", "options": [{"count": c, "creatures": creatures(ids)} for c, ids in options]}]
                  + SNA_RULES, text, casting="1-round", subschool="summoning")


RECORDS = {
    "animate-dead": record(
        "VSM", TOUCH, {"type": "object", "count": "all", "filter": "corpse", "note": "one or more corpses touched"},
        INSTANT, None, False,
        [rule("animates-undead", "Turns corpses into skeletons or zombies that obey your spoken commands: follow you, "
                                 "or guard a place and attack who enters", templates=["skeleton", "zombie"],
              hitDicePerCasting="2 * level"),
         rule("control-limit", "You control up to 4 HD of undead per caster level; above it, you free the older ones "
                               "you choose", maxHitDice="4 * level"),
         rule("remains", "A skeleton needs a mostly intact skeleton, a zombie a mostly intact corpse; a destroyed one "
                         "cannot be animated again"),
         rule("desecrate", "Inside a desecrate area you can animate twice as many HD in one casting")],
        "Turns corpses into skeletons or zombies (2 HD per caster level each casting) that obey you.",
        ["evil"], materialComponentCpPerHitDie=2500),
    "beast-shape-i": record(
        "VSM", PERSONAL, SELF, minutes(dismissible=True), None, False,
        [rule("polymorph", "You take the form of a Small or Medium animal; the polymorph rules (rules.json) apply",
              forms={"types": ["animal"], "sizes": ["small", "medium"]}),
         mod("dex", 2, "size", when="small-form"), mod("ac", 1, "natural-armor", when="small-form"),
         mod("str", 2, "size", when="medium-form"), mod("ac", 2, "natural-armor", when="medium-form"),
         rule("form-abilities", "If the form has them: climb, fly (average) and swim 6 hexes, darkvision 12 hexes, "
                                "low-light vision, scent", speeds={"climb": 6, "fly": 6, "swim": 6},
              flyManeuverability="average", senses={"darkvision": 12, "lowLightVision": True, "scent": True}),
         rule("natural-attacks", "You fight with the form's natural attacks: its damage dice, your bonuses")],
        "You turn into a Small (+2 Dex, +1 natural armor) or Medium animal (+2 Str, +2 natural armor) and use its "
        "attacks.", subschool="polymorph"),
    "summon-natures-ally-i": sna([(1, SNA_1)], "Summons one creature from the 1st-level list for 1 round per level."),
    "summon-natures-ally-ii": sna([(1, SNA_2), ("1d3", SNA_1)],
                                  "Summons one 2nd-level creature, or 1d3 of one kind from the 1st-level list, for 1 "
                                  "round per level."),
    "summon-natures-ally-iii": sna([(1, SNA_3), ("1d3", SNA_2), ("1d4+1", SNA_1)],
                                   "Summons one 3rd-level creature, 1d3 of one kind from the 2nd-level list, or 1d4+1 "
                                   "from the 1st-level list."),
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
    print(f"spells: {sum(s.get('detail') == 'full' for s in data['spells'])} full records (+{len(RECORDS)} in this batch)")
