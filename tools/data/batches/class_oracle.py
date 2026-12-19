"""The oracle (Advanced Player's Guide), verified 19-12-2026 on legacy.aonprd.com/advancedPlayersGuide/baseClasses/
oracle.html, starting wealth on advancedBaseClasses.html. Writes the class to classes.json, its kit to kits.json, the
new file mysteries.json (mysteries, revelations, curses) and the source pf1-apg to sources.json.
The oracle casts from the cleric list (spells.json levels "cleric", "levelsKey" in the class), so every spell she can
choose is already in the index. All ten mysteries; the bonus spells of the Advanced Player's Guide (fiery body, grove
of respite, world wave, clashing rocks, slipstream, seamantle, tsunami, alter winds, winds of vengeance) are added to
spells.json by spells_apg_um_index.py. Left out: the nature revelation bonded mount (a mount companion, as for the
mounted classes and archetypes left out).
Distances in hexes (10 ft. = 2, 30 ft. = 6, 100 ft. = 20). Revelation saves: DC 10 + half oracle level + Cha
modifier."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from class_kit import ADVENTURING_GEAR, check_core_tables, dump, feature, kit, table, upsert  # noqa: E402

APG = {"id": "pf1-apg", "title": "Pathfinder Roleplaying Game Advanced Player's Guide",
       "section15": "Pathfinder Roleplaying Game Advanced Player's Guide. \u00a9 2010, Paizo Publishing, LLC; Author: "
                    "Jason Bulmahn.",
       "readFrom": ["legacy.aonprd.com (official Paizo PRD)"], "readDate": "2026-12-19"}

SPELLS_PER_DAY = [[3], [4], [5], [6, 3], [6, 4], [6, 5, 3], [6, 6, 4], [6, 6, 5, 3], [6, 6, 6, 4], [6, 6, 6, 5, 3],
                  [6, 6, 6, 6, 4], [6, 6, 6, 6, 5, 3], [6, 6, 6, 6, 6, 4], [6, 6, 6, 6, 6, 5, 3], [6, 6, 6, 6, 6, 6, 4],
                  [6, 6, 6, 6, 6, 6, 5, 3], [6, 6, 6, 6, 6, 6, 6, 4], [6, 6, 6, 6, 6, 6, 6, 5, 3],
                  [6, 6, 6, 6, 6, 6, 6, 6, 4], [6] * 9]
SPELLS_KNOWN = [[4, 2], [5, 2], [5, 3], [6, 3, 1], [6, 4, 2], [7, 4, 2, 1], [7, 5, 3, 2], [8, 5, 3, 2, 1],
                [8, 5, 4, 3, 2], [9, 5, 4, 3, 2, 1], [9, 5, 5, 4, 3, 2], [9, 5, 5, 4, 3, 2, 1], [9, 5, 5, 4, 4, 3, 2],
                [9, 5, 5, 4, 4, 3, 2, 1], [9, 5, 5, 4, 4, 4, 3, 2], [9, 5, 5, 4, 4, 4, 3, 2, 1],
                [9, 5, 5, 4, 4, 4, 3, 3, 2], [9, 5, 5, 4, 4, 4, 3, 3, 2, 1], [9, 5, 5, 4, 4, 4, 3, 3, 3, 2],
                [9, 5, 5, 4, 4, 4, 3, 3, 3, 3]]
WOUNDS = ["light-wounds", "moderate-wounds", "serious-wounds", "critical-wounds"]
CURE = [f"cure-{w}" for w in WOUNDS] + [f"cure-{w}-mass" for w in WOUNDS]
INFLICT = [f"inflict-{w}" for w in WOUNDS] + [f"inflict-{w}-mass" for w in WOUNDS]
EVEN = range(2, 19, 2)

FEATURES = [
    feature("mystery", "Mystery", [1], "Choose a mystery (mysteries.json): it adds class skills, bonus spells and the "
                                       "revelations to choose from. It cannot be changed."),
    feature("oracles-curse", "Oracle's Curse", [1], "Choose a curse (mysteries.json): a drawback that grows into "
                                                    "benefits at 5th, 10th and 15th level. It cannot be changed."),
    feature("orisons", "Orisons", [1], "Known 0-level spells can be cast at will."),
    feature("cure-or-inflict-spells", "Cure or Inflict Spells", [1],
            "Choose cure or inflict spells: all of them are added to spells known as soon as she can cast them, "
            "beyond the table.", {"cure": CURE, "inflict": INFLICT}),
    feature("revelation", "Revelation", [1, 3, 7, 11, 15, 19], "Gains a revelation of her mystery."),
    feature("mystery-spell", "Mystery Spell", EVEN, "Adds the mystery's bonus spell for this level to spells known "
                                                    "(it cannot be swapped)."),
    feature("spell-swap", "Spell Swap", range(4, 21, 2), "May swap one known spell for another of the same level "
                                                         "(not cure, inflict or mystery spells)."),
    feature("final-revelation", "Final Revelation", [20], "Gains the final revelation of her mystery."),
]
PROGRESSION = {"bab": "medium", "fortitude": "poor", "reflex": "poor", "will": "good"}
ORACLE = {
    "id": "oracle", "name": {"en": "Oracle", "it": None}, "alignment": {"forbidden": []}, "hitDie": 8,
    "skillRanks": 4, "progression": PROGRESSION, "startingWealth": {"dice": "3d6", "multiplier": 10, "averageGp": 105},
    "classSkills": ["craft", "diplomacy", "heal", "knowledge-history", "knowledge-planes", "knowledge-religion",
                    "profession", "sense-motive", "spellcraft"],
    "proficiencies": {"weapons": ["simple"], "armor": ["light", "medium"], "shields": ["except-tower"]},
    "spells": {"type": "divine", "ability": "cha", "mode": "spontaneous", "list": "cleric", "levelsKey": "cleric",
               "minLevel": 1, "perDay": SPELLS_PER_DAY, "known": {"minLevel": 0, "table": SPELLS_KNOWN},
               "casterLevel": "level", "divineFocus": False},
    "features": FEATURES, "source": "pf1-apg", "table": table(PROGRESSION, FEATURES)}


def rev(id_, name, text, min_level=1, **values):
    r = {"id": id_, "name": {"en": name, "it": None}, "minLevel": min_level, "text": text}
    if values:
        r["values"] = values
    return r


def spells(*ids):
    return {str(lv): ({"id": i} if isinstance(i, str) else i) for lv, i in zip(EVEN, ids)}


COMBAT_HEALER = rev("combat-healer", "Combat Healer",
                    "Cast a cure spell as a swift action, as with Quicken Spell, by spending two spell slots of its "
                    "level; 1/day at 7th, +1 every four levels after.", 7, uses="1 + floor((level - 7) / 4)")


def mystery(id_, name, skills, bonus, revelations, final):
    return {"id": id_, "name": {"en": name, "it": None}, "source": "pf1-apg", "classSkills": skills,
            "spells": bonus, "revelations": revelations,
            "finalRevelation": {"id": f"{id_}-final-revelation", "name": {"en": "Final Revelation", "it": None},
                                "text": final}}


MYSTERIES = [
    mystery("battle", "Battle", ["intimidate", "knowledge-engineering", "perception", "ride"],
            spells("enlarge-person", "fog-cloud", "magic-vestment", "wall-of-fire", "righteous-might",
                   "bulls-strength-mass", "control-weather", "earthquake", "storm-of-vengeance"),
            [rev("battlecry", "Battlecry", "Standard action: allies within 20 hexes who hear you gain +1 morale on "
                                           "attacks, skill checks and saves for Cha modifier rounds (+2 at 10th); "
                                           "1/day, +1 at 5th and every 5 levels after.", uses="1 + floor(level / 5)"),
             rev("battlefield-clarity", "Battlefield Clarity",
                 "Immediate action, after failing a save against blinded, deafened, frightened, panicked, paralyzed, "
                 "shaken or stunned: reroll with +4 insight and keep the second roll; 1/day, +1 at 7th and 15th."),
             COMBAT_HEALER,
             rev("iron-skin", "Iron Skin", "1/day (2/day at 15th): DR 10/adamantine as stoneskin, caster level = oracle "
                                           "level.", 11),
             rev("maneuver-mastery", "Maneuver Mastery",
                 "Choose a combat maneuver: use oracle level as base attack for its CMB; the Improved feat at 7th and "
                 "the Greater feat at 11th, without prerequisites."),
             rev("resiliency", "Resiliency", "Not disabled or staggered at exactly 0 hp; Diehard at 7th (no "
                                             "prerequisite); at 11th a standard action while disabled costs no hp."),
             rev("skill-at-arms", "Skill at Arms", "Proficient with all martial weapons and heavy armor."),
             rev("surprising-charge", "Surprising Charge", "1/day, move up to your speed as an immediate action; +1 "
                                                           "use at 7th and 15th."),
             rev("war-sight", "War Sight", "Roll initiative twice and take either; at 7th always act in the surprise "
                                           "round (last if you missed the ambush); at 11th roll three times."),
             rev("weapon-mastery", "Weapon Mastery", "Weapon Focus with a weapon you are proficient with; Improved "
                                                     "Critical at 8th and Greater Weapon Focus at 12th, without "
                                                     "prerequisites.")],
            "A full attack and a move in one full-round action, in either order; your critical hits ignore DR; +4 "
            "insight to AC against confirming critical hits on you; you die only below minus twice your Constitution."),
    mystery("bones", "Bones", ["bluff", "disguise", "intimidate", "stealth"],
            spells("cause-fear", "false-life", "animate-dead", "fear", "slay-living", "circle-of-death",
                   "control-undead", "horrid-wilting", "wail-of-the-banshee"),
            [rev("armor-of-bones", "Armor of Bones", "+4 armor bonus (+2 at 7th and every four levels after); DR "
                                                     "5/bludgeoning at 13th; 1 hour per oracle level each day, in "
                                                     "1-hour blocks.", armorBonus="4 + 2 * max(0, floor((level - 3) / 4))"),
             rev("bleeding-wounds", "Bleeding Wounds", "Creatures damaged by your negative energy also bleed 1 per "
                                                       "round (+1 at 5th and every 5 levels); a DC 15 Heal check or "
                                                       "any healing stops it.", bleed="1 + floor(level / 5)"),
             rev("deaths-touch", "Death's Touch", "Melee touch: 1d6 negative energy + 1 per two oracle levels; it heals "
                                                  "undead instead and gives them +2 channel resistance for 1 minute; "
                                                  "3 + Cha modifier times per day.", uses="3 + chaMod"),
             rev("near-death", "Near Death", "+2 insight on saves against disease, mind-affecting effects and poison; "
                                             "also death effects, sleep and stunning at 7th; +4 at 11th."),
             rev("raise-the-dead", "Raise the Dead",
                 "Standard action: summon a skeleton or zombie (templates.json) with Hit Dice = oracle level for Cha "
                 "modifier rounds; a bloody skeleton or fast zombie from 7th, advanced from 15th; 1/day, 2/day at "
                 "10th.", uses="1 + min(1, floor(level / 10))", templates=["skeleton", "zombie", "advanced"],
                 variantsFromLevel={"7": ["bloody", "fast"]}, advancedFromLevel=15),
             rev("resist-life", "Resist Life", "Treated as undead for positive and negative energy; not affected by "
                                               "turn or command undead; channel resistance +2 at 7th, +4 at 11th, +6 "
                                               "at 15th."),
             rev("soul-siphon", "Soul Siphon", "Ranged touch within 6 hexes: one negative level for Cha modifier "
                                               "minutes, and you heal hit points equal to your oracle level; 1/day, +1 "
                                               "at 11th and every four levels after.", 7),
             rev("spirit-walk", "Spirit Walk", "Standard action: incorporeal and invisible for oracle level rounds; "
                                               "you can only move; a standard action ends it; 1/day, 2/day at 15th.",
                 11),
             rev("undead-servitude", "Undead Servitude", "Command Undead as a bonus feat; channel negative energy 3 + "
                                                         "Cha modifier times per day, only for Command Undead.",
                 feat="command-undead"),
             rev("voice-of-the-grave", "Voice of the Grave", "Speak with dead for oracle level rounds per day; at 5th "
                                                             "and every 5 levels the corpse takes a cumulative -2 on "
                                                             "its Will save.")],
            "Bleed or stabilize as a free action once per round; you stabilize automatically; animate dead at will "
            "with no material component (Hit Dice limit still applies); power word kill 1/day on a creature of 150 hp "
            "or less."),
    mystery("flame", "Flame", ["acrobatics", "climb", "intimidate", "perform"],
            spells("burning-hands", "resist-energy", "fireball", "wall-of-fire",
                   {"id": "summon-monster-v", "limit": "fire elementals only"}, "fire-seeds", "fire-storm",
                   "incendiary-cloud", "fiery-body"),
            [rev("burning-magic", "Burning Magic", "A creature that fails its save against fire damage from your spell "
                                                   "catches fire: 1 fire per spell level at the start of its turns for "
                                                   "1d4 rounds; a move action and a Reflex save put it out."),
             rev("cinder-dance", "Cinder Dance", "+2 hexes of base speed; Nimble Moves at 5th and Acrobatic Steps at "
                                                 "10th as bonus feats. Not with the lame curse.",
                 excludesCurse="lame"),
             rev("fire-breath", "Fire Breath", "Standard action: 3-hex cone, 1d4 fire per oracle level, Reflex half; "
                                               "1/day, +1 at 5th and every 5 levels.", uses="1 + floor(level / 5)",
                 damage="1d4", diceCount="level"),
             rev("firestorm", "Firestorm", "Standard action, 1/day: one 2-hex cube of fire per oracle level, touching "
                                           "each other and you; 1d6 fire per oracle level, Reflex half; lasts Cha "
                                           "modifier rounds.", 11),
             rev("form-of-flame", "Form of Flame", "1/day for 1 hour per level: a fire elemental, Small at 7th "
                                                   "(elemental body I), Medium at 9th, Large at 11th, Huge at 13th.", 7),
             rev("gaze-of-flames", "Gaze of Flames", "See through fire, fog and smoke without penalty; at 7th look "
                                                     "through any flame within 2 hexes per level as clairvoyance, "
                                                     "oracle level rounds per day."),
             rev("heat-aura", "Heat Aura", "Swift action: 1d4 fire per two oracle levels to all within 2 hexes, Reflex "
                                           "half, and 20% concealment until your next turn; 1/day, +1 at 5th and every "
                                           "5 levels.", uses="1 + floor(level / 5)"),
             rev("molten-skin", "Molten Skin", "Resist fire 5, 10 at 5th, 20 at 11th; immune to fire at 17th."),
             rev("touch-of-flame", "Touch of Flame", "Melee touch: 1d6 fire + 1 per two oracle levels, 3 + Cha "
                                                     "modifier times per day; at 11th your weapons count as flaming.",
                 uses="3 + chaMod"),
             rev("wings-of-fire", "Wings of Fire", "Swift action: fly 12 hexes (average) for 1 minute per oracle level "
                                                   "each day, in 1-minute blocks.", 7)],
            "Apply Enlarge, Extend, Silent or Still Spell to any fire spell without raising its level or casting time."),
    mystery("heavens", "Heavens", ["fly", "knowledge-arcana", "perception", "survival"],
            spells("color-spray", "hypnotic-pattern", "daylight", "rainbow-pattern", "overland-flight",
                   "chain-lightning", "prismatic-spray", "sunburst", "meteor-swarm"),
            [rev("awesome-display", "Awesome Display", "Against your pattern illusions, creatures count their Hit Dice "
                                                       "minus your Cha modifier."),
             rev("coat-of-many-stars", "Coat of Many Stars", "+4 armor bonus (+2 at 7th and every four levels after); "
                                                             "DR 5/slashing at 13th; 1 hour per oracle level each day.",
                 armorBonus="4 + 2 * max(0, floor((level - 3) / 4))"),
             rev("dweller-in-darkness", "Dweller in Darkness", "1/day, phantasmal killer; at 17th more than one "
                                                               "creature can see it, as weird.", 11),
             rev("guiding-star", "Guiding Star", "Under the open night sky: know where you are and add Cha modifier "
                                                 "to Wisdom checks; once per night cast a spell with Empower, Extend, "
                                                 "Silent or Still Spell at no cost."),
             rev("interstellar-void", "Interstellar Void", "Standard action: one target within 6 hexes takes 1d6 cold "
                                                           "per oracle level, Fortitude half; fatigued at 10th, "
                                                           "exhausted and stunned 1 round at 15th; 1/day, 2/day at "
                                                           "10th."),
             rev("lure-of-the-heavens", "Lure of the Heavens", "No tracks; at 5th hover a few inches above the ground "
                                                               "or liquids; at 10th fly for oracle level minutes per "
                                                               "day."),
             rev("mantle-of-moonlight", "Mantle of Moonlight", "Immune to lycanthropy; a touch forces a lycanthrope "
                                                               "into humanoid form for oracle level rounds; at 5th the "
                                                               "touch can force rage, 1/day +1 every 5 levels."),
             rev("moonlight-bridge", "Moonlight Bridge", "A 2-hex-wide bridge 2 hexes long per oracle level, until "
                                                         "crossed or 24 hours; Cha bonus times per day; attacked, it "
                                                         "acts as wall of force."),
             rev("spray-of-shooting-stars", "Spray of Shooting Stars",
                 "Standard action: a ball within 12 hexes bursts in a 1-hex radius for 1d4 fire per level, Reflex half; "
                 "one ball per day, +1 at 5th and every 5 levels; several can be fired at once.",
                 uses="1 + floor(level / 5)"),
             rev("star-chart", "Star Chart", "1/day, 10 minutes of contemplation: the effect of commune.", 7)],
            "Cha modifier to all saves; you stabilize automatically; immune to fear; critical threats are confirmed "
            "automatically; if you die you are reborn 3 days later (as reincarnate)."),
    mystery("life", "Life", ["handle-animal", "knowledge-nature", "survival"],
            spells("detect-undead", "restoration-lesser", "neutralize-poison", "restoration", "breath-of-life", "heal",
                   "restoration-greater", "heal-mass", "true-resurrection"),
            [rev("channel", "Channel", "Channel positive energy as a cleric of your oracle level, 1 + Cha modifier times "
                                       "per day.", uses="1 + chaMod"),
             COMBAT_HEALER,
             rev("delay-affliction", "Delay Affliction", "Immediate action after failing a save against disease or "
                                                         "poison: ignore it for 1 hour per oracle level; 1/day, +1 at "
                                                         "7th and 15th."),
             rev("energy-body", "Energy Body", "Standard action, oracle level rounds per day: become living energy; "
                                               "undead that hit you take 1d6 + level positive energy; allies you pass "
                                               "through heal 1d6 + level once per round."),
             rev("enhanced-cures", "Enhanced Cures", "Your cure spells cap their bonus at your oracle level instead of "
                                                     "the spell's maximum."),
             rev("healing-hands", "Healing Hands", "+4 on Heal checks; first aid or poison treatment on two creatures "
                                                   "with one standard action; long-term care on yourself."),
             rev("life-link", "Life Link", "Standard action to bond with a creature (one bond per oracle level): if it "
                                           "is 5 or more hp below maximum, at the start of your turn it heals 5 and you "
                                           "take 5."),
             rev("lifesense", "Lifesense", "Notice and locate living creatures within 6 hexes, as blindsight.", 11),
             rev("safe-curing", "Safe Curing", "Spells that cure hit point damage do not provoke attacks of "
                                               "opportunity."),
             rev("spirit-boost", "Spirit Boost", "Healing beyond full hit points becomes temporary hit points (up to "
                                                 "your oracle level) for oracle level rounds.")],
            "Immune to bleed, death attacks, exhaustion, fatigue, nausea, negative levels and sickened; ability "
            "damage and drain never lower a score below 1; you automatically pass saves against massive damage; you "
            "die only below minus twice your Constitution."),
    mystery("lore", "Lore", ["appraise", "knowledge-arcana", "knowledge-dungeoneering", "knowledge-engineering",
                             "knowledge-geography", "knowledge-history", "knowledge-local", "knowledge-nature",
                             "knowledge-nobility", "knowledge-planes", "knowledge-religion"],
            spells("identify", "tongues", "locate-object", "legend-lore", "contact-other-plane", "owls-wisdom-mass",
                   "vision", "moment-of-prescience", "time-stop"),
            [rev("arcane-archivist", "Arcane Archivist", "1/day cast a sorcerer/wizard spell from your spellbook with a "
                                                         "slot one level higher; the spell is erased from the book.",
                 11),
             rev("automatic-writing", "Automatic Writing", "1/day, an hour of meditation: augury (90%), divination at "
                                                           "5th, commune with no material component at 8th."),
             rev("brain-drain", "Brain Drain", "Standard action, an intelligent foe within 20 hexes: 1d4 per oracle "
                                               "level, Will negates (mind-affecting); then you can use its Knowledge "
                                               "bonus; 1/day, +1 at 5th and every 5 levels.",
                 uses="1 + floor(level / 5)", damage="1d4", diceCount="level"),
             rev("focused-trance", "Focused Trance", "Trance for 1d6 rounds (move actions only): oracle level on saves "
                                                     "against sonic and gaze attacks, then one Intelligence skill check "
                                                     "at +20; Cha modifier times per day.", uses="chaMod"),
             rev("lore-keeper", "Lore Keeper", "Use Charisma instead of Intelligence on Knowledge checks."),
             rev("mental-acuity", "Mental Acuity", "+1 inherent bonus to Intelligence, +1 more every three oracle "
                                                   "levels after.", 7, bonus="1 + floor((level - 7) / 3)"),
             rev("sidestep-secret", "Sidestep Secret", "Add Charisma instead of Dexterity to AC and Reflex saves; "
                                                       "armor's maximum Dex bonus applies to Charisma."),
             rev("spontaneous-symbology", "Spontaneous Symbology", "Cast any spell with 'symbol' in its name with a "
                                                                   "slot of its level, even if not known.", 11),
             rev("think-on-it", "Think On It", "1/day, retry a failed Knowledge check with +10."),
             rev("whirlwind-lesson", "Whirlwind Lesson", "Study a magic tome in 8 hours instead of 48; share it with "
                                                         "one character at 7th, with oracle level characters at "
                                                         "15th.")],
            "Take 20 on all Knowledge checks; 1/day wish with no material component (no ability score bonuses and no "
            "spells with costly components)."),
]

MYSTERIES += [
    mystery("nature", "Nature", ["climb", "fly", "knowledge-nature", "ride", "survival", "swim"],
            spells("charm-animal", "barkskin", "speak-with-plants", "grove-of-respite", "awaken", "stone-tell",
                   "creeping-doom", "animal-shapes", "world-wave"),
            [rev("erosion-touch", "Erosion Touch", "Melee touch: 1d6 per oracle level to an object or construct (a "
                                                   "sunder against a held object); 1/day, +1 every three levels.",
                 uses="1 + floor(level / 3)", damage="1d6", diceCount="level"),
             rev("friend-to-the-animals", "Friend to the Animals", "All summon nature's ally spells join her list "
                                                                   "(still learned as spells known); animals within 6 "
                                                                   "hexes add her Cha modifier to their saves."),
             rev("life-leach", "Life Leach", "Standard action, a living creature within 6 hexes: 1d6 per two oracle "
                                             "levels (max 10d6), Fortitude half; she gains as many temporary hit "
                                             "points (up to its hp + Con) for Cha modifier hours; 1/day, +1 every four "
                                             "levels after 7th.", 7, uses="1 + floor((level - 7) / 4)", damage="1d6",
                 diceCount="min(10, floor(level / 2))"),
             rev("natural-divination", "Natural Divination", "10 minutes: within a day, Cha modifier as an insight "
                                                             "bonus on one save, or +10 on one skill check, or +4 on "
                                                             "one initiative check, declared before the roll; 1/day, "
                                                             "+1 every four levels.", uses="1 + floor(level / 4)"),
             rev("natures-whispers", "Nature's Whispers", "Charisma instead of Dexterity to AC and CMD; losing her "
                                                          "Dexterity bonus loses the Charisma one."),
             rev("speak-with-animals", "Speak with Animals", "Talks with one kind of animal as speak with animals; one "
                                                             "more kind every three levels."),
             rev("spirit-of-nature", "Spirit of Nature", "In natural places she stabilizes automatically below 0 hp; "
                                                         "fast healing 1 for 1d4 rounds when brought below 0 at 5th, "
                                                         "anywhere at 10th, fast healing 3 at 15th."),
             rev("transcendental-bond", "Transcendental Bond", "Telepathy with Cha modifier allies (chosen by touch) "
                                                               "for oracle level rounds a day; at 10th, once a day "
                                                               "she can cast a touch spell on one of them at range."),
             rev("undo-artifice", "Undo Artifice", "Polymorph any object on nonliving objects only, permanent, no "
                                                   "copied spells; Fortitude negates (+1 per 5,000 gp of a magic "
                                                   "item); Cha modifier times a day.", 11, uses="chaMod")],
            "Once a day, a full-round action: a cocoon for 8 hours, then she emerges as a plant, animal or humanoid "
            "(a new type each time), fully healed, cured of poison, disease and ability damage."),
    mystery("stone", "Stone", ["appraise", "climb", "intimidate", "survival"],
            spells("magic-stone", "stone-call", "meld-into-stone", "wall-of-stone", "stoneskin", "stone-tell",
                   "statue", "repel-metal-or-stone", "clashing-rocks"),
            [rev("acid-skin", "Acid Skin", "Resist acid 5, 10 at 5th, 20 at 11th; immune to acid at 17th."),
             rev("clobbering-strike", "Clobbering Strike", "After a critical hit with an attack-roll spell, a swift "
                                                           "action trip that does not provoke and cannot be "
                                                           "returned."),
             rev("crystal-sight", "Crystal Sight", "Sees through stone, earth or sand up to her oracle level in feet "
                                                   "(a twelfth through metal), oracle level rounds a day."),
             rev("earth-glide", "Earth Glide", "Free action: swims through earth (not worked stone or metal) at her "
                                               "land speed, 1 minute per oracle level a day; passengers cost extra "
                                               "minutes.", 7),
             rev("mighty-pebble", "Mighty Pebble", "Standard action: a thrown pebble (range increment 4 hexes, +1 "
                                                   "enhancement per four levels) bursts for 1d6 bludgeoning per two "
                                                   "oracle levels (min 1d6), half to adjacent creatures (Reflex "
                                                   "negates); 1/day, +1 at 5th and every 5 levels.",
                 uses="1 + floor(level / 5)", damage="1d6", diceCount="max(1, floor(level / 2))"),
             rev("rock-throwing", "Rock Throwing", "+1 racial on attacks with thrown rocks two sizes smaller than "
                                                   "her: range increment 4 hexes, 5 increments, 2d4 (2d3 if Small) + "
                                                   "1.5 times Strength bonus."),
             rev("shard-explosion", "Shard Explosion", "Swift action: a 2-hex burst deals 1d6 piercing per two oracle "
                                                       "levels (min 1d6), Reflex half; difficult terrain until her "
                                                       "next turn; 1/day, +1 at 5th and every 5 levels.",
                 uses="1 + floor(level / 5)", damage="1d6", diceCount="max(1, floor(level / 2))"),
             rev("steelbreaker-skin", "Steelbreaker Skin", "Standard action, 1/day for 1 minute per level: weapons "
                                                           "that hit her take damage equal to her oracle level "
                                                           "(ignoring up to 10 hardness at 15th).", 7),
             rev("stone-stability", "Stone Stability", "+4 CMD against bull rush and trip on the ground; Improved "
                                                       "Trip at 5th and Greater Trip at 10th, without prerequisites.",
                 feat="improved-trip"),
             rev("touch-of-acid", "Touch of Acid", "Melee touch: 1d6 acid + 1 per two oracle levels, 3 + Cha modifier "
                                                   "times a day; at 11th her weapons deal +1d6 acid.",
                 uses="3 + chaMod")],
            "Apply Enlarge, Extend, Silent or Still Spell to any acid or earth spell without raising its level or "
            "casting time."),
    mystery("waves", "Waves", ["acrobatics", "escape-artist", "knowledge-nature", "swim"],
            spells("touch-of-the-sea", "slipstream", "water-breathing", "wall-of-ice", "geyser", "fluid-form",
                   "vortex", "seamantle", "tsunami"),
            [rev("blizzard", "Blizzard", "Standard action, 1/day: one 2-hex cube of storm per oracle level, touching "
                                         "each other and her; 1d4 cold per oracle level, Reflex half; icy ground; "
                                         "total concealment beyond 1 hex; lasts Cha modifier rounds.", 11),
             rev("fluid-nature", "Fluid Nature", "+4 CMD against bull rush, drag, grapple, reposition and trip; -4 to "
                                                 "foes confirming critical hits on her; Dodge at 5th.",
                 feat="dodge"),
             rev("fluid-travel", "Fluid Travel", "Walks on liquids (lava still burns) at land speed; at 7th can swim "
                                                 "underwater at 12 hexes and breathe water; 1 hour per oracle level a "
                                                 "day."),
             rev("freezing-spells", "Freezing Spells", "A creature that fails its save against her cold-damage spell "
                                                       "is slowed for 1 round (1d4 rounds at 11th)."),
             rev("ice-armor", "Ice Armor", "+4 armor bonus (+2 at 7th and every four levels after); DR 5/piercing at "
                                           "13th; +2 in the cold, -2 in great heat; 1 hour per oracle level a day.",
                 armorBonus="4 + 2 * max(0, floor((level - 3) / 4))"),
             rev("icy-skin", "Icy Skin", "Resist cold 5, 10 at 5th, 20 at 11th; immune to cold at 17th."),
             rev("punitive-transformation", "Punitive Transformation", "Turns a foe into a harmless animal as "
                                                                       "baleful polymorph for 1 round per level; Cha "
                                                                       "modifier times a day.", 7, uses="chaMod",
                 spells=["baleful-polymorph"]),
             rev("water-form", "Water Form", "1/day for 1 hour per level: a water elemental, Small at 7th "
                                             "(elemental body I), Medium at 9th, Large at 11th, Huge at 13th.", 7),
             rev("water-sight", "Water Sight", "Sees through fog and mist; at 7th scries through a calm pool, greater "
                                               "scrying at 15th; oracle level rounds a day.",
                 spells=["scrying", "scrying-greater"]),
             rev("wintry-touch", "Wintry Touch", "Melee touch: 1d6 cold + 1 per two oracle levels, 3 + Cha modifier "
                                                 "times a day; at 11th her weapons are frost weapons.",
                 uses="3 + chaMod")],
            "Apply Enlarge, Extend, Silent or Still Spell to any cold or water spell without raising its level or "
            "casting time."),
    mystery("wind", "Wind", ["acrobatics", "escape-artist", "fly", "stealth"],
            spells("alter-winds", "gust-of-wind", "cloak-of-winds", "river-of-wind", "control-winds", "sirocco",
                   "control-weather", "whirlwind", "winds-of-vengeance"),
            [rev("air-barrier", "Air Barrier", "+4 armor bonus (+2 at 7th and every four levels after); at 13th "
                                               "ranged attacks against her have a 50% miss chance; 1 hour per oracle "
                                               "level a day.", armorBonus="4 + 2 * max(0, floor((level - 3) / 4))"),
             rev("gaseous-form", "Gaseous Form", "Standard action: gaseous form for 1 minute per oracle level a day; "
                                                 "passengers cost extra minutes.", 7, spells=["gaseous-form"]),
             rev("invisibility", "Invisibility", "Standard action: invisibility for 1 minute per oracle level a day; "
                                                 "from 9th greater invisibility, each round costing 1 minute.", 3,
                 spells=["invisibility", "invisibility-greater"]),
             rev("lightning-breath", "Lightning Breath", "Standard action: a 6-hex line, 1d4 electricity per oracle "
                                                         "level, Reflex half; 1/day, +1 at 5th and every 5 levels.",
                 uses="1 + floor(level / 5)", damage="1d4", diceCount="level"),
             rev("spark-skin", "Spark Skin", "Resist electricity 5, 10 at 5th, 20 at 11th; immune at 17th."),
             rev("thunderburst", "Thunderburst", "Standard action: a blast within 20 hexes, 4-hex radius (+1 hex per "
                                                 "four levels after 7th), 1d6 bludgeoning per oracle level and "
                                                 "deafened 1 hour, Fortitude half and not deafened; 1/day, +1 at 11th "
                                                 "and every four levels.", 7, uses="1 + floor((level - 7) / 4)",
                 damage="1d6", diceCount="level", conditions=["deafened"]),
             rev("touch-of-electricity", "Touch of Electricity", "Melee touch: 1d6 electricity + 1 per two oracle "
                                                                 "levels, 3 + Cha modifier times a day; at 11th her "
                                                                 "weapons are shock weapons.", uses="3 + chaMod"),
             rev("vortex-spells", "Vortex Spells", "A critical hit with an attack spell staggers the target for 1 "
                                                   "round (1d4 rounds at 11th).", conditions=["staggered"]),
             rev("wind-sight", "Wind Sight", "Ignores Perception penalties from wind and the first 20 hexes of "
                                             "distance; at 7th, standard action: sees and hears any place air can "
                                             "reach in range, as clairaudience/clairvoyance, oracle level rounds a "
                                             "day.", spells=["clairaudience-clairvoyance"]),
             rev("wings-of-air", "Wings of Air", "Swift action: fly 12 hexes (good), 18 hexes (perfect) at 10th, 1 "
                                                 "minute per oracle level a day.", 7)],
            "Apply Enlarge, Extend, Silent or Still Spell to any air or electricity spell without raising its level or "
            "casting time."),
]

CURSES = [
    {"id": "clouded-vision", "name": {"en": "Clouded Vision", "it": None}, "source": "pf1-apg",
     "levels": {"1": "You see no farther than 6 hexes, but have darkvision to that range.",
                "5": "Sight and darkvision reach 12 hexes.", "10": "Blindsense 6 hexes.", "15": "Blindsight 3 hexes."},
     "specialAbilities": {"10": {"id": "blindsense", "rangeHexes": 6}, "15": {"id": "blindsight", "rangeHexes": 3}}},
    {"id": "deaf", "name": {"en": "Deaf", "it": None}, "source": "pf1-apg",
     "levels": {"1": "Deafened (-4 initiative and the other penalties); all your spells are cast as with Silent Spell, "
                     "at no cost.",
                "5": "+3 competence on Perception checks that don't use hearing; the initiative penalty is -2.",
                "10": "Scent; no initiative penalty.", "15": "Tremorsense 6 hexes."},
     "conditions": ["deafened"],
     "specialAbilities": {"10": {"id": "scent"}, "15": {"id": "tremorsense", "rangeHexes": 6}}},
    {"id": "haunted", "name": {"en": "Haunted", "it": None}, "source": "pf1-apg",
     "levels": {"1": "Drawing a stored item takes a standard action; dropped items land 2 hexes away in a random "
                     "direction. Adds mage hand and ghost sound to spells known.",
                "5": "Adds levitate and minor image.", "10": "Adds telekinesis.", "15": "Adds reverse gravity."},
     "spellsKnown": {"1": ["mage-hand", "ghost-sound"], "5": ["levitate", "minor-image"], "10": ["telekinesis"],
                     "15": ["reverse-gravity"]}},
    {"id": "lame", "name": {"en": "Lame", "it": None}, "source": "pf1-apg",
     "levels": {"1": "Base land speed -2 hexes (-1 if under 6); load never reduces your speed.",
                "5": "Immune to fatigued (not exhausted).", "10": "Armor never reduces your speed.",
                "15": "Immune to exhausted."}},
    {"id": "tongues", "name": {"en": "Tongues", "it": None}, "source": "pf1-apg",
     "levels": {"1": "In combat you speak and understand only one chosen language (Abyssal, Aklo, Aquan, Auran, "
                     "Celestial, Ignan, Infernal or Terran), gained as a bonus language; spellcasting is not hindered.",
                "5": "A second such language, also usable in combat.",
                "10": "You understand any spoken language, as tongues, even in combat.",
                "15": "You speak and understand any language, still limited in combat."},
     "languageChoices": ["abyssal", "aklo", "aquan", "auran", "celestial", "ignan", "infernal", "terran"]},
    {"id": "wasting", "name": {"en": "Wasting", "it": None}, "source": "pf1-apg",
     "levels": {"1": "-4 on Charisma-based skill checks except Intimidate; +4 competence on saves against disease.",
                "5": "Immune to sickened (not nauseated).", "10": "Immune to disease.", "15": "Immune to nauseated."}},
]

MYSTERIES_FILE = {
    "note": "Oracle mysteries and curses (Advanced Player's Guide). A mystery's spells are keyed by the oracle level "
            "that adds them to spells known; a revelation can be taken from its minLevel. Left out: the nature "
            "revelation bonded mount.",
    "mysteries": MYSTERIES, "curses": CURSES}

if __name__ == "__main__":
    check_core_tables()
    upsert("classes.json", None, [ORACLE])
    upsert("kits.json", None, [kit("oracle", 105, [("heavy-mace", 1), ("light-crossbow", 1)], "hide-armor",
                                   "heavy-wooden-shield",
                                   [("crossbow-bolts", 1), ("spell-component-pouch", 1)] + ADVENTURING_GEAR)],
           id_key="class")
    dump("mysteries.json", MYSTERIES_FILE)
    upsert("sources.json", "sources", [APG])
    print(f"oracle: {len(MYSTERIES)} mysteries, {sum(len(m['revelations']) for m in MYSTERIES)} revelations, "
          f"{len(CURSES)} curses")
