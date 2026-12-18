"""Helpers for adding verified monster records to data/monsters.json.

Each batch is a small script that imports these helpers, declares records with monster(...) and calls save().
Every record must match its index entry (CR and type); a CR that the page corrects is declared with index_cr.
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
- poisons, diseases and paralysis use structured durations like spells: "1d4+1 rounds" becomes
  {"unit": "rounds", "value": "1d4+1"}, "1/round for 6 rounds" becomes {"per": "round", "for": {...}}, "1 save" and
  "2 consecutive saves" become the number of consecutive saves; the effect text stays in `effect` and its ability
  damage or condition is added in `effects` with the primitives;
- spell-like ability uses are "at-will", "constant" or "N/period";
- extra damage written in an attack's `special` ("1d6 acid and paralysis") moves to `extraDamage`
  ([{"dice": "1d6", "damageType": "acid"}]), ability damage ("1d6 Str damage") to `effects`.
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


DICE = re.compile(r"\d+d\d+([+-]\d+)?")
DEFENSE_ALIASES = {"+2 deflection to AC and +2 resistance on saves against evil": "protection-from-evil"}
IMMUNITY_ALIASES = {"cockatrice-petrification": "petrification:cockatrice"}


DAMAGE_TYPES = ("acid", "cold", "electricity", "fire", "sonic", "force", "negative-energy", "positive-energy")


def split_special(a):
    """Extra damage or ability damage written in `special` moves to `extraDamage` or `effects`."""
    sp = a.get("special")
    if not isinstance(sp, str):
        return
    m = re.match(r"(\d+d\d+(?:[+-]\d+)?)\s+(" + "|".join(DAMAGE_TYPES) + r")\b(?:\s+and\s+(.+))?$", sp)
    if m:
        a.setdefault("extraDamage", []).append({"dice": m.group(1), "damageType": m.group(2)})
    else:
        m = re.match(r"(\d+d\d+|\d+)\s+(Str|Dex|Con|Int|Wis|Cha)\s+damage(?:\s+and\s+(.+))?$", sp)
        if not m:
            return
        a.setdefault("effects", []).append({"type": "ability-damage", "stat": m.group(2).lower(),
                                            "value": int(m.group(1)) if m.group(1).isdigit() else m.group(1)})
    if m.group(3):
        a["special"] = m.group(3)
    else:
        del a["special"]


def normalize_attack(a):
    a = dict(a)
    split_special(a)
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
        elif DICE.fullmatch(head) and re.fullmatch(r"[a-z-]+", rest):
            a["damage"], a["damageType"] = head, rest
        else:
            a["damage"] = None
            if d != "none":
                a["special"] = f"{d}; {a['special']}" if a.get("special") else d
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
    if isinstance(p.get("cure"), str):
        m = re.fullmatch(r"(\d+)\s+(?:consecutive\s+)?saves?", p["cure"].strip())
        if m:
            p["cure"] = int(m.group(1))
    for key, fn in (("onset", duration), ("frequency", frequency), ("duration", duration)):
        if key in p:
            p[key] = fn(p[key])
    if isinstance(p.get("effect"), str) and "effects" not in p:
        effects = affliction_effects(p["effect"])
        if effects:
            p["effects"] = effects
    return p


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


def abilities(str_, dex, con, int_, wis, cha):
    return {"str": str_, "dex": dex, "con": con, "int": int_, "wis": wis, "cha": cha}


def sla(spell, uses, caster_level, dc=None, **extra):
    s = {"spell": spell, "uses": uses, "casterLevel": caster_level}
    if dc:
        s["dc"] = dc
    s.update(extra)
    return s


def monster(id_, cr, size, type_, alignment, initiative, senses, perception, ac, hp, saves, speed, attacks, ability_scores,
            bab, cmb, cmd, feats=(), skills=None, tactic="aggressive", subtypes=(), index_cr=None, **extra):
    r = {"cr": cr, "type": type_, "size": size, "subtypes": list(subtypes), "alignment": alignment,
         "initiative": initiative, "senses": senses, "perception": perception,
         "ac": dict(zip(["normal", "touch", "flatFooted"], ac)), "hp": {"dice": hp[0], "average": hp[1]},
         "saves": dict(zip(["fortitude", "reflex", "will"], saves)), "speed": speed, "attacks": attacks,
         "abilityScores": ability_scores, "bab": bab, "cmb": cmb, "cmd": cmd, "feats": list(feats),
         "skills": skills or {}, "tactic": tactic, "floors": floors(cr)}
    r.update(extra)
    RECORDS[id_] = (r, index_cr)


def save():
    with open(PATH, encoding="utf-8") as f:
        data = json.load(f)
    by_id = {m["id"]: m for m in data["monsters"]}
    for id_, (r, index_cr) in RECORDS.items():
        m = by_id.get(id_)
        if m is None:
            raise SystemExit(f"{id_}: not in the index")
        expected_cr = index_cr or r["cr"]
        if m["cr"] != expected_cr or m["type"] != r["type"]:
            raise SystemExit(f"{id_}: index says CR {m['cr']} {m['type']}, record says CR {expected_cr} {r['type']}")
        m["cr"], m["xp"] = r["cr"], XP_BY_CR[r["cr"]]
        m["verified"], m["detail"] = True, "full"
        m.update({k: v for k, v in r.items() if k not in ("cr", "type")})
    for m in data["monsters"]:
        normalize_monster(m)
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    full = sum(m["detail"] == "full" for m in data["monsters"])
    print(f"monsters: {len(data['monsters'])}, full records: {full} (+{len(RECORDS)} in this batch)")
