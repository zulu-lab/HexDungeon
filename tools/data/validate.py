"""Consistency checks for the Nethrune data files. Exits with code 1 on any error."""
import json
import os
import re
import sys

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data")
errors = []


def load(name):
    with open(os.path.join(D, name), encoding="utf-8") as f:
        return json.load(f)


def check(cond, msg):
    if not cond:
        errors.append(msg)


rules, skills, races, classes = load("rules.json"), load("skills.json"), load("races.json"), load("classes.json")
equipment, kits, sources = load("equipment.json"), load("kits.json"), load("sources.json")

skill_ids = {s["id"] for s in skills}
language_ids = {lang["id"] for lang in rules["languages"]}
alignment_ids = {a["id"] for a in rules["alignments"]}
items = {e["id"]: e for e in equipment}
source_ids = {s["id"] for s in sources["sources"]}

for label, coll in [("skills", skills), ("races", races), ("classes", classes), ("equipment", equipment)]:
    ids = [x["id"] for x in coll]
    check(len(ids) == len(set(ids)), f"{label}: duplicate ids")
    for x in coll:
        check(x.get("source") in source_ids, f"{label}/{x['id']}: missing or unknown source")
        check(set(x["name"]) == {"en", "it"}, f"{label}/{x['id']}: name needs en and it")

check(len(skills) == 35, f"expected 35 skills (26 with Knowledge split into 10), found {len(skills)}")

# point buy: costs rise and 18 is affordable
gen = rules["abilityScores"]["generation"]
costs = {int(k): v for k, v in gen["costs"].items()}
check(all(costs[s] < costs[s + 1] for s in range(7, 18)), "point buy: costs do not rise")
check(costs[18] <= gen["points"], "point buy: 18 cannot be bought")
for track, thresholds in rules["experience"]["tracks"].items():
    check(len(thresholds) == 20 and thresholds == sorted(thresholds), f"experience {track}: bad thresholds")

for r in races:
    mods = r["abilityScores"]
    check(mods == {"choice": 2} or sum(mods.values()) == 2, f"race {r['id']}: ability modifiers do not balance")
    for lang in r["languages"]["starting"]:
        check(lang in language_ids, f"race {r['id']}: unknown language {lang}")
    if isinstance(r["languages"]["bonus"], list):
        for lang in r["languages"]["bonus"]:
            check(lang in language_ids, f"race {r['id']}: unknown bonus language {lang}")
    check(r["size"] in rules["sizes"], f"race {r['id']}: unknown size")

# reference values read from the class tables on d20pfsrd: (bab list, fort, ref, will)
REF = {
    ("barbarian", 20): ([20, 15, 10, 5], 12, 6, 6), ("barbarian", 6): ([6, 1], 5, 2, 2),
    ("bard", 8): ([6, 1], 2, 6, 6), ("bard", 15): ([11, 6, 1], 5, 9, 9),
    ("cleric", 13): ([9, 4], 8, 4, 8), ("druid", 19): ([14, 9, 4], 11, 6, 11),
    ("fighter", 16): ([16, 11, 6, 1], 10, 5, 5), ("monk", 20): ([15, 10, 5], 12, 12, 12),
    ("paladin", 11): ([11, 6, 1], 7, 3, 7), ("ranger", 9): ([9, 4], 6, 6, 3),
    ("rogue", 15): ([11, 6, 1], 5, 9, 5), ("sorcerer", 19): ([9, 4], 6, 6, 11),
    ("wizard", 12): ([6, 1], 4, 4, 8),
}
cl = {c["id"]: c for c in classes}
for (cid, lvl), (b, f, r, w) in REF.items():
    row = cl[cid]["table"][lvl - 1]
    got = (row["bab"], row["fortitude"], row["reflex"], row["will"])
    check(got == (b, f, r, w), f"{cid} level {lvl}: expected {b} {f}/{r}/{w}, found {got}")

WEALTH = {"barbarian": 105, "bard": 105, "cleric": 140, "druid": 70, "fighter": 175, "monk": 35,
          "paladin": 175, "ranger": 175, "rogue": 140, "sorcerer": 70, "wizard": 70}
check(len(classes) == 11, "expected 11 classes")
spell_level_of = {s["id"]: s["levels"] for s in load("spells.json")["spells"]}
for c in classes:
    check(c["startingWealth"]["averageGp"] == WEALTH[c["id"]], f"{c['id']}: wrong average starting wealth")
    for s in c["classSkills"]:
        check(s in skill_ids, f"{c['id']}: unknown class skill {s}")
    check(len(c["classSkills"]) == len(set(c["classSkills"])), f"{c['id']}: duplicate class skills")
    for k in ("forbidden", "allowed"):
        for a in c["alignment"].get(k, []):
            check(a in alignment_ids, f"{c['id']}: unknown alignment {a}")
    for lang in c.get("bonusLanguages", []) + c.get("automaticLanguages", []):
        check(lang in language_ids, f"{c['id']}: unknown language {lang}")
    feats_ids = [p["id"] for p in c["features"]]
    check(len(feats_ids) == len(set(feats_ids)), f"{c['id']}: duplicate class features")
    for p in c["features"]:
        check(all(1 <= lv <= 20 for lv in p["levels"]), f"{c['id']}/{p['id']}: level out of range")
    sp = c.get("spells")
    if sp:
        per_day = sp["perDay"]
        check(len(per_day) == 20, f"{c['id']}: spells per day table lacks 20 levels")
        for lv in range(1, 20):
            a, b = per_day[lv - 1], per_day[lv]
            check(len(b) >= len(a) and all(b[i] >= a[i] for i in range(len(a))),
                  f"{c['id']}: spells per day drop from level {lv} to {lv + 1}")
        if "known" in sp:
            check(len(sp["known"]["table"]) == 20, f"{c['id']}: spells known table incomplete")
            check(sp["known"].get("minLevel") == 0, f"{c['id']}: the spells known table starts at level 0 (known.minLevel)")
        check(sp["mode"] in {"prepared", "spontaneous"}, f"{c['id']}: spells mode {sp['mode']!r}")
        check(sp["mode"] != "spontaneous" or "known" in sp, f"{c['id']}: a spontaneous caster has a spells known table")
        for energy, by_level in sp.get("spontaneous", {}).items():
            if energy == "note":
                continue
            check(energy in {"positive", "negative"}, f"{c['id']}: spontaneous casting energy {energy}")
            for lv, sid in by_level.items():
                check(sid in spell_level_of and spell_level_of[sid].get(c["id"]) == int(lv),
                      f"{c['id']}: spontaneous {energy} level {lv}: {sid} is not a level-{lv} {c['id']} spell")


# kits: items exist, cost within average wealth, proficiencies respected
def proficient(cls, weapon):
    prof = cls["proficiencies"]["weapons"]
    return weapon["id"] in prof or (weapon["type"] == "simple" and "simple" in prof) or \
        (weapon["type"] == "martial" and "martial" in prof)


def armor_ok(cls, piece):
    prof = cls["proficiencies"]
    if piece["category"] == "shield":
        return bool(prof["shields"])
    return piece["type"] in prof["armor"]


check({k["class"] for k in kits} == set(cl), "a class has no kit")
for k in kits:
    c = cl[k["class"]]
    for v in k["weapons"] + k["items"] + k["free"]:
        check(v["id"] in items, f"kit {k['class']}: item {v['id']} does not exist")
    for v in k["weapons"]:
        e = items.get(v["id"])
        check(e and e["category"] == "weapon", f"kit {k['class']}: {v['id']} is not a weapon")
        if e:
            check(proficient(c, e), f"kit {k['class']}: not proficient with {v['id']}")
    for piece in (k["armor"], k["shield"]):
        if piece:
            check(armor_ok(c, items[piece]), f"kit {k['class']}: not proficient with {piece}")
    check(k["leftoverCp"] >= 0, f"kit {k['class']}: exceeds average wealth by {-k['leftoverCp']} cp")
    if k["class"] == "druid":
        for piece in (k["armor"], k["shield"]):
            check(piece in ("hide-armor", "leather-armor", "light-wooden-shield", "heavy-wooden-shield", None),
                  f"druid kit: {piece} contains metal")

# ---------------------------------------------------------------- feats
feats = load("feats.json")
feat_ids = {t["id"] for t in feats}
check(len(feat_ids) == len(feats), "feats: duplicate ids")
SCHOOLS = {"abjuration", "conjuration", "divination", "enchantment", "evocation", "illusion", "necromancy", "transmutation"}


def feat_ref(ref, where):
    base, _, choice = ref.partition(":")
    check(base in feat_ids, f"{where}: feat {base} does not exist")
    if choice and base == "skill-focus":
        check(choice in skill_ids, f"{where}: skill {choice} does not exist")
    if choice and base.endswith("spell-focus"):
        check(choice in SCHOOLS, f"{where}: school {choice} does not exist")


for t in feats:
    check(t.get("source") in source_ids and set(t["name"]) == {"en", "it"}, f"feat {t['id']}: source or name")
    pr = t["prerequisites"]
    for ref in pr.get("feats", []) + pr.get("featsOneOf", []):
        feat_ref(ref, f"feat {t['id']}")
    for s in pr.get("ranks", {}):
        check(s in skill_ids, f"feat {t['id']}: skill {s} does not exist")

graph = {t["id"]: [r.split(":")[0] for r in t["prerequisites"].get("feats", [])] for t in feats}


def cycle(node, seen):
    return node in seen or any(cycle(n, seen | {node}) for n in graph.get(node, []))


for t in graph:
    check(not cycle(t, set()), f"feat {t}: circular prerequisites")
types = {}
for t in feats:
    for x in t["types"]:
        types[x] = types.get(x, 0) + 1
check(types.get("item-creation") == 8 and types.get("metamagic") == 9, f"feats: counts per type {types}")

for c in classes:
    for p in c["features"]:
        v = p.get("values", {})
        if "feat" in v:
            feat_ref(v["feat"], f"{c['id']}/{p['id']}")
        for lst in (v.get("list", {}).values() if p["id"] == "bonus-feat" else []):
            for ref in lst:
                feat_ref(ref, f"{c['id']}/{p['id']}")
        for style in v.get("styles", {}).values():
            for lst in style.values():
                for ref in lst:
                    feat_ref(ref, f"{c['id']}/{p['id']}")
for r in races:
    for tr in r["traits"]:
        for e in tr.get("effects", []):
            if e.get("id") == "bonus-feat" and e["feat"] != "any":
                feat_ref(e["feat"], f"race {r['id']}")

# ---------------------------------------------------------------- class options
domains = load("domains.json")
check(len(domains["domains"]) == 33, f"expected 33 domains, found {len(domains['domains'])}")
domain_ids = {d["id"] for d in domains["domains"]}
for d in domains["domains"]:
    check(len(d["spells"]) == 9, f"domain {d['id']}: spells are not 9")
    check(len(d["powers"]) == 2, f"domain {d['id']}: powers are not 2")
    for p in d["powers"]:
        if "feat" in p:
            feat_ref(p["feat"], f"domain {d['id']}")
    if "classSkills" in d:
        check(isinstance(d["classSkills"], list), f"domain {d['id']}: classSkills is a list")
        for s in d["classSkills"]:
            check(s in skill_ids, f"domain {d['id']}: skill {s}")
check(set(domains["druidDomains"]) <= domain_ids, "druid domains do not exist")

bloodlines = load("bloodlines.json")
check(len(bloodlines) == 10, "expected 10 bloodlines")
for b in bloodlines:
    check(len(b["spells"]) == 9 and len(b["powers"]) == 5 and len(b["feats"]) == 8, f"bloodline {b['id']}: incomplete")
    for ref in b["feats"]:
        feat_ref(ref, f"bloodline {b['id']}")
    check(isinstance(b["classSkills"], list), f"bloodline {b['id']}: classSkills is a list")
    for s in b["classSkills"]:
        check(s in skill_ids or s == "knowledge:any", f"bloodline {b['id']}: skill {s}")

schools = load("arcane-schools.json")
check({s["id"] for s in schools} == SCHOOLS | {"universalist"}, "arcane schools incomplete")

rage_powers = load("rage-powers.json")
check(len(rage_powers) == 28, f"expected 28 rage powers, found {len(rage_powers)}")
rage_ids = {p["id"] for p in rage_powers}
for p in rage_powers:
    if p.get("requires") and " " not in p["requires"]:
        check(p["requires"] in rage_ids, f"rage power {p['id']}: requires {p['requires']}")

rogue_talents = load("rogue-talents.json")
check(sum(not t["advanced"] for t in rogue_talents) == 15 and sum(t["advanced"] for t in rogue_talents) == 8,
      "rogue talents: expected 15 normal and 8 advanced")
rt_ids = {t["id"] for t in rogue_talents}
for t in rogue_talents:
    if t.get("feat") not in (None, "any", "any-combat"):
        feat_ref(t["feat"], f"rogue talent {t['id']}")
    for ref in t.get("requires", {}).get("feats", []):
        check(ref in rt_ids, f"rogue talent {t['id']}: requires {ref}")

companions = load("animal-companions.json")
check(len(companions["table"]) == 20, "animal companion table incomplete")
for key in ("hitDice", "bab", "fortitude", "reflex", "will", "naturalArmor", "strDex"):
    vals = [r[key] for r in companions["table"]]
    check(vals == sorted(vals), f"animal companion table: {key} does not rise")
comp_ids = {x["id"] for x in companions["companions"]}
check(len(companions["companions"]) == 17, f"expected 17 companions, found {len(companions['companions'])}")
check(set(companions["rangerCompanions"]) <= comp_ids, "ranger companions do not exist")
familiars = load("familiars.json")
check(len(familiars["familiars"]) == 11 and len(familiars["table"]) == 10, "familiars incomplete")

# ---------------------------------------------------------------- spells (index)
spells = load("spells.json")["spells"]
spell_ids = {s["id"] for s in spells}
check(len(spell_ids) == len(spells), "spells: duplicate ids")
MAX_LVL = {"bard": 6, "cleric": 9, "druid": 9, "paladin": 4, "ranger": 4, "sorcerer": 9, "wizard": 9}
for s in spells:
    check(s["school"] in SCHOOLS | {"universal"}, f"spell {s['id']}: school missing")
    check(bool(s["levels"]), f"spell {s['id']}: no class")
    for c, lv in s["levels"].items():
        check(c in MAX_LVL and 0 <= lv <= MAX_LVL[c], f"spell {s['id']}: level {c} {lv} out of range")
    check(("wizard" in s["levels"]) == ("sorcerer" in s["levels"]), f"spell {s['id']}: wizard and sorcerer differ")
    check(s["levels"].get("paladin", 9) != 0 and s["levels"].get("ranger", 9) != 0, f"spell {s['id']}: paladin or ranger level 0")


def spell_ref(ref, where):
    check(ref["id"] in spell_ids, f"{where}: spell {ref['id']} not in the index")


for d in domains["domains"]:
    for lv, ref in d["spells"].items():
        spell_ref(ref, f"domain {d['id']} level {lv}")
for b in bloodlines:
    for lv, ref in b["spells"].items():
        spell_ref(ref, f"bloodline {b['id']} level {lv}")
for r in races:
    for t in r["traits"]:
        for e in t.get("effects", []):
            for sid in e.get("spells", []):
                spell_ref({"id": sid}, f"race {r['id']}")
for c in classes:
    sp = c.get("spells")
    if sp:
        top = max(len(r) for r in sp["perDay"]) - 1 + sp["minLevel"]
        for lv in range(sp["minLevel"], top + 1):
            check(any(s["levels"].get(c["id"]) == lv for s in spells), f"{c['id']}: no spell of level {lv}")

# ---------------------------------------------------------------- spells (MVP records)
MVP = ["guidance", "resistance", "stabilize", "light", "detect-magic", "virtue", "bless", "bane", "cure-light-wounds",
       "inflict-light-wounds", "divine-favor", "shield-of-faith", "command", "doom", "protection-from-evil", "sanctuary",
       "remove-fear", "cure-moderate-wounds", "inflict-moderate-wounds", "bulls-strength", "bears-endurance", "hold-person",
       "spiritual-weapon", "sound-burst", "aid", "restoration-lesser", "find-traps", "resist-energy", "delay-poison",
       "acid-splash", "ray-of-frost", "daze", "disrupt-undead", "flare", "touch-of-fatigue", "magic-missile", "burning-hands",
       "shocking-grasp", "color-spray", "sleep", "grease", "ray-of-enfeeblement", "chill-touch", "mage-armor", "shield",
       "enlarge-person", "true-strike", "expeditious-retreat", "identify", "scorching-ray", "acid-arrow", "flaming-sphere",
       "glitterdust", "web", "hideous-laughter", "scare", "blindness-deafness", "mirror-image", "blur", "invisibility",
       "false-life", "protection-from-arrows", "cats-grace", "knock", "summon-monster-i", "summon-monster-ii"]
full_spells = {s["id"]: s for s in spells if s.get("detail") == "full"}
check(set(full_spells) == set(MVP), f"full spell records differ from the MVP list: {set(full_spells) ^ set(MVP)}")
PRIMITIVES = {"modifier", "damage", "heal", "condition", "rule", "temp-hp", "immunity", "ability-damage", "summon"}
SAVES = {"fortitude", "reflex", "will"}
for sid, s in full_spells.items():
    for field in ("castingTime", "components", "range", "targets", "duration", "spellResistance", "effects", "text"):
        check(field in s, f"spell {sid}: missing {field}")
    check(bool(s["effects"]), f"spell {sid}: no effect")
    for e in s["effects"]:
        check(e["type"] in PRIMITIVES, f"spell {sid}: unknown primitive {e['type']}")
    if s["savingThrow"]:
        check(s["savingThrow"]["type"] in SAVES, f"spell {sid}: saving throw {s['savingThrow']}")
    check(s["range"]["type"] in {"touch", "personal", "close", "medium", "long", "fixed"}, f"spell {sid}: range")
    check(set(s["components"]) <= {"V", "S", "M", "F", "DF", "M/DF", "F/DF"}, f"spell {sid}: components {s['components']}")
    check(len(s["text"]) <= 160, f"spell {sid}: text too long")

# ---------------------------------------------------------------- conditions and monsters
conditions = load("conditions.json")
cond_ids = {c["id"] for c in conditions}
check(len(cond_ids) == len(conditions), "conditions: duplicate ids")
for c in conditions:
    check(c["source"] in source_ids, f"condition {c['id']}: source")
    for k in ("worsensTo", "improvesTo", "worsensFrom"):
        if k in c:
            check(c[k] in cond_ids, f"condition {c['id']}: {k} {c[k]} does not exist")


def used_conditions(x):
    if isinstance(x, dict):
        if x.get("type") == "condition":
            yield x["id"]
        for v in x.values():
            yield from used_conditions(v)
    elif isinstance(x, list):
        for v in x:
            yield from used_conditions(v)


for sid, s in full_spells.items():
    for cid in used_conditions(s["effects"]):
        check(cid in cond_ids, f"spell {sid}: condition {cid} does not exist")
AFFLICTIONS = {"diseased", "cursed", "poisoned"}
mercy = next(p for p in cl["paladin"]["features"] if p["id"] == "mercy")
for lst in mercy["values"]["list"].values():
    for cid in lst:
        check(cid in cond_ids or cid in AFFLICTIONS, f"mercy: condition {cid} does not exist")

monsters = load("monsters.json")["monsters"]
XP_BY_CR = {"1/8": 50, "1/6": 65, "1/4": 100, "1/3": 135, "1/2": 200, "1": 400, "2": 600, "3": 800, "4": 1200, "5": 1600}
MONSTER_TYPES = {"aberration", "animal", "construct", "dragon", "fey", "humanoid", "magical-beast", "monstrous-humanoid",
                 "ooze", "outsider", "plant", "undead", "vermin"}
check(len({m["id"] for m in monsters}) == len(monsters), "monsters: duplicate ids")
for m in monsters:
    check(m["source"] in source_ids, f"monster {m['id']}: source")
    check(XP_BY_CR.get(m["cr"]) == m["xp"], f"monster {m['id']}: XP does not match CR")
    check(m["type"] in MONSTER_TYPES, f"monster {m['id']}: type {m['type']}")

tactics = {t["id"] for t in load("tactics.json")}
full_monsters = [m for m in monsters if m["detail"] == "full"]
for m in full_monsters:
    check(m["verified"], f"monster {m['id']}: full record not verified")
    check(m["tactic"] in tactics, f"monster {m['id']}: tactic {m['tactic']} does not exist")
    for ref in m["feats"]:
        feat_ref(ref, f"monster {m['id']}")
    for e in m.get("equipment", []):
        check(e in items, f"monster {m['id']}: item {e} does not exist")
    for s in m["skills"]:
        check(s in skill_ids, f"monster {m['id']}: skill {s} does not exist")
    for cid in m.get("permanentConditions", []):
        check(cid in cond_ids, f"monster {m['id']}: condition {cid} does not exist")
    ac = m["ac"]
    check(ac["touch"] <= ac["normal"] and ac["flatFooted"] <= ac["normal"], f"monster {m['id']}: inconsistent AC")
    check(m["floors"][0] >= 1 and m["floors"][1] == m["floors"][0] + 2, f"monster {m['id']}: floors")
    dice = re.findall(r"([+-]?)(\d+)d(\d+)", m["hp"]["dice"])
    flat = sum(int(x) for x in re.findall(r"[+-]\d+(?!d)", m["hp"]["dice"].replace(" ", "")))
    avg = sum(int(n) * (int(d) + 1) / 2 for _, n, d in dice) + flat
    first_max = avg + (int(dice[0][2]) - 1) / 2  # creatures with class levels get the first hit die at maximum
    check(m["hp"]["average"] in (int(avg), int(first_max)),
          f"monster {m['id']}: hp {m['hp']} (average of the dice is {int(avg)})")
    if "perception" in m["skills"]:
        check(m["skills"]["perception"] == m["perception"], f"monster {m['id']}: perception differs from the skill")
    for sla in m.get("spellLikeAbilities", []):
        check(sla["spell"] in spell_ids, f"monster {m['id']}: spell {sla['spell']} not in the index")

# ---------------------------------------------------------------- shared vocabularies
# One spelling per concept across files. A numeric field holds a number or a formula: numbers, dice (1d6), the
# variables below, + - * /, parentheses and floor/min/max.
FORMULA_VARS = {"partySize", "level", "hitDice", "hitDie", "score", "bab", "classRanks", "spellLevel", "opponentCmb", "strMod", "dexMod",
                "conMod", "intMod", "wisMod", "chaMod", "cr", "depth",
                # crafting.json: prices in copper pieces, the item's caster level and the Craft check
                "price", "basePrice", "casterLevel", "checkResult", "dc", "bonus", "acBonus", "strengthRating", "charges"}
FORMULA_TOKEN = re.compile(r"\s*(\d+d\d+|\d+|[A-Za-z]+|[-+*/(),])")


def formula_ok(x):
    if isinstance(x, (int, float)):
        return True
    if not isinstance(x, str) or not x.strip():
        return False
    pos, words = 0, []
    while pos < len(x.rstrip()):
        m = FORMULA_TOKEN.match(x, pos)
        if not m:
            return False
        tok = m.group(1)
        if tok.isalpha():
            words.append(tok)
        pos = m.end()
    return all(w in FORMULA_VARS or w in {"floor", "min", "max"} for w in words)


ATTACK_TYPES = {"melee", "ranged", "melee-touch", "ranged-touch", "swarm"}
DICE_ONLY = re.compile(r"\d+d\d+([+-]\d+)?")
DAMAGE_TYPES = {"acid", "cold", "electricity", "fire", "sonic", "force", "negative-energy", "positive-energy",
                "bludgeoning", "piercing", "slashing", "precision", "nonlethal"}
SIZES = set(rules["sizes"])
ID_WITH_VALUE = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*(:[a-z0-9+-]+)?")
IMMUNITIES = {"acid", "cold", "electricity", "fire", "sonic", "disease", "poison", "sleep", "paralysis", "petrification",
              "mind-affecting", "phantasms", "weapon-damage", "construct-traits", "elemental-traits", "plant-traits",
              "undead-traits", "ooze-traits", "magic-missile", "charm", "compulsion", "confusion", "insanity",
              "critical-hits", "precision", "piercing", "slashing"}
ABILITIES = {"str", "dex", "con", "int", "wis", "cha"}
DR_BYPASS = {"-", "magic", "cold-iron", "silver", "adamantine", "good", "evil", "lawful", "chaotic", "bludgeoning",
             "piercing", "slashing", "epic"}
BONUS_TYPES = {"alchemical", "armor", "circumstance", "competence", "deflection", "dodge", "enhancement", "insight",
               "luck", "morale", "natural-armor", "profane", "racial", "resistance", "sacred", "shield", "size", "trait",
               "untyped", "penalty"}


def dr_ok(dr):
    amount, _, bypass = dr.partition("/")
    return amount.isdigit() and bool(bypass) and all(b in DR_BYPASS for b in bypass.split(" or "))
DICE_IN_TEXT = re.compile(r"\b\d+d\d+\b(?!\s*(rounds?|minutes?|hours?|days?)\b)")  # a duration may stay in special


def check_attack(a, where, needs_bonus=True):
    check(a.get("type") in ATTACK_TYPES, f"{where}: attack {a.get('name')} type {a.get('type')}")
    d = a.get("damage")
    check(d is None or isinstance(d, int) or (isinstance(d, str) and DICE_ONLY.fullmatch(d)),
          f"{where}: attack {a.get('name')} damage {d!r} (dice, a whole number or null)")
    if "damageType" in a:
        check(a["damageType"] in DAMAGE_TYPES, f"{where}: attack {a.get('name')} damage type {a['damageType']}")
    if needs_bonus:
        check((a.get("bonus") is None) == (a.get("type") == "swarm"),
              f"{where}: attack {a.get('name')} bonus is null only for swarms")
    check("range" not in a, f"{where}: attack {a.get('name')} uses range (rangeIncrement or maxRange)")
    for x in a.get("extraDamage", []):
        check(set(x) == {"dice", "damageType"} and (isinstance(x["dice"], int) or DICE_ONLY.fullmatch(str(x["dice"])))
              and x["damageType"] in DAMAGE_TYPES, f"{where}: attack {a.get('name')} extraDamage {x}")
    for x in a.get("abilityDamage", []):
        # the keys of the ability-damage primitive
        check(set(x) <= {"stat", "value", "drain"} and x.get("stat") in ABILITIES
              and (isinstance(x.get("value"), int) or DICE_ONLY.fullmatch(str(x.get("value")))),
              f"{where}: attack {a.get('name')} abilityDamage {x} (stat, value, drain)")
    check(not DICE_IN_TEXT.search(a.get("special") or ""),
          f"{where}: attack {a.get('name')} has damage dice in special (use extraDamage or abilityDamage)")


def walk_attacks(lst):
    for x in lst:
        yield from (walk_attacks(x) if isinstance(x, list) else [x])


for m in full_monsters:
    where = f"monster {m['id']}"
    check(m["size"] in SIZES, f"{where}: size {m['size']} not in rules.sizes")
    for holder in (m, m.get("hybridForm") or {}):
        for key in ("attacks", "alternateAttacks"):
            for a in walk_attacks(holder.get(key, [])):
                check_attack(a, where)
    check(all(isinstance(v, (int, float)) for v in m["speed"].values()), f"{where}: speed holds only hexes")
    for d in m.get("defenses", []):
        check(isinstance(d, str) and ID_WITH_VALUE.fullmatch(d), f"{where}: defense {d!r} is not an id (id:value)")
    for i in m.get("immunities", []):
        check(i.split(":")[0] in IMMUNITIES, f"{where}: immunity {i} (add it to IMMUNITIES if it is new, not a second spelling)")
# breath weapons: {"recharge": duration, "forms": [...]}; a dragon's DC is 10 + HD / 2 + Con modifier
AGE_CATEGORIES = ["wyrmling", "very-young", "young", "juvenile", "young-adult", "adult", "mature-adult", "old",
                  "very-old", "ancient", "wyrm", "great-wyrm"]
for m in full_monsters:
    where = f"monster {m['id']}"
    check(not any("breath weapon" in s.lower() for s in m.get("specialAttacks", []) if isinstance(s, str)),
          f"{where}: breath weapon in specialAttacks (use breathWeapon)")
    if "ageCategory" in m:
        check(m["type"] == "dragon" and m["ageCategory"] in AGE_CATEGORIES, f"{where}: age category {m['ageCategory']}")
        check("breathWeapon" in m, f"{where}: a true dragon needs breathWeapon")
    bw = m.get("breathWeapon")
    if bw is None:
        continue
    rc = bw.get("recharge", {})
    check(set(bw) == {"recharge", "forms"} and rc.get("unit") == "rounds" and formula_ok(rc.get("value")) and bw["forms"],
          f"{where}: breathWeapon needs recharge (rounds) and forms")
    for f in bw.get("forms", []):
        sv = f.get("save", {})
        check(f.get("shape") in {"line", "cone"} and isinstance(f.get("length"), int) and f["length"] > 0,
              f"{where}: breath shape and length in hexes")
        check(f.get("damage") is None or DICE_ONLY.fullmatch(str(f["damage"])), f"{where}: breath damage {f.get('damage')!r}")
        check((f.get("damage") is None) == ("damageType" not in f) and f.get("damageType", "acid") in DAMAGE_TYPES,
              f"{where}: breath damageType goes with damage")
        check(sv.get("type") in {"fortitude", "reflex", "will"} and isinstance(sv.get("dc"), int)
              and sv.get("onSave") in {"half", "negates"}, f"{where}: breath save {sv}")
        for e in f.get("onFail", []):
            check(e.get("type") in PRIMITIVES, f"{where}: breath effect {e.get('type')}")
            if e.get("type") == "condition":
                check(e.get("id") in cond_ids, f"{where}: breath condition {e.get('id')}")
        if "ageCategory" in m:
            hd = int(re.match(r"(\d+)d", m["hp"]["dice"]).group(1))
            con = (m["abilityScores"]["con"] - 10) // 2
            check(sv.get("dc") == 10 + hd // 2 + con, f"{where}: breath DC {sv.get('dc')} is not 10 + HD/2 + Con")

for comp in companions["companions"]:
    for a in comp["attacks"] + comp.get("advancement", {}).get("attacks", []):
        check_attack(a, f"companion {comp['id']}", needs_bonus=False)


def immunity_ids(x):
    if isinstance(x, dict):
        if x.get("type") == "immunity" and "stat" in x:
            yield x["stat"]
        for v in x.values():
            yield from immunity_ids(v)
    elif isinstance(x, list):
        for v in x:
            yield from immunity_ids(v)


for label, coll in [("races", races), ("spells", spells), ("classes", classes), ("feats", feats)]:
    for i in immunity_ids(coll):
        check(i in IMMUNITIES, f"{label}: immunity {i} (add it to IMMUNITIES if it is new, not a second spelling)")

# ---------------------------------------------------------------- templates
templates = load("templates.json")["templates"]
template_ids = {t["id"] for t in templates}
check(len(template_ids) == len(templates), "templates: duplicate ids")
for t in templates:
    where = f"template {t['id']}"
    check(t["source"] in source_ids and set(t["name"]) == {"en", "it"}, f"{where}: source or name")
    for k in ("crIncrease", "spellResistance"):
        check(formula_ok(t[k]), f"{where}: {k} {t[k]!r} is not a number or formula")
    expected_min = 1
    for band in t["byHitDice"]:
        check(band["minHitDice"] == expected_min, f"{where}: hit dice bands leave a gap at {expected_min}")
        expected_min = (band["maxHitDice"] or 0) + 1
        for e, v in band["resistances"].items():
            check(e in DAMAGE_TYPES and isinstance(v, int), f"{where}: resistance {e} {v}")
        dr = band["damageReduction"]
        check(dr is None or dr_ok(dr), f"{where}: damage reduction {dr!r}")
    check(t["byHitDice"][-1]["maxHitDice"] is None, f"{where}: the last hit dice band must be open")
    for sa in t["specialAttacks"]:
        for e in sa["effects"]:
            check(e["type"] in PRIMITIVES, f"{where}: unknown primitive {e['type']}")
            if e["type"] == "modifier":
                check(formula_ok(e["value"]), f"{where}: value {e['value']!r} is not a number or formula")

# summon: each option summons `count` creatures of one kind chosen from `creatures`, which must be in monsters.json;
# `templates` lists the templates.json ids the creature can get (one of them)
monster_ids = {m["id"] for m in monsters}
for sid, s in full_spells.items():
    for e in s["effects"]:
        if e["type"] != "summon":
            continue
        for opt in e["options"]:
            check(formula_ok(opt["count"]), f"spell {sid}: summon count {opt['count']!r}")
            for c in opt["creatures"]:
                check(c["id"] in monster_ids, f"spell {sid}: summoned creature {c['id']} not in monsters.json")
                for tid in c.get("templates", []):
                    check(tid in template_ids, f"spell {sid}: template {tid} not in templates.json")
                check("template" not in c, f"spell {sid}: {c['id']} uses template (templates is a list)")

# ---------------------------------------------------------------- crafting (Core Rulebook item creation)
crafting = load("crafting.json")
mund, mag = crafting["mundane"], crafting["magic"]
CRAFT_SUBSKILLS = {"alchemy", "armor", "bows", "traps", "weapons", "any"}


def craft_skill_ok(s):
    base, _, sub = s.partition(":")
    return base in skill_ids and (not sub or (base == "craft" and sub in CRAFT_SUBSKILLS))


def evaluate(f, **values):
    """A formula of crafting.json evaluated for a check (numbers, + - * /, brackets, floor/min/max)."""
    import math
    return f if isinstance(f, (int, float)) else eval(f, {"__builtins__": {}},
                                                       dict(floor=math.floor, min=min, max=max, **values))


check(craft_skill_ok(mund["skill"]) and craft_skill_ok(mag["skill"]), "crafting: skill")
for key in ("rawMaterialCost", "progressPerWeek", "progressPerDay", "earnMoneyPerWeek"):
    check(formula_ok(mund[key]), f"crafting mundane.{key}: {mund[key]!r} is not a formula")
check(formula_ok(mund["failure"]["missedBy5OrMore"]["extraCost"]) and formula_ok(mund["masterwork"]["rawMaterialCost"])
      and formula_ok(mund["repair"]["cost"]), "crafting mundane: failure, masterwork or repair formula")
check(all(isinstance(v, int) for v in mund["masterwork"]["componentPrice"].values()), "crafting: masterwork prices in cp")
dc_ids = [r["id"] for r in mund["dcTable"]]
check(len(dc_ids) == len(set(dc_ids)), "crafting: duplicate Craft DC ids")
for r in mund["dcTable"]:
    check(craft_skill_ok(r["skill"]), f"crafting DC {r['id']}: skill {r['skill']}")
    check((r["dc"] is None and "rule" in r) or formula_ok(r["dc"]), f"crafting DC {r['id']}: {r['dc']!r}")
type_ids = {t["id"] for t in mag["itemTypes"]}
classified = list(mund["items"]) + list(mund["notCraftable"]) + list(mund["magicItems"])
check(sorted(classified) == sorted(items), f"crafting: equipment not classified once each: {set(items) ^ set(classified)}")
for iid, row in mund["items"].items():
    check(row in dc_ids, f"crafting item {iid}: DC row {row}")
    it = items.get(iid, {})
    if it.get("category") in ("armor", "shield"):
        check(row == "armor-or-shield", f"crafting item {iid}: armor and shields use armor-or-shield")
    elif it.get("category") == "weapon" and it.get("type"):
        allowed = {"simple": {"simple-weapon", "crossbow-or-bolts", "bow-or-arrows"},
                   "martial": {"martial-weapon", "crossbow-or-bolts", "bow-or-arrows"},
                   "exotic": {"exotic-weapon"}}[it["type"]]
        check(row in allowed, f"crafting item {iid}: a {it['type']} weapon cannot use {row}")
for iid, t in mund["magicItems"].items():
    check(t in type_ids, f"crafting magic item {iid}: type {t}")
for key in ("creationCost", "hours", "checkDc", "itemSaveBonus", "sellPrice"):
    check(formula_ok(mag[key]), f"crafting magic.{key}: {mag[key]!r} is not a formula")
check(formula_ok(mag["accelerated"]["hours"]) and set(mag["shortWork"]["itemTypes"]) <= type_ids, "crafting: accelerated or short work")
creation_feats = {f["id"] for f in feats if "item-creation" in f["types"]}
used_feats = set()
for t in mag["itemTypes"]:
    check(t["feat"] in creation_feats, f"crafting item type {t['id']}: feat {t['feat']} is not an item creation feat")
    used_feats.add(t["feat"])
    for f in [t.get("basePrice")] + list(t.get("spellPrices", {}).values()):
        if f is not None:
            check(formula_ok(f), f"crafting item type {t['id']}: price {f!r} is not a formula")
    check("basePrice" in t or "spellPrices" in t or t.get("pricing") == "price-table", f"crafting item type {t['id']}: no price")
    if "spellLevels" in t:
        lo, hi = t["spellLevels"]
        check(0 <= lo <= hi <= 9, f"crafting item type {t['id']}: spell levels {t['spellLevels']}")
check(used_feats == creation_feats, f"crafting: item creation feats without an item type: {creation_feats - used_feats}")
for r in mag["priceTable"]:
    check(formula_ok(r["basePrice"]), f"crafting price row {r['id']}: {r['basePrice']!r}")
for a in mag["adjustments"]:
    check(all(formula_ok(v) for k, v in a.items() if k.endswith("actor")), f"crafting adjustment {a['id']}")
# the formulas give the prices of the book: potion of cure light wounds 50 gp, wand of fireball (CL 5) 11,250 gp
potion = next(t for t in mag["itemTypes"] if t["id"] == "potion")
check(evaluate(potion["basePrice"], spellLevel=1, casterLevel=1) == items["potion-of-cure-light-wounds"]["costCp"],
      "crafting: the potion formula does not give the price of potion-of-cure-light-wounds")
wand = next(t for t in mag["itemTypes"] if t["id"] == "wand")
check(evaluate(wand["basePrice"], spellLevel=3, casterLevel=5) == 11250 * 100, "crafting: wand of fireball price")
check(evaluate(mag["hours"], basePrice=100000) == 8 and evaluate(mag["hours"], basePrice=100001) == 16
      and evaluate(mag["hours"], basePrice=5000) == 8, "crafting: hours per 1,000 gp")

hr = crafting["houseRules"]
check(hr["materials"]["file"] == "materials.json" and isinstance(hr["materials"]["craftingValueFactor"], (int, float))
      and hr["materials"]["craftingValueFactor"] > 0 and hr["mundaneRawMaterialsPaidWith"] == "coins",
      "crafting houseRules: materials")
# crafting materials: one for each item creation feat in each size, valued by the size table
materials = load("materials.json")
mat_ids = [x["id"] for x in materials["materials"]]
check(len(mat_ids) == len(set(mat_ids)), "materials: duplicate ids")
for x in materials["materials"]:
    check(x["feat"] in creation_feats and x["size"] in materials["sizes"], f"material {x['id']}: feat or size")
    check(x["saleValueCp"] == materials["sizes"][x["size"]], f"material {x['id']}: value differs from its size")
    check(x["source"] in source_ids and x["name"].get("en") and x["name"].get("it"), f"material {x['id']}: source or name")
check(sorted((x["feat"], x["size"]) for x in materials["materials"])
      == sorted((f, z) for f in creation_feats for z in materials["sizes"]), "materials: one per item creation feat and size")
check(hr["workPeriod"].get("clock") in {"real-time", "game-time"} and hr["workPeriod"].get("unit") == "hours"
      and isinstance(hr["workPeriod"].get("value"), int), f"crafting houseRules: workPeriod {hr['workPeriod']}")
for key in ("mundaneProgressPerPeriod", "magicPeriodsNeeded", "magicPeriodsNeededAccelerated"):
    check(formula_ok(hr[key]), f"crafting houseRules.{key}: {hr[key]!r} is not a formula")
check(evaluate(hr["magicPeriodsNeeded"], basePrice=100000) == 1 and evaluate(hr["magicPeriodsNeeded"], basePrice=100001) == 2
      and evaluate(hr["magicPeriodsNeededAccelerated"], basePrice=200000) == 1
      and evaluate(hr["magicPeriodsNeededAccelerated"], basePrice=200001) == 2, "crafting houseRules: periods per 1,000 gp")
for path in hr["timeRulesApply"]:
    part, _, key = path.partition(".")
    check(key in crafting.get(part, {}), f"crafting houseRules: {path} does not exist")

SPELL_ATTACKS = {"melee", "ranged", "melee-touch", "ranged-touch"}
FORMULA_KEYS = {"value", "bonus", "attackBonus", "images", "absorbMax", "diceCount", "count"}
# level scaling is written only as formulas: these older keys are refused
OLD_SCALING = {"perLevel", "perTwoLevels", "base", "maxBonus", "dicePerLevel", "maxDice", "repetitions", "ongoing",
               "extraRounds"}
RANGE_HEXES = {"close", "medium", "long", "fixed"}
DURATION_UNITS = {"instantaneous", "rounds", "minutes", "hours", "days", "weeks", "permanent", "concentration", "special"}
for sid, s in full_spells.items():
    t = s["targets"]
    if isinstance(t, dict) and "max" in t:
        check(formula_ok(t["max"]), f"spell {sid}: targets.max {t['max']!r} is not a number or formula")
    if isinstance(t, dict) and "count" in t:
        check(t["count"] == "all" or formula_ok(t["count"]), f"spell {sid}: targets.count {t['count']!r}")
    r, d = s["range"], s["duration"]
    check(not OLD_SCALING & set(r) and (r["type"] not in RANGE_HEXES or formula_ok(r.get("hexes"))),
          f"spell {sid}: range {r} (type and hexes, a number or formula)")
    check(not OLD_SCALING & set(d) and d.get("unit") in DURATION_UNITS and formula_ok(d.get("value", 0))
          and ("max" not in d or formula_ok(d["max"].get("value"))), f"spell {sid}: duration {d} (unit and value formula)")
    for e in s["effects"]:
        check(not OLD_SCALING & set(e), f"spell {sid}: effect uses {sorted(OLD_SCALING & set(e))} (write a formula)")
        if "attack" in e:
            check(e["attack"] in SPELL_ATTACKS, f"spell {sid}: attack {e['attack']!r}")
        for k in FORMULA_KEYS & set(e):
            if e["type"] in ("modifier", "damage") or k != "value":
                check(formula_ok(e[k]), f"spell {sid}: {k} {e[k]!r} is not a number or formula")

# effects everywhere use the primitives; uses, DCs and afflictions are structured
USES = re.compile(r"(at-will|constant|\d+/(round|minute|hour|day|week))")


def all_effects(x, where):
    if isinstance(x, dict):
        for e in x.get("effects", []) if isinstance(x.get("effects"), list) else []:
            if isinstance(e, dict):
                yield e, where
        for k, v in x.items():
            yield from all_effects(v, where)
    elif isinstance(x, list):
        for v in x:
            yield from all_effects(v, where)


for fn in sorted(os.listdir(D)):
    if not fn.endswith(".json"):
        continue
    for e, where in all_effects(load(fn), fn):
        if "type" in e:
            check(e["type"] in PRIMITIVES, f"{where}: effect type {e['type']} is not a primitive (use rule)")
        if isinstance(e.get("dc"), str):
            check(formula_ok(e["dc"]), f"{where}: dc {e['dc']!r} is not a formula")
        if isinstance(e.get("uses"), str):
            check(bool(USES.fullmatch(e["uses"])) or formula_ok(e["uses"]), f"{where}: uses {e['uses']!r}")
        if isinstance(e.get("duration"), dict):
            check(e["duration"].get("unit") in DURATION_UNITS, f"{where}: duration unit {e['duration']}")


def duration_ok(d):
    return isinstance(d, dict) and d.get("unit") in DURATION_UNITS and formula_ok(d.get("value", 0))


for m in full_monsters:
    where = f"monster {m['id']}"
    for key in ("poisons", "diseases"):
        for p in m.get(key, []):
            check(isinstance(p.get("cure"), int) or (p.get("cure") is None and any(
                e.get("id") == "cured-only-after-curse-removed" for e in p.get("effects", []))),
                f"{where}: {key} cure {p.get('cure')!r} (number of consecutive saves)")
            check(bool(p.get("effects")), f"{where}: {key} without effects")
            if "onset" in p:
                check(duration_ok(p["onset"]), f"{where}: {key} onset {p['onset']!r}")
            if "frequency" in p:
                f = p["frequency"]
                check(isinstance(f, dict) and f.get("per") in {"round", "minute", "hour", "day", "week"}
                      and ("for" not in f or duration_ok(f["for"])), f"{where}: {key} frequency {f!r}")
    if "paralysis" in m:
        check(duration_ok(m["paralysis"].get("duration")), f"{where}: paralysis duration {m['paralysis'].get('duration')!r}")
    for sla_ in m.get("spellLikeAbilities", []):
        check(bool(USES.fullmatch(str(sla_["uses"]))), f"{where}: spell-like uses {sla_['uses']!r}")

for x in rogue_talents:
    for t in x.get("prerequisites", {}).get("rogueTalents", []):
        check(t in {y["id"] for y in rogue_talents}, f"rogue talent {x['id']}: prerequisite {t}")
    check("requires" not in x, f"rogue talent {x['id']}: requires (use prerequisites)")
for x in rage_powers:
    for t in x.get("prerequisites", {}).get("ragePowers", []):
        check(t in {y["id"] for y in rage_powers}, f"rage power {x['id']}: prerequisite {t}")
    check("requires" not in x, f"rage power {x['id']}: requires (use prerequisites)")

# rules: every formula is a formula
for path, f in [("abilityScores.modifier", rules["abilityScores"]["modifier"]),
                ("hitPoints.firstLevel", rules["hitPoints"]["firstLevel"]),
                ("hitPoints.laterLevels", rules["hitPoints"]["laterLevels"]),
                ("skills.ranksPerLevel", rules["skills"]["ranksPerLevel"]), ("skills.maxRanks", rules["skills"]["maxRanks"])] + \
        [(f"progressions.{k}.{n}", v) for k in ("bab", "saves") for n, v in rules["progressions"][k].items()]:
    check(formula_ok(f), f"rules {path}: {f!r} is not a formula")
for big, small in rules["smallWeaponDamage"].items():
    check(isinstance(small, int) or bool(DICE_ONLY.fullmatch(small)), f"rules smallWeaponDamage {big}: {small!r}")

# ---------------------------------------------------------------- shared vocabularies of effects
# A modifier's stat: an ability, a skill, a save or one of these. A new stat is added here, never a second spelling.
STATS = ABILITIES | SAVES | skill_ids | {
    "ac", "attack", "melee-attack", "next-attack", "cmd", "initiative", "speed", "saves", "weapon-damage",
    "ability-checks", "skill-checks", "str-dex-checks", "reactive-checks", "caster-level-check", "concentration",
    "critical-confirmation", "channel-dc", "chosen-school-dc", "chosen-skill", "chosen-special-attack-dc",
    "chosen-weapon-attack", "chosen-weapon-damage", "chosen-craft-or-profession", "chosen-roll", "illusion-spell-dc",
    "opposed-perception", "sight-perception", "ranged-attack-and-damage", "shield-ac", "target-save"}
KEBAB = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
for fn in sorted(os.listdir(D)):
    if not fn.endswith(".json"):
        continue
    for e, where in all_effects(load(fn), fn):
        if e.get("type") == "modifier":
            check(e.get("stat") in STATS, f"{where}: modifier stat {e.get('stat')!r} (add it to STATS if it is new)")
            check(e.get("bonusType") in BONUS_TYPES, f"{where}: bonus type {e.get('bonusType')!r}")
        if "when" in e:
            check(bool(KEBAB.fullmatch(e["when"])), f"{where}: when {e['when']!r} is not a kebab-case id")
        if e.get("type") == "immunity":
            check(e.get("stat") in IMMUNITIES, f"{where}: immunity {e.get('stat')!r}")
        if e.get("type") == "ability-damage":
            check(e.get("stat") in ABILITIES and formula_ok(e.get("value")), f"{where}: ability damage {e}")

# damage reduction: "amount/bypass", bypass ids joined by " or " ("5/good or silver"); "-" means nothing bypasses it
for m in full_monsters:
    for holder in (m, m.get("hybridForm") or {}):
        if holder.get("damageReduction") is not None:
            check(dr_ok(holder["damageReduction"]), f"monster {m['id']}: damage reduction {holder['damageReduction']!r}")
    for k in (m.get("constructionPoints") or {}).get("options", {}):
        check(bool(KEBAB.fullmatch(k)), f"monster {m['id']}: construction option {k!r} is not kebab-case")

# Section 15: every monster that comes from the Tome of Horrors carries its credit line
TOME_OF_HORRORS = {
    'Adherer',
    'Aerial Servant',
    'Amphisbaena',
    'Angel, Monadic Deva',
    'Angel, Movanic Deva',
    'Animal Lord',
    'Ascomid',
    'Atomie',
    'Aurumvorax',
    'Axe Beak',
    'Baphomet',
    'Basidirond',
    'Bat, Mobat',
    'Beetle, Slicer',
    'Blindheim',
    'Brownie',
    'Bunyip',
    'Carbuncle',
    'Caryatid Column',
    'Cave Fisher',
    'Crypt Thing',
    'Crystal Ooze',
    'Daemon, Ceustodaemon (Guardian Daemon)',
    'Daemon, Derghodaemon',
    'Daemon, Guardian',
    'Daemon, Hydrodaemon',
    'Daemon, Piscodaemon',
    'Dark Creeper',
    'Dark Stalker',
    'Death Dog',
    'Death Worm',
    'Decapus',
    'Demodand, Shaggy',
    'Demodand, Slimy',
    'Demodand, Tarry',
    'Demon Lord, Kostchtchie',
    'Demon Lord, Pazuzu',
    'Demon, Nabasu',
    'Demon, Shadow',
    'Dire Corby',
    'Disenchanter',
    'Dracolisk',
    'Dragon Horse',
    'Dragon, Faerie',
    'Dust Digger',
    "Executioner's Hood",
    'Flail Snail',
    'Flind and Flindbar',
    'Flumph',
    'Foo Creature',
    'Forlarren',
    'Froghemoth',
    'Genie, Marid',
    'Giant Slug',
    'Giant, Wood',
    'Gloomwing',
    'Grippli',
    'Gryph',
    'Hangman Tree',
    'Hippocampus',
    'Huecuva',
    'Ice Golem',
    'Iron Cobra',
    'Jackalwere',
    'Jubilex',
    'Kamadan',
    'Kech',
    'Kelpie',
    'Korred',
    'Leprechaun',
    'Lurker Above',
    'Magma ooze',
    'Marid',
    'Mihstu',
    'Mite',
    'Mongrelman',
    'Moon Dog',
    'Muckdweller',
    'Nabasu Demon',
    'Necrophidius',
    'Nereid',
    'Pech',
    'Phycomid',
    'Poltergeist',
    'Quickling',
    'Quickwood',
    'Rot Grub',
    'Russet Mold',
    'Sandman',
    'Scarecrow',
    'Shadow Demon',
    'Skulk',
    'Slime Mold',
    'Slithering Tracker',
    'Soul Eater',
    'Spriggan',
    'Tenebrous Worm',
    'Tentamort',
    'Tick, Giant & Dragon',
    'Trapper',
    'Troll, Ice',
    'Troll, Rock',
    'Vegepygmy',
    "Wolf-In-Sheep's-Clothing",
    'Wood Golem',
    'Yellow Musk Creeper',
    'Yellow Musk Zombie',
    'Yeti',
    'Zombie, Juju',
}
credits = {}
for src in sources["sources"]:
    credits.update(src.get("section15ByMonster", {}))
for mid in credits:
    check(mid in {m["id"] for m in monsters}, f"sources: section15ByMonster names {mid}, not in monsters.json")
for m in monsters:
    en = m["name"]["en"].lower()
    if any(en == n.lower() or en == n.lower().split(" (")[0] for n in TOME_OF_HORRORS):
        check(m["id"] in credits, f"monster {m['id']}: Tome of Horrors creature without its Section 15 line in sources.json")
for src in sources["sources"]:
    check("section15" in src, f"source {src['id']}: section15 missing (null for house rules)")


# ---------------------------------------------------------------- hex dungeon (house rules)
dungeon = load("dungeon.json")
check(dungeon["source"] in source_ids, "dungeon: source")
EVENT_TYPES = {"encounter", "treasure", "trap", "chance-encounter", "mishap"}
check(set(dungeon["events"]["weights"]) == EVENT_TYPES, f"dungeon: event weights {sorted(dungeon['events']['weights'])}")
check(all(isinstance(w, int) and w > 0 for w in dungeon["events"]["weights"].values()), "dungeon: event weights are positive")
for path, f in [("floor.cells", dungeon["floor"]["cells"]), ("floor.restOnDescent", dungeon["floor"]["restOnDescent"]),
                ("encounter.zones.count", dungeon["encounter"]["zones"]["count"]), ("treasure.coinsCp", dungeon["treasure"]["coinsCp"])] + \
        [(f"cells.lights.{l['id']}", l["weight"]) for l in dungeon["cells"]["lights"]]:
    check(formula_ok(f), f"dungeon {path}: {f!r} is not a number or formula")
check(isinstance(dungeon["floor"]["lastFloor"], int), "dungeon: lastFloor")
check(isinstance(dungeon["floor"].get("roundsPerMove"), int) and dungeon["floor"]["roundsPerMove"] >= 0, "dungeon: floor.roundsPerMove must be a whole number of rounds")
cp = dungeon["companion"]
check(set(cp["tactics"]) <= tactics, f"dungeon: companion tactics {cp['tactics']}")
for k in ("defaultTactic", "defaultClass"):
    check(set(cp[k]) == {"fighter", "rogue", "cleric", "wizard"}, f"dungeon: companion.{k} covers the MVP classes")
check(set(cp["defaultTactic"].values()) <= set(cp["tactics"]), "dungeon: companion.defaultTactic")
check(set(cp["defaultClass"].values()) <= {"fighter", "rogue", "cleric", "wizard"}, "dungeon: companion.defaultClass")
check(all(isinstance(p, str) and p for p in cp["personalities"]), "dungeon: companion.personalities")
check(isinstance(cp["recoverHp"], int) and cp["recoverHp"] > 0, "dungeon: companion.recoverHp")
cb = dungeon["combat"]
for k in ("startDistance", "rangedStartDistance"):
    check(formula_ok(cb[k]), f"dungeon combat.{k}: {cb[k]!r} is not a number or formula")
check(all(isinstance(cb[k], int) and cb[k] > 0 for k in ("escapeDistance", "maxRounds")), "dungeon: combat escapeDistance and maxRounds")
check(isinstance(cb.get("deathAt"), int) and cb["deathAt"] < 0, "dungeon: combat.deathAt must be a negative whole number")
en = dungeon["encounter"]
DIFFICULTIES = ["easy", "average", "challenging", "hard", "epic"]
check([d["id"] for d in en["difficulties"]] == DIFFICULTIES, "dungeon: encounter.difficulties from easy to epic")
check(all(isinstance(d["crOffset"], int) for d in en["difficulties"]), "dungeon: encounter.difficulties crOffset")
check([x["cr"] for x in en["crXp"]][:6] == ["1/8", "1/6", "1/4", "1/3", "1/2", "1"], "dungeon: encounter.crXp starts 1/8 ... 1")
check(all(isinstance(x["xp"], int) for x in en["crXp"]) and [x["xp"] for x in en["crXp"]] == sorted(x["xp"] for x in en["crXp"]), "dungeon: encounter.crXp xp grows")
check({str(m["cr"]) for m in monsters if m.get("detail") == "full"} <= {x["cr"] for x in en["crXp"]}, "dungeon: encounter.crXp covers every CR of the monsters")
check(all(m["xp"] == next(x["xp"] for x in en["crXp"] if x["cr"] == str(m["cr"])) for m in monsters if m.get("detail") == "full"), "dungeon: monster xp matches encounter.crXp")
zn = en["zones"]
check(all(set(r["weights"]) <= set(DIFFICULTIES) and all(isinstance(w, int) and w >= 0 for w in r["weights"].values()) for r in zn["rings"]), "dungeon: encounter.zones.rings weights")
check([r["closeness"] for r in zn["rings"]] == sorted(r["closeness"] for r in zn["rings"]) and zn["rings"][0]["closeness"] == 0, "dungeon: encounter.zones.rings from closeness 0")
check(all(zn[k] in DIFFICULTIES for k in ("lair", "climax", "wandering")), "dungeon: encounter.zones lair, climax, wandering")
check(all(isinstance(zn[k], int) and 0 <= zn[k] for k in ("climaxAfter", "wanderingChance", "soloEasierChance")), "dungeon: encounter.zones numbers")
ap = en["apl"]
check(all(isinstance(ap[k], int) for k in ("smallParty", "adjustSmall", "largeParty", "adjustLarge")), "dungeon: encounter.apl")
check(isinstance(en["maxCreatures"], int) and 0 < en["minFill"] <= 1, "dungeon: encounter.maxCreatures and minFill")
for mid in dungeon["encounter"]["excludedCreatures"]:
    check(mid in {m["id"] for m in monsters}, f"dungeon: excluded creature {mid} not in monsters.json")
for t in dungeon["treasure"]["items"]:
    check(t["id"] in items and 0 < t["chance"] <= 100, f"dungeon: treasure item {t}")
def check_skill_check(c, where, outcome=False):
    """A skill check outside a fight (dungeon.json skillChecks): skills or abilities, a dc formula, who tries."""
    keys = {"skills", "dc", "by"} | ({"outcome"} if outcome else set())
    check(isinstance(c, dict) and set(c) <= keys and {"skills", "dc", "by"} <= set(c), f"{where}: check keys {sorted(c) if isinstance(c, dict) else c}")
    check(bool(c.get("skills")) and all(x in skill_ids or x in ABILITIES for x in c.get("skills", [])), f"{where}: check skills {c.get('skills')}")
    check(formula_ok(c.get("dc")), f"{where}: check dc {c.get('dc')!r}")
    check(c.get("by") in {"party", "hero"}, f"{where}: check by {c.get('by')!r} (party or hero)")
    if "outcome" in c:
        check(c["outcome"] in {"negates", "half"}, f"{where}: check outcome {c['outcome']!r}")

def check_dungeon_effects(effects, where):
    for e in effects:
        if e["type"] == "damage":
            check(e["damageType"] in DAMAGE_TYPES and bool(DICE_ONLY.fullmatch(e["dice"]))
                  and all(formula_ok(e[k]) for k in ("diceCount", "bonus") if k in e), f"{where}: damage {e}")
        elif e["type"] == "heal":
            check(bool(DICE_ONLY.fullmatch(e["dice"])), f"{where}: heal {e}")
        elif e["type"] == "rule":
            check(e.get("id") == "lose-coins" and formula_ok(e["value"]), f"{where}: rule {e} (the engine knows lose-coins)")
        else:
            check(False, f"{where}: effect {e['type']} is not handled by the dungeon engine")

chest = dungeon["treasure"]["lockedChest"]
check(0 < chest["chance"] <= 100 and isinstance(chest["text"], str) and formula_ok(chest["coinsCp"]), "dungeon: treasure.lockedChest")
check_skill_check(chest["check"], "dungeon treasure.lockedChest")
for t in chest["items"]:
    check(t["id"] in items and 0 < t["chance"] <= 100, f"dungeon: locked chest item {t}")
for kind in ("traps", "mishaps"):
    ids = [x["id"] for x in dungeon[kind]]
    check(len(ids) == len(set(ids)), f"dungeon: duplicate {kind} ids")
    for x in dungeon[kind]:
        where = f"dungeon {kind[:-1]} {x['id']}"
        check(bool(KEBAB.fullmatch(x["id"])) and set(x["name"]) == {"en", "it"}, f"{where}: id or name")
        if kind == "traps":
            check_skill_check(x["spot"], f"{where} spot")
            d = x["disarm"]
            check_skill_check(d["check"], f"{where} disarm")
            check(formula_ok(d["xp"]) and isinstance(d["springsOnFailureBy"], int) and d["springsOnFailureBy"] > 0, f"{where}: disarm xp and springsOnFailureBy")
            check("save" in x, f"{where}: a trap that goes off has a save")
        else:
            check(not ("save" in x and "check" in x), f"{where}: a mishap has a save or a check, not both")
            if "check" in x:
                check_skill_check(x["check"], where, outcome=True)
        if "save" in x:
            check(x["save"]["type"] in SAVES and formula_ok(x["save"]["dc"]) and x["save"]["outcome"] in {"negates", "half"},
                  f"{where}: save {x['save']}")
        check(not any(e["type"] == "heal" for e in x["effects"]), f"{where}: no heal in a trap or mishap")
        check_dungeon_effects(x["effects"], where)
ce = dungeon["chanceEncounters"]
check(all(bool(KEBAB.fullmatch(c["id"])) and set(c["name"]) == {"en", "it"} for c in ce["creatures"]), "dungeon: chance encounter ids")
check(set(ce["attitudes"]) == {"friendly", "indifferent", "unfriendly"}, "dungeon: chance encounter attitudes")
check(set(ce["improve"]) == {"indifferent", "unfriendly"}, "dungeon: chanceEncounters.improve covers indifferent and unfriendly")
for att, c in ce["improve"].items():
    check_skill_check(c, f"dungeon chanceEncounters.improve.{att}")
check_dungeon_effects(ce["friendly"]["effects"], "dungeon friendly strangers")
check_skill_check(ce["friendly"]["bonus"]["check"], "dungeon friendly bonus")
check_dungeon_effects(ce["friendly"]["bonus"]["effects"], "dungeon friendly bonus")
check_dungeon_effects(ce["unfriendly"]["effects"], "dungeon unfriendly strangers")
check(all(isinstance(t, str) and t for t in dungeon["cells"]["terrains"]), "dungeon: terrains")
lobby = dungeon["lobby"]
for key in ("newDungeonDepth", "maxSpellLevel", "casterLevel", "costCp"):
    v = lobby["rest"][key] if key == "costCp" else lobby["spellItems"][key] if key in lobby["spellItems"] else lobby[key]
    check(formula_ok(v), f"dungeon lobby: {key} {v!r} is not a formula")
check({m["sells"] for m in lobby["merchants"]} == {"potion", "scroll", "magic-item"}
      and len({m["id"] for m in lobby["merchants"]}) == len(lobby["merchants"]), "dungeon lobby: merchants")
price_rows = {r["id"]: r for r in mag["priceTable"]}
mi_ids = [x["id"] for x in lobby["magicItems"]]
check(len(mi_ids) == len(set(mi_ids)) and not set(mi_ids) & (set(items) | set(mat_ids)), "dungeon lobby: magic item ids")
for x in lobby["magicItems"]:
    where = f"dungeon lobby magic item {x['id']}"
    check(KEBAB.fullmatch(x["id"]) and x["name"].get("en") and x["name"].get("it"), f"{where}: id or name")
    check(x["slot"] in lobby["slots"] and x.get("appliesTo", "weapon") in {"weapon", "armor"}
          and x.get("appliesTo", x["slot"]) == x["slot"], f"{where}: slot {x['slot']}")
    check(isinstance(x["minLevel"], int) and 1 <= x["minLevel"] <= 20, f"{where}: minLevel")
    row = price_rows.get(x["pricing"])
    check(row is not None and evaluate(row["basePrice"], bonus=x["bonus"]) == x["costCp"],
          f"{where}: costCp {x['costCp']} differs from the {x['pricing']} price for +{x['bonus']}")
    for e in x["effects"]:
        check(e["type"] == "modifier" and e["stat"] in STATS and e["bonusType"] in BONUS_TYPES and isinstance(e["value"], int),
              f"{where}: effect {e}")
check(all(isinstance(n, int) and n > 0 for n in lobby["slots"].values()), "dungeon lobby: slots")
sl = lobby["spellLearning"]
check_skill_check(sl["check"], "dungeon lobby spellLearning")
check(formula_ok(sl["writingCostCp"]) and formula_ok(sl["teacher"]["feeCp"]) and set(sl["teacher"]["name"]) == {"en", "it"}, "dungeon lobby: spellLearning costs and teacher")

# ---------------------------------------------------------------- English only (name.it is the one exception)
ITALIAN = re.compile(
    r"\b(di|del|della|delle|dei|degli|il|gli|una|che|ogni|livello|livelli|esagoni|alleati|nemici|bersaglio|"
    r"contro|mischia|distanza|tutti|più|è|nella|sulla|talento|talenti|abilita|incantesimo|incantesimi|danno|danni|"
    r"tempra|riflessi|volonta|furtivita|percezione|piccola|grande|scudo|armatura|armi|attacco|privilegi|caratteristica|"
    r"razziale|modificatore|condizione|regola|chierico|mago|stregone|ladro|guerriero|paladino|druido|bardo|barbaro|"
    r"monaco|giorno|giorni|round|minuti|ore|tipo|nome|fonte|scheda|mostri|tiro|salvezza|velocita|nuotare|volare|"
    r"scalare|esterno|umanoide|parassita|folletto|vegetale|costrutto|melma|veleno|paura|sonno|fuoco|freddo|acido)\b")
ALLOWED_EN = {"round"}
ITALIAN_ABBR = re.compile(r"\b(TS|PF|CD|CA|GS|DV|PE|BMC|DMC|RI)\b")


def english_only(x, path):
    if isinstance(x, dict):
        for k, v in x.items():
            if ITALIAN.search(k.replace("-", " ")):
                errors.append(f"{path}: Italian key {k}")
            if k in ("it", "section15", "section15ByMonster"):
                continue
            english_only(v, f"{path}.{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            english_only(v, f"{path}[{i}]")
    elif isinstance(x, str):
        words = ({w for w in ITALIAN.findall(x.replace("-", " ").lower())} - ALLOWED_EN) | set(ITALIAN_ABBR.findall(x))
        if words:
            errors.append(f"{path}: Italian term(s) {sorted(words)} in {x[:60]!r}")


for fn in sorted(os.listdir(D)):
    if fn.endswith(".json"):
        english_only(load(fn), fn)

if errors:
    print(f"{len(errors)} errors:")
    for e in errors[:200]:
        print(" -", e)
    sys.exit(1)
print(f"All good: {len(skills)} skills, {len(races)} races, {len(classes)} classes, {len(equipment)} items, {len(kits)} kits, "
      f"{len(feats)} feats {types}, {len(domains['domains'])} domains, {len(bloodlines)} bloodlines, {len(schools)} schools, "
      f"{len(rage_powers)} rage powers, {len(rogue_talents)} rogue talents, {len(companions['companions'])} companions, "
      f"{len(familiars['familiars'])} familiars, {len(spells)} spells ({len(full_spells)} full), {len(conditions)} conditions, "
      f"{len(monsters)} monsters ({len(full_monsters)} full), {len(templates)} templates, {len(mund['dcTable'])} Craft DCs, "
      f"{len(mag['itemTypes'])} magic item types, "
      f"{len(materials['materials'])} materials")
