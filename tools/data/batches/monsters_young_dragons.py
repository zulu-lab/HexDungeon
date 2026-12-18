"""True dragons up to CR 5 (Bestiary, legacy.aonprd.com/bestiary/dragon.html, verified 18-12-2026).

The PRD prints full stat blocks only for the young, adult and ancient ages. The wyrmling and very young records are
built here with the Bestiary dragon rules from each variety's base statistics:
- age categories: wyrmling = base; very young = CR +2, size +1, HD +2, natural armor +3, breath dice x2,
  Str +4, Dex -2, Con +2, Int +2, Wis +2, Cha +2 (young = CR +4, size +2, HD +4, natural armor +6, breath x3,
  Str +8, Dex -2, Con +4, Int +2, Wis +2, Cha +2);
- dragon type: d12 HD, BAB = HD, good Fortitude, Reflex and Will, skill ranks 6 + Int modifier per HD;
- attacks by size: Tiny bite 1d4, claws 1d3; Small bite 1d6, claws 1d4; Medium adds wings 1d4; bite 1.5 x Str,
  claws Str, wings secondary with half Str; the bite reaches as a creature one size larger;
- fly speed by size: Tiny 100 ft. (average), Small and Medium 150 ft. (average); breath: line 30/40/60 ft. or cone
  15/20/30 ft. (Tiny/Small/Medium), once every 1d4 rounds, DC 10 + HD / 2 + Con modifier;
- dragon senses: darkvision 120 ft., blindsense 60 ft., low-light vision; immune to sleep and paralysis.
build() reproduces every printed young dragon of these varieties (AC, hp, saves, CMB, CMD, breath DC, bite,
Perception): check_young() stops the script if one differs.
Feats and skills of the built ages are our choice, since the PRD prints none: feats the young dragon has, when the
built dragon qualifies, filled with Improved Initiative, Weapon Focus (bite) or Alertness; skills are the young
dragon's skills, maxed, dropping the last ones when the ranks run out.
Red, gold and silver dragons start above CR 5 (base CR 6, 7 and 6)."""
import json
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from monster_kit import PATH, abilities, atk, breath_form, monster, new_entry, save, sla  # noqa: E402

SIZES = ["tiny", "small", "medium", "large"]
SIZE_AC = {"tiny": 2, "small": 1, "medium": 0, "large": -1}
SIZE_CMB = {"tiny": -2, "small": -1, "medium": 0, "large": 1}
STEALTH = {"tiny": 8, "small": 4, "medium": 0, "large": -4}
FLY_SIZE = {"tiny": 4, "small": 2, "medium": 0, "large": -2}
FLY = {"tiny": (20, "average", 0), "small": (30, "average", 0), "medium": (30, "average", 0), "large": (40, "poor", -4)}
BITE = {"tiny": "1d4", "small": "1d6", "medium": "1d8", "large": "2d6"}
CLAW = {"tiny": "1d3", "small": "1d4", "medium": "1d6", "large": "1d8"}
WING = {"medium": "1d4", "large": "1d6"}
TAIL = {"large": "1d8"}
LINE = {"tiny": 6, "small": 8, "medium": 12, "large": 16}
CONE = {"tiny": 3, "small": 4, "medium": 6, "large": 8}
BITE_REACH = {"tiny": 1, "small": 1, "medium": 2, "large": 2}
AGES = {"wyrmling": (1, 0, 0, 0, 0, 1, (0, 0, 0, 0, 0, 0)),
        "very-young": (2, 2, 1, 2, 3, 2, (4, -2, 2, 2, 2, 2)),
        "young": (3, 4, 2, 4, 6, 3, (8, -2, 4, 2, 2, 2))}
CLASS_SKILLS = {"appraise", "bluff", "climb", "craft", "diplomacy", "fly", "heal", "intimidate", "linguistics",
                "perception", "sense-motive", "spellcraft", "stealth", "survival", "swim", "use-magic-device"}
SKILL_ABILITY = {"appraise": "int", "bluff": "cha", "climb": "str", "craft": "int", "diplomacy": "cha", "fly": "dex",
                 "handle-animal": "cha", "heal": "wis", "intimidate": "cha", "linguistics": "int",
                 "perception": "wis", "perform": "cha", "sense-motive": "wis", "spellcraft": "int", "stealth": "dex",
                 "survival": "wis", "swim": "str", "use-magic-device": "cha"}
CR_TEXT = {2: "2", 3: "3", 4: "4", 5: "5"}


def mod(score):
    return (score - 10) // 2


def is_class(skill):
    return skill in CLASS_SKILLS or skill.startswith("knowledge-")


def build(v, age, feats, skills):
    """A dragon of variety v at an age, with the feats and the skills (in priority order) given."""
    _, cr_up, size_up, hd_up, nat_up, mult, ab_up = AGES[age]
    size = SIZES[SIZES.index(v["size"]) + size_up]
    hd = v["hd"] + hd_up
    sc = dict(zip(["str", "dex", "con", "int", "wis", "cha"], [b + u for b, u in zip(v["abilities"], ab_up)]))
    m = {k: mod(x) for k, x in sc.items()}
    nat = v["natural"] + nat_up
    ac = 10 + m["dex"] + nat + SIZE_AC[size]
    base_save = 2 + hd // 2
    saves = [base_save + m["con"], base_save + m["dex"], base_save + m["wis"] + (2 if "iron-will" in feats else 0)]
    cmb_ability = m["dex"] if size == "tiny" else m["str"]
    cmb = hd + cmb_ability + SIZE_CMB[size]
    cmd = 10 + hd + m["str"] + m["dex"] + SIZE_CMB[size]
    wf = 1 if "weapon-focus:bite" in feats else 0
    to_hit = hd + m["str"] + SIZE_AC[size]
    secondary = 2 if "multiattack" in feats else 5

    def dmg(dice, bonus):
        return dice if bonus == 0 else f"{dice}{bonus:+d}"

    attacks = [atk("bite", "melee", to_hit + wf, dmg(BITE[size], math.floor(1.5 * m["str"])), reach=BITE_REACH[size]),
               atk("claw", "melee", to_hit, dmg(CLAW[size], m["str"]), count=2)]
    if size in WING:
        attacks.append(atk("wing", "melee", to_hit - secondary, dmg(WING[size], m["str"] // 2), count=2, secondary=True))
    if size in TAIL:
        attacks.append(atk("tail slap", "melee", to_hit - secondary, dmg(TAIL[size], math.floor(1.5 * m["str"])),
                           secondary=True))
    ranks_total = (6 + m["int"]) * hd
    sk = {}
    for s in skills:
        if ranks_total < hd:
            break
        bonus = hd + (3 if is_class(s) else 0) + m[SKILL_ABILITY.get(s, "int")]
        if s == "stealth":
            bonus += STEALTH[size]
        if s == "fly":
            bonus += FLY_SIZE[size] + FLY[size][2]
        if s == "swim" and "swim" in v["speed"]:
            bonus += 8
        if s in ("perception", "sense-motive") and "alertness" in feats:
            bonus += 4 if hd >= 10 else 2
        if f"skill-focus:{s}" in feats:
            bonus += 6 if hd >= 10 else 3
        sk[s] = bonus
        ranks_total -= hd
    fly_hexes, maneuver, _ = FLY[size]
    dc = 10 + hd // 2 + m["con"]
    cat = AGES[age][0]
    dice_n, die = map(int, v["breath"][2].split("d"))
    forms = [breath_form(v["breath"][0], (LINE if v["breath"][0] == "line" else CONE)[size], "reflex", dc,
                         f"{dice_n * mult}d{die}", v["breath"][1])]
    if "second_breath" in v:
        save_type, effect = v["second_breath"]
        forms.append(breath_form("cone", CONE[size], save_type, dc, on_save="negates",
                                 on_fail=[dict(effect, duration={"unit": "rounds", "value": f"1d6+{cat}"})]))
    init = m["dex"] + (4 if "improved-initiative" in feats else 0)
    cr = v["cr"] + cr_up
    rec = dict(cr=CR_TEXT.get(cr, str(cr)), size=size, hd=f"{hd}d12{hd * m['con']:+d}" if m["con"] else f"{hd}d12",
               hp=math.floor(hd * 6.5) + hd * m["con"], ac=(ac, 10 + m["dex"] + SIZE_AC[size], ac - m["dex"]),
               saves=tuple(saves), speed=dict(v["speed"], fly=fly_hexes), maneuver=maneuver, attacks=attacks,
               scores=sc, bab=hd, cmb=cmb, cmd=cmd, init=init, skills=sk, dc=dc, forms=forms, category=cat)
    return rec


def check_young(name, v, feats, skills, expect):
    r = build(v, "young", feats, skills)
    got = {"ac": r["ac"], "hp": r["hp"], "saves": r["saves"], "cmb": r["cmb"], "cmd": r["cmd"], "dc": r["dc"],
           "bite": (r["attacks"][0]["bonus"], r["attacks"][0]["damage"]), "perception": r["skills"].get("perception")}
    diff = {k: (got[k], expect[k]) for k in expect if got[k] != expect[k]}
    if diff:
        raise SystemExit(f"young {name}: the rules do not reproduce the page: {diff}")


# base statistics (wyrmling) from the page: size, HD, speed in hexes, natural armor, breath (shape, type, dice),
# ability scores, plus what the variety gains up to very young
VARIETIES = {
    "black": dict(cr=3, size="tiny", hd=4, speed={"land": 12, "swim": 12}, natural=3, breath=("line", "acid", "2d6"),
                  abilities=(11, 16, 13, 8, 11, 8), alignment="ce", subtype="water", immune=["acid"],
                  young=(["alertness", "improved-initiative", "skill-focus:stealth", "weapon-focus:bite"],
                         ["perception", "stealth", "fly", "swim", "intimidate", "handle-animal"],
                         dict(ac=(21, 12, 19), hp=76, saves=(9, 8, 7), cmb=12, cmd=24, dc=17, bite=(13, "1d8+6"),
                              perception=14))),
    "blue": dict(cr=5, size="small", hd=6, speed={"land": 8, "burrow": 4}, natural=5,
                 breath=("line", "electricity", "2d8"), abilities=(13, 14, 13, 10, 11, 10), alignment="le",
                 subtype="earth", immune=["electricity"],
                 young=(["dazzling-display", "improved-initiative", "multiattack", "shatter-defenses",
                         "weapon-focus:bite"],
                        ["perception", "stealth", "fly", "bluff", "intimidate", "survival", "knowledge-local"],
                        dict(ac=(21, 10, 20), hp=95, saves=(10, 8, 8), cmb=16, cmd=27, dc=18, bite=(15, "2d6+7"),
                             perception=14))),
    "green": dict(cr=4, size="small", hd=5, speed={"land": 8, "swim": 8}, natural=4, breath=("cone", "acid", "2d6"),
                  abilities=(13, 14, 13, 10, 11, 10), alignment="le", subtype="air", immune=["acid"],
                  young=(["alertness", "cleave", "great-cleave", "iron-will", "power-attack"],
                         ["perception", "stealth", "fly", "swim", "survival", "knowledge-nature", "spellcraft"],
                         dict(ac=(20, 10, 19), hp=85, saves=(9, 7, 9), cmb=15, cmd=26, dc=17, bite=(13, "2d6+7"),
                              perception=15))),
    "white": dict(cr=2, size="tiny", hd=3, speed={"land": 12, "burrow": 6, "swim": 12}, natural=2,
                  breath=("cone", "cold", "2d4"), abilities=(11, 16, 13, 6, 9, 6), alignment="ce", subtype="cold",
                  immune=["cold"], weak=["vulnerability-to-fire"],
                  young=(["alertness", "flyby-attack", "improved-initiative", "power-attack"],
                         ["perception", "stealth", "fly", "swim", "intimidate"],
                         dict(ac=(20, 12, 18), hp=66, saves=(8, 7, 5), cmb=11, cmd=23, dc=16, bite=(11, "1d8+6"),
                              perception=12))),
    "brass": dict(cr=3, size="tiny", hd=4, speed={"land": 12, "burrow": 6}, natural=3, breath=("line", "fire", "2d4"),
                  abilities=(11, 16, 13, 10, 11, 10), alignment="cg", subtype="fire", immune=["fire"],
                  weak=["vulnerability-to-cold"], second_breath=("will", {"type": "condition", "id": "asleep"}),
                  young=(["alertness", "hover", "improved-initiative", "spell-focus:enchantment"],
                         ["perception", "sense-motive", "fly", "bluff", "diplomacy", "heal", "linguistics"],
                         dict(ac=(21, 12, 19), hp=76, saves=(9, 8, 7), cmb=12, cmd=24, dc=17, bite=(12, "1d8+6"),
                              perception=14))),
    "bronze": dict(cr=5, size="small", hd=6, speed={"land": 8, "swim": 12}, natural=5,
                   breath=("line", "electricity", "2d6"), abilities=(13, 14, 13, 14, 15, 14), alignment="lg",
                   subtype="water", immune=["electricity"],
                   second_breath=("will", {"type": "rule", "id": "repulsed", "spell": "repulsion"}),
                   young=(["alertness", "flyby-attack", "multiattack", "power-attack", "vital-strike"],
                          ["perception", "sense-motive", "stealth", "fly", "swim", "diplomacy", "intimidate",
                           "knowledge-arcana", "spellcraft"],
                          dict(ac=(21, 10, 20), hp=95, saves=(10, 8, 10), cmb=16, cmd=27, dc=18, bite=(14, "2d6+7"),
                               perception=20))),
    "copper": dict(cr=4, size="tiny", hd=5, speed={"land": 8}, natural=4, breath=("line", "acid", "2d6"),
                   abilities=(11, 16, 13, 12, 13, 12), alignment="cg", subtype="earth", immune=["acid"],
                   second_breath=("fortitude", {"type": "rule", "id": "slowed", "spell": "slow"}),
                   young=(["combat-expertise", "improved-critical:bite", "improved-initiative", "improved-trip",
                           "power-attack"],
                          ["perception", "stealth", "fly", "sense-motive", "bluff", "use-magic-device", "craft",
                           "perform"],
                          dict(ac=(22, 12, 20), hp=85, saves=(9, 8, 8), cmb=13, cmd=25, dc=17, bite=(13, "1d8+6"),
                               perception=14))),
}

# the records up to CR 5: variety, age, feats chosen, special abilities, spell-like abilities
SPECIAL = {
    "black": ["water breathing: breathes water and uses its breath weapon and abilities underwater"],
    "green": ["water breathing: breathes water and uses its breath weapon and abilities underwater"],
    "bronze": ["water breathing: breathes water and uses its breath weapon and abilities underwater"],
    "white": ["icewalking: climbs icy surfaces as with spider climb and moves on ice without penalty"],
    "copper": ["stone climbing: climbs stone surfaces as with spider climb"],
    "blue": ["desert thirst: instead of create water, destroys liquids in a 2-hex burst; a held liquid item is "
             "destroyed unless its holder makes a Will save (DC 13)"],
}
VERY_YOUNG = {
    "black": "swamp stride: moves through bogs and quicksand at normal speed without penalty",
    "white": "snow vision: no penalty on Perception checks in snow",
}
BUILDS = [
    ("black", "wyrmling", ["improved-initiative", "weapon-focus:bite"]),
    ("black", "very-young", ["improved-initiative", "weapon-focus:bite", "alertness"]),
    ("blue", "wyrmling", ["improved-initiative", "weapon-focus:bite", "dazzling-display"]),
    ("green", "wyrmling", ["alertness", "iron-will", "power-attack"]),
    ("white", "wyrmling", ["improved-initiative", "alertness"]),
    ("white", "very-young", ["improved-initiative", "alertness", "power-attack"]),
    ("brass", "wyrmling", ["improved-initiative", "alertness"]),
    ("brass", "very-young", ["improved-initiative", "alertness", "hover"]),
    ("bronze", "wyrmling", ["alertness", "power-attack", "flyby-attack"]),
    ("copper", "wyrmling", ["improved-initiative", "weapon-focus:bite", "alertness"]),
]
AGE_NAME = {"wyrmling": "Wyrmling", "very-young": "Very Young"}

for name, v in VARIETIES.items():
    check_young(name, v, *v["young"])

for name, age, feats in BUILDS:
    v = VARIETIES[name]
    r = build(v, age, feats, v["young"][1])
    id_ = f"{name}-dragon-{age}"
    new_entry(id_, f"{name.title()} Dragon ({AGE_NAME[age]})")
    special = list(SPECIAL.get(name, []))
    if age == "very-young" and name in VERY_YOUNG:
        special.append(VERY_YOUNG[name])
    slas = []
    if name == "blue":
        slas.append(sla("create-water", "at-will", r["bab"]))
    if name == "brass" and age == "very-young":
        slas.append(sla("speak-with-animals", "at-will", r["bab"]))
    extra = {}
    if special:
        extra["specialAbilities"] = special
    if slas:
        extra["spellLikeAbilities"] = slas
    if v.get("weak"):
        extra["weaknesses"] = v["weak"]
    sc = r["scores"]
    monster(id_, r["cr"], r["size"], "dragon", v["alignment"], r["init"],
            {"darkvision": 24, "blindsense": 12, "lowLightVision": True}, r["skills"]["perception"], r["ac"],
            (r["hd"], r["hp"]), r["saves"], r["speed"], r["attacks"],
            abilities(sc["str"], sc["dex"], sc["con"], sc["int"], sc["wis"], sc["cha"]), r["bab"], r["cmb"], r["cmd"],
            feats, r["skills"], "aggressive", subtypes=[v["subtype"]], flyManeuverability=r["maneuver"],
            cmdVs={"trip": r["cmd"] + 4}, immunities=v["immune"] + ["paralysis", "sleep"], ageCategory=age,
            breathWeapon={"recharge": {"unit": "rounds", "value": "1d4"}, "forms": r["forms"]}, **extra)

if __name__ == "__main__":
    save()
    with open(PATH, encoding="utf-8") as f:
        data = json.load(f)
    rest = [x for x in data.get("excluded", []) if not x.startswith("dragons:")]
    if rest != data.get("excluded"):
        data["excluded"] = rest
        with open(PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
