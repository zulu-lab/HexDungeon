"""Rules of use of the 35 skills, from the Core Rulebook, verified 19-12-2026 on legacy.aonprd.com/coreRulebook/skills/
<skill>.html and coreRulebook/usingSkills.html. Adds "uses" (and "special" where the book has one) to every record of
skills.json, and the general check rules (untrained checks, take 10, take 20, aid another) to rules.json "skills".

A use: id, name, action (none = part of another action or a reaction), dc (number or formula, null when opposed or
tabled), opposedBy (a skill, or "cmd" / "perception-of-observers"), dcTable, modifiers (added to the DC unless
appliesTo says "check"), time (a duration object when it takes longer than one action), retry, success, failure,
failBy5. A use of a trained-only skill that can still be tried untrained says untrained true and untrainedMaxDc or
why. Distances in hexes (1 hex = 5 ft); heights in hexes too. Craft keeps its numbers in crafting.json."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from class_kit import load, dump  # noqa: E402


def use(id_, name, action, dc=None, **kw):
    u = {"id": id_, "name": name, "action": action, "dc": dc}
    u.update(kw)
    return u


def t(dc, task):
    return {"dc": dc, "task": task}


def m(value, when, applies_to=None):
    x = {"value": value, "when": when}
    if applies_to:
        x["appliesTo"] = applies_to
    return x


def dur(unit, value):
    return {"unit": unit, "value": value}


SURFACE = [m(2, "slightly obstructed (gravel, sand)"), m(5, "severely obstructed (cavern, rubble)"),
           m(2, "slightly slippery (wet)"), m(5, "severely slippery (icy)"), m(2, "slightly sloped (under 45 degrees)"),
           m(5, "severely sloped (over 45 degrees)"), m(2, "slightly unsteady (boat in rough water)"),
           m(5, "moderately unsteady (boat in a storm)"), m(10, "severely unsteady (earthquake)"),
           m(5, "full speed on a narrow or uneven surface (not for jumps)")]
SPEED_JUMP = "4 * floor(max(0, speedHexes - 6) / 2) - 4 * floor(max(0, 6 - speedHexes) / 2)"

SKILLS = {
    "acrobatics": {
        "uses": [
            use("balance", "Balance on narrow or uneven surfaces", "none",
                dcTable=[t(0, "wider than 3 ft (no check unless modifiers raise the DC to 10 or more)"),
                         t(5, "1 to 3 ft wide"), t(10, "7 to 11 in wide"), t(15, "2 to 6 in wide"),
                         t(20, "less than 2 in wide")],
                modifiers=SURFACE, success="Move at half speed across it; one check per round.",
                failure="You fall or cannot move that round.",
                notes="While balancing you are flat-footed (lose your Dexterity bonus to AC); taking damage forces "
                      "another check at the same DC or you fall or are knocked prone."),
            use("tumble-past", "Move through threatened hexes", "none", dc="targetCmd",
                modifiers=[m(10, "moving at full speed instead of half"), m(2, "each further foe avoided this round"),
                           m(5, "prone: a full-round action to move 1 hex")],
                success="Your movement out of threatened hexes provokes no attacks of opportunity from that foe.",
                failure="You provoke attacks of opportunity as normal.",
                notes="Not usable while a medium or heavy load or armor slows you, unless an ability lets you move at "
                      "full speed."),
            use("tumble-through", "Move through an enemy's hex", "none", dc="5 + targetCmd",
                modifiers=[m(10, "moving at full speed instead of half"), m(2, "each further foe avoided this round")],
                success="You move through the foe's hex as if it were difficult terrain.",
                failure="You lose the move and provoke an attack of opportunity."),
            use("long-jump", "Long jump", "none", dc="5 * hexes",
                modifiers=[m("dc", "no running start of 2 hexes: the DC doubles"),
                           m(SPEED_JUMP, "base land speed above or below 6 hexes: +4 per 2 hexes above, -4 per 2 hexes "
                                         "below", "check")] + SURFACE[:8],
                success="You clear the distance (a running jump covers the check result in feet, a standing one half).",
                failure="Failing by 4 or less: a DC 20 Reflex save grabs the far edge.",
                failBy5="You fall short and fall."),
            use("high-jump", "High jump", "none", dc="20 * heightHexes",
                modifiers=[m("dc", "no running start of 2 hexes: the DC doubles"),
                           m(SPEED_JUMP, "base land speed above or below 6 hexes", "check")] + SURFACE[:8],
                success="You reach the height (4 DC per foot, 20 per hex).", failure="You do not reach it.",
                failBy5="You land prone."),
            use("soft-fall", "Fall deliberately", "none", dc=15,
                success="Ignore the first 2 hexes (10 ft) of the fall; you still land prone if you take damage."),
        ],
        "special": ["With 3 or more ranks, fighting defensively gives +3 dodge to AC instead of +2, and total defense "
                    "+6 instead of +4.", "The Acrobatic feat gives a bonus on Acrobatics checks."],
    },
    "appraise": {
        "uses": [
            use("appraise-item", "Appraise an item", "standard", dc=20,
                modifiers=[m(5, "rare or exotic item (or more)")],
                success="You know its value; beating the DC by 5 or more also tells you whether it is magic (not its "
                        "powers).",
                failure="Failing by less than 5: the price within 20% of the real value.",
                failBy5="The price is wildly wrong.", retry="No: further attempts on the same item give the same "
                                                           "result."),
            use("most-valuable-item", "Find the most valuable item in a hoard", "full-round", dc=20,
                modifiers=[m(10, "a particularly large hoard (up to DC 30)")],
                success="You spot the most valuable item.", retry="No: same result."),
        ],
        "special": ["A spellcaster with a raven familiar gets +3 on Appraise."],
    },
    "bluff": {
        "uses": [
            use("lie", "Tell a lie", "1-round", opposedBy="sense-motive",
                modifiers=[m(5, "the target wants to believe you", "check"), m(0, "believable lie", "check"),
                           m(-5, "unlikely lie", "check"), m(-10, "far-fetched lie", "check"),
                           m(-20, "impossible lie (some lies cannot be sold)", "check"),
                           m(5, "the target is drunk or impaired", "check"), m(10, "convincing proof (up to)", "check")],
                success="The target believes you (and acts on it if it would anyway).",
                failure="The target does not believe you.",
                retry="At -10 after a failed lie, and the target may refuse to listen.",
                notes="Elaborate lies take longer than 1 round."),
            use("feint", "Feint in combat", "standard", dc="max(10 + targetBab + targetWisMod, 10 + targetSenseMotive)",
                success="The target loses its Dexterity bonus to AC against your next melee attack (before the end of "
                        "your next turn).",
                notes="Use 10 + Sense Motive bonus only if the target is trained in Sense Motive and it is higher.",
                retry="Yes."),
            use("secret-message", "Pass a secret message", "none", dcTable=[t(15, "simple message"),
                                                                           t(20, "complex message")],
                success="The target understands, if it speaks your language; others need a Sense Motive check opposed "
                        "by your Bluff to read it.",
                failBy5="The target gets the wrong message.", retry="Yes.",
                notes="Relaying it takes twice as long as saying it plainly."),
        ],
        "special": ["A spellcaster with a viper familiar gets +3 on Bluff.", "The Deceitful feat gives a bonus."],
    },
    "climb": {
        "uses": [
            use("climb", "Climb a slope, wall or ceiling", "part-of-move",
                dcTable=[t(0, "slope too steep to walk up; knotted rope with a wall to brace against"),
                         t(5, "rope with a wall to brace against; knotted rope"),
                         t(10, "ledged surface, very rough wall, ship's rigging"),
                         t(15, "adequate handholds and footholds; very rough rock; tree; unknotted rope; pulling "
                               "yourself up while dangling by your hands"),
                         t(20, "uneven surface with narrow handholds (a typical dungeon wall)"),
                         t(25, "rough surface (natural rock, brick wall)"), t(30, "overhang or ceiling with handholds"),
                         t(None, "perfectly smooth vertical or inverted surface: impossible")],
                modifiers=[m(-10, "chimney or two opposite walls to brace against"),
                           m(-5, "corner with two perpendicular walls"), m(5, "slippery surface"),
                           m(-5, "accelerated climbing (half speed instead of a quarter)", "check")],
                success="Move a quarter of your speed (half if accelerated); one check per move action.",
                failure="Failing by 4 or less: no progress.", failBy5="You fall from the height you reached.",
                notes="Both hands free (one to cling while acting with the other). While climbing you lose your "
                      "Dexterity bonus to AC and cannot use a shield; damage forces a check against the surface DC or "
                      "you fall. Pitons make a DC 15 surface (1 minute per piton, one per hex of height)."),
            use("catch-yourself", "Catch yourself while falling", "none", dc="surfaceDc + 20",
                modifiers=[m(-10, "a slope instead of a wall (surface DC + 10)")]),
            use("catch-falling-creature", "Catch a falling creature", "none", dc="surfaceDc + 10",
                success="After a melee touch attack hits it, you hold it if its weight with gear is within your heavy "
                        "load.",
                failure="Failing by 4 or less: it keeps falling, you keep your grip.", failBy5="You fall too."),
        ],
        "special": ["Hauling or lowering with a rope lifts double your maximum load.",
                    "A creature with a climb speed gets +8, must still check on surfaces above DC 0, can always take "
                    "10, keeps its Dexterity bonus to AC, and can climb accelerated at double climb speed with one "
                    "check at -5 (but not run).", "The Athletic feat gives a bonus."],
    },
    "craft": {
        "uses": [
            use("craft-item", "Make an item", "1-week", rules="crafting.json mundane", retry="Yes; failing by 5 or "
                                                                                            "more ruins half the raw "
                                                                                            "materials."),
            use("repair-item", "Repair an item", "1-week", rules="crafting.json mundane",
                success="Same DC as making it; costs one fifth of the item's price."),
        ],
        "special": ["You can add +10 to the DC before each check to progress faster.",
                    "A gnome gets +2 on one Craft or Profession of its choice."],
    },
    "diplomacy": {
        "uses": [
            use("influence-attitude", "Change a creature's attitude", "1-minute",
                dcTable=[t("25 + targetChaMod", "hostile"), t("20 + targetChaMod", "unfriendly"),
                         t("15 + targetChaMod", "indifferent"), t("10 + targetChaMod", "friendly"),
                         t("targetChaMod", "helpful")],
                success="Attitude improves one step, plus one per 5 points over the DC (at most two steps); lasts 1d4 "
                        "hours.",
                failure="Failing by 4 or less: no change.", failBy5="Attitude worsens one step.",
                retry="Once per 24 hours on the same creature.",
                notes="Not in combat, nor on creatures about to harm you or your allies, nor on creatures that do not "
                      "understand you or have Intelligence 3 or less."),
            use("request", "Make a request", "1-round", dc="attitudeDc",
                modifiers=[m(-5, "simple advice or directions"), m(0, "detailed advice"), m(0, "simple aid"),
                           m(5, "reveal an unimportant secret"), m(5, "lengthy or complicated aid"),
                           m(10, "dangerous aid"), m(10, "reveal an important secret (or more)"),
                           m(15, "aid that could bring punishment (or more)"), m(5, "each additional request")],
                success="The creature does it (a helpful creature usually agrees without a check unless it is against "
                        "its nature or puts it in serious peril).",
                retry="No: a refused request stays refused; other requests can be made.",
                notes="Only on creatures at least indifferent; attitudeDc is the DC of its current attitude."),
            use("gather-information", "Gather information", "varies",
                dcTable=[t(10, "common facts or rumors"), t(20, "obscure or secret knowledge (or more)")],
                time=dur("hours", "1d4"), retry="Yes."),
        ],
        "special": ["The Persuasive feat gives a bonus."],
    },
    "disable-device": {
        "uses": [
            use("disable-device", "Disable or sabotage a device or trap", "full-round",
                dcTable=[t(10, "simple device, 1 round (jam a lock)"),
                         t(15, "tricky device, 1d4 rounds (sabotage a wagon wheel)"),
                         t(20, "difficult device, 2d4 rounds (disarm or reset a trap)"),
                         t(25, "extreme device, 2d4 rounds (disarm a complex trap)")],
                modifiers=[m(5, "leave no trace of tampering")],
                success="The device is disabled; beating a trap's DC by 10 or more lets you bypass it (and your "
                        "allies with you) without disarming it.",
                failure="Failing by 4 or less: nothing happens; you can try again.",
                failBy5="A trap goes off; a sabotaged device seems disabled but works.",
                notes="Rolled secretly. Time by the table."),
            use("magic-trap", "Disable a magic trap", "full-round", dc="25 + spellLevel", requires="trapfinding",
                notes="Only characters with trapfinding can disarm magic traps."),
            use("open-lock", "Open a lock", "full-round",
                dcTable=[t(20, "simple lock"), t(25, "average lock"), t(30, "good lock"), t(40, "superior lock")],
                modifiers=[m(10, "without thieves' tools")], retry="Yes."),
        ],
        "special": ["The Deft Hands feat gives a bonus."],
    },
    "disguise": {
        "uses": [
            use("disguise", "Put on a disguise", "varies", opposedBy="perception-of-observers",
                time=dur("minutes", "1d3 * 10"),
                modifiers=[m(5, "minor details only", "check"), m(-2, "different gender", "check"),
                           m(-2, "different race", "check"), m(-2, "each step of different age category", "check"),
                           m(-10, "different size category", "check"),
                           m(4, "observer recognizes the person impersonated on sight", "observer"),
                           m(6, "observer is a friend or associate of that person", "observer"),
                           m(8, "observer is a close friend", "observer"), m(10, "observer is intimate", "observer")],
                success="The result sets how good the disguise is: observers who notice you check on meeting you and "
                        "again every hour; suspicious observers take 10.",
                retry="Yes, but those who noticed are more suspicious.",
                notes="You can look one size larger or smaller, but your real size and reach do not change."),
        ],
        "special": ["Magic that changes your form (alter self, disguise self, polymorph) gives +10.",
                    "The Deceitful feat gives a bonus."],
    },
    "escape-artist": {
        "uses": [
            use("escape", "Escape bonds or a tight space", "1-minute",
                dcTable=[t("binderCmb + 20", "ropes or bindings, 1 minute"),
                         t(20, "net, animate rope, entangle (full-round action)"), t(23, "snare spell, 1 minute"),
                         t(30, "manacles, 1 minute"), t(30, "tight space, at least 1 minute"),
                         t(35, "masterwork manacles, 1 minute")],
                retry="Yes, unless someone actively opposes you; you can take 20.",
                notes="A space your head does not fit through cannot be passed."),
            use("escape-grapple", "Escape a grapple or pin", "standard", dc="targetCmd",
                success="You break free (in place of the combat maneuver check)."),
        ],
        "special": ["The Stealthy feat gives a bonus."],
    },
    "fly": {
        "uses": [
            use("maneuver", "Fly maneuver", "none",
                dcTable=[t(10, "move less than half speed and stay airborne"), t(15, "hover"),
                         t(15, "turn more than one hex side (60 degrees) in a hex"),
                         t(20, "turn around (180 degrees) within 2 hexes"), t(20, "climb steeper than 45 degrees")],
                modifiers=[m(-8, "clumsy maneuverability", "check"), m(-4, "poor maneuverability", "check"),
                           m(4, "good maneuverability", "check"), m(8, "perfect maneuverability", "check"),
                           {"fromSizeTable": "fly", "when": "size (rules.sizes fly)", "appliesTo": "check"}],
                success="You perform it.", failBy5="A winged flier falls and takes falling damage.",
                notes="No check to fly at more than half speed, turn one hex side per hex moved, rise at half speed or "
                      "dive at normal speed (hex adaptation of the 45-degree rule)."),
            use("hit-while-flying", "Keep altitude when hit", "none", dc=10,
                failure="A winged flier loses 2 hexes of altitude (no action, no attack of opportunity)."),
            use("collision", "Recover from a collision", "none", dc=25,
                failure="A winged flier hitting an object its size or larger falls and takes falling damage."),
            use("avoid-falling-damage", "Avoid falling damage", "none", dc=10,
                success="No falling damage (not after a failed Fly check or a collision)."),
            use("wind", "Fly in strong winds", "none",
                dcTable=[t(20, "checked by the wind: needed to move at all"),
                         t(25, "blown away: or pushed back 2d6 x 2 hexes and 2d6 nonlethal damage, every round")],
                modifiers=[m(-2, "strong wind (Tiny checked)", "check"),
                           m(-4, "severe wind (Small checked, Tiny blown away)", "check"),
                           m(-8, "windstorm (Medium checked, Small blown away)", "check"),
                           m(-12, "hurricane (Large checked, Medium blown away)", "check"),
                           m(-16, "tornado (Huge checked, Large blown away)", "check")]),
        ],
        "special": ["A spellcaster with a bat familiar gets +3.", "Ranks only with a natural or reliable daily way to "
                                                                 "fly.", "The Acrobatic feat gives a bonus."],
    },
    "handle-animal": {
        "uses": [
            use("handle", "Handle an animal", "move", dc=10, modifiers=[m(2, "the animal is wounded or hurt")],
                untrained=True, untrainedWhy="a Charisma check, for domestic animals and your own companion",
                success="The animal performs a trick it knows on its next action.", retry="Yes."),
            use("push", "Push an animal", "full-round", dc=25, modifiers=[m(2, "the animal is wounded or hurt")],
                untrained=True, untrainedWhy="a Charisma check, for domestic animals and your own companion",
                success="The animal performs a trick it does not know, or a forced march.", retry="Yes."),
            use("teach-trick", "Teach a trick", "1-week",
                dcTable=[t(20, "attack (attacking any creature counts as two tricks)"), t(15, "come"), t(20, "defend"),
                         t(15, "down"), t(15, "fetch"), t(20, "guard"), t(15, "heel"), t(15, "perform"),
                         t(15, "seek"), t(15, "stay"), t(20, "track (needs scent)"), t(15, "work")],
                notes="Intelligence 1: up to 3 tricks; 2: up to 6. Half the time (3 hours a day) before the check; a "
                      "failed check ends the attempt.", retry="Yes."),
            use("train-purpose", "Train for a general purpose", "1-week",
                dcTable=[t(20, "combat training: attack, come, defend, down, guard, heel; 6 weeks"),
                         t(20, "fighting: attack, down, stay; 3 weeks"),
                         t(20, "guarding: attack, defend, down, guard; 4 weeks"),
                         t(15, "heavy labor: come, work; 2 weeks"),
                         t(20, "hunting: attack, down, fetch, heel, seek, track; 6 weeks"),
                         t(15, "performance: come, fetch, heel, perform, stay; 5 weeks"),
                         t(15, "riding: come, heel, stay; 3 weeks")],
                notes="One purpose per animal; more than 3 tricks needs Intelligence 2.", retry="Yes."),
            use("rear", "Rear a wild animal", "1-week", dc="15 + targetHitDice", retry="No.",
                notes="Up to 3 of the same kind at once, from infancy."),
        ],
        "special": ["Creatures with Intelligence 1 or 2 that are not animals: DC +5.",
                    "Druids and rangers get +4 on checks with their animal companion, and handle it as a free action "
                    "(push as a move action); its bonus tricks need no training."],
    },
    "heal": {
        "uses": [
            use("first-aid", "First aid", "standard", dc=15,
                success="A dying creature becomes stable; bleeding stops.", retry="Yes, while the creature lives."),
            use("treat-caltrops", "Treat caltrop or spike wounds", "standard", dc=15,
                success="Removes the speed penalty of caltrops (10 minutes and the spell's DC for spike growth or "
                        "spike stones)."),
            use("treat-deadly-wounds", "Treat deadly wounds", "1-hour", dc=20,
                success="Restores 1 hit point per level, plus Wisdom bonus if the check beats the DC by 5 or more.",
                notes="Within 24 hours of the injury, once per day; uses 2 uses of a healer's kit (-2 per missing "
                      "use)."),
            use("treat-poison", "Treat poison", "standard", dc="saveDc",
                success="Each time the patient saves against the poison, +4 competence on that save."),
            use("treat-disease", "Treat disease", "10-minutes", dc="saveDc",
                success="+4 competence on the patient's saves against the disease."),
            use("long-term-care", "Long-term care", "8-hours", dc=15,
                success="Up to 6 patients recover hit points and ability damage at double rate (2 per level and 2 "
                        "points per 8 hours of rest, 4 per day of full rest).",
                notes="Not on yourself; needs supplies of a settled place."),
        ],
        "special": ["A healer's kit gives +2 circumstance.", "The Self-Sufficient feat gives a bonus.",
                    "Generally no retry without proof that the first check failed."],
    },
    "intimidate": {
        "uses": [
            use("influence", "Force a creature to act friendly", "1-minute", dc="10 + targetHitDice + targetWisMod",
                success="For 1d6 x 10 minutes it gives information, does things that do not endanger it or offers "
                        "limited help; afterwards it is unfriendly and may report you.",
                failBy5="It tries to deceive or hinder you.",
                retry="+5 DC for each further attempt on the same creature (resets after 1 hour)."),
            use("demoralize", "Demoralize a foe", "standard", dc="10 + targetHitDice + targetWisMod",
                success="Shaken for 1 round, +1 round per 5 points over the DC; repeating it only extends the "
                        "duration.",
                retry="+5 DC for each further attempt on the same creature (resets after 1 hour).",
                notes="The foe must be within 6 hexes and see and hear you clearly.", rangeHexes=6),
        ],
        "special": ["+4 if you are larger than the target, -4 if smaller.", "The Persuasive feat gives a bonus."],
    },
    "linguistics": {
        "uses": [
            use("decipher", "Decipher writing", "1-minute",
                dcTable=[t(20, "simple message"), t(25, "standard text"), t(30, "intricate, exotic or very old "
                                                                               "writing")],
                success="You understand the gist of about a page.",
                failure="A DC 5 Wisdom check (secret) or you draw a false conclusion.", retry="Yes.",
                untrained=True, untrainedWhy="only archaic or strange forms of your racial bonus languages"),
            use("forge", "Create a forgery", "1-minute", opposedBy="linguistics",
                modifiers=[m(-2, "document type unknown to the examiner", "observer"),
                           m(2, "document type well known", "observer"), m(-2, "handwriting unknown", "observer"),
                           m(2, "handwriting intimately known", "observer"), m(-2, "examiner only glances at it",
                                                                                 "observer"),
                           m(2, "document contradicts orders or knowledge", "observer"),
                           m(8, "non-personal document, having seen a similar one", "check"),
                           m(4, "signature, having an autograph to copy", "check")],
                time=dur("minutes", "1d4"), notes="Rolled secretly when someone examines it; a longer document in a "
                                                  "person's hand needs a large sample.", retry="Yes."),
            use("detect-forgery", "Detect a forgery", "1-round", opposedBy="linguistics", untrained=True,
                untrainedWhy="anyone can try", retry="Yes."),
        ],
        "special": ["Each rank lets you speak and read one new language."],
    },
    "perception": {
        "uses": [
            use("notice", "Notice something", "none",
                dcTable=[t(-10, "sounds of battle"), t(-10, "stench of rotting garbage"), t(0, "smell of smoke"),
                         t(0, "details of a conversation"), t(0, "a visible creature"), t(5, "spoiled food"),
                         t(10, "a creature walking"), t(15, "details of a whispered conversation"),
                         t(15, "an average concealed door"), t(20, "a key turning in a lock"),
                         t(20, "an average secret door"), t(25, "a bow being drawn"),
                         t(25, "a burrowing creature underneath you"), t("15 + casterLevel", "a potion by taste"),
                         t("trapDc", "a hidden trap (its Perception DC)")],
                modifiers=[m("floor(hexes / 2)", "distance: +1 per 2 hexes"), m(5, "through a closed door"),
                           m(10, "through a wall, per foot of thickness"), m(-2, "favorable conditions"),
                           m(2, "unfavorable conditions"), m(5, "terrible conditions"), m(5, "you are distracted"),
                           m(10, "you are asleep"), m(20, "the target is invisible")],
                retry="Yes, while the stimulus is there."),
            use("search", "Search actively", "move", dc="varies", notes="As notice, on purpose."),
            use("spot-hidden-creature", "Spot a creature using Stealth", "none", opposedBy="stealth"),
            use("notice-pickpocket", "Notice a pickpocket", "none", opposedBy="sleight-of-hand"),
        ],
        "special": ["Scent gives +8 to detect a scent; tremorsense +8 against creatures touching the ground and "
                    "automatic success within range.", "A spellcaster with a hawk or owl familiar gets +3.",
                    "The Alertness feat gives a bonus."],
    },
    "perform": {
        "uses": [
            use("earn", "Perform for money", "1-day",
                dcTable=[t(10, "routine: 1d10 cp a day"), t(15, "enjoyable: 1d10 sp a day in a prosperous city"),
                         t(20, "great: 3d10 sp a day; regional reputation"),
                         t(25, "memorable: 1d6 gp a day; national reputation"),
                         t(30, "extraordinary: 3d6 gp a day; distant or extraplanar patrons")],
                retry="Yes, but each earlier failure adds +2 to the DC."),
        ],
        "special": ["A masterwork instrument gives +2 circumstance.",
                    "Bardic performance needs ranks in the right categories."],
    },
    "profession": {
        "uses": [
            use("earn", "Practice a trade", "1-week", incomeCp="checkResult * 50", success="Earn half the check result in gold pieces (50 cp per "
                                                              "point) for the week.",
                retry="No: the week's wage stands; the next check sets the next week.", untrained=True,
                untrainedWhy="untrained laborers earn 1 sp a day"),
            use("answer", "Answer a question about the trade", "none", dcTable=[t(10, "basic question"),
                                                                               t(15, "complex question (or more)")]),
        ],
        "special": ["A gnome gets +2 on one Craft or Profession of its choice."],
    },
    "ride": {
        "uses": [
            use("guide-with-knees", "Guide with knees", "none", dc=5,
                failure="Only one hand free that round (checked at the start of your turn)."),
            use("stay-in-saddle", "Stay in the saddle", "none", dc=5,
                failure="You fall when the mount rears or bolts or you take damage."),
            use("fight-with-mount", "Fight with a combat-trained mount", "free", dc=10),
            use("cover", "Use the mount as cover", "immediate", dc=15,
                failure="No cover; you cannot attack or cast while covering; recovering is a move action."),
            use("soft-fall", "Soft fall", "none", dc=15, failure="1d6 damage and prone."),
            use("leap", "Leap", "none", dc=15, failure="You fall off (at least 1d6 damage).",
                notes="Jump distance uses the lower of your Ride and the mount's jump modifier."),
            use("spur", "Spur the mount", "move", dc=15,
                success="+2 hexes of speed for 1 round; 1d3 damage to the mount, fatigued after rounds equal to its "
                        "Constitution."),
            use("control-in-battle", "Control a mount in battle", "move", dc=20,
                failure="You do nothing else that round (combat-trained horses need no check)."),
            use("fast-mount", "Fast mount or dismount", "free", dc=20,
                failure="It takes a move action (mounts up to one size larger than you)."),
        ],
        "special": ["-5 on an ill-suited mount or riding bareback.", "A military saddle gives +2 to stay in the "
                                                                    "saddle.", "The Animal Affinity feat gives a "
                                                                               "bonus."],
    },
    "sense-motive": {
        "uses": [
            use("detect-lie", "See through a lie", "none", opposedBy="bluff",
                retry="No, but every Bluff against you gets a check."),
            use("hunch", "Get a hunch", "1-minute", dc=20,
                success="You sense something is wrong (an impostor) or that someone is trustworthy.", retry="No."),
            use("sense-enchantment", "Sense an enchantment", "1-minute", dc=25,
                modifiers=[m(-10, "the creature is dominated (DC 15)")], retry="No."),
            use("discern-secret-message", "Read a secret message", "none", opposedBy="bluff",
                modifiers=[m(-2, "each missing piece of information", "check")],
                success="Beating it by 4 or less: something hidden is said; by 5 or more: you understand it.",
                failure="Failing by 4 or less: you notice nothing.", failBy5="You infer something false."),
        ],
        "special": ["Rangers get their favored enemy bonus.", "The Alertness feat gives a bonus."],
    },
    "sleight-of-hand": {
        "uses": [
            use("palm", "Palm a small object or do a trick", "standard", dc=10,
                untrained=True, untrainedMaxDc=10,
                notes="Under close observation, opposed by the observer's Perception (it notices, the action still "
                      "works). As a move action at -20."),
            use("hide-object", "Hide an object on your body", "standard", opposedBy="perception",
                untrained=True, untrainedWhy="no limit for hiding an object",
                modifiers=[m(2, "the object is a dagger", "check"), m(4, "an extraordinarily small object (coin, "
                                                                         "ring)", "check"),
                           m(2, "heavy or baggy clothing", "check"), m(4, "the observer frisks you", "observer")]),
            use("pickpocket", "Take an object from a creature", "standard", dc=20, opposedBy="perception",
                success="You get the item; the target notices if its Perception beats your result.",
                notes="Not in combat against an aware creature.",
                retry="+10 DC against the same target or an observer who noticed you."),
        ],
        "special": ["Drawing a hidden weapon is a standard action that provokes no attack of opportunity.",
                    "The Deft Hands feat gives a bonus."],
    },
    "spellcraft": {
        "uses": [
            use("identify-spell", "Identify a spell being cast", "none", dc="15 + spellLevel", retry="No.",
                notes="You must see the casting; Perception's distance and condition modifiers apply."),
            use("learn-spell", "Learn a spell from a spellbook or scroll", "1-hour", dc="15 + spellLevel",
                time=dur("hours", "spellLevel"), retry="After 1 week.",
                notes="Half an hour for a 0-level spell."),
            use("prepare-borrowed", "Prepare a spell from a borrowed spellbook", "none", dc="15 + spellLevel",
                retry="The next day."),
            use("identify-item", "Identify a magic item (with detect magic)", "varies", dc="15 + casterLevel",
                time=dur("rounds", 3), retry="Once a day per item."),
            use("decipher-scroll", "Decipher a scroll", "none", dc="20 + spellLevel"),
            use("craft-magic-item", "Craft a magic item", "none", rules="crafting.json magic"),
        ],
        "special": ["A specialist wizard gets +2 with spells of its school and -5 with its opposition schools.",
                    "Elves get +2 to identify magic items.", "The Magical Aptitude feat gives a bonus."],
    },
    "stealth": {
        "uses": [
            use("hide", "Hide and move silently", "none", opposedBy="perception",
                modifiers=[{"fromSizeTable": "stealth", "when": "size (rules.sizes stealth)", "appliesTo": "check"},
                           m(-5, "moving more than half speed", "check")],
                success="Those who fail are unaware of you and treat you as having total concealment.",
                notes="Needs cover or concealment and no observer by any sense; impossible while running or charging; "
                      "ends after any attack roll except sniping. Breaking from observation: start hidden, leave "
                      "cover, succeed, end in cover or concealment."),
            use("snipe", "Snipe", "move", opposedBy="perception", modifiers=[m(-20, "after the ranged attack",
                                                                               "check")],
                notes="Hidden at least 2 hexes from the target, one ranged attack, then Stealth again."),
            use("diversion", "Hide while observed", "none", opposedBy="perception",
                modifiers=[m(-10, "moving to an unseen spot during the distraction", "check")],
                notes="A successful Bluff gives the momentary distraction."),
        ],
        "special": ["Invisibility gives +40 when still, +20 when moving.", "The Stealthy feat gives a bonus."],
    },
    "survival": {
        "uses": [
            use("forage", "Get along in the wild", "1-day", dc=10,
                success="Move at half overland speed while hunting and foraging; feed and water one more person per 2 "
                        "points over 10.", retry="Once per 24 hours."),
            use("weather-protection", "Protect against severe weather", "1-day", dc=15,
                success="+2 on Fortitude against severe weather moving at half speed (+4 if still), and the same for "
                        "one more character per point over 15."),
            use("avoid-getting-lost", "Avoid getting lost or natural hazards", "none", dc=15,
                retry="No for the same situation."),
            use("predict-weather", "Predict the weather", "none", dc=15,
                success="24 hours ahead, one more day per 5 points over 15."),
            use("track", "Find and follow tracks", "full-round",
                dcTable=[t(5, "very soft ground (fresh snow, thick dust, wet mud)"), t(10, "soft ground"),
                         t(15, "firm ground (lawns, fields, woods, thick rugs)"),
                         t(20, "hard ground (bare rock, indoor floors)")],
                modifiers=[m(-1, "every 3 creatures in the group"),
                           {"bySize": {"fine": 8, "diminutive": 4, "tiny": 2, "small": 1, "medium": 0, "large": -1,
                                       "huge": -2, "gargantuan": -4, "colossal": -8},
                            "when": "size of the largest creature of the group"},
                           m(1, "every 24 hours since the trail was made"), m(1, "every hour of rain since"),
                           m(10, "fresh snow since"), m(6, "overcast or moonless night"), m(3, "moonlight"),
                           m(3, "fog or precipitation"), m(5, "the quarry hides its trail (moving at half speed)"),
                           m(-5, "you move at normal speed instead of half", "check"),
                           m(-20, "you move at up to double speed", "check")],
                untrainedMaxDc=10,
                notes="One check per mile or when the trail becomes hard to follow; untrained you can find tracks but "
                      "follow only DC 10 or lower. Perception finds a print with the same DCs but cannot follow.",
                retry="After 1 hour outdoors or 10 minutes indoors."),
        ],
        "special": ["Trained characters always know where north is.", "Rangers add their favored enemy bonus to "
                                                                      "track it.",
                    "The Self-Sufficient feat gives a bonus."],
    },
    "swim": {
        "uses": [
            use("swim", "Swim", "move", dcTable=[t(10, "calm water"), t(15, "rough water"),
                                                 t(20, "stormy water (no taking 10)")],
                success="Swim a quarter of your speed as a move action, or half as a full-round action.",
                failure="Failing by 4 or less: no progress.", failBy5="You go underwater.",
                notes="One check per round in water."),
            use("hold-breath", "Hold your breath", "none", dc="10 + roundsBeyond",
                notes="2 x Constitution rounds with only move or free actions (a standard or full-round action takes "
                      "1 round off); then a Constitution check each round, DC 10 +1 per round, or you start to drown.",
                checkType="con"),
            use("endurance", "Swim for an hour", "1-hour", dc=20, failure="1d6 nonlethal damage."),
        ],
        "special": ["A creature with a swim speed needs no check to move, gets +8 on Swim, can always take 10 and can "
                    "run in a straight line.", "The Athletic feat gives a bonus."],
    },
    "use-magic-device": {
        "uses": [
            use("activate-blindly", "Activate blindly", "none", dc=25,
                modifiers=[m(2, "you activated it before", "check")],
                failure="Failing by 9 or less: no activation.",
                failBy10="Mishap: the wrong target, or 2d6 damage to you."),
            use("decipher-written-spell", "Decipher a written spell", "1-minute", dc="25 + spellLevel"),
            use("use-scroll", "Use a scroll", "none", dc="20 + casterLevel",
                notes="Also needs the ability score of 10 + spell level, or emulating it."),
            use("use-wand", "Use a wand, staff or spell trigger item", "none", dc=20,
                failure="No charge is spent."),
            use("emulate-class-feature", "Emulate a class feature", "none", dc=20,
                success="Effective class level = check result - 20."),
            use("emulate-ability-score", "Emulate an ability score", "none", dc="varies",
                success="Effective score = check result - 15."),
            use("emulate-race", "Emulate a race", "none", dc=25),
            use("emulate-alignment", "Emulate an alignment", "none", dc=30),
        ],
        "special": ["A natural 1 when activating an item and failing: no new try with that item for 24 hours.",
                    "Emulation lasting longer is checked once per hour.", "No taking 10 and no aid another.",
                    "The Magical Aptitude feat gives a bonus."],
        "noTakeTen": True, "noAidAnother": True,
    },
}

KNOWLEDGE = {
    "knowledge-arcana": (["ancient mysteries", "magic traditions", "arcane symbols", "constructs", "dragons",
                          "magical beasts"], ["construct", "dragon", "magical-beast"],
                         [t("15 + spellLevel", "identify auras while using detect magic"),
                          t("20 + spellLevel", "identify a spell effect in place"),
                          t("20 + spellLevel", "identify materials made by magic"),
                          t("25 + spellLevel", "identify a spell that just targeted you"),
                          t(20, "identify the spells that use a material component")]),
    "knowledge-dungeoneering": (["aberrations", "caverns", "oozes", "spelunking"], ["aberration", "ooze"],
                                [t("15 + cr", "identify an underground hazard (its CR)"),
                                 t(10, "identify a mineral, stone or metal"), t(15, "determine a slope"),
                                 t(20, "determine depth underground")]),
    "knowledge-engineering": (["buildings", "aqueducts", "bridges", "fortifications"], [],
                              [t(10, "identify dangerous construction"), t(15, "determine a structure's style or age"),
                               t(20, "determine a structure's weakness")]),
    "knowledge-geography": (["lands", "terrain", "climate", "people"], [],
                            [t(10, "identify a creature's ethnicity or accent"), t(15, "recognize regional terrain"),
                             t(20, "know the nearest community or noteworthy site")]),
    "knowledge-history": (["wars", "colonies", "migrations", "founding of cities"], [],
                          [t(10, "know a recent or significant event"), t(15, "know the approximate date of an event"),
                           t(20, "know an obscure or ancient event")]),
    "knowledge-local": (["legends", "personalities", "inhabitants", "laws", "customs", "traditions", "humanoids"],
                        ["humanoid"],
                        [t(10, "know local laws, rulers and popular places"), t(15, "know a common rumor or tradition"),
                         t(20, "know hidden organizations, rulers and places")]),
    "knowledge-nature": (["animals", "fey", "monstrous humanoids", "plants", "seasons and cycles", "weather",
                          "vermin"], ["animal", "fey", "monstrous-humanoid", "plant", "vermin"],
                         [t("15 + cr", "identify a natural hazard (its CR)"), t(10, "identify a common plant or animal"),
                          t(15, "identify unnatural weather"), t(20, "determine the artificial nature of a feature")]),
    "knowledge-nobility": (["lineages", "heraldry", "personalities", "royalty"], [],
                           [t(10, "know current rulers and their symbols"), t(15, "know proper etiquette"),
                            t(20, "know a line of succession")]),
    "knowledge-planes": (["the Inner Planes", "the Outer Planes", "the Astral Plane", "the Ethereal Plane",
                          "outsiders", "planar magic"], ["outsider"],
                         [t(10, "know the names of the planes"), t(15, "recognize the current plane"),
                          t(20, "identify a creature's planar origin")]),
    "knowledge-religion": (["gods and goddesses", "mythic history", "ecclesiastic tradition", "holy symbols",
                            "undead"], ["undead"],
                           [t(10, "recognize a common deity's symbol or clergy"),
                            t(15, "know common mythology and tenets"),
                            t(20, "recognize an obscure deity's symbol or clergy")]),
}
for kid, (covers, types, table) in KNOWLEDGE.items():
    SKILLS[kid] = {
        "covers": covers, "monsterTypes": types,
        "uses": [
            use("answer-question", "Answer a question", "none",
                dcTable=[t(10, "really easy question"), t(15, "basic question"), t(20, "really tough question (to "
                                                                                      "30)")] + table,
                untrained=True, untrainedMaxDc=10, retry="No.",
                notes="An extensive library removes the DC 10 limit for untrained checks, but a check then takes 1d4 "
                      "hours."),
        ] + ([use("identify-monster", "Identify a monster", "none", dc="10 + cr",
                  modifiers=[m(-5, "common monster"), m(5, "rare monster (or more)")],
                  success="One useful fact (abilities, weaknesses), plus one per 5 points over the DC.",
                  untrained=True, untrainedMaxDc=10, retry="No.")] if types else []),
    }

GENERAL = {"untrainedCheck": "1d20 + ability modifier + racial modifier (only skills that can be used untrained)",
           "takeTen": "Use 10 instead of the d20 when not in danger or distracted; never on aid another.",
           "takeTwenty": {"timeMultiplier": 20, "text": "Use 20 with plenty of time and no penalty for failing; takes "
                                                        "20 times as long (2 minutes for a 1-round check)."},
           "aidAnother": {"dc": 10, "bonus": 2, "text": "A check result of 10 or more gives +2 to the helped "
                                                         "character; no taking 10."},
           "armorCheckPenalty": "Applies to the skills marked armorCheckPenalty."}

if __name__ == "__main__":
    skills = load("skills.json")
    for s in skills:
        rec = SKILLS[s["id"]]
        for k in ("covers", "monsterTypes", "uses", "special", "noTakeTen", "noAidAnother"):
            s.pop(k, None)
            if k in rec:
                s[k] = rec[k]
    dump("skills.json", skills)
    rules = load("rules.json")
    rules["skills"].update(GENERAL)
    dump("rules.json", rules)
    print(f"skills: rules of use of {len(skills)} skills ({sum(len(s['uses']) for s in skills)} uses)")
