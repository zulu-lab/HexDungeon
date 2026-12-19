"""Class archetypes (the "subclasses" of Pathfinder 1) from the Advanced Player's Guide, verified 19-12-2026 on
legacy.aonprd.com/advancedPlayersGuide/coreClasses/<class>.html. Writes the new file archetypes.json.
An archetype changes a class: each entry of "replaces" removes a class feature (all of it, or only the levels
given; "spells" removes the class's spellcasting), "modifies" notes a feature that keeps its id but works
differently, "features" are added. Archetypes of one class can be combined when they replace different features.
Kept, two per class where the class has good ones for a dungeon crawler: barbarian (invulnerable rager, savage
barbarian), bard (arcane duelist, archivist), druid (cave druid), fighter (two-handed fighter, archer), monk (monk of
the healing hand, monk of the sacred mountain), paladin (hospitaler, undead scourge), ranger (skirmisher, guide),
rogue (scout, trapsmith). Left out: mounted ones (mounted fury, shining knight, roughrider...), the other terrain
druids (their terrain is not a dungeon), the zen archer (three of its feats are Advanced Player's Guide feats not in
feats.json), the poisoner. The cleric, sorcerer and wizard get subdomains, bloodlines and schools in that book, not
archetypes. Distances in hexes."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from class_kit import dump, feature  # noqa: E402


def rep(feature_id, levels=None):
    return {"feature": feature_id, "levels": levels}


def mod(feature_id, text, **values):
    m = {"feature": feature_id, "text": text}
    if values:
        m["values"] = values
    return m


def arch(id_, cls, name, replaces, features, modifies=(), **extra):
    return dict({"id": id_, "class": cls, "name": {"en": name, "it": None}, "source": "pf1-apg",
                 "replaces": replaces, "modifies": list(modifies), "features": features}, **extra)


def trick(id_, name, action, text):
    return {"id": id_, "name": {"en": name, "it": None}, "action": action, "text": text}


TRICKS = [
    trick("aiding-attack", "Aiding Attack", "free", "After a hit, the next ally's attack on that foe gets +2."),
    trick("bolster-companion", "Bolster Companion", "immediate", "His attacked animal companion gets +4 AC and CMD "
                                                                 "against the attack and takes half damage."),
    trick("catfall", "Catfall", "immediate", "Ignores the first 4 hexes of a fall."),
    trick("chameleon-step", "Chameleon Step", "move", "Moves up to twice his speed with no Stealth penalty for "
                                                      "moving."),
    trick("cunning-pantomime", "Cunning Pantomime", "standard", "Talks with one creature as tongues for 10 minutes "
                                                                "(-4 on Bluff and Diplomacy with it)."),
    trick("defensive-bow-stance", "Defensive Bow Stance", "swift", "His ranged attacks do not provoke until his next "
                                                                   "turn."),
    trick("deft-stand", "Deft Stand", "move", "Stands up without provoking."),
    trick("distracting-attack", "Distracting Attack", "free", "On a hit, the foe takes -2 on attacks for 1 round."),
    trick("hateful-attack", "Hateful Attack", "free", "Against a favored enemy, doubles the weapon's threat range."),
    trick("heel", "Heel", "immediate", "His moving companion does not provoke from its first hex and ends next to him."),
    trick("hobbling-attack", "Hobbling Attack", "free", "On a hit, the foe's land speed is halved for 1d4 rounds."),
    trick("quick-climb", "Quick Climb", "move", "Climbs at full speed with no penalty."),
    trick("quick-healing", "Quick Healing", "swift", "Heal check on a dying adjacent ally, or (move action) feeds a "
                                                     "potion to an unconscious one."),
    trick("quick-swim", "Quick Swim", "move", "Swims at full speed with no penalty."),
    trick("rangers-counsel", "Ranger's Counsel", "swift", "Allies within 6 hexes get +2 on one skill he has ranks in "
                                                          "for 1 round."),
    trick("rattling-strike", "Rattling Strike", "free", "On a melee hit, the foe is shaken for 1d4 rounds."),
    trick("second-chance-strike", "Second Chance Strike", "immediate", "Rerolls a missed melee attack at -5."),
    trick("sic-em", "Sic 'Em", "swift", "His companion makes one melee attack against an adjacent creature."),
    trick("skill-sage", "Skill Sage", "free", "Rolls a skill he has ranks in twice and takes the better."),
    trick("stags-leap", "Stag's Leap", "free", "A running jump without the run-up."),
    trick("surprise-shift", "Surprise Shift", "swift", "Moves 1 hex without provoking (not a 5-foot step)."),
    trick("tangling-attack", "Tangling Attack", "free", "On a hit, the foe is entangled for 1 round."),
    trick("trick-shot", "Trick Shot", "standard", "A ranged attack that ignores concealment (not total) and soft or "
                                                  "partial cover."),
    trick("uncanny-senses", "Uncanny Senses", "immediate", "+10 insight on Perception for 1 round."),
    trick("upending-strike", "Upending Strike", "free", "On a melee hit, a free trip attempt."),
    trick("vengeance-strike", "Vengeance Strike", "immediate", "When an adjacent foe hits an ally, one melee attack "
                                                               "against it at full base attack."),
]

ARCHETYPES = [
    arch("invulnerable-rager", "barbarian", "Invulnerable Rager",
         [rep("uncanny-dodge"), rep("improved-uncanny-dodge"), rep("damage-reduction"), rep("trap-sense")],
         [feature("invulnerability", "Invulnerability", [2], "DR/- equal to half barbarian level, doubled against "
                                                             "nonlethal damage.", {"dr": "floor(level / 2)"}),
          feature("extreme-endurance", "Extreme Endurance", [3, 6, 9, 12, 15, 18],
                  "Inured to hot or cold climate (her choice) as endure elements; fire or cold resistance 1 for every "
                  "three levels beyond 3rd.", {"resistance": "floor((level - 3) / 3)"})]),
    arch("savage-barbarian", "barbarian", "Savage Barbarian", [rep("trap-sense"), rep("damage-reduction")],
         [feature("naked-courage", "Naked Courage", [3, 9, 15], "With no armor (shields allowed): +1 dodge to AC and "
                                                                "+1 morale on saves against fear, +1 every six levels "
                                                                "after 3rd.", {"bonus": "1 + floor((level - 3) / 6)"}),
          feature("natural-toughness", "Natural Toughness", [7, 10, 13, 16, 19],
                  "With no armor (shields allowed): +1 natural armor, +1 every three levels after 7th.",
                  {"bonus": "1 + floor((level - 7) / 3)"})]),
    arch("arcane-duelist", "bard", "Arcane Duelist",
         [rep("bardic-knowledge"), rep("countersong"), rep("suggestion"), rep("mass-suggestion"),
          rep("versatile-performance"), rep("well-versed"), rep("lore-master"), rep("jack-of-all-trades")],
         [feature("arcane-strike", "Arcane Strike", [1], "Arcane Strike as a bonus feat.", {"feat": "arcane-strike"}),
          feature("rallying-cry", "Rallying Cry", [1], "Bardic performance: allies within 6 hexes (himself "
                                                       "included) can use his Intimidate check instead of their save "
                                                       "against fear and despair, retrying each round."),
          feature("bladethirst", "Bladethirst", [6, 9, 12, 15, 18],
                  "Bardic performance: one weapon (or 50 pieces of ammunition) within 6 hexes gains +1 enhancement, "
                  "+1 every three levels after 6th (+5 at 18th), or properties such as defending, keen or speed.",
                  {"enhancement": "1 + floor((level - 6) / 3)"}),
          feature("mass-bladethirst", "Mass Bladethirst", [18], "Bladethirst on any number of allies within 6 hexes: "
                                                                "+4 for two, +3 for three, +2 for four, +1 for five "
                                                                "or more; same power on every weapon."),
          feature("duelist-bonus-feats", "Bonus Feats", [2, 6, 10, 14, 18], "Combat Casting at 2nd, Disruptive at "
                                                                            "6th, Spellbreaker at 10th, Penetrating "
                                                                            "Strike at 14th, Greater Penetrating "
                                                                            "Strike at 18th.",
                  {"feats": {"2": "combat-casting", "6": "disruptive", "10": "spellbreaker",
                             "14": "penetrating-strike", "18": "greater-penetrating-strike"}}),
          feature("arcane-bond", "Arcane Bond", [5], "A bonded weapon as the wizard's arcane bond: once a day it casts "
                                                     "one more bard spell he knows; the hand holding it can make "
                                                     "somatic components."),
          feature("arcane-armor", "Arcane Armor", [10, 16], "Medium armor proficiency and no arcane spell failure for "
                                                            "bard spells in it; heavy armor too at 16th.")],
         proficiencies={"armor": {"10": ["medium"], "16": ["heavy"]}}),
    arch("archivist", "bard", "Archivist",
         [rep("inspire-courage"), rep("suggestion"), rep("mass-suggestion"), rep("versatile-performance"),
          rep("well-versed"), rep("lore-master"), rep("jack-of-all-trades")],
         [feature("naturalist", "Naturalist", [1, 5, 11, 17],
                  "Bardic performance, after identifying a creature with Knowledge: he and allies within 6 hexes get "
                  "+1 insight to AC, attacks and saves against that kind of monster's abilities (+1 at 5th and every "
                  "six levels after).", {"bonus": "1 + floor((level + 1) / 6)"}),
          feature("lamentable-belaborment", "Lamentable Belaborment", [6],
                  "Bardic performance, standard action, on a fascinated creature: dazed or confused while the "
                  "performance lasts (Will negates, DC 10 + half bard level + Cha modifier); damage ends it.",
                  {"dc": "10 + floor(level / 2) + chaMod", "conditions": ["dazed", "confused"]}),
          feature("pedantic-lecture", "Pedantic Lecture", [18], "Lamentable belaborment on every fascinated creature; "
                                                                "it can put them to sleep instead.",
                  {"conditions": ["asleep"]}),
          feature("archivist-lore-master", "Lore Master", [2, 8, 14, 20], "Takes 20 on a Knowledge check once a day, "
                                                                          "+1 use every six levels after 2nd.",
                  {"uses": "1 + floor((level - 2) / 6)"}),
          feature("magic-lore", "Magic Lore", [2], "+half bard level on Spellcraft to identify magic items or read "
                                                   "scrolls (can take 10); disarms magic traps as with trapfinding; "
                                                   "+4 on saves against magic traps, language-dependent effects and "
                                                   "magic writings, symbols and glyphs."),
          feature("archivist-jack-of-all-trades", "Jack of All Trades", [5, 11, 17],
                  "Uses any skill untrained; all skills are class skills at 11th; takes 10 on any skill at 17th."),
          feature("probable-path", "Probable Path", [10, 13, 16, 19], "Takes 10 on any d20 roll once a day, +1 use "
                                                                      "every three levels after 10th.",
                  {"uses": "1 + floor((level - 10) / 3)"})]),
    arch("cave-druid", "druid", "Cave Druid",
         [rep("nature-sense"), rep("woodland-stride"), rep("trackless-step"), rep("resist-natures-lure")],
         [feature("cavesense", "Cavesense", [1], "+2 on Knowledge (dungeoneering) and Survival checks."),
          feature("tunnelrunner", "Tunnelrunner", [2], "Moves through rubble and narrow passages (squeezing) at "
                                                       "normal speed and without penalty."),
          feature("lightfoot", "Lightfoot", [3], "Cannot be detected by tremorsense."),
          feature("resist-subterranean-corruption", "Resist Subterranean Corruption", [4],
                  "+2 on saves against the extraordinary, supernatural and spell-like abilities of oozes and "
                  "aberrations.")],
         [mod("wild-empathy", "Can influence oozes instead of magical beasts, at -4."),
          mod("nature-bond", "Domains: Darkness is added, Air and Weather are not available."),
          mod("wild-shape", "Gained at 6th, as a druid 2 levels lower; no plant forms; Small or Medium ooze at 10th "
                            "(beast shape III), Tiny or Large ooze at 12th (beast shape IV, no natural armor); in ooze "
                            "form immune to poison, sneak attacks and critical hits.",
              effectiveLevel="level - 2", levels=[6, 8, 10, 12, 14, 16, 18, 20])],
         classSkills={"add": ["knowledge-dungeoneering"], "remove": ["knowledge-geography"]},
         domains={"add": ["darkness"], "remove": ["air", "weather"]}),
    arch("two-handed-fighter", "fighter", "Two-Handed Fighter",
         [rep("bravery"), rep("armor-training"), rep("armor-mastery")],
         [feature("shattering-strike", "Shattering Strike", [2, 6, 10, 14, 18],
                  "+1 on CMB and CMD for sunder and +1 damage against objects, +1 every four levels after 2nd.",
                  {"bonus": "1 + floor((level - 2) / 4)"}),
          feature("overhand-chop", "Overhand Chop", [3], "A single attack (attack action or charge) with a two-handed "
                                                         "weapon adds twice his Strength bonus to damage."),
          feature("backswing", "Backswing", [7], "In a full attack with a two-handed weapon, every attack after the "
                                                 "first adds twice his Strength bonus to damage."),
          feature("piledriver", "Piledriver", [11], "Standard action: one two-handed attack; on a hit, a free bull "
                                                    "rush or trip that does not provoke."),
          feature("greater-power-attack", "Greater Power Attack", [15], "Power Attack with a two-handed weapon adds "
                                                                        "+100% damage instead of +50%."),
          feature("devastating-blow", "Devastating Blow", [19], "Standard action: one two-handed attack at -5; a hit "
                                                                "is a critical threat (critical-only weapon powers do "
                                                                "not trigger).")],
         [mod("weapon-training", "Its bonuses apply only with two-handed melee weapons.")]),
    arch("archer", "fighter", "Archer",
         [rep("bravery"), rep("armor-training"), rep("weapon-training"), rep("armor-mastery")],
         [feature("hawkeye", "Hawkeye", [2, 6, 10, 14, 18], "+1 on Perception and +1 hex of bow range increment, +1 "
                                                            "and +1 hex every four levels after 2nd.",
                  {"bonus": "1 + floor((level - 2) / 4)"}),
          feature("trick-shot", "Trick Shot", [3, 7, 11, 15], "With a bow, a disarm, feint or sunder against a target "
                                                              "within 6 hexes at -4 CMB; one more trick every four "
                                                              "levels; bull rush, grapple or trip from 11th."),
          feature("expert-archer", "Expert Archer", [5, 9, 13, 17], "+1 on attack and damage with bows, +1 every four "
                                                                    "levels after 5th.",
                  {"bonus": "1 + floor((level - 5) / 4)"}),
          feature("safe-shot", "Safe Shot", [9], "Bow attacks do not provoke attacks of opportunity."),
          feature("evasive-archer", "Evasive Archer", [13, 17], "+2 dodge to AC against ranged attacks, +4 at 17th."),
          feature("volley", "Volley", [17], "Full-round action: one bow attack at full base attack against every "
                                            "creature in a 3-hex-radius burst."),
          feature("ranged-defense", "Ranged Defense", [19], "DR 5/- against ranged attacks; immediate action: catch "
                                                            "an arrow and shoot it back, as Snatch Arrows.")],
         [mod("weapon-mastery", "Must be a type of bow.")]),
    arch("monk-of-the-healing-hand", "monk", "Monk of the Healing Hand",
         [rep("wholeness-of-body"), rep("diamond-body"), rep("quivering-palm"), rep("perfect-self")],
         [feature("ancient-healing-hand", "Ancient Healing Hand", [7], "Full-round action, 2 ki: touch another "
                                                                       "creature to heal hit points equal to monk "
                                                                       "level (not himself).", {"heal": "level"}),
          feature("ki-sacrifice", "Ki Sacrifice", [11, 15], "A 1-hour ritual using his whole ki pool (at least 6): "
                                                            "raise dead at monk level, no material component; "
                                                            "resurrection at 15th (at least 8 ki); no ki for 24 hours.",
                  {"spells": ["raise-dead", "resurrection"]}),
          feature("true-sacrifice", "True Sacrifice", [20], "All his ki: every dead ally within 10 hexes returns as "
                                                            "true resurrection, and he is destroyed forever.",
                  {"spells": ["true-resurrection"]})]),
    arch("monk-of-the-sacred-mountain", "monk", "Monk of the Sacred Mountain",
         [rep("evasion"), rep("slow-fall"), rep("high-jump"), rep("improved-evasion"),
          rep("tongue-of-the-sun-and-moon")],
         [feature("iron-monk", "Iron Monk", [2], "Toughness as a bonus feat and +1 natural armor.",
                  {"feat": "toughness"}),
          feature("bastion-stance", "Bastion Stance", [4, 16], "If he starts and ends his turn in the same hex he "
                                                               "cannot be knocked prone or moved until his next turn; "
                                                               "immune to all forced movement at 16th."),
          feature("iron-limb-defense", "Iron Limb Defense", [5], "If he starts and ends his turn in the same hex: +2 "
                                                                 "shield bonus to AC and CMD until his next turn, +4 "
                                                                 "for 1 ki (swift action)."),
          feature("adamantine-monk", "Adamantine Monk", [9, 12, 15, 18], "DR 1/-, +1 every three levels after 9th; "
                                                                         "1 ki (swift) doubles it until his next turn.",
                  {"dr": "1 + floor((level - 9) / 3)"}),
          feature("vow-of-silence", "Vow of Silence", [17], "+2 insight to AC and CMD and +4 on Perception, Sense "
                                                            "Motive and Stealth; speaking loses it for 24 hours.")]),
    arch("hospitaler", "paladin", "Hospitaler", [rep("smite-evil", [4, 10, 16]), rep("channel-positive-energy"),
                                                 rep("aura-of-justice")],
         [feature("hospitaler-channel-positive-energy", "Channel Positive Energy", [4],
                  "Channels positive energy as a cleric of paladin level - 3, 3 + Cha modifier times a day, without "
                  "spending lay on hands.", {"clericLevel": "level - 3", "uses": "3 + chaMod"}),
          feature("aura-of-healing", "Aura of Healing", [11],
                  "One channel use: a 6-hex aura for paladin level rounds; allies in it stabilize automatically and "
                  "are immune to bleed; an ally that spends a full round in it heals its Hit Dice in hit points and "
                  "can save again against one curse, disease or poison (once a day).")],
         [mod("smite-evil", "Extra uses only at 7th, 13th and 19th.",
              usesByLevel={"1": "1/day", "7": "2/day", "13": "3/day", "19": "4/day"})]),
    arch("undead-scourge", "paladin", "Undead Scourge", [rep("aura-of-resolve"), rep("aura-of-justice")],
         [feature("aura-of-life", "Aura of Life", [8], "Undead within 2 hexes take -4 on Will saves against positive "
                                                       "energy and do not heal from channeled negative energy."),
          feature("undead-annihilation", "Undead Annihilation", [11],
                  "One use of smite evil, standard action: a melee attack against an undead; on a hit it is destroyed "
                  "unless it makes a Will save (DC 10 + half level + Cha modifier); undead with twice his Hit Dice are "
                  "immune.", {"dc": "10 + floor(level / 2) + chaMod"})],
         [mod("smite-evil", "The extra damage on the first hit applies to evil undead on every smite attack, not to "
                            "evil dragons and outsiders.")]),
    arch("skirmisher", "ranger", "Skirmisher", [rep("spells")],
         [feature("hunters-tricks", "Hunter's Tricks", [5, 7, 9, 11, 13, 15, 17, 19],
                  "No spells: one hunter's trick at 5th and one more every two levels; half ranger level + Wis "
                  "modifier uses a day, shared; no trick twice.",
                  {"uses": "floor(level / 2) + wisMod", "tricks": TRICKS})]),
    arch("guide", "ranger", "Guide",
         [rep("favored-enemy"), rep("hunters-bond"), rep("evasion"), rep("quarry"), rep("improved-quarry"),
          rep("improved-evasion")],
         [feature("rangers-focus", "Ranger's Focus", [1, 4, 5, 7, 10, 13, 15, 16, 19, 20],
                  "Swift action: +2 on attack and damage against one visible foe until it drops or surrenders (+2 at "
                  "5th, 10th, 15th and 20th); once a day, +1 use at 4th and every three levels.",
                  {"bonus": "2 + 2 * floor(level / 5)", "uses": "1 + floor((level - 1) / 3)"}),
          feature("terrain-bond", "Terrain Bond", [4], "In his favored terrain, allies who see and hear him get +2 on "
                                                       "initiative, Perception, Stealth and Survival; his group leaves "
                                                       "no trail."),
          feature("rangers-luck", "Ranger's Luck", [9, 14, 19], "Once a day, reroll one of his attacks or force a foe "
                                                                "who hit him to reroll; +1 use at 14th and 19th.",
                  {"uses": "1 + floor((level - 9) / 5)"}),
          feature("inspired-moment", "Inspired Moment", [11, 19],
                  "Once a day (twice at 19th), free action until the end of his next turn: +2 hexes of speed, an "
                  "extra move or swift action, +4 on AC, attacks, skill and ability checks, automatic critical "
                  "confirmation.", {"uses": "1 + floor(level / 19)"}),
          feature("improved-rangers-luck", "Improved Ranger's Luck", [16], "+4 on his ranger's luck rerolls, -4 on "
                                                                           "the foe's.")]),
    arch("scout", "rogue", "Scout", [rep("uncanny-dodge"), rep("improved-uncanny-dodge")],
         [feature("scouts-charge", "Scout's Charge", [4], "When she charges, the target counts as flat-footed for her "
                                                          "sneak attack (not against uncanny dodge)."),
          feature("skirmisher", "Skirmisher", [8], "If she moves more than 2 hexes in a round, her first attack counts "
                                                   "as against a flat-footed foe for sneak attack (not against "
                                                   "uncanny dodge).")]),
    arch("trapsmith", "rogue", "Trapsmith", [rep("uncanny-dodge"), rep("improved-uncanny-dodge")],
         [feature("careful-disarm", "Careful Disarm", [4], "A failed Disable Device on a trap sets it off only if she "
                                                           "fails by 10 or more; then she adds twice her trap sense "
                                                           "bonus to avoid it."),
          feature("trap-master", "Trap Master", [8], "A disarmed trap can be bypassed without beating the DC by 10; a "
                                                     "magic trap can be made to let allies pass and stop foes.")]),
]

if __name__ == "__main__":
    dump("archetypes.json", {
        "note": "Class archetypes (Advanced Player's Guide). replaces: a class feature removed (levels null: all of "
                "it; \"spells\": the class's spellcasting); modifies: a feature that keeps its id but works "
                "differently; features: added. Two archetypes of a class can be taken together when they replace "
                "different features.",
        "archetypes": ARCHETYPES})
    print(f"archetypes: {len(ARCHETYPES)} for {len({a['class'] for a in ARCHETYPES})} classes")
