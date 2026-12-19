"""Helpers for class batches: the class table from the progressions, features, starting kits with their cost
computed from equipment.json, and the load/save of the data files. check_core_tables() rebuilds the base attack and
saves of the 11 Core Rulebook classes and compares them with classes.json."""
import json
import os

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data")


def load(name):
    with open(os.path.join(D, name), encoding="utf-8") as f:
        return json.load(f)


def dump(name, data):
    with open(os.path.join(D, name), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def bab(kind, level):
    return {"full": level, "medium": level * 3 // 4, "poor": level // 2}[kind]


def save_bonus(kind, level):
    return 2 + level // 2 if kind == "good" else level // 3


def attacks(b):
    out = [b]
    while out[-1] > 5:
        out.append(out[-1] - 5)
    return out


def table(progression, features):
    rows = []
    for lv in range(1, 21):
        rows.append({"level": lv, "bab": attacks(bab(progression["bab"], lv)),
                     **{s: save_bonus(progression[s], lv) for s in ("fortitude", "reflex", "will")},
                     "special": [f["id"] for f in features if lv in f["levels"]]})
    return rows


def feature(id_, name, levels, text, values=None):
    f = {"id": id_, "name": {"en": name, "it": None}, "levels": list(levels), "text": text}
    if values is not None:
        f["values"] = values
    return f


def kit(cls, average_gp, weapons, armor, shield, items):
    equipment = {e["id"]: e for e in load("equipment.json")}
    cost = sum(equipment[i]["costCp"] * q for i, q in weapons + items)
    cost += sum(equipment[p]["costCp"] for p in (armor, shield) if p)
    left = average_gp * 100 - cost
    if left < 0:
        raise SystemExit(f"kit {cls}: {cost} cp is more than {average_gp} gp")
    return {"class": cls, "weapons": [{"id": i, "quantity": q} for i, q in weapons], "armor": armor, "shield": shield,
            "items": [{"id": i, "quantity": q} for i, q in items], "free": [], "costCp": cost, "leftoverCp": left}


ADVENTURING_GEAR = [("backpack", 1), ("bedroll", 1), ("flint-and-steel", 1), ("torch", 5), ("trail-rations", 5),
                    ("waterskin", 1), ("belt-pouch", 1)]


def upsert(name, key, records, id_key="id"):
    """Replace or append records (by id) in data[key] of a data file (or in the list itself if key is None)."""
    data = load(name)
    lst = data if key is None else data[key]
    ids = {r[id_key] for r in records}
    lst[:] = [r for r in lst if r[id_key] not in ids] + records
    dump(name, data)


def check_core_tables():
    for c in load("classes.json"):
        if c["source"] != "pf1-core":
            continue
        rebuilt = table(c["progression"], [])
        for got, row in zip(rebuilt, c["table"]):
            if [got[k] for k in ("bab", "fortitude", "reflex", "will")] != \
                    [row[k] for k in ("bab", "fortitude", "reflex", "will")]:
                raise SystemExit(f"class_kit.table does not rebuild {c['id']} level {row['level']}")
