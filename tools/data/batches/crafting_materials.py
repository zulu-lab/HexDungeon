"""Writes data/materials.json: the crafting materials found in the dungeon (Nethrune house rule, 18-12-2026).

One material for each item creation feat of feats.json, in three sizes: small (100 gp), medium (300 gp) and
large (500 gp). The value is what the material sells for; used to make an item of its own kind (the item types
of its feat in crafting.json) it counts twice its value toward the creation cost (houseRules in crafting.json).
Values in copper pieces like the rest of the data."""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "data", "materials.json")
GP = 100
SIZES = {"small": ("Small", "Piccolo", 100 * GP), "medium": ("Medium", "Medio", 300 * GP),
         "large": ("Large", "Grande", 500 * GP)}
# item creation feat -> (id stem, English name, Italian name)
KINDS = {
    "brew-potion": ("potion", "Potion", "Pozioni"),
    "scribe-scroll": ("scroll", "Scroll", "Pergamene"),
    "craft-wand": ("wand", "Wand", "Bacchette"),
    "craft-staff": ("staff", "Staff", "Bastoni"),
    "craft-rod": ("rod", "Rod", "Verghe"),
    "forge-ring": ("ring", "Ring", "Anelli"),
    "craft-wondrous-item": ("wondrous-item", "Wondrous Item", "Oggetti Meravigliosi"),
    "craft-magic-arms-and-armor": ("arms-and-armor", "Arms and Armor", "Armi e Armature"),
}

DATA = {
    "note": "Crafting materials found in the dungeon. saleValueCp is what a material sells for; it counts twice that "
            "value toward the creation cost of an item made with its feat (crafting.json houseRules).",
    "sizes": {size: value for size, (_, _, value) in SIZES.items()},
    "materials": [
        {"id": f"{stem}-material-{size}",
         "name": {"en": f"{en} Material ({size_en})", "it": f"Materiale per {it} {size_it}"},
         "source": "nethrune", "feat": feat, "size": size, "saleValueCp": value}
        for feat, (stem, en, it) in KINDS.items() for size, (size_en, size_it, value) in SIZES.items()
    ],
}

if __name__ == "__main__":
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(DATA, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"materials: {len(DATA['materials'])} ({len(KINDS)} kinds x {len(SIZES)} sizes)")
