"""Racial feats of the Advanced Race Guide for the 16 races of the game, and teamwork feats of Ultimate Combat, up to
4th level (base attack bonus, caster level, character level and channel dice a 4th-level character can have, at most
4 skill ranks). Verified 19-12-2026 on legacy.aonprd.com/advancedRaceGuide/coreRaces/<race>.html,
advancedRaceGuide/featuredRaces/<races>.html and ultimateCombat/ultimateCombatFeats.html; adds the source pf1-uc.

Left out, with the reason:
- Hard-Headed (helmets), Gnome Weapon Focus and Orc Weapon Expertise (no gnome or orc weapons), Demoralizing Lash
  (no whips or flails), Goblin Gunslinger (no firearms): the equipment they need is not in the game.
- Half-Drow Paragon, Fortunate One, Improved Low Blow, Lucky Healer, Sure and Fleet: they need alternate racial traits
  the races of the game do not have.
- Haunted Gnome (its spell is not in the game), Earth Child Style and Twin Thunders (style and two-weapon chains),
  Cavalry Formation (mounted combat).
- Above 4th level: Spirit of the Wild, Improved Channel Force, Angel Wings, Flame Heart, Tangle Feet, Burrowing Teeth,
  Claw Pounce, Blood Beak, Tengu Wings, Deathless Initiate, Broken Wing Gambit, Combat Medic, Improved Back to Back,
  Coordinated Charge, Improved Feint Partner, Target of Opportunity, Seize the Moment, and the higher feats of each
  race.
Only the parts that work in the game are kept: Armor of the Pit and Draconic Aspect without the scaled-skin and
dragon-scaled options, Catfolk Exemplar without Aspect of the Beast, Fiend Sight taken once, Heavenly Radiance with
the options up to 4th level that the game has.
Prerequisites: races names the races exactly as the book does (a half-orc counts as an orc and a half-elf as an elf,
by their racial traits); racialTraits needs one of the listed traits. Distances in hexes (1 hex = 5 ft)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from class_kit import upsert  # noqa: E402

UC = {"id": "pf1-uc", "title": "Pathfinder Roleplaying Game Ultimate Combat",
      "section15": "Pathfinder Roleplaying Game Ultimate Combat. \u00a9 2011, Paizo Publishing, LLC; Authors: Dennis Baker, "
                   "Jesse Benner, Benjamin Bruck, Jason Bulmahn, Brian J. Cortijo, Jim Groves, Tim Hitchcock, Richard "
                   "A. Hunt, Colin McComb, Jason Nelson, Tom Phillips, Patrick Renie, Sean K Reynolds, and Russ Taylor.",
      "readFrom": ["legacy.aonprd.com (official Paizo PRD)"], "readDate": "2026-12-19"}

COMPANION = ["nature-bond", "hunters-bond", "divine-bond"]
FAMILIAR = ["arcane-bond", "witchs-familiar"]
ELVEN_MELEE = ["elven-curve-blade", "longsword", "rapier"]


def feat(id_, name, types, prereq, benefit, effects=None, source="pf1-arg", **extra):
    f = {"id": id_, "name": {"en": name, "it": None}, "types": types, "source": source, "prerequisites": prereq,
         "benefit": benefit}
    if effects:
        f["effects"] = effects
    f.update(extra)
    return f


def mod(stat, value, bonus_type, when=None):
    m = {"type": "modifier", "stat": stat, "value": value, "bonusType": bonus_type}
    if when:
        m["when"] = when
    return m


def rule(id_, **kw):
    return dict({"type": "rule", "id": id_}, **kw)


def race(*ids, **kw):
    return dict({"races": list(ids)}, **kw)


ORCS = ("half-orc", "orc")
NONLAWFUL_ORCS = race(*ORCS, alignment="nonlawful")

DWARF = [
    feat("brewmaster", "Brewmaster", ["general"], race("dwarf", ranks={"craft": 1, "profession": 1},
                                                       other="the ranks are in Craft (alchemy) and Profession (brewer)"),
         "+2 on Craft (alchemy) and Profession (brewer) checks; +1 DC to ingested poisons you make.",
         [mod("craft", 2, "untyped", when="alchemy"), mod("profession", 2, "untyped", when="brewer"),
          rule("crafted-poison-dc", value=1, poisonType="ingested")]),
    feat("goblin-cleaver", "Goblin Cleaver", ["combat"],
         race("dwarf", abilityScores={"str": 13}, feats=["cleave", "power-attack"]),
         "With Cleave or Great Cleave, after the first hit the extra attacks can target any smaller foe you threaten, "
         "not only adjacent ones; +2 circumstance on those extra attacks against goblinoid humanoids.",
         [rule("cleave-any-threatened", sizes="smaller"),
          mod("attack", 2, "circumstance", when="cleave-extra-attack-vs-goblinoid-subtype")]),
    feat("orc-hewer", "Orc Hewer", ["combat"],
         race("dwarf", abilityScores={"str": 13}, feats=["cleave", "goblin-cleaver", "power-attack"]),
         "As Goblin Cleaver, but the extra attacks can target foes of your size or smaller; +2 circumstance on those "
         "extra attacks against orc humanoids.",
         [rule("cleave-any-threatened", sizes="same-or-smaller"),
          mod("attack", 2, "circumstance", when="cleave-extra-attack-vs-orc-subtype")]),
    feat("ledge-walker", "Ledge Walker", ["general"], race("dwarf", abilityScores={"dex": 13}, racialTraits=["stability"]),
         "Full speed while balancing with Acrobatics on narrow surfaces; +4 on Climb checks to catch yourself or "
         "another falling creature; +4 on saves against effects that knock you prone (not CMD against bull rush or "
         "trip).",
         [rule("balance-at-full-speed"), mod("climb", 4, "untyped", when="catch-falling"),
          mod("saves", 4, "untyped", when="vs-knocked-prone")]),
    feat("toxic-recovery", "Toxic Recovery", ["general"], race("dwarf", racialTraits=["hardy"]),
         "A successful save against a poison heals 1 point of the ability damage it dealt; whenever you heal ability "
         "damage (natural or magical) you heal 1 more point. No effect on penalties or drain.",
         [rule("heal-poison-ability-damage-on-save", value=1), rule("extra-ability-damage-healed", value=1)]),
]

ELF = [
    feat("attuned-to-the-wild", "Attuned to the Wild", ["general"], race("elf"),
         "Choose a favored terrain of the ranger (not urban): your natural healing (hit points and ability damage from a "
         "night's rest) doubles there. Repeatable for another terrain; the effects do not stack.",
         [rule("natural-healing-doubled", terrainChoice="favored-terrain", excludeTerrains=["urban"])],
         repeatable=True),
    feat("elven-battle-training", "Elven Battle Training", ["combat"], race("elf", bab=1),
         "+2 to CMD against disarm and sunder of an elven weapon you wield; wielding an elven melee weapon gives one "
         "extra attack of opportunity per round (stacks with Combat Reflexes).",
         [mod("cmd", 2, "untyped", when="vs-disarm-or-sunder-of-elven-weapon"),
          rule("extra-attacks-of-opportunity", value=1, weapons=ELVEN_MELEE)]),
    feat("guardian-of-the-wild", "Guardian of the Wild", ["general"], race("elf", feats=["attuned-to-the-wild"]),
         "+2 dodge bonus to AC in a terrain chosen for Attuned to the Wild (only one terrain counts at a time).",
         [mod("ac", 2, "dodge", when="in-attuned-terrain")]),
    feat("mage-of-the-wild", "Mage of the Wild", ["general"], race("elf", feats=["attuned-to-the-wild"]),
         "+2 on caster level checks, concentration checks, Knowledge (arcana) and Spellcraft in a terrain chosen for "
         "Attuned to the Wild (only one terrain counts at a time).",
         [mod("caster-level-check", 2, "untyped", when="in-attuned-terrain"),
          mod("concentration", 2, "untyped", when="in-attuned-terrain"),
          mod("knowledge-arcana", 2, "untyped", when="in-attuned-terrain"),
          mod("spellcraft", 2, "untyped", when="in-attuned-terrain")]),
]

GNOME = [
    feat("casual-illusionist", "Casual Illusionist", ["general"], race("gnome", racialTraits=["gnome-magic"]),
         "+2 racial bonus on Bluff, Disguise and Sleight of Hand while you have an unused gnome magic spell-like ability "
         "(+4 at 10th level). Counts as Deceitful for prerequisites.",
         [mod("bluff", 2, "racial", when="gnome-magic-use-left"), mod("disguise", 2, "racial", when="gnome-magic-use-left"),
          mod("sleight-of-hand", 2, "racial", when="gnome-magic-use-left"), rule("counts-as-feat", feat="deceitful")]),
    feat("expanded-resistance", "Expanded Resistance", ["general"], race("gnome", racialTraits=["illusion-resistance"]),
         "Choose a school other than illusion: +2 racial bonus on saves against its spells and effects. Repeatable for "
         "another school.",
         [mod("saves", 2, "racial", when="vs-chosen-school")], repeatable=True),
    feat("great-hatred", "Great Hatred", ["combat"], race("gnome", racialTraits=["hatred"]),
         "+1 more on melee and thrown weapon attacks against the targets of your hatred trait (stacks with it).",
         [mod("attack", 1, "untyped", when="melee-or-thrown-vs-hatred-targets")]),
    feat("vast-hatred", "Vast Hatred", ["combat"], race("gnome", racialTraits=["hatred"]),
         "Choose two creature types (and subtypes) from the ranger's favored enemy list: your hatred bonus applies to "
         "them too. Repeatable for two more types.",
         [rule("hatred-extra-targets", **{"choose": 2, "from": "favored-enemy"})], repeatable=True),
]

HALF_ELF = [
    feat("discerning-eye", "Discerning Eye", ["general"], race("elf", "half-elf", racialTraits=["keen-senses"]),
         "+2 racial bonus on saves against illusions; +2 on Linguistics to detect forgeries, which you can do "
         "untrained.",
         [mod("saves", 2, "racial", when="vs-illusion"), mod("linguistics", 2, "untyped", when="detect-forgery"),
          rule("untrained-skill-use", skill="linguistics", use="detect-forgery")]),
    feat("exiles-path", "Exile's Path", ["general"], race("half-elf"),
         "Once per day, reroll a failed Will save against an enchantment; the new result stands.",
         [rule("reroll-save", save="will", when="failed-vs-enchantment", uses="1/day")]),
    feat("shared-manipulation", "Shared Manipulation", ["general"], race("half-elf", abilityScores={"cha": 13}),
         "Move action: allies within 6 hexes that see or hear you get +2 on Bluff or Intimidate (chosen each time) for "
         "Charisma modifier rounds (minimum 1).",
         [rule("ally-skill-bonus", skill=["bluff", "intimidate"], value=2, rangeHexes=6, action="move",
               rounds="max(1, chaMod)")]),
]

ORC_FEATS = [
    feat("blood-vengeance", "Blood Vengeance", ["general"], NONLAWFUL_ORCS,
         "When an ally with at least your Hit Dice drops below 0 hit points or dies, on your next turn you can enter a "
         "lesser rage (free action): as barbarian rage with +2 morale to Strength and Constitution, for 4 rounds (+4 "
         "per further fallen ally); fatigued after, and not usable while fatigued.",
         [rule("lesser-rage", trigger="ally-hd-at-least-yours-falls", rounds=4, str=2, con=2, fatigueAfter=True)]),
    feat("destroyers-blessing", "Destroyer's Blessing", ["combat"], race(*ORCS, features=["rage"]),
         "While raging, a successful sunder restores 1 round of rage, and breaking the object also heals 1 hit point; "
         "once per round.",
         [rule("regain-rage-round", trigger="successful-sunder", perRound=1, healIfBroken=1)]),
    feat("ferocious-resolve", "Ferocious Resolve", ["general"],
         race("half-orc", abilityScores={"con": 13}, racialTraits=["orc-ferocity"]),
         "You gain the ferocity ability (fight on below 0 hit points, staggered, losing 1 hit point each round) and +2 "
         "on Intimidate while using it.",
         [rule("ferocity", condition="staggered", hpLossPerRound=1), mod("intimidate", 2, "untyped", when="using-ferocity")]),
    feat("ferocious-tenacity", "Ferocious Tenacity", ["combat"],
         race(*ORCS, racialTraits=["orc-ferocity", "ferocity"], features=["rage"]),
         "Once per day while raging, when a hit would kill you, spend rounds of rage (immediate action): each reduces "
         "the damage by 1, down to 1. If you are still unconscious, the rage ends.",
         [rule("spend-rage-to-reduce-lethal-damage", perRound=1, uses="1/day")]),
    feat("gore-fiend", "Gore Fiend", ["general"], race(*ORCS, features=["rage"]),
         "While raging, confirming a melee critical hit, or being hit by a confirmed critical, restores 1 round of "
         "rage (up to the daily maximum); once per round.",
         [rule("regain-rage-round", trigger="critical-dealt-or-taken", perRound=1)]),
    feat("horde-charge", "Horde Charge", ["combat", "teamwork"], race(*ORCS, bab=1, ally="any"),
         "Charging in the same round as an ally with the feat: +2 on attack and damage rolls besides the charge bonus "
         "(first attack only).",
         [mod("attack", 2, "untyped", when="charge-same-round-as-ally"),
          mod("weapon-damage", 2, "untyped", when="charge-same-round-as-ally")]),
    feat("resilient-brute", "Resilient Brute", ["general"], race(*ORCS),
         "Once per day, when a critical hit is confirmed against you, treat half the damage as nonlethal (not if immune "
         "to nonlethal damage).",
         [rule("half-critical-damage-nonlethal", uses="1/day")]),
    feat("sympathetic-rage", "Sympathetic Rage", ["combat"], NONLAWFUL_ORCS,
         "Adjacent to a raging ally, enter a lesser rage on your turn (free action): as barbarian rage with +2 morale to "
         "Strength and Constitution, while you stay adjacent to a raging ally; fatigued after, and not usable while "
         "fatigued.",
         [rule("lesser-rage", trigger="adjacent-raging-ally", str=2, con=2, fatigueAfter=True)]),
    feat("thrill-of-the-kill", "Thrill of the Kill", ["general"], race(*ORCS, features=["rage"]),
         "While raging, dropping or killing a foe with at least your Hit Dice restores 1 round of rage; once per round.",
         [rule("regain-rage-round", trigger="drop-foe-hd-at-least-yours", perRound=1)]),
    feat("born-alone", "Born Alone", ["general"], race("orc"),
         "Killing or knocking out a foe in melee gives temporary hit points equal to your Constitution bonus (minimum 1) "
         "until your next turn (no stacking; not against helpless foes or those with less than half your Hit Dice).",
         [{"type": "temp-hp", "value": "max(1, conMod)", "when": "melee-drop-foe", "duration": "until-next-turn"}]),
    feat("bullying-blow", "Bullying Blow", ["combat"], race("orc", ranks={"intimidate": 1}),
         "Standard action: a melee attack at -2; if it deals damage, demoralize the foe with Intimidate as a free action.",
         [rule("attack-then-demoralize", attackPenalty=-2, action="standard")]),
    feat("ferocious-action", "Ferocious Action", ["general"], race("orc", racialTraits=["ferocity"]),
         "At 0 hit points or fewer you lose 2 hit points per round but are not staggered (1 per round while raging).",
         [rule("ferocity-not-staggered", hpLossPerRound=2, hpLossWhileRaging=1)]),
    feat("foment-the-blood", "Foment the Blood", ["general"], race("orc", features=["channel-energy"]),
         "Instead of the normal effect on orcs, your channel gives them a bonus equal to its dice on weapon damage and "
         "critical confirmation rolls until your next turn; other creatures are affected normally.",
         [rule("channel-option", option="orc-weapon-damage-bonus", value="channel-dice")]),
    feat("grudge-fighter", "Grudge Fighter", ["combat"], race("orc"),
         "+1 morale bonus on attack and damage rolls against creatures that attacked you in this combat.",
         [mod("attack", 1, "morale", when="vs-creature-that-attacked-you"),
          mod("weapon-damage", 1, "morale", when="vs-creature-that-attacked-you")]),
    feat("resolute-rager", "Resolute Rager", ["general"], race("orc", features=["rage"]),
         "While raging, a new save at the start of each turn against a fear effect that allows one; success ends it.",
         [rule("repeat-save-each-turn", vs="fear", when="raging")]),
    feat("reverse-feint", "Reverse-Feint", ["combat"], race("orc", feats=["toughness"], bab=1),
         "Move action: an adjacent foe gets +4 on its next attack against you; hit or miss, you make one melee attack "
         "against it as an immediate action at +2.",
         [rule("reverse-feint", foeBonus=4, counterAttackBonus=2, action="move")]),
    feat("trap-wrecker", "Trap Wrecker", ["general"], race("orc", feats=["power-attack"], ranks={"disable-device": 1}),
         "Full-round action: hit a nonmagical trap you can reach (AC = its Disable Device DC); damage of at least half "
         "the DC disables it, otherwise (or on a miss) it goes off.",
         [rule("smash-trap", action="full-round", nonmagicalOnly=True)]),
]

HALFLING = [
    feat("cautious-fighter", "Cautious Fighter", ["combat"], race("halfling"),
         "+2 to the dodge bonus to AC from fighting defensively or total defense.",
         [mod("ac", 2, "dodge", when="fighting-defensively-or-total-defense")]),
    feat("blundering-defense", "Blundering Defense", ["combat"], race("halfling", feats=["cautious-fighter"]),
         "Fighting defensively or in total defense, adjacent allies get a luck bonus to AC and CMD equal to half your "
         "dodge bonus from it.",
         [rule("adjacent-allies-luck-bonus", stats=["ac", "cmd"], value="half-defensive-dodge-bonus")]),
    feat("courageous-resolve", "Courageous Resolve", ["general"], race("halfling", racialTraits=["fearless"]),
         "Your racial bonus on saves against fear from Fearless rises from +2 to +4.",
         [rule("racial-bonus-raised", trait="fearless", value=4)]),
    feat("desperate-swing", "Desperate Swing", ["combat"], race("halfling", feats=["cautious-fighter"], bab=1),
         "Once per day, one melee attack at -4 during total defense; +4 on critical confirmation rolls while fighting "
         "defensively or with this attack.",
         [rule("attack-in-total-defense", attackPenalty=-4, uses="1/day"),
          mod("critical-confirmation", 4, "untyped", when="fighting-defensively")]),
    feat("risky-striker", "Risky Striker", ["combat"], race("halfling", bab=1),
         "Take -1 to AC for +2 melee damage against creatures two or more sizes larger, until your next turn; -1/+2 "
         "more at base attack bonus +4 and every 4 after.",
         [rule("risky-strike", acPenalty="1 + floor(bab / 4)", damage="2 * (1 + floor(bab / 4))",
               when="vs-two-sizes-larger")]),
    feat("uncanny-defense", "Uncanny Defense", ["combat"], race("halfling", feats=["cautious-fighter"], bab=3),
         "Fighting defensively or in total defense, add half the dodge bonus from it to Reflex saves and CMD.",
         [rule("defensive-bonus-to", stats=["reflex", "cmd"], value="half-defensive-dodge-bonus")]),
]

HUMAN = [
    feat("defiant-luck", "Defiant Luck", ["general"], race("human"),
         "Once per day, after a natural 1 on a save or a critical hit confirmed on you, reroll the save or make the "
         "attacker reroll the confirmation.",
         [rule("reroll", what=["natural-1-save", "critical-confirmation-against-you"], uses="1/day")]),
    feat("inexplicable-luck", "Inexplicable Luck", ["general"], race("human", feats=["defiant-luck"]),
         "Once per day, +8 on one d20 roll declared before rolling (+4 if declared after).",
         [rule("d20-bonus", before=8, after=4, uses="1/day")]),
    feat("bestow-luck", "Bestow Luck", ["general"], race("human", feats=["defiant-luck", "inexplicable-luck"]),
         "One more daily use of Defiant Luck; you can use Inexplicable Luck on an ally that sees and hears you "
         "(immediate action).",
         [rule("extra-feat-use", feat="defiant-luck", value=1), rule("share-feat", feat="inexplicable-luck")]),
    feat("fast-learner", "Fast Learner", ["general"], race("human", abilityScores={"int": 13}),
         "Each favored class level gives both +1 hit point and +1 skill rank.",
         [rule("favored-class-both-bonuses")]),
    feat("fearless-curiosity", "Fearless Curiosity", ["general"], race("human", abilityScores={"cha": 13}),
         "+1 on saves against emotion effects; under a fear effect at the start of your turn, a new save lowers it one "
         "step (panicked to frightened to shaken to none).",
         [mod("saves", 1, "untyped", when="vs-emotion"), rule("fear-step-down-save")]),
    feat("heroic-will", "Heroic Will", ["general"], race("human", feats=["iron-will"], baseSave={"will": 4}),
         "Once per day, a new save against a harmful Will condition (standard action, or no action at the start of "
         "your turn if dominated, which ends your turn on a success).",
         [rule("new-save", save="will", uses="1/day", action="standard")]),
    feat("huntmaster", "Huntmaster", ["general"],
         race("human", ranks={"handle-animal": 1}, featuresOneOf=COMPANION,
              other="the animal companion or mount option of the feature"),
         "+2 on Handle Animal and Knowledge (nature) with one animal type (bird, dog, small cat or horse; horse for a "
         "mount); your companion or mount of that type counts you as one level higher.",
         [mod("handle-animal", 2, "untyped", when="chosen-animal-type"),
          mod("knowledge-nature", 2, "untyped", when="chosen-animal-type"),
          rule("companion-level-bonus", value=1, animals=["bird", "dog", "small-cat", "horse"])]),
    feat("improvisation", "Improvisation", ["general"], race("human", abilityScores={"int": 13}, feats=["fast-learner"]),
         "+2 on checks with skills in which you have no ranks; you can use trained-only skills untrained.",
         [mod("skill-checks", 2, "untyped", when="no-ranks"), rule("trained-only-skills-untrained")]),
    feat("improved-improvisation", "Improved Improvisation", ["general"],
         race("human", abilityScores={"int": 13}, feats=["fast-learner", "improvisation"]),
         "Nonproficiency penalties with weapons, armor and shields are halved; the Improvisation bonus rises to +4.",
         [rule("nonproficiency-penalty-halved"), rule("feat-bonus-raised", feat="improvisation", value=4)]),
    feat("martial-versatility", "Martial Versatility", ["combat"], race("human", classLevel={"fighter": 4}),
         "Choose a combat feat you have that applies to one weapon: it applies to every weapon of that weapon's group. "
         "Repeatable for another feat.",
         [rule("feat-weapon-to-group")], repeatable=True),
    feat("surge-of-success", "Surge of Success", ["general"], race("human"),
         "Confirming a critical hit or rolling a natural 20 on a save gives +2 circumstance on one attack, save, skill "
         "or ability check (chosen before rolling) before the end of your next turn.",
         [rule("triggered-bonus", value=2, bonusType="circumstance", trigger="critical-or-natural-20-save")]),
]

AASIMAR = [
    feat("angelic-blood", "Angelic Blood", ["general"], race("aasimar", abilityScores={"con": 13}),
         "+2 on saves against evil effects and on Constitution checks to stabilize; when you take bleed or blood drain "
         "damage, each adjacent undead or evil creature takes 1 damage.",
         [mod("saves", 2, "untyped", when="vs-evil"), mod("con", 2, "untyped", when="check-to-stabilize"),
          rule("bleed-harms-adjacent", value=1, targets=["undead", "evil-subtype"])]),
    feat("angelic-flesh", "Angelic Flesh", ["general"], race("aasimar", feats=["angelic-blood"]),
         "-2 on Disguise and Stealth. Choose one: brazen (fire resistance 5, +2 on saves against fire), golden (+2 on "
         "saves against blindness, dazzle, patterns and light; +1 caster level for pattern and light spells), silver "
         "(+2 on saves against paralysis, petrification and poison; your natural and unarmed attacks count as silver), "
         "steel (+1 natural armor; your natural and unarmed attacks count as cold iron).",
         [mod("disguise", -2, "untyped"), mod("stealth", -2, "untyped"),
          rule("choice", options={"brazen": [rule("energy-resistance", resistances={"fire": 5}),
                                             mod("saves", 2, "untyped", when="vs-fire")],
                                  "golden": [mod("saves", 2, "untyped", when="vs-blind-dazzle-pattern-light"),
                                             rule("caster-level-bonus", value=1, appliesTo="pattern-or-light-spells")],
                                  "silver": [mod("saves", 2, "untyped", when="vs-paralysis-petrification-poison"),
                                             rule("natural-attacks-count-as", material="silver")],
                                  "steel": [mod("ac", 1, "natural-armor"),
                                            rule("natural-attacks-count-as", material="cold-iron")]})]),
    feat("celestial-servant", "Celestial Servant", ["general"],
         race("aasimar", featuresOneOf=COMPANION + FAMILIAR, other="an animal companion, familiar or mount"),
         "Your animal companion, familiar or mount gains the celestial template and becomes a magical beast (still an "
         "animal for Handle Animal and wild empathy).",
         [rule("companion-template", template="celestial")]),
    feat("channel-force", "Channel Force", ["general"], race("aasimar", features=["channel-energy"], channelDice=2),
         "When you channel energy to deal damage, you can instead affect one target within 6 hexes; if it fails its "
         "save, push or pull it 1 hex per 2d6 of channel damage.",
         [rule("channel-option", option="single-target-push-pull", rangeHexes=6, hexesPer2Dice=1)]),
    feat("heavenly-radiance", "Heavenly Radiance", ["general"], race("aasimar", racialTraits=["spell-like-ability"]),
         "One more daily use of daylight; a use can instead cast flare burst (1st level) as a spell-like ability "
         "(Charisma-based DC). Repeatable.",
         [rule("extra-spell-like-use", spell="daylight", value=1),
          rule("spell-like-option", cost={"spell": "daylight", "uses": 1}, spells={"1": ["flare-burst"]},
               dc="10 + spellLevel + chaMod")], repeatable=True),
]

TIEFLING = [
    feat("armor-of-the-pit", "Armor of the Pit", ["general"], race("tiefling"), "+2 natural armor bonus to AC.",
         [mod("ac", 2, "natural-armor")]),
    feat("expanded-fiendish-resistance", "Expanded Fiendish Resistance", ["general"], race("tiefling"),
         "Resistance 5 to one of acid, cold, electricity or fire you do not already resist. Repeatable for another.",
         [rule("energy-resistance", choose=1, energies=["acid", "cold", "electricity", "fire"], value=5, notAlreadyResisted=True)],
         repeatable=True),
    feat("fiend-sight", "Fiend Sight", ["general"], race("tiefling", racialTraits=["darkvision"]),
         "You gain low-light vision and your darkvision reaches 24 hexes (120 ft).",
         [rule("low-light-vision"), rule("darkvision", rangeHexes=24)]),
    feat("grasping-tail", "Grasping Tail", ["general"], race("tiefling"),
         "Swift action: your tail retrieves a small stowed object you carry (it cannot wield weapons).",
         [rule("retrieve-stowed-item", action="swift")]),
]

GOBLINOID = [
    feat("burn-burn-burn", "Burn! Burn! Burn!", ["general"], race("goblin", ranks={"disable-device": 1}),
         "+1d4 fire damage on attacks with nonmagical fire (alchemist's fire, torches; not bombs or splash); +4 "
         "competence on Reflex saves to avoid catching fire or to put yourself out.",
         [{"type": "damage", "dice": "1d4", "damageType": "fire", "when": "nonmagical-fire-attack-direct-hit"},
          mod("reflex", 4, "competence", when="catching-fire")]),
    feat("fire-hand", "Fire Hand", ["combat"], race("goblin"),
         "No nonproficiency penalty with a torch as a weapon; +1 on attacks with melee weapons that deal fire damage.",
         [rule("proficient-with", item="torch"), mod("attack", 1, "untyped", when="melee-weapon-dealing-fire")]),
    feat("fire-tamer", "Fire Tamer", ["general"], race("goblin"),
         "+2 on saves against fire spells; +2 circumstance on Diplomacy and Intimidate with goblins.",
         [mod("saves", 2, "untyped", when="vs-fire-spells"), mod("diplomacy", 2, "circumstance", when="with-goblins"),
          mod("intimidate", 2, "circumstance", when="with-goblins")]),
    feat("deafening-explosion", "Deafening Explosion", ["general"], race("hobgoblin", features=["bomb"]),
         "A fire, force or sonic bomb can deal one die less to deafen the creature it hits directly for 1 minute "
         "(save against the bomb's DC negates).",
         [rule("bomb-option", diceCost=1, condition="deafened", durationRounds=10, energies=["fire", "force", "sonic"])]),
    feat("hobgoblin-discipline", "Hobgoblin Discipline", ["general"], race("hobgoblin", bab=1),
         "+1 morale bonus on saves within 6 hexes of at least two other hobgoblins.",
         [mod("saves", 1, "morale", when="two-hobgoblins-within-6-hexes")]),
    feat("focusing-blow", "Focusing Blow", ["teamwork"], race("hobgoblin", feats=["hobgoblin-discipline"], ally="any"),
         "An ally with the feat who deals you at least 5 damage lets you reroll the save against an ongoing "
         "mind-affecting effect, +1 per 5 damage beyond; success ends it.",
         [rule("damage-grants-save", minDamage=5, bonusPer5=1, vs="mind-affecting")]),
]

DRAGON_COLORS = {"black": "acid", "blue": "electricity", "green": "acid", "red": "fire", "white": "cold"}
KOBOLD = [
    feat("draconic-aspect", "Draconic Aspect", ["general"], race("kobold"),
         "Your scales take the color of a chromatic dragon: resistance 5 to its energy (black or green acid, blue "
         "electricity, red fire, white cold).",
         [rule("energy-resistance", byColor=DRAGON_COLORS, value=5)]),
    feat("draconic-breath", "Draconic Breath", ["general"], race("kobold", feats=["draconic-aspect"]),
         "+2 on saves against sleep and paralysis. Once per day, standard action without attacks of opportunity: a "
         "2d6 breath of your color's energy (black or blue a 6-hex line, green, red or white a 3-hex cone), Reflex "
         "half, DC 10 + level + Constitution modifier (Charisma for a sorcerer of the draconic bloodline).",
         [mod("saves", 2, "untyped", when="vs-sleep-or-paralysis"),
          rule("breath-weapon", dice="2d6", energy="dragon-color", uses="1/day", save="reflex-half",
               dc="10 + level + conMod", shapes={"black": {"line": 6}, "blue": {"line": 6}, "green": {"cone": 3},
                                                 "red": {"cone": 3}, "white": {"cone": 3}})]),
    feat("draconic-glide", "Draconic Glide", ["general"], race("kobold", feats=["draconic-aspect"]),
         "+2 on saves against sleep and paralysis; a DC 15 Fly check lets you fall from any height without damage, and "
         "another DC 15 check lets you glide 1 hex sideways per 4 hexes fallen.",
         [mod("saves", 2, "untyped", when="vs-sleep-or-paralysis"),
          rule("glide", flyDc=15, hexesPer4Fallen=1)]),
    feat("kobold-ambusher", "Kobold Ambusher", ["combat"], race("kobold", ranks={"stealth": 4}),
         "No Stealth penalty for moving at full speed; you can run or charge hidden at -10 (instead of -5 and -20).",
         [rule("stealth-movement-penalty", fullSpeed=0, runOrCharge=-10)]),
    feat("kobold-sniper", "Kobold Sniper", ["combat"], race("kobold", ranks={"stealth": 1}),
         "Sniping, your Stealth check to stay hidden takes -10 instead of -20.",
         [rule("sniping-penalty", value=-10)]),
    feat("tail-terror", "Tail Terror", ["combat"], race("kobold", bab=1),
         "You gain a tail slap: secondary natural attack, 1d4 bludgeoning.",
         [rule("natural-attack", attack={"name": "tail slap", "damage": "1d4", "damageTypes": ["bludgeoning"],
                                         "secondary": True})]),
]

CATFOLK_RATFOLK_TENGU = [
    feat("black-cat", "Black Cat", ["general"], race("catfolk"),
         "Once per day (supernatural, immediate action), when a melee attack hits you, the attacker rerolls it at -4 "
         "and takes the second result.",
         [rule("force-reroll", attack="melee", penalty=-4, uses="1/day", action="immediate")]),
    feat("catfolk-exemplar", "Catfolk Exemplar", ["general"], race("catfolk"),
         "Choose one manifestation, fixed: enhanced senses (switch at will between low-light vision and scent), fast "
         "sprinter (+2 hexes of speed when charging, running or withdrawing, +4 with the sprinter trait) or sharp "
         "claws (two claws, 1d4). Repeatable for another manifestation.",
         [rule("choice", options={"enhanced-senses": [rule("swap-senses", senses=["low-light-vision", "scent"])],
                                  "fast-sprinter": [mod("speed", 2, "untyped", when="charge-run-or-withdraw")],
                                  "sharp-claws": [rule("natural-attack", attack={"name": "claw", "count": 2,
                                                                                 "damage": "1d4",
                                                                                 "damageTypes": ["slashing"]})]})],
         repeatable=True),
    feat("feline-grace", "Feline Grace", ["general"], race("catfolk", abilityScores={"dex": 13}),
         "+2 to CMD against bull rush, grapple, overrun, reposition and trip.",
         [mod("cmd", 2, "untyped", when="vs-bull-rush-grapple-overrun-reposition-trip")]),
    feat("nimble-striker", "Nimble Striker", ["combat"],
         race("catfolk", abilityScores={"dex": 13}, bab=1, racialTraits=["sprinter"]),
         "No -2 penalty to AC when you use Cleave or Lunge or charge.",
         [rule("no-ac-penalty", actions=["cleave", "lunge", "charge"])]),
    feat("sharpclaw", "Sharpclaw", ["combat"], race("ratfolk"), "Two claws: primary natural attacks, 1d4 each.",
         [rule("natural-attack", attack={"name": "claw", "count": 2, "damage": "1d4", "damageTypes": ["slashing"]})]),
    feat("tunnel-rat", "Tunnel Rat", ["general"], race("ratfolk", racialTraits=["swarming"]),
         "You squeeze as a creature one size smaller (Tiny).", [rule("squeeze-as-smaller", sizes=1)]),
    feat("carrion-feeder", "Carrion Feeder", ["general"], race("tengu"),
         "+2 racial bonus on saves against disease and ingested poison; +2 on Survival to find food for yourself.",
         [mod("saves", 2, "racial", when="vs-disease-or-ingested-poison"),
          mod("survival", 2, "untyped", when="find-food-for-self")]),
    feat("long-nose-form", "Long-Nose Form", ["general"], race("tengu", characterLevel=3),
         "Once per day, alter self (caster level = your level) into a long-nosed human: scent and +2 size bonus to "
         "Strength, but no Disguise bonus from the polymorph.",
         [rule("spell-like-abilities", uses="1/day", spells=["alter-self"], casterLevel="level",
               form={"race": "human", "specialAbilities": ["scent"], "str": 2, "disguiseBonus": False})]),
    feat("scavengers-eye", "Scavenger's Eye", ["general"], race("tengu"),
         "+2 on Appraise; finding the most valuable item of a hoard is a standard action with +2 more; failing an "
         "Appraise check by 5 or more counts as failing by less.",
         [mod("appraise", 2, "untyped"), mod("appraise", 2, "untyped", when="most-valuable-item"),
          rule("appraise-fail-softened")]),
]

TEAMWORK_UC = [
    feat("back-to-back", "Back to Back", ["teamwork"], {"ranks": {"perception": 3}, "ally": "adjacent"},
         "Flanked and adjacent to an ally with the feat: +2 circumstance to AC against the foes flanking you.",
         [mod("ac", 2, "circumstance", when="flanked-ally-adjacent-vs-flankers")], source="pf1-uc"),
    feat("enfilading-fire", "Enfilading Fire", ["combat", "teamwork"],
         {"feats": ["point-blank-shot", "precise-shot"], "teamworkFeats": 1, "ally": "ally-flanking"},
         "+2 on ranged attacks against a foe flanked by one or more allies with the feat.",
         [mod("attack", 2, "untyped", when="ranged-vs-foe-flanked-by-ally")], source="pf1-uc"),
    feat("escape-route", "Escape Route", ["teamwork"], {"ally": "adjacent"},
         "An ally with the feat provokes no attacks of opportunity for moving through hexes adjacent to you or "
         "through your hex.",
         [rule("ally-moves-without-provoking", where="adjacent-or-own-hex")], source="pf1-uc"),
    feat("feint-partner", "Feint Partner", ["combat", "teamwork"], {"ranks": {"bluff": 1}, "ally": "any"},
         "When an ally with the feat feints a foe, it also loses its Dexterity bonus to AC against your next attack "
         "before the end of the ally's next turn.",
         [rule("ally-feint-applies", attacks=1)], source="pf1-uc"),
    feat("pack-attack", "Pack Attack", ["combat", "teamwork"], {"bab": 1, "ally": "adjacent"},
         "Adjacent to an ally with the feat, the first time you make a melee attack on a foe you can take a 5-foot "
         "step as an immediate action, even if you already moved.",
         [rule("step-after-attack", action="immediate", hexes=1)], source="pf1-uc"),
    feat("shake-it-off", "Shake It Off", ["teamwork"], {"ally": "adjacent"},
         "+1 on saves for each adjacent ally with the feat (maximum +4).",
         [rule("save-bonus-per-ally-with-feat", value=1, max=4, where="adjacent")], source="pf1-uc"),
    feat("stealth-synergy", "Stealth Synergy", ["teamwork"], {"ally": "in-sight"},
         "While you see an ally with the feat, all of you use the highest d20 roll of the group on Stealth, each "
         "with your own modifiers.",
         [rule("group-uses-best-roll", skill="stealth")], source="pf1-uc"),
    feat("tandem-trip", "Tandem Trip", ["combat", "teamwork"], {"ally": "threatening"},
         "Tripping a foe threatened by an ally with the feat, roll twice and take the better result.",
         [rule("roll-twice", what="trip", when="ally-threatens-target")], source="pf1-uc"),
    feat("team-pickpocketing", "Team Pickpocketing", ["teamwork"],
         {"ranks": {"bluff": 1, "sleight-of-hand": 1}, "ally": "any"},
         "When an ally with the feat feints a foe adjacent to you, you can try to pick its pocket with Sleight of "
         "Hand at +4 (immediate action).",
         [rule("ally-feint-pickpocket", bonus=4, action="immediate")], source="pf1-uc"),
]

ALL = DWARF + ELF + GNOME + HALF_ELF + ORC_FEATS + HALFLING + HUMAN + AASIMAR + TIEFLING + GOBLINOID + KOBOLD + \
    CATFOLK_RATFOLK_TENGU + TEAMWORK_UC

if __name__ == "__main__":
    upsert("sources.json", "sources", [UC])
    upsert("feats.json", None, ALL)
    racial = sum(1 for f in ALL if f["source"] == "pf1-arg")
    print(f"feats: {racial} racial feats of the Advanced Race Guide (2 of them teamwork) and {len(TEAMWORK_UC)} "
          f"teamwork feats of Ultimate Combat")
