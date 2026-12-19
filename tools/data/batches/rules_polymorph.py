"""Adds the polymorph rules of the Core Rulebook (Magic chapter, transmutation) to data/rules.json as "polymorph",
verified on legacy.aonprd.com/corerulebook/magic.html (19-12-2026). A polymorph spell (beast shape I) says which forms
it allows, the size bonuses and the abilities it can give; these are the rules every polymorph shares.
The table that adjusts the original creature's scores when it is smaller than Small or larger than Medium is left
out: heroes are Small or Medium. The page says nothing about hit points, death or creature type under polymorph:
hit points do not change and the hero keeps its own type."""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "data", "rules.json")

POLYMORPH = {
    "source": "pf1-core",
    "oneAtATime": True,
    "newPolymorph": "replaces the current one if you allow it; wild shape counts as a polymorph",
    "sizeSpellsIgnored": True,
    "disguiseBonus": 10,
    "appearance": "a generic member of the form's kind: no specific individual, template or advanced creature",
    "gains": {
        "abilityScoresAndNaturalArmor": "the spell's bonuses for the form's size",
        "speedsSensesResistances": "only the ones the spell lists and the form has; the lower of the two values",
        "baseSpeed": "the form's land speed",
        "breathesWhileSwimmingOrBurrowing": True,
        "abilityDc": "the polymorph spell's DC",
        "naturalAttacks": "the form's natural attacks with proficiency: its damage dice; attack bab + strMod "
                          "(dexMod with Weapon Finesse), damage strMod",
    },
    "losses": ["extraordinary and supernatural abilities that depend on your original form",
               "natural attacks and movement types of your original form",
               "class features that depend on your form (those that only add abilities still work)"],
    "size": "the new size's modifiers to AC, attack, CMB, CMD and Stealth; ability scores change only by the spell's "
            "size bonuses",
    "equipmentMelding": {
        "forms": ["animal", "dragon", "elemental", "magical-beast", "plant", "vermin"],
        "constantItemsWork": True, "armorAndShieldBonusesStop": True, "activatedItemsUnusable": True,
        "spellcasting": "no material components without Eschew Materials or Natural Spell; verbal and somatic "
                        "components only if the form can speak and move that way",
        "otherForms": "equipment resizes to fit",
    },
    "hitPoints": "unchanged",
}

if __name__ == "__main__":
    with open(PATH, encoding="utf-8") as f:
        data = json.load(f)
    data["polymorph"] = POLYMORPH
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("rules: polymorph added")
