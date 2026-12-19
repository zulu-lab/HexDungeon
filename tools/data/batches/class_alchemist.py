"""The alchemist (Advanced Player's Guide), verified 19-12-2026 on legacy.aonprd.com/advancedPlayersGuide/baseClasses/
alchemist.html (class, discoveries, formulae list), starting wealth on advancedBaseClasses.html. Writes the class to
classes.json, its kit to kits.json, the new file alchemist-discoveries.json and the alchemist level on every formula
of the list that spells.json has (levels "alchemist"); the Advanced Player's Guide formulae are not in spells.json
(FORMULAE_NOT_IN_INDEX in the file).
Left out: the discoveries concentrate poison and sticky poison (the game has no poisons to apply), the grand
discoveries eternal youth (no ageing) and philosopher's stone (once a month makes no sense on the game clock).
Extracts are alchemical: they work like spells drunk as potions (caster level = alchemist level). Bomb DC: 10 + half
alchemist level + Int modifier. Distances in hexes (20 ft. = 4, 10 ft. = 2)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from class_kit import ADVENTURING_GEAR, check_core_tables, dump, feature, kit, load, table, upsert  # noqa: E402
from class_magus import spell_id  # noqa: E402

FORMULAE = {
    1: "ant haul, bomber's eye, comprehend languages, crafter's fortune, cure light wounds, detect secret doors, detect "
       "undead, disguise self, endure elements, enlarge person, expeditious retreat, identify, jump, keen senses, "
       "negate aroma, reduce person, shield, stone fist, touch of the sea, true strike",
    2: "aid, alchemical allocation, alter self, barkskin, bear's endurance, blur, bull's strength, cat's grace, cure "
       "moderate wounds, darkvision, delay poison, detect thoughts, eagle's splendor, elemental touch, false life, fire "
       "breath, fox's cunning, invisibility, levitate, owl's wisdom, perceive cues, protection from arrows, resist "
       "energy, restoration (lesser), see invisibility, spider climb, transmute potion to poison, undetectable "
       "alignment, vomit swarm",
    3: "absorbing touch, amplify elixir, arcane sight, beast shape I, bloodhound, cure serious wounds, displacement, "
       "draconic reservoir, elemental aura, fly, gaseous form, haste, heroism, nondetection, protection from energy, "
       "rage, remove blindness/deafness, remove curse, remove disease, seek thoughts, thorn body, tongues, water "
       "breathing",
    4: "air walk, arcane eye, beast shape II, cure critical wounds, death ward, detonate, discern lies, dragon's breath, "
       "elemental body I, fire shield, fluid form, freedom of movement, invisibility (greater), neutralize poison, "
       "restoration, spell immunity, stoneskin, universal formula",
    5: "beast shape III, contact other plane, delayed consumption, dream, elemental body II, elude time, magic jar, "
       "nightmare, overland flight, planar adaptation, plant shape I, polymorph, resurgent transformation, sending, "
       "spell resistance",
    6: "analyze dweomer, beast shape IV, elemental body III, eyebite, form of the dragon I, giant form I, heal, mislead, "
       "plant shape II, shadow walk, statue, transformation, true seeing, twin form, wind walk",
}
EXTRACTS_PER_DAY = [[1], [2], [3], [3, 1], [4, 2], [4, 3], [4, 3, 1], [4, 4, 2], [5, 4, 3], [5, 4, 3, 1],
                    [5, 4, 4, 2], [5, 5, 4, 3], [5, 5, 4, 3, 1], [5, 5, 4, 4, 2], [5, 5, 5, 4, 3], [5, 5, 5, 4, 3, 1],
                    [5, 5, 5, 4, 4, 2], [5, 5, 5, 5, 4, 3], [5, 5, 5, 5, 5, 4], [5] * 6]
BOMB_DC = "10 + floor(level / 2) + intMod"
FEATURES = [
    feature("alchemy", "Alchemy", [1], "Prepares extracts from the formulae in his formula book (1 minute each; potent "
                                       "for a day, only in his hands); drinking one is a standard action. Starts with "
                                       "two 1st-level formulae + Int modifier, then one per level; he can copy spells "
                                       "as a wizard. Craft (alchemy) checks gain his alchemist level.",
            {"startingFormulae": "2 + intMod", "formulaePerLevel": 1}),
    feature("bomb", "Bomb", range(1, 20, 2),
            "Alchemist level + Int modifier bombs a day; throwing one is a standard action (range 4 hexes, splash "
            "weapon): 1d6 fire + Int modifier on a direct hit, +1d6 at every odd level; splash equal to the minimum "
            "damage, Reflex half. A bomb goes inert if not thrown in the round it is made.",
            {"uses": "level + intMod", "damage": "1d6", "diceCount": "floor((level + 1) / 2)", "damageType": "fire",
             "rangeHexes": 4, "dc": BOMB_DC}),
    feature("brew-potion", "Brew Potion", [1], "Brew Potion as a bonus feat: potions of formulae he knows up to 3rd "
                                               "level, caster level = alchemist level.", {"feat": "brew-potion"}),
    feature("mutagen", "Mutagen", [1, 14],
            "One hour to brew, standard action to drink, one at a time: +2 natural armor and +4 alchemical bonus to "
            "Str, Dex or Con, with -2 to Int, Wis or Cha respectively, for 10 minutes per level (1 hour per level from "
            "14th). Another creature that drinks it must make a Fortitude save or be nauseated for an hour.",
            {"naturalArmor": 2, "abilityBonus": 4, "abilityPenalty": -2, "durationMinutes": "10 * level",
             "pairs": {"str": "int", "dex": "wis", "con": "cha"}}),
    feature("throw-anything", "Throw Anything", [1], "Throw Anything as a bonus feat; adds Int modifier to the damage "
                                                     "of splash weapons, splash included.", {"feat": "throw-anything"}),
    feature("discovery", "Discovery", range(2, 19, 2), "Gains a discovery (alchemist-discoveries.json)."),
    feature("poison-resistance", "Poison Resistance", [2, 5, 8, 10], "+2 on saves against poison, +4 at 5th, +6 at "
                                                                     "8th; immune at 10th.",
            {"2": 2, "5": 4, "8": 6, "10": "immunity"}),
    feature("poison-use", "Poison Use", [2], "Never poisons himself by accident when applying poison."),
    feature("swift-alchemy", "Swift Alchemy", [3], "Makes alchemical items in half the time; applies poison as a move "
                                                   "action."),
    feature("swift-poisoning", "Swift Poisoning", [6], "Applies poison as a swift action."),
    feature("instant-alchemy", "Instant Alchemy", [18], "Makes an alchemical item as a full-round action if he has the "
                                                        "materials and makes the Craft check."),
    feature("grand-discovery", "Grand Discovery", [20], "Two discoveries and one grand discovery."),
]
PROGRESSION = {"bab": "medium", "fortitude": "good", "reflex": "good", "will": "poor"}
ALCHEMIST = {
    "id": "alchemist", "name": {"en": "Alchemist", "it": None}, "alignment": {"forbidden": []}, "hitDie": 8,
    "skillRanks": 4, "progression": PROGRESSION, "startingWealth": {"dice": "3d6", "multiplier": 10, "averageGp": 105},
    "classSkills": ["appraise", "craft", "disable-device", "fly", "heal", "knowledge-arcana", "knowledge-nature",
                    "perception", "profession", "sleight-of-hand", "spellcraft", "survival", "use-magic-device"],
    "proficiencies": {"weapons": ["simple", "bombs"], "armor": ["light"], "shields": []},
    "spells": {"type": "alchemical", "ability": "int", "mode": "prepared", "list": "alchemist", "minLevel": 1,
               "perDay": EXTRACTS_PER_DAY, "casterLevel": "level",
               "book": {"starting": {"firstLevel": "2 + intMod"}, "perLevel": 1}, "note": "extracts"},
    "features": FEATURES, "source": "pf1-apg", "table": table(PROGRESSION, FEATURES)}


def disc(id_, name, text, min_level=1, requires=None, bomb_modifier=False, **values):
    d = {"id": id_, "name": {"en": name, "it": None}, "source": "pf1-apg", "minLevel": min_level,
         "requires": requires or [], "bombModifier": bomb_modifier, "text": text}
    if values:
        d["values"] = values
    return d


DISCOVERIES = [
    disc("acid-bomb", "Acid Bomb", "Bombs deal acid damage; a direct hit takes 1d6 acid more the next round.",
         bomb_modifier=True, damageType="acid"),
    disc("combine-extracts", "Combine Extracts", "Two formulae in one extract, which takes a slot two levels higher "
                                                 "than the higher one.", 8),
    disc("concussive-bomb", "Concussive Bomb", "Bombs deal 1d4 sonic per die instead of 1d6; a direct hit deafens for "
                                               "1 minute (Fortitude negates).", 6, bomb_modifier=True,
         damageType="sonic", damage="1d4", conditions=["deafened"]),
    disc("delayed-bomb", "Delayed Bomb", "A bomb set down explodes after up to alchemist level rounds; one at a time; "
                                         "Disable Device DC 10 + level + Int modifier.", 8),
    disc("dilution", "Dilution", "Once a day, turns one potion into two by spending a quarter of its price (not "
                                 "extracts or mutagens).", 12),
    disc("dispelling-bomb", "Dispelling Bomb", "A direct hit makes a targeted dispel magic at alchemist level "
                                               "instead of damage.", 6, bomb_modifier=True, spells=["dispel-magic"]),
    disc("elixir-of-life", "Elixir of Life", "Once a day, 1 hour and 25,000 gp: an elixir that brings a creature back "
                                             "as true resurrection, or saves him if he dies within Int modifier days.",
         16, costCp=2500000, spells=["true-resurrection"]),
    disc("enhance-potion", "Enhance Potion", "Int modifier times a day, a potion he drinks works at his alchemist "
                                             "level.", uses="intMod"),
    disc("eternal-potion", "Eternal Potion", "An extended potion on himself lasts until he makes another eternal.", 16,
         ["extend-potion"]),
    disc("explosive-bomb", "Explosive Bomb", "Splash radius 2 hexes; a direct hit sets the target on fire (1d6 fire a "
                                             "round until put out).", bomb_modifier=True, splashHexes=2),
    disc("extend-potion", "Extend Potion", "Int modifier times a day, a potion he drinks lasts twice as long (not "
                                           "extracts).", uses="intMod"),
    disc("fast-bombs", "Fast Bombs", "As a full-round action he throws as many bombs as his base attack allows "
                                     "attacks.", 8),
    disc("feral-mutagen", "Feral Mutagen", "With his mutagen: two claws (1d6) and a bite (1d8), all primary at full "
                                           "base attack (1d4 and 1d6 if Small), and +2 on Intimidate.",
         attacks={"medium": {"claw": "1d6", "bite": "1d8"}, "small": {"claw": "1d4", "bite": "1d6"}}),
    disc("force-bomb", "Force Bomb", "Bombs deal 1d4 force per die; a direct hit knocks prone (Reflex negates).", 8,
         bomb_modifier=True, damageType="force", damage="1d4", conditions=["prone"]),
    disc("frost-bomb", "Frost Bomb", "Bombs deal cold damage; a direct hit is staggered on its next turn (Fortitude "
                                     "negates).", bomb_modifier=True, damageType="cold", conditions=["staggered"]),
    disc("grand-mutagen", "Grand Mutagen", "Mutagen: +6 natural armor, +8/+6/+4 alchemical to Str, Dex and Con as he "
                                           "chooses, -2 to Int, Wis and Cha.", 16, ["greater-mutagen"]),
    disc("greater-mutagen", "Greater Mutagen", "Mutagen: +4 natural armor, +6 and +4 alchemical to two physical "
                                               "scores, -2 to both matching mental scores.", 12),
    disc("infuse-mutagen", "Infuse Mutagen", "For 2 Int damage and 1,000 gp, a mutagen stays potent after a new one is "
                                             "made (only the newest works).", costCp=100000),
    disc("inferno-bomb", "Inferno Bomb", "The smoke of a smoke bomb acts as incendiary cloud over twice the splash "
                                         "radius for 1 round per level.", 16, ["smoke-bomb"], True,
         spells=["incendiary-cloud"]),
    disc("infusion", "Infusion", "His extracts stay potent when set down (still using his slots) and others can drink "
                                 "them."),
    disc("madness-bomb", "Madness Bomb", "A direct hit also deals 1d4 Wis damage, but the bomb deals 2d6 less; less "
                                         "Wis damage on further hits within a day.", 12),
    disc("poison-bomb", "Poison Bomb", "The smoke of a smoke bomb acts as cloudkill over twice the splash radius for 1 "
                                       "round per level.", 12, ["smoke-bomb"], True, spells=["cloudkill"]),
    disc("precise-bombs", "Precise Bombs", "Int modifier hexes in the splash are left out of it.", hexes="intMod"),
    disc("shock-bomb", "Shock Bomb", "Bombs deal electricity damage; a direct hit is dazzled for 1d4 rounds.",
         bomb_modifier=True, damageType="electricity", conditions=["dazzled"]),
    disc("smoke-bomb", "Smoke Bomb", "The bomb also makes smoke as fog cloud over twice the splash radius for 1 round "
                                     "per level.", bomb_modifier=True, spells=["fog-cloud"]),
    disc("sticky-bomb", "Sticky Bomb", "A direct hit takes the splash damage again the next round; delayed effects of "
                                       "the bomb come a round later.", 10),
    disc("stink-bomb", "Stink Bomb", "The smoke of a smoke bomb can act as stinking cloud over twice the splash radius "
                                     "for 1 round.", 1, ["smoke-bomb"], True, spells=["stinking-cloud"]),
]
GRAND_DISCOVERIES = [
    disc("awakened-intellect", "Awakened Intellect", "+2 Intelligence, permanent.", 20),
    disc("fast-healing", "Fast Healing", "Fast healing 5.", 20, specialAbility="fast-healing", value=5),
    disc("poison-touch", "Poison Touch", "A touch that acts as the poison spell; turned on or off as a free action.",
         20, spells=["poison"]),
    disc("true-mutagen", "True Mutagen", "Mutagen: +8 natural armor and +8 alchemical to Str, Dex and Con, -2 to Int, "
                                         "Wis and Cha.", 20, ["grand-mutagen"]),
]

if __name__ == "__main__":
    check_core_tables()
    data = load("spells.json")
    by_id = {s["id"]: s for s in data["spells"]}
    not_in_index = []
    for lvl, names in FORMULAE.items():
        for name in names.split(", "):
            sid = spell_id(name)
            if sid in by_id:
                by_id[sid]["levels"]["alchemist"] = lvl
            else:
                not_in_index.append(name)
    dump("spells.json", data)
    upsert("classes.json", None, [ALCHEMIST])
    upsert("kits.json", None, [kit("alchemist", 105, [("light-crossbow", 1), ("dagger", 1)], "studded-leather", None,
                                   [("crossbow-bolts", 1)] + ADVENTURING_GEAR)], id_key="class")
    dump("alchemist-discoveries.json", {
        "note": "Alchemist discoveries (Advanced Player's Guide). A discovery can be taken from its minLevel once its "
                "requires are known; bomb modifiers (bombModifier) do not stack on one bomb. Left out: concentrate "
                "poison, sticky poison, eternal youth, philosopher's stone.",
        "discoveries": DISCOVERIES, "grandDiscoveries": GRAND_DISCOVERIES,
        "formulaeNotInIndex": sorted(not_in_index)})
    print(f"alchemist: {sum('alchemist' in s['levels'] for s in data['spells'])} formulae in the index, "
          f"{len(not_in_index)} not in it; {len(DISCOVERIES)} discoveries, {len(GRAND_DISCOVERIES)} grand")
