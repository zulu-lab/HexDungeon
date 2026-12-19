"""Full effects for the feats of the Core Rulebook and the Bestiary that a character can take up to 4th level (base
attack bonus, caster level, character level, class level and skill ranks up to 4, or a class feature that grants the
feat by 4th level, like the monk's Stunning Fist). Verified 19-12-2026 on legacy.aonprd.com/coreRulebook/feats.html.
Each feat gets the full benefit text and its effects; Improved Familiar lists only the familiars available at 3rd
level. Leadership (character level 7) and Master Craftsman (5 ranks) get structured prerequisites and stay without
effects, like the other feats above 4th level. Distances in hexes (1 hex = 5 ft)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from class_kit import load, dump  # noqa: E402


def mod(stat, value, bonus_type="untyped", when=None):
    m = {"type": "modifier", "stat": stat, "value": value, "bonusType": bonus_type}
    if when:
        m["when"] = when
    return m


def rule(id_, **kw):
    return dict({"type": "rule", "id": id_}, **kw)


STEP = "1 + floor(bab / 4)"
CLERIC_DC = "10 + floor(level / 2) + chaMod"


def maneuver(name):
    return (f"You do not provoke an attack of opportunity when you attempt a {name} combat maneuver; +2 on checks to "
            f"{name} a foe and +2 to your CMD against {name} attempts.",
            [rule("maneuver-bonus", maneuver=name, cmb=2, cmd=2, noAttackOfOpportunity=True)])


def proficiency(category, group, text, **kw):
    return text, [rule("proficiency", category=category, group=group, **kw)]


def metamagic(levels, text, **kw):
    return text, [rule("metamagic", levelIncrease=levels, **kw)]


def reroll(save):
    return (f"Once per day you may reroll a {save.capitalize()} save before the result is revealed; you must take the "
            f"second roll.", [rule("reroll-save", save=save, uses="1/day")])


NONPROFICIENT_ARMOR = ("Normal: in armor you are not proficient with, its armor check penalty applies to attack rolls "
                       "and to all skill checks that involve moving.")

EFFECTS = {
    # proficiencies
    "armor-proficiency-light": proficiency("armor", "light", "Light armor's check penalty applies only to Strength- "
                                                             "and Dexterity-based skill checks. " + NONPROFICIENT_ARMOR),
    "armor-proficiency-medium": proficiency("armor", "medium", "As light armor proficiency, for medium armor. "
                                            + NONPROFICIENT_ARMOR),
    "armor-proficiency-heavy": proficiency("armor", "heavy", "As light armor proficiency, for heavy armor. "
                                           + NONPROFICIENT_ARMOR),
    "shield-proficiency": proficiency("armor", "shield", "A shield's check penalty applies only to Strength- and "
                                                         "Dexterity-based skill checks (not tower shields). Normal: it "
                                                         "applies to attack rolls and moving skill checks."),
    "tower-shield-proficiency": proficiency("armor", "tower-shield", "A tower shield's check penalty applies only to "
                                                                     "Strength- and Dexterity-based skill checks. "
                                                                     "Normal: it applies to attack rolls and moving "
                                                                     "skill checks, Ride included."),
    "simple-weapon-proficiency": proficiency("weapon", "simple", "No penalty on attacks with simple weapons. Normal: "
                                                                 "-4 with weapons you are not proficient with."),
    "martial-weapon-proficiency": proficiency("weapon", "martial", "No penalty on attacks with one chosen martial "
                                                                   "weapon (repeatable for another). Normal: -4.",
                                              choose=1),
    "exotic-weapon-proficiency": proficiency("weapon", "exotic", "No penalty on attacks with one chosen exotic weapon "
                                                                 "(repeatable for another). Normal: -4.", choose=1),
    # general
    "endurance": ("+4 on Swim checks against nonlethal damage from exhaustion; on Constitution checks to keep running, "
                  "avoid nonlethal damage from a forced march, hold your breath and resist starvation or thirst; and on "
                  "Fortitude saves against hot or cold environments and suffocation. You can sleep in light or medium "
                  "armor without becoming fatigued.",
                  [mod("swim", 4, when="avoid-nonlethal-from-exhaustion"),
                   mod("con", 4, when="run-forced-march-hold-breath-starvation-or-thirst"),
                   mod("fortitude", 4, when="vs-hot-or-cold-environment-or-suffocation"),
                   rule("sleep-in-armor", armor=["light", "medium"])]),
    "diehard": ("Below 0 hit points you stabilize automatically and can choose to act as if disabled: staggered, and "
                "each standard action or strenuous action deals you 1 damage. You still die at negative hit points equal "
                "to your Constitution score.",
                [rule("auto-stabilize"), rule("act-below-zero-hp", condition="staggered", damagePerStandardAction=1)]),
    "run": ("You run at 5 times your speed (4 times in heavy armor or with a heavy load), keep your Dexterity bonus to "
            "AC while running and get +4 on Acrobatics checks for a running jump. Normal: 4 times (3 in heavy armor or "
            "load), and you lose your Dexterity bonus to AC.",
            [rule("run-multiplier", normal=5, heavy=4), rule("keep-dex-ac-while-running"),
             mod("acrobatics", 4, when="running-jump")]),
    "eschew-materials": ("You cast spells without material components that cost 1 gp or less (the spell still "
                         "provokes as normal); costlier components are still needed.",
                         [rule("ignore-material-components", maxCostCp=100)]),
    "improved-great-fortitude": reroll("fortitude"),
    "improved-iron-will": reroll("will"),
    "improved-lightning-reflexes": reroll("reflex"),
    "improved-counterspell": ("You can counter a spell with a spell of the same school that is one or more levels "
                              "higher. Normal: only the same spell or one designated to counter it.",
                              [rule("counterspell-same-school", minLevelAbove=1)]),
    "improved-familiar": ("When you could gain a new familiar, you can choose an improved one whose alignment is within "
                          "one step of yours on each axis: at arcane spellcaster level 3 a celestial hawk (neutral "
                          "good), a dire rat (neutral) or a fiendish viper (neutral evil). Higher options start at 5th "
                          "level. It keeps its type and does not gain speak with animals of its kind.",
                          [rule("familiar-options", options=[
                              {"monster": "hawk-familiar", "template": "celestial", "alignment": "ng", "minLevel": 3},
                              {"monster": "dire-rat", "alignment": "n", "minLevel": 3},
                              {"monster": "viper-familiar", "template": "fiendish", "alignment": "ne", "minLevel": 3}])]),
    "spell-mastery": ("Choose spells you know equal to your Intelligence modifier: you can prepare them without a "
                      "spellbook. Repeatable for more spells. Normal: only read magic without a spellbook.",
                      [rule("prepare-without-spellbook", count="intMod")]),
    "natural-spell": ("You can cast spells in a wild shape form, replacing verbal and somatic components with the "
                      "form's noises and gestures; material components and foci must be melded into the form.",
                      [rule("cast-while-wild-shaped")]),
    "augment-summoning": ("Creatures you conjure with any summon spell get +4 enhancement bonus to Strength and "
                          "Constitution for the spell's duration.",
                          [rule("summoned-creature-bonus", bonusType="enhancement", str=4, con=4)]),
    "extra-mercy": ("Choose one more mercy you could select; your lay on hands also applies it. Repeatable for another "
                    "mercy.", [rule("extra-choice", feature="mercy", value=1)]),
    "selective-channeling": ("When you channel energy, choose up to your Charisma modifier targets in the area that it "
                             "does not affect. Normal: it affects every target in the 6-hex burst.",
                             [rule("channel-exclude-targets", count="chaMod")]),
    "alignment-channel": ("Choose chaotic, evil, good or lawful: your channel energy can heal or harm outsiders of that "
                          "subtype instead of its normal effect (chosen each use). Repeatable for another alignment.",
                          [rule("channel-option", option="outsiders-of-alignment",
                                subtypes=["chaotic", "evil", "good", "lawful"])]),
    "elemental-channel": ("Choose air, earth, fire or water: your channel energy can heal or harm outsiders of that "
                          "subtype instead of its normal effect (chosen each use). Repeatable for another element.",
                          [rule("channel-option", option="outsiders-of-element",
                                subtypes=["air", "earth", "fire", "water"])]),
    "command-undead": ("Standard action, one use of negative channel energy: undead within 6 hexes save (Will, DC 10 + "
                       "half cleric level + Charisma modifier) or fall under your control, up to total Hit Dice equal to "
                       "your cleric level. Intelligent undead get a new save each day.",
                       [rule("command-undead", action="standard", rangeHexes=6, save="will", dc=CLERIC_DC,
                             maxHitDice="level")]),
    "turn-undead": ("Standard action, one use of positive channel energy: undead within 6 hexes save (Will, DC 10 + half "
                    "cleric level + Charisma modifier) or flee as if panicked for 1 minute; intelligent undead get a new "
                    "save each round. The channel has no other effect.",
                    [rule("turn-undead", action="standard", rangeHexes=6, save="will", dc=CLERIC_DC,
                          condition="panicked", duration={"unit": "minutes", "value": 1})]),
    "channel-smite": ("Swift action before a melee attack: spend one channel energy use; on a hit the target also takes "
                      "the channel damage (undead for positive energy, living creatures for negative), Will half. A "
                      "miss still spends the use.",
                      [rule("channel-smite", action="swift", save="will-half")]),
    "arcane-armor-training": ("Swift action: reduce the arcane spell failure chance of your armor by 10% for the "
                              "spells you cast this round.",
                              [rule("reduce-arcane-spell-failure", value=10, action="swift")]),
    "arcane-strike": ("Swift action: for 1 round your weapons deal +1 damage and count as magic for damage reduction; "
                      "+1 more per 5 caster levels (+5 at 20th).",
                      [rule("arcane-strike", action="swift", damage="1 + floor(casterLevel / 5)", magicForDr=True)]),
    # combat
    "blind-fight": ("In melee, reroll a miss caused by concealment once; invisible melee attackers get no bonus against "
                    "you (you keep your Dexterity bonus to AC); blinded or in darkness you need no Acrobatics check to "
                    "move at full speed. No effect against blink.",
                    [rule("reroll-concealment-miss", attack="melee"), rule("invisible-attackers-no-bonus", attack="melee"),
                     rule("blind-move-without-acrobatics")]),
    "catch-off-guard": ("No penalty with improvised melee weapons; unarmed foes are flat-footed against your attacks "
                        "with them. Normal: -4.",
                        [rule("proficient-with", item="improvised-melee"),
                         rule("unarmed-foes-flat-footed-vs-improvised")]),
    "combat-expertise": ("Before a melee attack or full attack, take -1 on melee attacks and combat maneuver checks for "
                         "+1 dodge bonus to AC until your next turn; both grow by 1 at base attack bonus +4 and every 4 "
                         "after.",
                         [rule("combat-expertise", penalty=STEP, acBonus=STEP, bonusType="dodge")]),
    "combat-reflexes": ("You make extra attacks of opportunity each round equal to your Dexterity bonus, and can make "
                        "them while flat-footed. Normal: one per round, not while flat-footed.",
                        [rule("extra-attacks-of-opportunity", value="dexMod"),
                         rule("attacks-of-opportunity-while-flat-footed")]),
    "dazzling-display": ("Full-round action while wielding your Weapon Focus weapon: one Intimidate check to "
                         "demoralize every foe within 6 hexes that can see you.",
                         [rule("demoralize-all", action="full-round", rangeHexes=6, weapon="weapon-focus")]),
    "deadly-aim": ("Take -1 on ranged attacks for +2 ranged damage until your next turn; -1/+2 more at base attack "
                   "bonus +4 and every 4 after. Not on touch attacks or effects that deal no damage.",
                   [rule("deadly-aim", penalty=STEP, damage=f"2 * ({STEP})")]),
    "defensive-combat-training": ("Your total Hit Dice count as your base attack bonus for your CMD.",
                                  [rule("cmd-uses-hit-dice-as-bab")]),
    "deflect-arrows": ("Once per round, when a ranged weapon would hit you, you deflect it and take no damage; you need "
                       "a free hand, must be aware of the attack and not flat-footed. Not against massive ranged weapons "
                       "or spell effects.",
                       [rule("deflect-ranged-attack", perRound=1, needsFreeHand=True)]),
    "snatch-arrows": ("When you deflect a ranged attack you can catch it instead; a thrown weapon can be thrown back at "
                      "once (even out of turn) or kept. You need a free hand.",
                      [rule("catch-ranged-attack", throwBack=True)]),
    "double-slice": ("Add your full Strength bonus to damage rolls with your off-hand weapon. Normal: half.",
                     [rule("off-hand-strength-damage", multiplier=1)]),
    "improved-unarmed-strike": ("You count as armed when unarmed: no attack of opportunity when you attack unarmed, "
                                "and your unarmed strikes deal lethal or nonlethal damage at your choice. Normal: you "
                                "provoke and deal only nonlethal damage.",
                                [rule("armed-when-unarmed"), rule("unarmed-lethal-or-nonlethal")]),
    "improved-grapple": maneuver("grapple"),
    "improved-trip": maneuver("trip"),
    "improved-disarm": maneuver("disarm"),
    "improved-bull-rush": maneuver("bull rush"),
    "improved-sunder": maneuver("sunder"),
    "improved-overrun": (maneuver("overrun")[0] + " Targets cannot choose to avoid you.",
                         maneuver("overrun")[1] + [rule("overrun-cannot-be-avoided")]),
    "improved-feint": ("You can feint as a move action. Normal: a standard action.",
                       [rule("feint-action", action="move")]),
    "improved-shield-bash": ("You keep your shield's bonus to AC when you shield bash. Normal: you lose it until your "
                             "next turn.", [rule("keep-shield-ac-when-bashing")]),
    "scorpion-style": ("Standard action, one unarmed attack: if it hits, the target's land speed drops to 1 hex for "
                       "Wisdom modifier rounds unless it saves (Fortitude, DC 10 + half your level + Wisdom modifier).",
                       [rule("unarmed-speed-reduction", action="standard", speedHexes=1, rounds="wisMod",
                             save="fortitude", dc="10 + floor(level / 2) + wisMod")]),
    "stunning-fist": ("Declare before an unarmed attack: if it deals damage, the foe saves (Fortitude, DC 10 + half "
                      "your level + Wisdom modifier) or is stunned for 1 round. Once per day per 4 levels, at most once "
                      "per round; not against creatures immune to critical hits. A monk gets it at 1st level and uses "
                      "the monk's number of uses.",
                      [rule("stunning-fist", uses="floor(level / 4)", perRound=1, save="fortitude",
                            dc="10 + floor(level / 2) + wisMod", condition="stunned",
                            duration={"unit": "rounds", "value": 1})]),
    "mobility": ("+4 dodge bonus to AC against attacks of opportunity provoked by moving out of or through a threatened "
                 "hex.", [mod("ac", 4, "dodge", when="vs-attacks-of-opportunity-from-movement")]),
    "spring-attack": ("Full-round action: move up to your speed and make one melee attack at any point, without "
                      "provoking from the target. You must move at least 2 hexes before the attack, the total move "
                      "cannot exceed your speed, and you cannot attack a foe adjacent to you at the start of your turn.",
                      [rule("spring-attack", minMoveHexes=2, action="full-round")]),
    "whirlwind-attack": ("Instead of a full attack, one melee attack at your full base attack bonus against each foe "
                         "within reach (separate rolls); you give up any extra attacks from other feats or abilities.",
                         [rule("whirlwind-attack", action="full-round")]),
    "shot-on-the-run": ("Full-round action: move up to your speed and make one ranged attack at any point of the move. "
                        "Normal: you cannot move both before and after a ranged attack.",
                        [rule("shot-on-the-run", action="full-round")]),
    "stand-still": ("When a foe provokes an attack of opportunity by moving out of or within a hex you threaten, you "
                    "can make a combat maneuver check as that attack; on a success it cannot move for the rest of its "
                    "turn (it can still act).", [rule("stand-still")]),
    "step-up": ("When an adjacent foe takes a 5-foot step away, you can take a 1-hex step as an immediate action to "
                "stay adjacent; you then cannot take a 1-hex step on your next turn, and a move action on that turn "
                "moves 1 hex less.", [rule("step-up", action="immediate")]),
    "power-attack": ("Before a melee attack or full attack, take -1 on melee attacks and combat maneuver checks for +2 "
                     "melee damage (+50% with a two-handed weapon or a one-handed weapon in two hands, -50% with an "
                     "off-hand weapon or secondary natural attack) until your next turn; -1/+2 more at base attack bonus "
                     "+4 and every 4 after.",
                     [rule("power-attack", penalty=STEP, damage=f"2 * ({STEP})", twoHandedMultiplier=1.5,
                           offHandMultiplier=0.5)]),
    "cleave": ("Standard action: one attack at your full base attack bonus; if it hits, one extra attack at the same "
               "bonus against a foe adjacent to the first and within reach (once per round). You take -2 to AC until "
               "your next turn.", [rule("cleave", action="standard", acPenalty=2, extraAttacks=1)]),
    "great-cleave": ("As Cleave, but after each hit you can attack another adjacent foe within reach, never the same foe "
                     "twice in the round. You take -2 to AC until your next turn.",
                     [rule("cleave", action="standard", acPenalty=2, extraAttacks="unlimited")]),
    "far-shot": ("Range increment penalties are -1 per full increment instead of -2.",
                 [rule("range-increment-penalty", value=-1)]),
    "precise-shot": ("No -4 penalty for shooting or throwing at a foe engaged in melee.",
                     [rule("no-penalty-shooting-into-melee")]),
    "rapid-shot": ("On a full attack with a ranged weapon, one extra attack at your highest bonus; every attack that "
                   "round takes -2.", [rule("extra-ranged-attack", penalty=2, action="full-round")]),
    "quick-draw": ("Draw a weapon as a free action (a hidden weapon as a move action); you can throw weapons at your "
                   "full number of attacks. Normal: drawing is a move action.",
                   [rule("draw-weapon", action="free", hiddenAction="move")]),
    "throw-anything": ("No penalty with improvised thrown weapons; +1 circumstance on attack rolls with thrown splash "
                       "weapons. Normal: -4 with improvised weapons.",
                       [rule("proficient-with", item="improvised-ranged"),
                        mod("attack", 1, "circumstance", when="thrown-splash-weapon")]),
    "two-weapon-fighting": ("Your penalties for fighting with two weapons drop by 2 for the primary hand and by 6 for "
                            "the off hand. Normal: -6 and -10, each 2 less with a light off-hand weapon.",
                            [rule("two-weapon-penalties-reduced", primary=2, offHand=6)]),
    "two-weapon-defense": ("Wielding a double weapon or two weapons (not natural or unarmed attacks): +1 shield bonus to "
                           "AC, +2 when fighting defensively or in total defense.",
                           [mod("ac", 1, "shield", when="wielding-two-weapons"),
                            mod("ac", 2, "shield", when="wielding-two-weapons-and-fighting-defensively")]),
    "weapon-finesse": ("Use your Dexterity modifier instead of Strength on attack rolls with light weapons, rapiers, "
                       "whips and spiked chains (natural weapons count as light); a shield's check penalty then applies "
                       "to those attacks.",
                       [rule("finesse-attack", weapons=["light", "rapier", "whip", "spiked-chain", "natural"])]),
    "agile-maneuvers": ("Use your Dexterity modifier instead of Strength for your CMB. Normal: Strength.",
                        [rule("cmb-ability", ability="dex")]),
    "nimble-moves": ("Each round you can move through 1 hex of difficult terrain as if it were normal terrain.",
                     [rule("ignore-difficult-terrain", hexesPerRound=1)]),
    "acrobatic-steps": ("Each round you can move through 3 hexes of difficult terrain as if it were normal terrain; with "
                        "Nimble Moves, 4 hexes.", [rule("ignore-difficult-terrain", hexesPerRound=3,
                                                        withNimbleMoves=4)]),
    "mounted-combat": ("Once per round, when your mount is hit, a Ride check (immediate action) negates the hit if it "
                       "beats the attack roll.", [rule("protect-mount", action="immediate", perRound=1)]),
    "mounted-archery": ("Your penalty for ranged attacks while mounted is halved: -2 when the mount takes a double move, "
                        "-4 when it runs.", [rule("mounted-ranged-penalty", doubleMove=-2, running=-4)]),
    "ride-by-attack": ("When mounted and charging, you can move, attack and move again, in a straight line, up to double "
                       "your mount's speed; you do not provoke from the target.", [rule("ride-by-attack")]),
    "spirited-charge": ("A mounted charge deals double damage with a melee weapon (triple with a lance).",
                        [rule("mounted-charge-damage", multiplier=2, lanceMultiplier=3)]),
    "trample": ("When mounted, a foe cannot choose to avoid your overrun; your mount can make one hoof attack against a "
                "foe you knock prone, with the +4 bonus against prone targets.",
                [rule("overrun-cannot-be-avoided", when="mounted"), rule("mount-hoof-attack-on-prone")]),
    "unseat": ("When you hit with a lance on a mounted charge, a free bull rush (no attack of opportunity) can knock the "
               "target off its mount and prone.", [rule("unseat")]),
    # item creation and metamagic
    "brew-potion": ("Create a potion of a spell of 3rd level or lower that you know and that targets creatures or "
                    "objects: 2 hours if the base price is 250 gp or less, otherwise 1 day per 1,000 gp; raw materials "
                    "cost half the base price.",
                    [rule("craft-magic-item", category="potion", maxSpellLevel=3, rules="crafting.json magic")]),
    "scribe-scroll": ("Create a scroll of any spell you know: 2 hours if the base price is 250 gp or less, otherwise 1 "
                      "day per 1,000 gp; raw materials cost half the base price.",
                      [rule("craft-magic-item", category="scroll", rules="crafting.json magic")]),
    "craft-wondrous-item": ("Create wondrous items: 1 day per 1,000 gp of price, raw materials at half the price; you "
                            "can mend a broken one for half the materials and time.",
                            [rule("craft-magic-item", category="wondrous", rules="crafting.json magic")]),
    "empower-spell": metamagic(2, "Every variable numeric effect of the spell is increased by half; saves and opposed "
                                  "rolls are not affected.", effect="variable-numbers-x1.5"),
    "enlarge-spell": metamagic(1, "Doubles the range of a close, medium or long range spell.", effect="range-x2"),
    "extend-spell": metamagic(1, "Doubles the duration (not concentration, instantaneous or permanent).",
                              effect="duration-x2"),
    "heighten-spell": metamagic("chosen", "The spell is treated as a higher-level spell (up to 9th) for its DC, "
                                          "effects and slot.", effect="higher-level"),
    "maximize-spell": metamagic(3, "Every variable numeric effect of the spell is maximized; with Empower, add half of "
                                   "the normal roll.", effect="variable-numbers-maximized"),
    "quicken-spell": metamagic(4, "Cast the spell as a swift action, without provoking; not for spells with a casting "
                                  "time longer than 1 round.", effect="swift-casting"),
    "silent-spell": metamagic(1, "Cast without verbal components (not bard spells).", effect="no-verbal"),
    "still-spell": metamagic(1, "Cast without somatic components.", effect="no-somatic"),
    "widen-spell": metamagic(3, "Doubles the area of a burst, emanation or spread.", effect="area-x2"),
    # Bestiary
    "multiattack": ("Your secondary natural attacks take -2 instead of -5.",
                    [rule("secondary-natural-attack-penalty", value=-2)]),
    "flyby-attack": ("When flying, you can take a move action and another standard action at any point during the "
                     "move.", [rule("flyby-attack")]),
    "hover": ("You can hover without Fly checks; a Large or larger creature hovering near the ground raises a cloud of "
              "debris that gives concealment within 1 hex per size category above Medium.",
              [rule("hover-without-check"), rule("hover-debris-cloud")]),
}

REPEATABLE = {"spell-mastery", "extra-mercy", "alignment-channel", "elemental-channel", "martial-weapon-proficiency",
              "exotic-weapon-proficiency"}
PREREQ_FIX = {"leadership": ({"characterLevel": 7}, ["other"]), "improved-familiar": ({"casterLevel": 3}, []),
              "master-craftsman": ({"ranksOneOf": {"craft": 5, "profession": 5}}, ["other"])}

if __name__ == "__main__":
    feats = load("feats.json")
    by_id = {f["id"]: f for f in feats}
    assert set(EFFECTS) <= set(by_id), set(EFFECTS) - set(by_id)
    for fid, (text, effects) in EFFECTS.items():
        f = by_id[fid]
        f["benefit"] = text
        f["effects"] = effects
        if fid in REPEATABLE:
            f["repeatable"] = True
    for fid, (add, drop) in PREREQ_FIX.items():
        pr = by_id[fid]["prerequisites"]
        for k in drop:
            pr.pop(k, None)
        pr.update(add)
    dump("feats.json", feats)
    print(f"feats: full effects for {len(EFFECTS)} feats of the Core Rulebook and the Bestiary up to 4th level")
