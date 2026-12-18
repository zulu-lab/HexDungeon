"""Writes data/crafting.json: the Core Rulebook rules for making items, verified 18-12-2026 on
legacy.aonprd.com/coreRulebook/skills/craft.html (Craft skill) and
legacy.aonprd.com/coreRuleBook/magicItems/magicItemCreation.html (magic item creation).
Prices and costs are in copper pieces like the rest of the data (100 cp = 1 gp, 10 cp = 1 sp).

Mundane items: pay 1/3 of the price in raw materials; each week a Craft check adds check result x DC in silver
pieces of progress (x 10 in copper), each day 1/7 of that; the item is done when progress reaches its price.
Missing by 4 or less: no progress; by 5 or more: half the raw materials are ruined and half the raw material cost
must be paid again. +10 to the DC (chosen before each check) to work faster. Masterwork component: DC 20, 300 gp for
a weapon, 150 gp for armor or a shield. Repair: same DC, 1/5 of the price. Improvised tools -2, masterwork
artisan's tools +2 (circumstance), alchemist's lab +2 on Craft (alchemy).
The DC table lists the PRD examples; which DC each item of equipment.json uses is our classification (`items`).

Magic items: an item creation feat (mandatory), half the base price paid at the start, 8 hours per 1,000 gp of
base price (minimum 8; potions and scrolls of 250 gp or less: 2 hours), one item per day, Spellcraft DC
5 + caster level, +5 per prerequisite not met, accelerated work +5 DC for half the time, failure: the item does not
work; failure by 5 or more: a cursed item. Base prices from Table: Estimating Magic Item Gold Piece Values.

Nethrune house rules (decided 18-12-2026), in `houseRules`, on top of the book:
- a crafting material found in the dungeon (materials.json: one per item creation feat, small, medium or large) sells
  for its value and counts twice its value toward the creation cost of an item of its own kind (its feat's item
  types); it cannot pay for other items, and mundane items (Craft skill) are paid only with coins;
- work goes in periods of 36 real hours (an app timer that runs while the game is closed): each period gives one full
  Craft check of the book (the weekly check) for a mundane item, or one 8-hour work day for a magic item;
- the book's rules that shorten or lengthen the time still apply: +10 to the Craft DC, accelerated creation,
  working while adventuring or in a distracting place (half progress)."""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "data", "crafting.json")
GP = 100  # copper pieces per gold piece


def dc_row(id_, skill, dc, **extra):
    r = {"id": id_, "skill": skill, "dc": dc}
    r.update(extra)
    return r


def price_row(id_, base_price, example, **extra):
    r = {"id": id_, "basePrice": base_price, "example": example}
    r.update(extra)
    return r


DATA = {
    "note": "Rules for making items (Core Rulebook). Costs and prices in copper pieces. Formula variables: price "
            "(item price), basePrice (magic item base price), checkResult, dc, casterLevel (the item's), spellLevel "
            "(a 0-level spell counts as 0.5 for prices), bonus, acBonus, strengthRating, charges.",
    "mundane": {
        "skill": "craft",
        "rawMaterialCost": "price / 3",
        "progressPerWeek": "checkResult * dc * 10",
        "progressPerDay": "checkResult * dc * 10 / 7",
        "completeWhen": "progress-reaches-price",
        "faster": {"dcIncrease": 10, "chosenBeforeEachCheck": True},
        "failure": {"missedBy1To4": "no-progress",
                    "missedBy5OrMore": {"rule": "half-raw-materials-ruined", "extraCost": "price / 6"}},
        "masterwork": {"dc": 20, "rawMaterialCost": "price / 3", "rule": "crafted-as-a-separate-component",
                       "componentPrice": {"weapon": 300 * GP, "armor-or-shield": 150 * GP}},
        "repair": {"dcSameAsCrafting": True, "cost": "price / 5"},
        "earnMoneyPerWeek": "checkResult * 50",
        "effects": [
            {"type": "modifier", "stat": "craft", "value": -2, "bonusType": "penalty", "when": "improvised-tools"},
            {"type": "modifier", "stat": "craft", "value": 2, "bonusType": "circumstance",
             "when": "masterwork-artisans-tools"},
            {"type": "modifier", "stat": "craft", "value": 2, "bonusType": "circumstance",
             "when": "alchemy-in-alchemists-lab"},
        ],
        "dcTable": [
            dc_row("acid", "craft:alchemy", 15),
            dc_row("alchemists-fire", "craft:alchemy", 20),
            dc_row("smokestick", "craft:alchemy", 20),
            dc_row("tindertwig", "craft:alchemy", 20),
            dc_row("antitoxin", "craft:alchemy", 25),
            dc_row("sunrod", "craft:alchemy", 25),
            dc_row("tanglefoot-bag", "craft:alchemy", 25),
            dc_row("thunderstone", "craft:alchemy", 25),
            dc_row("armor-or-shield", "craft:armor", "10 + acBonus"),
            dc_row("bow-or-arrows", "craft:bows", 12),
            dc_row("composite-bow", "craft:bows", "15 + 2 * strengthRating"),
            dc_row("mechanical-trap", "craft:traps", None, rule="dc-given-by-the-trap"),
            dc_row("crossbow-or-bolts", "craft:weapons", 15),
            dc_row("simple-weapon", "craft:weapons", 12),
            dc_row("martial-weapon", "craft:weapons", 15),
            dc_row("exotic-weapon", "craft:weapons", 18),
            dc_row("very-simple-item", "craft:any", 5),
            dc_row("typical-item", "craft:any", 10),
            dc_row("high-quality-item", "craft:any", 15),
            dc_row("complex-item", "craft:any", 20),
        ],
        "items": {
            "dagger": "simple-weapon", "club": "simple-weapon", "heavy-mace": "simple-weapon",
            "quarterstaff": "simple-weapon", "javelin": "simple-weapon", "sling": "simple-weapon",
            "sling-bullets": "simple-weapon", "light-crossbow": "crossbow-or-bolts", "crossbow-bolts": "crossbow-or-bolts",
            "short-sword": "martial-weapon", "scimitar": "martial-weapon", "longsword": "martial-weapon",
            "rapier": "martial-weapon", "greataxe": "martial-weapon", "shortbow": "bow-or-arrows",
            "longbow": "bow-or-arrows", "arrows": "bow-or-arrows",
            "leather-armor": "armor-or-shield", "studded-leather": "armor-or-shield", "hide-armor": "armor-or-shield",
            "scale-mail": "armor-or-shield", "light-wooden-shield": "armor-or-shield",
            "heavy-wooden-shield": "armor-or-shield", "heavy-steel-shield": "armor-or-shield",
            "backpack": "typical-item", "bedroll": "very-simple-item", "flint-and-steel": "typical-item",
            "torch": "very-simple-item", "waterskin": "typical-item", "belt-pouch": "very-simple-item",
            "wooden-holy-symbol": "very-simple-item", "thieves-tools": "complex-item",
            "musical-instrument": "high-quality-item", "spellbook": "typical-item",
        },
        "notCraftable": {"trail-rations": "food", "spell-component-pouch": "spell-components"},
        "magicItems": {"potion-of-cure-light-wounds": "potion"},
    },
    "magic": {
        "skill": "spellcraft",
        "creationCost": "basePrice / 2",
        "costPaidAtStart": True,
        "hours": "8 * max(1, floor((basePrice + 99999) / 100000))",
        "shortWork": {"itemTypes": ["potion", "scroll"], "maxBasePrice": 250 * GP, "hours": 2},
        "accelerated": {"dcIncrease": 5, "hours": "4 * max(1, floor((basePrice + 99999) / 100000))"},
        "adventuring": {"hoursSpent": 4, "hoursCounted": 2},
        "distractingPlaceProgress": 0.5,
        "itemsPerDay": 1,
        "itemsInProgress": 1,
        "newItemWastesMaterials": True,
        "checkDc": "5 + casterLevel",
        "missingPrerequisiteDc": 5,
        "featMandatory": True,
        "failure": {"missed": "item-does-not-work", "missedBy5OrMore": "cursed-item"},
        "itemSaveBonus": "2 + floor(casterLevel / 2)",
        "sellPrice": "basePrice / 2",
        "zeroLevelSpellValue": 0.5,
        "itemTypes": [
            {"id": "potion", "feat": "brew-potion", "basePrice": "spellLevel * casterLevel * 5000",
             "spellLevels": [0, 3], "charges": 1, "excludedRange": "personal", "materialComponentCharges": 1,
             "casterLevel": "chosen-between-spell-minimum-and-own"},
            {"id": "scroll", "feat": "scribe-scroll", "basePrice": "spellLevel * casterLevel * 2500",
             "spellLevels": [0, 9], "charges": 1, "materialComponentCharges": 1,
             "casterLevel": "chosen-between-spell-minimum-and-own"},
            {"id": "wand", "feat": "craft-wand", "basePrice": "spellLevel * casterLevel * 75000",
             "spellLevels": [0, 4], "charges": 50, "materialComponentCharges": 50,
             "casterLevel": "chosen-between-spell-minimum-and-own"},
            {"id": "staff", "feat": "craft-staff", "charges": 10, "minCasterLevel": 8,
             "spellPrices": {"highest": "spellLevel * casterLevel * 40000",
                             "second": "spellLevel * casterLevel * 30000",
                             "others": "spellLevel * casterLevel * 20000"},
             "rule": "a-spell-using-more-charges-divides-its-price-by-them"},
            {"id": "magic-weapon", "feat": "craft-magic-arms-and-armor", "basePrice": "bonus * bonus * 200000",
             "addsMasterwork": "weapon"},
            {"id": "magic-armor", "feat": "craft-magic-arms-and-armor", "basePrice": "bonus * bonus * 100000",
             "addsMasterwork": "armor-or-shield"},
            {"id": "ring", "feat": "forge-ring", "pricing": "price-table"},
            {"id": "rod", "feat": "craft-rod", "pricing": "price-table"},
            {"id": "wondrous-item", "feat": "craft-wondrous-item", "pricing": "price-table"},
        ],
        "priceTable": [
            price_row("ability-bonus-enhancement", "bonus * bonus * 100000", "belt of incredible dexterity +2"),
            price_row("armor-bonus-enhancement", "bonus * bonus * 100000", "+1 chainmail"),
            price_row("bonus-spell", "spellLevel * spellLevel * 100000", "pearl of power"),
            price_row("ac-bonus-deflection", "bonus * bonus * 200000", "ring of protection +3"),
            price_row("ac-bonus-other", "bonus * bonus * 250000", "ioun stone, dusty rose prism",
                      bonusTypes=["luck", "insight", "sacred", "profane"]),
            price_row("natural-armor-enhancement", "bonus * bonus * 200000", "amulet of natural armor +1"),
            price_row("save-bonus-resistance", "bonus * bonus * 100000", "cloak of resistance +5"),
            price_row("save-bonus-other", "bonus * bonus * 200000", "stone of good luck",
                      bonusTypes=["luck", "insight", "sacred", "profane"]),
            price_row("skill-bonus-competence", "bonus * bonus * 10000", "cloak of elvenkind"),
            price_row("spell-resistance", "(bonus - 12) * 1000000", "mantle of spell resistance", minimum=13),
            price_row("weapon-bonus-enhancement", "bonus * bonus * 200000", "+1 longsword"),
            price_row("spell-single-use-completion", "spellLevel * casterLevel * 2500", "scroll of haste"),
            price_row("spell-single-use-use-activated", "spellLevel * casterLevel * 5000",
                      "potion of cure light wounds"),
            price_row("spell-50-charges-trigger", "spellLevel * casterLevel * 75000", "wand of fireball"),
            price_row("spell-command-word", "spellLevel * casterLevel * 180000", "cape of the mountebank"),
            price_row("spell-use-activated-or-continuous", "spellLevel * casterLevel * 200000", "lantern of revealing",
                      durationFactors={"rounds": 4, "minutes-per-level": 2, "ten-minutes-per-level": 1.5,
                                       "24-hours-or-more": 0.5}),
        ],
        "adjustments": [
            {"id": "charges-per-day", "factor": "charges / 5"},
            {"id": "no-body-slot", "factor": 2},
            {"id": "multiple-different-abilities", "lowerCostFactor": 1.5},
            {"id": "charged-50-charges", "factor": 0.5},
            {"id": "multiple-similar-abilities-no-slot", "factors": [1, 0.75, 0.5]},
            {"id": "extra-ability-on-body-slot-item", "factor": 1.5},
            {"id": "requires-a-skill", "factor": 0.9},
            {"id": "class-or-alignment-only", "factor": 0.7},
        ],
        "componentCosts": {"masterworkForArmsAndArmor": True, "materialComponentPerCharge": True,
                           "continuousCharges": 100, "dailyLimitCharges": 50},
    },
    "houseRules": {
        "note": "Nethrune rules on top of the book, decided 18-12-2026.",
        "materials": {"file": "materials.json", "craftingValueFactor": 2, "usableFor": "item-types-of-its-feat"},
        "mundaneRawMaterialsPaidWith": "coins",
        "workPeriod": {"clock": "real-time", "unit": "hours", "value": 36},
        "mundaneProgressPerPeriod": "checkResult * dc * 10",
        "magicPeriodsNeeded": "max(1, floor((basePrice + 99999) / 100000))",
        "magicPeriodsNeededAccelerated": "max(1, floor((basePrice + 199999) / 200000))",
        "periodProgressFactors": {"adventuring": 0.5, "distracting-place": 0.5},
        "timeRulesApply": ["mundane.faster", "magic.accelerated", "magic.adventuring", "magic.distractingPlaceProgress"],
    },
}

if __name__ == "__main__":
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(DATA, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"crafting: {len(DATA['mundane']['dcTable'])} Craft DCs, {len(DATA['magic']['itemTypes'])} magic item types, "
          f"{len(DATA['magic']['priceTable'])} price rows")
