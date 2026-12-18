"""Helpers for adding verified monster records to data/monsters.json.

Each batch is a small script that imports these helpers, declares records with monster(...) and calls save().
Every record must match its index entry (CR and type); a CR that the page corrects is declared with index_cr.
Distances are in hexes (1 hex = 5 ft). Floors: from the CR rounded up to that value + 2 (minimum 1).
"""
import json
import math
import os
from fractions import Fraction

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "monsters.json")
XP_BY_CR = {"1/8": 50, "1/6": 65, "1/4": 100, "1/3": 135, "1/2": 200, "1": 400, "2": 600, "3": 800, "4": 1200, "5": 1600}
DARKVISION = {"darkvision": 12}
LOW_LIGHT_SCENT = {"lowLightVision": True, "scent": True}
UNDEAD = {"immunities": ["undead-traits"]}
RECORDS = {}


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
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    full = sum(m["detail"] == "full" for m in data["monsters"])
    print(f"monsters: {len(data['monsters'])}, full records: {full} (+{len(RECORDS)} in this batch)")
