"""Block I-C, part 3: full records for 27 more Core Rulebook spells whose lowest level is 3rd, verified 19-12-2026 on
legacy.aonprd.com/corerulebook/spells/<name>.html (lesser geas is on geasQuest.html). Same conventions as
spells_level3_part1.py, whose helpers it uses. A "functions like" spell takes the missing lines from the spell it
names: heal (heal mount), silent image (major image). Distances in hexes: 10 ft. = 2, 30 ft. = 6, 5 miles = 5280.
New in this part: range type "unlimited" (scrying: the sensor appears at the subject wherever it is on your plane),
castingTime "1-minute" and "1-hour", and a concentration duration that lasts a few rounds after you stop
("afterConcentration"). A save or spell resistance that applies only to an object says so in "onlyFor".
Still left out of block I-C at 3rd level: animate dead (needs the skeleton and zombie templates), beast shape I
(needs the polymorph rules) and summon nature's ally III (needs the lists of the 1st and 2nd level)."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spells_level3_part1 import (CLOSE, INSTANT, LONG, MEDIUM, PATH, TOUCH, hours, minutes, mod, record,  # noqa: E402
                                 rule, save)

SELF = {"type": "self"}
PERSONAL = {"type": "personal"}
DAYS = {"unit": "days", "value": "level"}
PLANT_AREA = "20-hex-radius circle, 30-hex semicircle or 40-hex quarter circle"
HEAL_ENDS = ["blinded", "confused", "dazed", "dazzled", "deafened", "exhausted", "fatigued", "nauseated", "sickened",
             "stunned"]

RECORDS = {
    "clairaudience-clairvoyance": record(
        ["V", "S", "F/DF"], LONG, {"type": "effect", "name": "magical sensor"}, minutes(dismissible=True), None, False,
        [rule("remote-sense", "Hear or see (your choice when casting) at a place you know or an obvious one, such as "
                              "behind a door; the sensor does not move but you can turn it", choice=["hearing", "sight"]),
         rule("darkness", "In magical darkness you see nothing; in natural darkness you see 2 hexes around the sensor",
              radius=2)],
        "You hear or see, as if you were there, at a place within range that you know or that is obvious.",
        casting="10-minute", subschool="scrying"),
    "command-plants": record(
        ["V"], CLOSE, {"type": "creatures", "totalHitDice": "2 * level", "filter": "plant", "maxDistanceBetweenTargets": 6},
        DAYS, save("will", "negates"), True,
        [rule("friendly", "Plant creatures understand you, see you as a friend and do not attack you"),
         rule("orders", "To make one do something it wouldn't, win an opposed Charisma check (no retry); it never obeys "
                        "suicidal or obviously harmful orders")],
        "Up to 2 HD of plant creatures per level become friendly; an opposed Charisma check makes them obey."),
    "create-food-and-water": record(
        "VS", CLOSE, {"type": "effect", "name": "food and water"}, hours(24), None, False,
        [rule("feeds", "Simple, nourishing food and clean water for 3 humans or 1 horse per caster level for a day",
              people="3 * level", horses="level"),
         rule("spoils", "The food spoils after 24 hours (purify food and drink keeps it another 24 hours); the water "
                        "never does")],
        "Food and water for 3 humans or 1 horse per caster level for a day.", casting="10-minute", subschool="creation"),
    "diminish-plants": record(
        ["V", "S", "DF"], LONG, {"type": "area", "who": "all", "count": "all", "originalForm": PLANT_AREA}, INSTANT,
        None, False,
        [rule("prune-growth", "Normal plants in the area shrink to a third of their size; you can leave parts of it "
                              "untouched"),
         rule("dispels-plant-magic", "Prune growth dispels entangle, plant growth and wall of thorns in the area",
              spells=["entangle", "plant-growth", "wall-of-thorns"]),
         rule("stunt-growth", "Or plants within half a mile produce a third less for a year"),
         rule("no-effect-on-plant-creatures", "Plant creatures are not affected")],
        "Shrinks plants to a third of their size and dispels plant magic, or stunts the crops within half a mile."),
    "discern-lies": record(
        ["V", "S", "DF"], CLOSE, {"type": "creatures", "max": "level", "maxDistanceBetweenTargets": 6},
        {"unit": "concentration", "max": {"unit": "rounds", "value": "level"}}, save("will", "negates"), False,
        [rule("detects-lies", "Each round you concentrate on one target and learn whether it knowingly lies; it shows "
                              "neither the truth nor evasions")],
        "Each round you learn whether one target knowingly lies."),
    "explosive-runes": record(
        "VS", TOUCH, {"type": "object", "count": 1, "note": "up to 10 lb."}, {"unit": "permanent", "dischargeable": True},
        save("reflex", "half", note="only the creatures near the reader"), True,
        [{"type": "damage", "dice": "6d6", "damageType": "force", "appliesTo": "reader", "note": "no save"},
         {"type": "damage", "dice": "6d6", "damageType": "force", "appliesTo": "creatures within 2 hexes",
          "note": "Reflex half"},
         rule("object-damaged", "The object takes full damage, no save"),
         rule("safe-readers", "You and the readers you name read it safely; you can remove the runes at will"),
         rule("failed-removal", "A failed dispel magic or erase sets the runes off"),
         rule("trap", "Only characters with trapfinding can find (Perception) and disable them", dc=28)],
        "Runes that blast whoever reads them for 6d6 force (no save); creatures within 2 hexes take 6d6, Reflex half.",
        ["force"]),
    "geas-lesser": record(
        ["V"], CLOSE, {"type": "creature", "count": 1, "maxHitDice": 7, "filter": "living",
                       "note": "must understand you"},
        {"unit": "days", "value": "level", "dismissible": True, "dischargeable": True}, save("will", "negates"), True,
        [rule("geas", "The subject must carry out a task or avoid an action you set; an order that means certain death "
                      "has no effect"),
         rule("disobedience-penalty", "-2 to every ability score for each day it is kept from obeying, up to -8, no "
                                      "score below 1; gone 24 hours after it obeys again", perDay=-2, max=-8),
         rule("removal", "Ended only by break enchantment, limited wish, remove curse, miracle or wish; dispel magic "
                         "does not work")],
        "A creature of 7 HD or less must do (or avoid) what you order, or loses 2 points of every ability per day.",
        ["language-dependent", "mind-affecting"], casting="1-round", subschool="compulsion"),
    "glibness": record(
        ["S"], PERSONAL, SELF, minutes("10 * level", dismissible=True), None, False,
        [mod("bluff", 20, "untyped", when="convincing-others-you-tell-the-truth"),
         rule("fools-lie-detection", "Magic that detects lies or forces the truth needs a caster level check against "
                                     "DC 15 + your caster level", dc="15 + level")],
        "+20 on Bluff checks to make others believe your words (not feints or diversions)."),
    "heal-mount": record(
        "VS", TOUCH, {"type": "creature", "count": 1, "filter": "your-special-mount"}, INSTANT,
        save("will", "negates", harmless=True), True,
        [{"type": "heal", "value": "min(150, 10 * level)"},
         rule("cures", "Also ends ability damage, disease, feeblemind, insanity and poison; not negative levels or "
                       "drained ability points", conditions=HEAL_ENDS)],
        "Heals your paladin's mount of 10 hit points per caster level (max 150) and ends most ailments.",
        subschool="healing"),
    "helping-hand": record(
        ["V", "S", "DF"], {"type": "fixed", "hexes": 5280}, {"type": "effect", "name": "ghostly hand"}, hours(), None,
        False,
        [rule("finds-creature", "Seeks the nearest creature that matches a physical description (race, gender, looks) "
                                "within 5 miles and leads it back to you if it is willing"),
         rule("search-time", "From 1 round within 20 hexes up to 4 hours at 5 miles; if nothing is found it comes back "
                             "palm up"),
         rule("hand", "Invisible to all but you and the subject; moves 48 hexes per round; cannot fight or pass solid "
                      "objects", speed=48)],
        "A ghostly hand finds a creature you describe within 5 miles and leads it to you."),
    "illusory-script": record(
        "VSM", TOUCH, {"type": "object", "count": 1, "note": "up to 10 lb."}, {"unit": "days", "value": "level",
                                                                              "dismissible": True},
        save("will", "negates"), True,
        [rule("hidden-message", "Only the readers you name can read the writing"),
         rule("reader-suggestion", "An unauthorized reader who fails the save follows a suggestion you set (such as "
                                   "'close the book and leave') for 30 minutes", duration=minutes(30)),
         rule("removal", "Dispel magic destroys the script; true seeing with read magic or comprehend languages "
                         "reads it")],
        "Writing only the readers you name can read; others who fail a Will save obey your suggestion for 30 minutes.",
        ["mind-affecting"], casting="1-minute", castingTimeNote="1 minute per page", subschool="phantasm",
        materialComponentCp=5000),
    "major-image": record(
        "VSF", LONG, {"type": "effect", "name": "figment with sound, smell and temperature",
                      "note": "up to four 2-hex cubes + one 2-hex cube per level"},
        {"unit": "concentration", "afterConcentration": {"unit": "rounds", "value": 3}},
        save("will", "disbelief", onlyIfInteracted=True), False,
        [rule("figment", "The image of an object, creature or force, with sound, smell and temperature; you can move "
                         "it within range while you concentrate"),
         rule("struck", "It vanishes when hit unless you make it react properly"),
         rule("disbelief", "A creature that interacts with it gets a Will save to see through it")],
        "An illusion with sound, smell and temperature that lasts 3 rounds after you stop concentrating.",
        subschool="figment"),
    "meld-into-stone": record(
        ["V", "S", "DF"], PERSONAL, SELF, minutes("10 * level"), None, False,
        [rule("merged", "You and up to 100 lb. of gear merge into a stone big enough for you; you hear but cannot see, "
                        "and can cast spells on yourself"),
         rule("expelled", "You leave at will; the spell ending, being dispelled, stone to flesh or damage that no longer "
                          "fits you throws you out for 5d6 damage", damage="5d6"),
         rule("stone-destroyed", "If the stone is destroyed or turned to mud you die unless you make a DC 18 Fortitude "
                                 "save, and still take 5d6", dc=18, damage="5d6"),
         rule("stone-shape", "Stone shape on your stone deals 3d6 damage without throwing you out", damage="3d6"),
         rule("passwall", "Passwall throws you out unharmed")],
        "You merge with a stone and stay hidden inside it for 10 minutes per level.", ["earth"]),
    "nondetection": record(
        "VSM", TOUCH, {"type": "creature-or-object", "count": 1}, hours(), save("will", "negates", harmless=True), True,
        [rule("blocks-divination", "A divination on the target needs a caster level check against DC 11 + your caster "
                                   "level (15 + your level if you warded yourself or your gear)", dc="11 + level",
              dcOnSelf="15 + level")],
        "Divinations on the target work only with a caster level check against DC 11 + your caster level.",
        materialComponentCp=5000),
    "phantom-steed": record(
        "VS", PERSONAL, {"type": "effect", "name": "one Large horselike mount"}, hours(dismissible=True), None, False,
        [rule("steed", "Only you or a person you name can ride it; AC 18, 7 + caster level hit points; it vanishes at 0",
              ac=18, hp="7 + level"),
         rule("steed-speed", "Speed 4 hexes per two caster levels (max 20); carries its rider and 10 lb. per level",
              hexes="min(20, 4 * floor(level / 2))", carry="10 * level"),
         rule("rough-ground", "From caster level 8: ignores sand, mud and swamp", minLevel=8),
         rule("water-walk", "From caster level 10: walks on water", minLevel=10),
         rule("air-walk", "From caster level 12: walks on air for one round at a time", minLevel=12),
         rule("flies", "From caster level 14: flies at its speed, Fly bonus equal to your caster level", minLevel=14)],
        "A quasi-real horse: AC 18, 7 + level hit points, 4 hexes of speed per two levels, new powers at higher levels.",
        casting="10-minute", subschool="creation"),
    "plant-growth": record(
        ["V", "S", "DF"], LONG, {"type": "area", "who": "all", "count": "all", "originalForm": PLANT_AREA}, INSTANT,
        None, False,
        [rule("overgrowth", "Brush and trees in the area become a thick tangle: movement 1 hex, 2 for Large or bigger "
                            "creatures; you can leave parts untouched", hexes=1, hexesLarge=2),
         rule("enrichment", "Or plants within half a mile produce a third more for a year"),
         rule("counters", spell="diminish-plants"),
         rule("no-effect-on-plant-creatures", "Plant creatures are not affected")],
        "Turns the brush and trees in a wide area into a tangle (movement 1 hex), or enriches the crops."),
    "quench": record(
        ["V", "S", "DF"], MEDIUM, {"type": "area-or-object", "who": "all", "count": "all",
                                   "originalForm": "one 4-hex cube per level, or one fire-based magic item"},
        INSTANT, save("will", "negates", onlyFor="object"), True,
        [rule("extinguishes", "Puts out nonmagical fires in the area"),
         rule("dispels-fire-spells", "Dispel check 1d20 + caster level (max +15) against DC 11 + each fire spell's "
                                     "caster level"),
         {"type": "damage", "dice": "1d6", "diceCount": "min(10, level)", "onlyVs": "fire-subtype", "note": "no save"},
         rule("fire-item", "A fire-based magic item that fails a Will save loses its fire powers for 1d4 hours; "
                           "artifacts are immune", duration=hours("1d4"))],
        "Puts out fires and dispels fire spells; creatures of fire take 1d6 per level (max 10d6), no save.",
        spellResistanceOnlyFor="object"),
    "repel-vermin": record(
        ["V", "S", "DF"], {"type": "fixed", "hexes": 2},
        {"type": "area", "who": "enemies", "count": "all", "filter": "vermin",
         "originalForm": "2-hex-radius emanation centered on you"},
        minutes("10 * level", dismissible=True), save("will", "negates", note="only vermin that can cross"), True,
        [rule("barrier", "Vermin with fewer Hit Dice than a third of your caster level cannot come in"),
         rule("crossing", "Stronger vermin cross only with a Will save, and take 2d6 damage"),
         {"type": "damage", "dice": "2d6", "onlyVs": "vermin-crossing"}],
        "Vermin keep out of a 2-hex radius around you; strong ones cross with a Will save and take 2d6."),
    "scrying": record(
        ["V", "S", "M/DF", "F"], {"type": "unlimited", "note": "the subject must be on your plane"},
        {"type": "creature", "count": 1}, minutes(), save("will", "negates"), True,
        [rule("sensor", "If the subject fails the save you see and hear it and 2 hexes around it; the sensor follows "
                        "it at up to 30 hexes per round", radius=2, speed=30),
         rule("save-modifiers", "Knowledge: none +10 (needs a connection), secondhand +5, firsthand 0, familiar -5. "
                                "Connection: likeness -2, belonging -4, body part -10. Another plane +5",
              knowledge={"none": 10, "secondhand": 5, "firsthand": 0, "familiar": -5},
              connection={"likeness": -2, "possession": -4, "body-part": -10}, otherPlane=5),
         rule("failed-attempt", "If the subject saves you can't scry it again for 24 hours"),
         rule("spells-through-sensor", "Detect chaos, evil, good, law, detect magic and message work through it with a "
                                       "5% chance per caster level", chance="5 * level")],
        "You watch and hear a creature wherever it is on your plane; the better you know it, the harder its Will save.",
        casting="1-hour", subschool="scrying", focusCp=100000),
    "sculpt-sound": record(
        "VS", CLOSE, {"type": "creatures", "max": "level", "maxDistanceBetweenTargets": 6,
                      "note": "creatures or objects"},
        hours(dismissible=True), save("will", "negates", onlyFor="object"), True,
        [rule("changes-sounds", "Creates, silences or changes the sounds of the targets, all in the same way; you "
                                "can't create words you don't know"),
         rule("voice-changed", "A creature whose voice is changed dramatically can't cast spells with verbal components")],
        "Changes or silences the sounds of the targets; a caster whose voice you change can't use verbal components.",
        spellResistanceOnlyFor="object"),
    "secret-page": record(
        "VSM", TOUCH, {"type": "object", "count": 1, "note": "one page of up to 3 sq. ft."}, {"unit": "permanent"},
        None, False,
        [rule("disguised-page", "The page shows other content; a spell on it can look like another one you know of the "
                                "same or lower level (not on a scroll, which it can only hide)"),
         rule("command-word", "Your command word shows the real page; saying it twice ends the spell"),
         rule("detection", "Detect magic shows a dim aura; true seeing shows hidden writing, readable with comprehend "
                           "languages; dispel magic ends it, erase destroys the writing")],
        "A page shows different content until you say the command word.", casting="10-minute"),
    "sepia-snake-sigil": record(
        "VSM", TOUCH, {"type": "object", "count": 1, "note": "a written work of at least 25 words"},
        {"unit": "permanent", "dischargeable": True}, save("reflex", "negates"), False,
        [{"type": "condition", "id": "helpless", "duration": {"unit": "days", "value": "1d4 + level"}},
         rule("amber-field", "The reader is held in amber force, unaware, not ageing, breathing or healing; a dying "
                             "victim neither loses hit points nor stabilizes; you can release it at will"),
         rule("trigger", "Set off when someone deliberately reads the text"),
         rule("detection", "Hidden to sight; detect magic shows only that the text is magical; dispel magic removes "
                           "it, erase destroys the page")],
        "Whoever reads the text is trapped in amber for 1d4 days + 1 per level; Reflex negates.",
        ["force"], casting="10-minute", subschool="creation", materialComponentCp=50000),
    "shrink-item": record(
        "VS", TOUCH, {"type": "object", "count": 1, "note": "nonmagical, up to 2 cu. ft. per level"}, DAYS,
        save("will", "negates"), True,
        [rule("shrunk", "The object shrinks to 1/16 of its size (four size categories smaller), clothlike if you wish"),
         rule("restore", "Throwing it onto a solid surface or your command word restores it and ends the spell"),
         rule("permanency", "Made permanent, you alone can shrink and restore it again and again")],
        "Shrinks a nonmagical object to 1/16 of its size, until it is thrown down or you say the command word."),
    "speak-with-dead": record(
        ["V", "S", "DF"], {"type": "fixed", "hexes": 2}, {"type": "creature", "count": 1, "filter": "dead-with-a-mouth"},
        minutes(), save("will", "negates", note="only a corpse whose alignment differs from yours"), False,
        [rule("questions", "One question per two caster levels; brief, cryptic answers about what it knew in life",
              count="floor(level / 2)"),
         rule("resists", "A corpse that makes its save can refuse to answer or lie (Bluff)"),
         rule("limits", "Fails on a corpse questioned in the past week or turned into undead; a damaged corpse "
                        "answers in part")],
        "A corpse answers one question per two caster levels about what it knew in life.",
        ["language-dependent"], casting="10-minute"),
    "stone-shape": record(
        ["V", "S", "M/DF"], TOUCH, {"type": "object", "count": 1, "note": "stone, up to 10 cu. ft. + 1 cu. ft. per level"},
        INSTANT, None, False,
        [rule("shapes-stone", "Shapes stone into a crude form (a weapon, a door, a coffer, a passage); no fine detail",
              volume="10 + level"),
         rule("moving-parts", "A shape with moving parts has a 30% chance of not working", chance=30)],
        "Shapes stone into a crude object or opening.", ["earth"]),
    "tiny-hut": record(
        "VSM", {"type": "fixed", "hexes": 4}, {"type": "effect", "name": "4-hex-radius sphere centered on you"},
        hours("2 * level", dismissible=True), None, False,
        [rule("shelter", "Holds you and up to nine Medium creatures; keeps a mild temperature and stops rain, dust and "
                         "winds below hurricane force", occupants=9),
         rule("total-concealment", "Those inside have total concealment from outside; weapons and spells pass through"),
         rule("ends-if-you-leave", "The hut ends if you leave it")],
        "A sphere of force shelters you and nine others from weather and sight.", ["force"]),
    "water-walk": record(
        ["V", "S", "DF"], TOUCH, {"type": "creatures", "max": "level"}, minutes("10 * level", dismissible=True),
        save("will", "negates", harmless=True), True,
        [rule("walks-on-liquids", "Walk on water, mud, oil, snow, quicksand, ice or lava as on firm ground (lava still "
                                  "burns)"),
         rule("rises", "Under water, the subjects rise 12 hexes per round", speed=12)],
        "One creature per level walks on water, mud, snow, ice or lava.", ["water"]),
}

if __name__ == "__main__":
    with open(PATH, encoding="utf-8") as f:
        data = json.load(f)
    by_id = {s["id"]: s for s in data["spells"]}
    for sid, rec in RECORDS.items():
        by_id[sid].update(rec)
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"spells: {sum(s.get('detail') == 'full' for s in data['spells'])} full records (+{len(RECORDS)} in this batch)")
