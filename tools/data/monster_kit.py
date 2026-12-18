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
- immunities are ids, with a limit written as id:qualifier ("petrification:cockatrice").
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
