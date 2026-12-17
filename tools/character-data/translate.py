"""Translate the generated character data (Italian, in build/) into the English data the game reads (data/character/).

The build_*.py scripts and valida.py come from the data agent and stay in Italian; this step maps every key and
every id-like value to English and fails on anything it cannot map, so a new data block can never slip Italian
into data/character/ unnoticed.

- Entity ids come from name.en (e.g. "attacco-poderoso" -> "power-attack"); every reference follows.
- Keys, enum values and free text come from glossary_keys.py, glossary_values.py and glossary_text.py.
- name.it is kept as the Italian display name.

Usage: python3 translate.py [--check]   (--check: report problems without writing)
"""
import json
import os
import re
import sys

from glossary_keys import KEYS
from glossary_text import TEXT
from glossary_values import ID_BY_FILE, ID_OVERRIDES, VALUES, VALUES_BY_KEY

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "build")
DST = os.path.join(HERE, "..", "..", "data", "character")

FILES = {
    "abilita.json": "skills.json", "classi.json": "classes.json", "compagni-animali.json": "animal-companions.json",
    "domini.json": "domains.json", "equipaggiamento.json": "equipment.json", "famigli.json": "familiars.json",
    "fonti.json": "sources.json", "incantesimi.json": "spells.json", "kit.json": "kits.json",
    "poteri-ira.json": "rage-powers.json", "razze.json": "races.json", "regole.json": "rules.json",
    "scuole-arcane.json": "arcane-schools.json", "stirpi.json": "bloodlines.json",
    "talenti-ladro.json": "rogue-talents.json", "talenti.json": "feats.json",
}

ID_LIKE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
NUMERIC = re.compile(r"-?\d+(?:\.\d+)?")
# Lowercase Italian function words that do not occur in English text.
ITALIAN = re.compile(r"\b(di|il|lo|gli|della|delle|dei|degli|che|con|non|una|uno|ogni|nel|nella|sul|sui|alla|anche|"
                     r"solo|oppure|più|livello|livelli|esagoni|giorno|è|ciò|né|tutti|tutte|qualsiasi|dal|dalla|ai|"
                     r"incantesimi|ufficiale|terze|parti|contenuti|nomi|propri|o|entro|dall|potere|tratto|scrigno|[a-z]*[àèìòù])\b")


def slug(text):
    text = text.lower().replace("'", "").replace("\u2019", "")
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def is_name(value):
    return isinstance(value, dict) and set(value) <= {"en", "it"} and "en" in value


def build_id_map(sources):
    """Italian id -> English id, from every object with an id and a name.en."""
    ids, problems = {}, []

    def walk(node, fname):
        if isinstance(node, dict):
            nid, name = node.get("id"), node.get("nome")
            if isinstance(nid, str) and is_name(name) and name["en"] and (fname, nid) not in ID_BY_FILE:
                en = ID_OVERRIDES.get(nid, slug(name["en"]))
                if ids.setdefault(nid, en) != en:
                    problems.append(f"id {nid!r} means both {ids[nid]!r} and {en!r}: add it to ID_BY_FILE")
            for value in node.values():
                walk(value, fname)
        elif isinstance(node, list):
            for value in node:
                walk(value, fname)

    for fname, data in sources.items():
        walk(data, fname)
    return ids, problems


class Translator:
    def __init__(self, ids):
        self.ids = ids
        self.problems = []

    def key(self, k, fname):
        if k in KEYS:
            return KEYS[k]
        if (fname, k) in ID_BY_FILE:
            return ID_BY_FILE[(fname, k)]
        if k in ID_OVERRIDES:
            return ID_OVERRIDES[k]
        if k in self.ids:
            return self.ids[k]
        if NUMERIC.fullmatch(k):
            return k
        self.problems.append(f"{fname}: unknown key {k!r}")
        return k

    def string(self, v, parent_key, fname):
        if (parent_key, v) in VALUES_BY_KEY:
            return VALUES_BY_KEY[(parent_key, v)]
        if ID_LIKE.fullmatch(v):
            if (fname, v) in ID_BY_FILE:
                return ID_BY_FILE[(fname, v)]
            if v in ID_OVERRIDES:
                return ID_OVERRIDES[v]
            if v in self.ids:
                return self.ids[v]
            if v in VALUES:
                return VALUES[v]
            self.problems.append(f"{fname}: unknown value {v!r} (key {parent_key!r})")
            return v
        if ":" in v and all(ID_LIKE.fullmatch(p) for p in v.split(":")):  # "spell-focus:conjuration"
            return ":".join(self.string(p, parent_key, fname) for p in v.split(":"))
        out = TEXT.get(v, v)
        if ITALIAN.search(out):
            self.problems.append(f"{fname}: Italian text under {parent_key!r}: {v!r}")
        return out

    def node(self, node, parent_key, fname):
        if isinstance(node, dict):
            if is_name(node):
                return dict(node)  # en and it stay as they are
            return {self.key(k, fname): self.node(v, k, fname) for k, v in node.items()}
        if isinstance(node, list):
            return [self.node(v, parent_key, fname) for v in node]
        if isinstance(node, str):
            return self.string(node, parent_key, fname)
        return node


def main():
    check_only = "--check" in sys.argv
    names = sorted(f for f in os.listdir(SRC) if f.endswith(".json"))
    unknown_files = [f for f in names if f not in FILES]
    if unknown_files:
        sys.exit(f"No English file name for: {unknown_files} (add them to FILES)")
    sources = {f: json.load(open(os.path.join(SRC, f), encoding="utf-8")) for f in names}
    ids, problems = build_id_map(sources)
    tr = Translator(ids)
    out = {FILES[f]: tr.node(data, None, f) for f, data in sources.items()}
    problems += tr.problems
    english_ids = list(ids.values())
    if problems:
        print("\n".join(sorted(set(problems))))
        sys.exit(f"translate.py: {len(set(problems))} problems, nothing written")
    if check_only:
        print(f"translate.py: ok ({len(out)} files, {len(set(english_ids))} ids)")
        return
    os.makedirs(DST, exist_ok=True)
    for fname, data in out.items():
        with open(os.path.join(DST, fname), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
    print(f"translate.py: {len(out)} files written to data/character ({len(set(english_ids))} ids)")


if __name__ == "__main__":
    main()
