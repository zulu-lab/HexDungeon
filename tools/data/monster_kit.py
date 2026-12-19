"""Helpers for adding verified monster records to data/monsters.json.

Each batch is a small script that imports these helpers, declares records with monster(...) and calls save().
Every record must match its index entry (CR and type); a CR or type that the page corrects is declared with index_cr
or index_type. new_entry() adds an entry the index lacks (e.g. one per mephit type, replacing the generic one) and
bestiary_feat() adds a Bestiary feat to feats.json when a record uses it.
Distances are in hexes (1 hex = 5 ft). Floors: from the CR rounded up to that value + 2 (minimum 1).

save() normalises every record in the file (normalize_monster), so batches written in the older style still give
the current format:
- attack damage is dice ("1d6+2"), a whole number for fixed damage, or null; a word such as "entangled" moves to
  `special`, a damage type written after the dice ("1d6 electricity") moves to `damageType`;
- attack types are melee, ranged, melee-touch, ranged-touch, swarm ("touch" becomes melee-touch);
- `speed` holds only hexes: the flight class moves to `flyManeuverability`;
- defenses are ids, with a value written as id:value ("channel-resistance +2" becomes "channel-resistance:2");
  a condition in brackets moves to specialAbilities ("fast healing: only underwater");
- immunities are ids, with a limit written as id:qualifier ("petrification:cockatrice");
- extra damage in `special` ("1d6 fire", "1d4 acid and grab") moves to `extraDamage`
  ([{"dice": "1d4", "damageType": "acid"}]) and ability damage ("1d6 Str damage", "1d6 Con drain") to `abilityDamage`,
  with the keys of the ability-damage primitive ([{"stat": "con", "value": "1d6", "drain": true}]); the rest stays in
  `special` ("grab");
- damage reduction is "amount/bypass" with kebab-case bypass ids ("5/cold-iron", "5/good or silver");
- keys of option tables are kebab-case ("additional-attack");
- poisons, diseases and paralysis use structured durations like spells: "1d4+1 rounds" becomes
  {"unit": "rounds", "value": "1d4+1"}, "1/round for 6 rounds" becomes {"per": "round", "for": {...}}, "1 save" and
  "2 consecutive saves" become the number of consecutive saves; the effect text stays in `effect` and its ability
  damage or condition is added in `effects` with the primitives;
- spell-like ability uses are "at-will", "constant" or "N/period";
- a breath weapon written in `specialAttacks` ("breath weapon: 2-hex cone, once every 2d4 rounds, 2d6 fire, Reflex DC 14
  half") moves to the structured `breathWeapon`: {"recharge": duration, "forms": [form]}, where a form is
  {"shape": "cone" or "line", "length": hexes, "damage", "damageType", "save": {"type", "dc", "onSave"}} plus
  `onFail` effects (a condition that the save negates).
"""
import json
import math
import os
import re
from fractions import Fraction

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "monsters.json")
XP_BY_CR = {"1/8": 50, "1/6": 65, "1/4": 100, "1/3": 135, "1/2": 200, "1": 400, "2": 600, "3": 800, "4": 1200, "5": 1600}
DARKVISION = {"darkvision": 12}
LOW_LIGHT_SCENT = {"lowLightVision": True, "scent": True}
UNDEAD = {"immunities": ["undead-traits"]}
RECORDS = {}
NEW_ENTRIES = {}  # id -> (English name, id of the index entry it replaces or None)
FEATS = []
FEATS_PATH = os.path.join(os.path.dirname(PATH), "feats.json")


DICE = re.compile(r"\d+d\d+([+-]\d+)?")
DEFENSE_ALIASES = {"+2 deflection to AC and +2 resistance on saves against evil": "protection-from-evil"}
IMMUNITY_ALIASES = {"cockatrice-petrification": "petrification:cockatrice"}
ENERGY = "acid|cold|electricity|fire|sonic|force|negative-energy|positive-energy"
DAMAGE_TYPES = set(ENERGY.split("|")) | {"bludgeoning", "piercing", "slashing", "precision", "nonlethal"}
EXTRA_PART = re.compile(rf"(?:plus\s+)?(\d+d\d+(?:[+-]\d+)?)\s+({ENERGY})")
ABILITY_PART = re.compile(r"(?:plus\s+)?(\d+d\d+|\d+)\s+(str|dex|con|int|wis|cha)\s+(damage|drain)", re.I)


def normalize_attack(a):
    a = dict(a)
    if a.get("type") == "touch":
        a["type"] = "melee-touch"
    if "range" in a and "maxRange" not in a:
        a["maxRange"] = a.pop("range")
    d = a.get("damage")
    if isinstance(d, str):
        d = d.strip()
        head, _, rest = d.partition(" ")
        if DICE.fullmatch(d):
            pass
        elif d.isdigit():
            a["damage"] = int(d)
        elif DICE.fullmatch(head) and rest.replace(" ", "-") in DAMAGE_TYPES:
            a["damage"], a["damageType"] = head, rest.replace(" ", "-")
        else:
            a["damage"] = None
            if d != "none":
                a["special"] = f"{d}; {a['special']}" if a.get("special") else d
    for e in [e for e in a.get("effects", []) if e.get("type") == "ability-damage"]:
        a.setdefault("abilityDamage", []).append({"stat": e["stat"], "value": e["value"]})
        a["effects"].remove(e)
    if a.get("effects") == []:
        del a["effects"]
    # older form {"dice", "ability"}: the same keys as the ability-damage primitive
    a["abilityDamage"] = [{"stat": x["ability"], "value": x["dice"], **({"drain": True} if x.get("drain") else {})}
                          if "ability" in x else x for x in a.get("abilityDamage", [])] or None
    if a["abilityDamage"] is None:
        del a["abilityDamage"]
    if isinstance(a.get("special"), str):
        rest = []
        for part in re.split(r"\s+and\s+|;\s*", a["special"].strip()):
            e, ab = EXTRA_PART.fullmatch(part), ABILITY_PART.fullmatch(part)
            if e:
                a.setdefault("extraDamage", []).append({"dice": e.group(1), "damageType": e.group(2)})
            elif ab:
                dmg = {"stat": ab.group(2).lower(), "value": int(ab.group(1)) if ab.group(1).isdigit() else ab.group(1)}
                if ab.group(3).lower() == "drain":
                    dmg["drain"] = True
                a.setdefault("abilityDamage", []).append(dmg)
            else:
                rest.append(part)
        if len(rest) < len(re.split(r"\s+and\s+|;\s*", a["special"].strip())):
            if rest:
                a["special"] = " and ".join(rest)
            else:
                del a["special"]
    return a


def normalize_defense(d, m=None):
    """A condition in brackets ("fast healing 2 (only underwater)") moves to specialAbilities."""
    if not isinstance(d, str):
        return d
    d = DEFENSE_ALIASES.get(d, d)
    cond = re.fullmatch(r"(.+?)\s*\((.+)\)", d)
    if cond and m is not None:
        d, note = cond.group(1), f"{re.sub(r'\s+\+?\d+$', '', cond.group(1))}: {cond.group(2)}"
        if note not in m.setdefault("specialAbilities", []):
            m["specialAbilities"].append(note)
    m = re.fullmatch(r"([a-z][a-z -]*?)\s+\+?(\d+)", d)
    return f"{m.group(1).replace(' ', '-')}:{m.group(2)}" if m else d


UNITS = {"round": "rounds", "minute": "minutes", "hour": "hours", "day": "days", "week": "weeks"}
AMOUNT = r"(\d+d\d+(?:[+-]\d+)?|\d+)"
ABILITY = {"Str": "str", "Dex": "dex", "Con": "con", "Int": "int", "Wis": "wis", "Cha": "cha"}


def amount(x):
    return int(x) if x.isdigit() else x


def duration(text):
    """"1d4+1 rounds" -> {"unit": "rounds", "value": "1d4+1"}; anything else is returned unchanged."""
    if not isinstance(text, str):
        return text
    m = re.fullmatch(AMOUNT + r"\s+(round|minute|hour|day|week)s?", text.strip())
    return {"unit": UNITS[m.group(2)], "value": amount(m.group(1))} if m else text


def frequency(text):
    if not isinstance(text, str):
        return text
    m = re.fullmatch(r"1/(round|minute|hour|day|week)(?:\s+for\s+(.+))?", text.strip())
    if not m:
        return text
    f = {"per": m.group(1)}
    if m.group(2):
        f["for"] = duration(m.group(2))
    return f


def affliction_effects(text):
    effects = [{"type": "ability-damage", "stat": ABILITY[a], "value": amount(n)}
               for n, a in re.findall(AMOUNT + r"\s+(Str|Dex|Con|Int|Wis|Cha)\b", text)]
    m = re.match(r"(asleep|unconscious|paralyzed|nauseated|sickened|staggered|confused) for " + AMOUNT +
                 r"\s+(round|minute|hour|day)s?", text)
    if m:
        effects.append({"type": "condition", "id": m.group(1), "duration": duration(f"{m.group(2)} {m.group(3)}")})
    return effects


def normalize_affliction(p):
    curse = False
    if isinstance(p.get("cure"), str):
        m = re.fullmatch(r"(\d+)\s+(?:consecutive\s+)?saves?", p["cure"].strip())
        if m:
            p["cure"] = int(m.group(1))
        elif "curse" in p["cure"]:
            # mummy rot: no number of saves ends it until the curse is lifted
            p["cure"] = None
            curse = True
    for key, fn in (("onset", duration), ("frequency", frequency), ("duration", duration)):
        if key in p:
            p[key] = fn(p[key])
    if isinstance(p.get("effect"), str) and "effects" not in p:
        effects = affliction_effects(p["effect"])
        if effects:
            p["effects"] = effects
    if curse:
        p.setdefault("effects", []).append({"type": "rule", "id": "cured-only-after-curse-removed"})
    return p


BREATH = re.compile(r"breath weapon:\s*(.+)", re.I)
SAVE_NAMES = {"Reflex": "reflex", "Fortitude": "fortitude", "Will": "will"}


def parse_breath(text):
    """The older prose form of a breath weapon -> {"recharge", "forms"}; None if the text is not understood."""
    m = BREATH.fullmatch(text.strip())
    if not m:
        return None
    t = m.group(1)
    shape = re.search(r"(\d+)-hex (cone|line)", t)
    recharge = re.search(r"every (\d+d\d+|\d+) rounds", t)
    damage = re.search(r"(\d+d\d+(?:[+-]\d+)?) (" + "|".join(sorted(DAMAGE_TYPES)) + r")\b", t)
    save = re.search(r"(Reflex|Fortitude|Will) DC (\d+) (half|negates)", t)
    if not (shape and recharge and damage and save):
        return None
    form = {"shape": shape.group(2), "length": int(shape.group(1)), "damage": damage.group(1),
            "damageType": damage.group(2),
            "save": {"type": SAVE_NAMES[save.group(1)], "dc": int(save.group(2)), "onSave": save.group(3)}}
    cond = re.search(r"plus (\w+) for " + AMOUNT + r" (round|minute)s?", t)
    if cond:
        form["onFail"] = [{"type": "condition", "id": cond.group(1),
                           "duration": duration(f"{cond.group(2)} {cond.group(3)}")}]
    return {"recharge": duration(f"{recharge.group(1)} rounds"), "forms": [form]}


def breath_form(shape, length, save, dc, damage=None, damage_type=None, on_save="half", on_fail=None):
    """One form of a breath weapon: breath_form("line", 6, "reflex", 13, "2d6", "acid")."""
    f = {"shape": shape, "length": length, "damage": damage}
    if damage_type:
        f["damageType"] = damage_type
    f["save"] = {"type": save, "dc": dc, "onSave": on_save}
    if on_fail:
        f["onFail"] = on_fail
    return f


def normalize_attacks(lst):
    return [normalize_attacks(x) if isinstance(x, list) else normalize_attack(x) for x in lst]


def normalize_monster(m):
    for holder in (m, m.get("hybridForm") or {}):
        for key in ("attacks", "alternateAttacks"):
            if key in holder:
                holder[key] = normalize_attacks(holder[key])
    speed = m.get("speed")
    if isinstance(speed, dict) and "maneuverability" in speed:
        m["flyManeuverability"] = speed.pop("maneuverability")
    if "defenses" in m:
        m["defenses"] = [normalize_defense(d, m) for d in m["defenses"]]
    for key in ("poisons", "diseases"):
        for p in m.get(key, []):
            normalize_affliction(p)
    if isinstance(m.get("paralysis"), dict):
        normalize_affliction(m["paralysis"])
    for sla_ in m.get("spellLikeAbilities", []):
        if sla_.get("uses") == "at will":
            sla_["uses"] = "at-will"
    if "immunities" in m:
        m["immunities"] = [IMMUNITY_ALIASES.get(i, i) for i in m["immunities"]]
    for sa in list(m.get("specialAttacks", [])):
        bw = parse_breath(sa) if isinstance(sa, str) else None  # a rerun of an older batch brings the prose back
        if bw:
            m["breathWeapon"] = bw
            m["specialAttacks"].remove(sa)
    if m.get("specialAttacks") == []:
        del m["specialAttacks"]
    for holder in (m, m.get("hybridForm") or {}):
        if isinstance(holder.get("damageReduction"), str):
            amount, _, bypass = holder["damageReduction"].partition("/")
            bypass = " or ".join(w.strip().replace(" ", "-") for w in bypass.split(" or "))
            holder["damageReduction"] = f"{amount.strip()}/{bypass}"
    for holder in (m.get("constructionPoints") or {},):
        if isinstance(holder.get("options"), dict):
            holder["options"] = {k.replace(" ", "-"): v for k, v in holder["options"].items()}
    return m


def floors(cr):
    c = max(1, math.ceil(Fraction(cr)))
    return [c, c + 2]


def atk(name, type_, bonus, damage, crit=(20, 2), range_increment=None, **extra):
    a = {"name": name, "type": type_, "bonus": bonus, "damage": damage, "critical": {"from": crit[0], "x": crit[1]}}
    if range_increment:
        a["rangeIncrement"] = range_increment
    a.update(extra)
    return a


def plus(dice, damage_type):
    """Extra damage on a hit: atk(..., extraDamage=[plus("1d6", "fire")])."""
    return {"dice": dice, "damageType": damage_type}


def ability_damage(dice, ability, drain=False):
    """Ability damage or drain on a hit: atk(..., abilityDamage=[ability_damage("1d6", "con", drain=True)])."""
    d = {"stat": ability, "value": dice}
    if drain:
        d["drain"] = True
    return d


def abilities(str_, dex, con, int_, wis, cha):
    return {"str": str_, "dex": dex, "con": con, "int": int_, "wis": wis, "cha": cha}


def sla(spell, uses, caster_level, dc=None, **extra):
    s = {"spell": spell, "uses": uses, "casterLevel": caster_level}
    if dc:
        s["dc"] = dc
    s.update(extra)
    return s


def monster(id_, cr, size, type_, alignment, initiative, senses, perception, ac, hp, saves, speed, attacks, ability_scores,
            bab, cmb, cmd, feats=(), skills=None, tactic="aggressive", subtypes=(), index_cr=None, index_type=None, **extra):
    r = {"cr": cr, "type": type_, "size": size, "subtypes": list(subtypes), "alignment": alignment,
         "initiative": initiative, "senses": senses, "perception": perception,
         "ac": dict(zip(["normal", "touch", "flatFooted"], ac)), "hp": {"dice": hp[0], "average": hp[1]},
         "saves": dict(zip(["fortitude", "reflex", "will"], saves)), "speed": speed, "attacks": attacks,
         "abilityScores": ability_scores, "bab": bab, "cmb": cmb, "cmd": cmd, "feats": list(feats),
         "skills": skills or {}, "tactic": tactic, "floors": floors(cr)}
    r.update(extra)
    RECORDS[id_] = (r, index_cr, index_type)


def new_entry(id_, name_en, replaces=None):
    """Add an index entry that the Bestiary index lacks, optionally replacing a generic one."""
    NEW_ENTRIES[id_] = (name_en, replaces)


def bestiary_feat(id_, name_en, name_it, types, prerequisites, benefit, **extra):
    t = {"id": id_, "name": {"en": name_en, "it": name_it}, "types": types, "source": "pf1-bestiary",
         "prerequisites": prerequisites, "benefit": benefit}
    t.update(extra)
    FEATS.append(t)


def _save_feats():
    with open(FEATS_PATH, encoding="utf-8") as f:
        feats = json.load(f)
    known = {t["id"] for t in feats}
    added = [t for t in FEATS if t["id"] not in known]
    if added:
        feats.extend(added)
        with open(FEATS_PATH, "w", encoding="utf-8") as f:
            json.dump(feats, f, ensure_ascii=False, indent=2)
            f.write("\n")
        print(f"feats: +{len(added)} ({', '.join(t['id'] for t in added)})")


def _apply_new_entries(data):
    monsters = data["monsters"]
    for id_, (name_en, replaces) in NEW_ENTRIES.items():
        if any(m["id"] == id_ for m in monsters):
            continue
        r = RECORDS[id_][0]
        entry = {"id": id_, "name": {"en": name_en, "it": None}, "cr": r["cr"], "xp": XP_BY_CR[r["cr"]], "type": r["type"],
                 "source": "pf1-bestiary", "verified": False, "detail": "index"}
        pos = next((i for i, m in enumerate(monsters) if m["id"] == replaces), None)
        monsters.insert(len(monsters) if pos is None else pos, entry)
    gone = {rep for _, rep in NEW_ENTRIES.values() if rep}
    data["monsters"] = [m for m in monsters if m["id"] not in gone]


def save():
    _save_feats()
    with open(PATH, encoding="utf-8") as f:
        data = json.load(f)
    _apply_new_entries(data)
    by_id = {m["id"]: m for m in data["monsters"]}
    for id_, (r, index_cr, index_type) in RECORDS.items():
        m = by_id.get(id_)
        if m is None:
            raise SystemExit(f"{id_}: not in the index")
        expected_cr, expected_type = index_cr or r["cr"], index_type or r["type"]
        if (m["cr"], m["type"]) not in ((expected_cr, expected_type), (r["cr"], r["type"])):  # a rerun finds it corrected
            raise SystemExit(f"{id_}: index says CR {m['cr']} {m['type']}, record expects CR {expected_cr} {expected_type}")
        m["cr"], m["xp"], m["type"] = r["cr"], XP_BY_CR[r["cr"]], r["type"]
        m["verified"], m["detail"] = True, "full"
        m.update({k: v for k, v in r.items() if k not in ("cr", "type")})
    for m in data["monsters"]:
        normalize_monster(m)
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    full = sum(m["detail"] == "full" for m in data["monsters"])
    print(f"monsters: {len(data['monsters'])}, full records: {full} (+{len(RECORDS)} in this batch)")
