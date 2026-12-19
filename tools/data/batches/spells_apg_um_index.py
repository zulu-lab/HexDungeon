"""Index records (school, class levels, source) for the 108 spells of the Advanced Player's Guide and Ultimate Magic
that the classes of this package name: the magus, witch and alchemist lists, the bonus spells of the oracle mysteries
(fiery body; grove of respite, world wave, clashing rocks, slipstream, seamantle, tsunami, alter winds, winds of
vengeance) and the witch patrons (vortex; slipstream, seamantle, tsunami for water). Each was verified 19-12-2026 on its own PRD page,
legacy.aonprd.com/advancedPlayersGuide/spells/<name>.html or ultimateMagic/spells/<name>.html (School and Level
lines); the levels below are those of the classes in classes.json. Ultimate Magic added the magus to some Advanced
Player's Guide spells, so the magus, witch and alchemist levels also come from the class lists of class_magus.py,
class_witch.py and class_alchemist.py; the two must agree. The batch then recomputes the lists of spells still
missing (now empty). "wizard" alone (blood transcription) is as printed: that spell is not on the sorcerer list."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from class_alchemist import FORMULAE  # noqa: E402
from class_kit import dump, load  # noqa: E402
from class_magus import MAGUS_LIST, spell_id  # noqa: E402
from class_witch import WITCH_LIST  # noqa: E402

SOURCES = {"apg": "pf1-apg", "um": "pf1-um"}
SPELLS = [
    ('absorbing touch', "apg", "transmutation", "alchemist 3"),
    ('acidic spray', "um", "conjuration", "magus 5, sorcerer-wizard 5"),
    ('alchemical allocation', "apg", "transmutation", "alchemist 2"),
    ('amplify elixir', "apg", "transmutation", "alchemist 3"),
    ('ant haul', "apg", "transmutation", "alchemist 1, cleric 1, druid 1, ranger 1, sorcerer-wizard 1"),
    ('aqueous orb', "apg", "conjuration", "druid 3, sorcerer-wizard 3"),
    ('arcana theft', "um", "abjuration", "magus 4"),
    ('ball lightning', "apg", "evocation", "druid 4, sorcerer-wizard 4"),
    ('banish seeming', "apg", "abjuration", "witch 5"),
    ('beguiling gift', "apg", "enchantment", "bard 1, witch 1"),
    ('blood transcription', "um", "divination", "alchemist 2, magus 2, wizard 2, witch 2"),
    ('bloodhound', "apg", "transmutation", "alchemist 3, ranger 2"),
    ("bomber's eye", "apg", "transmutation", "alchemist 1"),
    ('burning gaze', "apg", "evocation", "druid 2, sorcerer-wizard 2, witch 2"),
    ('cloak of dreams', "apg", "enchantment", "bard 5, sorcerer-wizard 6, witch 6"),
    ('cloak of winds', "apg", "abjuration", "druid 3, ranger 3, sorcerer-wizard 3"),
    ('contagious flame', "apg", "evocation", "sorcerer-wizard 6"),
    ('corrosive consumption', "um", "conjuration", "magus 5, sorcerer-wizard 5"),
    ('corrosive touch', "um", "conjuration", "magus 1, sorcerer-wizard 1"),
    ("crafter's fortune", "apg", "transmutation", "alchemist 1, sorcerer-wizard 1"),
    ('cup of dust', "apg", "transmutation", "druid 3, witch 3"),
    ('dancing lantern', "apg", "transmutation", "bard 1, cleric 1, ranger 1, sorcerer-wizard 1, witch 1"),
    ('defensive shock', "um", "evocation", "alchemist 2, magus 2, sorcerer-wizard 2"),
    ('delayed consumption', "apg", "transmutation", "alchemist 5"),
    ('detonate', "apg", "evocation", "alchemist 4, sorcerer-wizard 4"),
    ('draconic reservoir', "apg", "evocation", "alchemist 3, sorcerer-wizard 3"),
    ("dragon's breath", "apg", "evocation", "alchemist 4, sorcerer-wizard 4"),
    ('elemental aura', "apg", "evocation", "alchemist 3, sorcerer-wizard 3"),
    ('elemental touch', "apg", "evocation", "alchemist 2, sorcerer-wizard 2"),
    ('elude time', "apg", "transmutation", "alchemist 5"),
    ('feast of ashes', "apg", "transmutation", "druid 2, witch 2"),
    ('fester', "apg", "necromancy", "witch 2"),
    ('fester (mass)', "apg", "necromancy", "witch 6"),
    ('fiery body', "apg", "transmutation", "sorcerer-wizard 9"),
    ('fire breath', "apg", "evocation", "alchemist 2, sorcerer-wizard 2"),
    ('fire snake', "apg", "evocation", "druid 5, sorcerer-wizard 5"),
    ('firefall', "apg", "transmutation", "sorcerer-wizard 4"),
    ('flare burst', "apg", "evocation", "bard 1, druid 1, sorcerer-wizard 1"),
    ('fluid form', "apg", "transmutation", "alchemist 4, sorcerer-wizard 6"),
    ('force hook charge', "um", "evocation", "magus 3"),
    ('force punch', "um", "evocation", "magus 3, sorcerer-wizard 3"),
    ('frigid touch', "um", "evocation", "druid 2, magus 2, sorcerer-wizard 2"),
    ('frostbite', "um", "transmutation", "druid 1, magus 1, witch 1"),
    ('geyser', "apg", "conjuration", "druid 4, sorcerer-wizard 5"),
    ('glide', "apg", "transmutation", "druid 2, ranger 1, sorcerer-wizard 2, witch 2"),
    ('guiding star', "apg", "divination", "cleric 3, ranger 2, witch 3"),
    ('hidden speech', "apg", "transmutation", "bard 2, witch 2"),
    ('hydraulic push', "apg", "evocation", "druid 1, sorcerer-wizard 1"),
    ('hydraulic torrent', "apg", "evocation", "druid 3, sorcerer-wizard 3"),
    ('ill omen', "apg", "enchantment", "witch 1"),
    ('keen senses', "apg", "transmutation", "alchemist 1, druid 1, ranger 1"),
    ('mask dweomer', "apg", "illusion", "witch 1"),
    ('monstrous physique I', "um", "transmutation", "alchemist 3, magus 3, sorcerer-wizard 3"),
    ('monstrous physique II', "um", "transmutation", "alchemist 4, magus 4, sorcerer-wizard 4"),
    ('monstrous physique III', "um", "transmutation", "alchemist 5, magus 5, sorcerer-wizard 5"),
    ('monstrous physique IV', "um", "transmutation", "alchemist 6, magus 6, sorcerer-wizard 6"),
    ('moonstruck', "apg", "enchantment", "druid 4, sorcerer-wizard 4, witch 4"),
    ("nature's exile", "apg", "transmutation", "druid 3, witch 3"),
    ('negate aroma', "apg", "transmutation", "alchemist 1, druid 1, ranger 1"),
    ('pain strike', "apg", "evocation", "sorcerer-wizard 3, witch 3"),
    ('pain strike (mass)', "apg", "evocation", "sorcerer-wizard 5, witch 5"),
    ('perceive cues', "apg", "transmutation", "alchemist 2, ranger 2, witch 2"),
    ('planar adaptation', "apg", "transmutation", "alchemist 5, cleric 4, sorcerer-wizard 5"),
    ('pox pustules', "apg", "necromancy", "druid 2, witch 2"),
    ('putrefy food and drink', "apg", "transmutation", "witch 0"),
    ('rest eternal', "apg", "necromancy", "cleric 4, druid 5, witch 5"),
    ('resurgent transformation', "apg", "conjuration", "alchemist 5"),
    ('river of wind', "apg", "evocation", "druid 4, sorcerer-wizard 4"),
    ('screech', "apg", "evocation", "witch 3"),
    ('seek thoughts', "apg", "divination", "alchemist 3, bard 3, sorcerer-wizard 3, witch 3"),
    ('share senses', "apg", "divination", "sorcerer-wizard 4, witch 3"),
    ('sirocco', "apg", "evocation", "druid 6, sorcerer-wizard 6"),
    ('sleepwalk', "apg", "enchantment", "witch 4"),
    ('spark', "apg", "evocation", "bard 0, cleric 0, druid 0, sorcerer-wizard 0, witch 0"),
    ('spite', "apg", "abjuration", "witch 4"),
    ('stone call', "apg", "conjuration", "druid 2, ranger 2, sorcerer-wizard 2"),
    ('stone fist', "apg", "transmutation", "alchemist 1, druid 1, sorcerer-wizard 1"),
    ('stormbolts', "apg", "evocation", "cleric 8, druid 8, sorcerer-wizard 8, witch 8"),
    ('suffocation', "apg", "necromancy", "sorcerer-wizard 5, witch 5"),
    ('suffocation (mass)', "apg", "necromancy", "sorcerer-wizard 9, witch 9"),
    ('swarm skin', "apg", "transmutation", "druid 6, witch 6"),
    ('thorn body', "apg", "transmutation", "alchemist 3, druid 4"),
    ('threefold aspect', "apg", "transmutation", "druid 5, witch 4"),
    ('touch of the sea', "apg", "transmutation", "alchemist 1, druid 1, sorcerer-wizard 1"),
    ('transmute potion to poison', "apg", "transmutation", "alchemist 2"),
    ('twilight knife', "apg", "evocation", "sorcerer-wizard 3, witch 3"),
    ('twin form', "apg", "transmutation", "alchemist 6"),
    ('undead anatomy I', "um", "transmutation", "alchemist 3, magus 3, sorcerer-wizard 3"),
    ('undead anatomy II', "um", "transmutation", "alchemist 5, magus 5, sorcerer-wizard 5"),
    ('undead anatomy III', "um", "transmutation", "alchemist 6, magus 6, sorcerer-wizard 6"),
    ('universal formula', "apg", "transmutation", "alchemist 4"),
    ('unwilling shield', "apg", "necromancy", "bard 5, sorcerer-wizard 6, witch 6"),
    ('vanish', "apg", "illusion", "bard 1, sorcerer-wizard 1"),
    ('vermin shape I', "um", "transmutation", "alchemist 4, druid 3, magus 4, sorcerer-wizard 4, witch 3"),
    ('vermin shape II', "um", "transmutation", "alchemist 5, druid 4, magus 5, sorcerer-wizard 5, witch 4"),
    ('versatile weapon', "apg", "transmutation", "bard 2, ranger 2, sorcerer-wizard 3"),
    ('vomit swarm', "apg", "conjuration", "alchemist 2, witch 2"),
    ('vortex', "apg", "evocation", "druid 7, sorcerer-wizard 7"),
    ('wall of sound', "um", "evocation", "bard 4, magus 4, sorcerer-wizard 5"),
    ('wandering star motes', "apg", "illusion", "bard 4, sorcerer-wizard 4, witch 4"),
    ('alter winds', "apg", "transmutation", "druid 1, sorcerer-wizard 1"),
    ('clashing rocks', "apg", "conjuration", "druid 9, sorcerer-wizard 9"),
    ('grove of respite', "apg", "conjuration", "druid 4, ranger 4"),
    ('seamantle', "apg", "conjuration", "druid 8, sorcerer-wizard 8"),
    ('slipstream', "apg", "conjuration", "druid 2, ranger 2, sorcerer-wizard 2"),
    ('tsunami', "apg", "conjuration", "druid 9, sorcerer-wizard 9"),
    ('winds of vengeance', "apg", "evocation", "cleric 9, druid 9, sorcerer-wizard 9"),
    ('world wave', "apg", "transmutation", "druid 9, sorcerer-wizard 9"),
]
CLASS_LISTS = {"magus": MAGUS_LIST, "witch": WITCH_LIST, "alchemist": FORMULAE}
MISSING_KEYS = {"magus": ("magus-arcana.json", "magusListNotInIndex"),
                "witch": ("witch-options.json", "witchListNotInIndex"),
                "alchemist": ("alchemist-discoveries.json", "formulaeNotInIndex")}


def display_name(name):
    words = name.replace(" (mass)", "").split()
    small = {"of", "the", "to", "and"}
    out = " ".join(w if (i and w in small) else (w.upper() if w in ("i", "ii", "iii", "iv") else
                                                   w[0].upper() + w[1:]) for i, w in enumerate(words))
    return out + (", Mass" if name.endswith(" (mass)") else "")


def levels(text):
    out = {}
    for part in filter(None, (p.strip() for p in text.split(","))):
        cls, lv = part.rsplit(" ", 1)
        for c in (("sorcerer", "wizard") if cls == "sorcerer-wizard" else (cls,)):
            out[c] = int(lv)
    return out


def build():
    records = []
    for name, book, school, lv in SPELLS:
        records.append({"id": spell_id(name), "name": {"en": display_name(name), "it": None}, "school": school,
                        "levels": levels(lv), "source": SOURCES[book], "detail": "index"})
    by_id = {r["id"]: r for r in records}
    for cls, lists in CLASS_LISTS.items():
        for lvl, names in lists.items():
            for name in names.split(", "):
                r = by_id.get(spell_id(name))
                if r is None:
                    continue
                if r["levels"].get(cls, lvl) != lvl:
                    raise SystemExit(f"{name}: {cls} {r['levels'][cls]} on its page, {lvl} on the class list")
                r["levels"][cls] = lvl
    return records


if __name__ == "__main__":
    records = build()
    data = load("spells.json")
    ids = {r["id"] for r in records}
    clash = [s["id"] for s in data["spells"] if s["id"] in ids and s["source"] == "pf1-core"]
    if clash:
        raise SystemExit(f"already Core Rulebook spells: {clash}")
    data["spells"] = sorted([s for s in data["spells"] if s["id"] not in ids] + records, key=lambda s: s["id"])
    dump("spells.json", data)
    known = {s["id"] for s in data["spells"]}
    for cls, (fname, key) in MISSING_KEYS.items():
        f = load(fname)
        f[key] = sorted(n for lvl, names in CLASS_LISTS[cls].items() for n in names.split(", ")
                        if spell_id(n) not in known)
        dump(fname, f)
    print(f"spells: {len(records)} Advanced Player's Guide and Ultimate Magic spells added, {len(data['spells'])} in all")
