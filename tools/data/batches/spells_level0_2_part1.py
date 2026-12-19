"""Block I-D, part 1: full records for the 18 0-level spells (cantrips and orisons) that were still index records,
verified 19-12-2026 on legacy.aonprd.com/coreRulebook/spells/<name>.html and advancedPlayersGuide/spells/<name>.html
(putrefy food and drink, spark). Same conventions as spells_level3_part1.py, whose helpers it uses. Distances in
hexes: 10 ft. = 2, 15 ft. = 3, 10-ft. radius = 2, 100 ft. per round = 20 hexes. Weights stay in pounds."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spells_level3_part1 import (CLOSE, INSTANT, MEDIUM, PATH, TOUCH, minutes, mod, record, rounds, rule,  # noqa: E402
                                 save)

SELF = {"type": "self"}
PERSONAL = {"type": "personal"}
TEN_FEET = {"type": "fixed", "hexes": 2}
OBJECT_SAVE = save("will", "negates", object=True)

RECORDS = {
    "arcane-mark": record(
        ["V", "S"], TOUCH, {"type": "effect", "name": "personal rune or mark of up to six characters, within 1 sq. ft."},
        {"unit": "permanent"}, None, False,
        [rule("mark", "Visible or invisible; etched on any substance without harm; on a living creature it fades in "
                      "about a month"),
         rule("reveal", "Detect magic makes an invisible mark glow; see invisibility, true seeing, a gem of seeing or a "
                        "robe of eyes show it; read magic reveals its words"),
         rule("removal", "Cannot be dispelled; you or erase can remove it")],
        "Inscribes your personal rune, visible or invisible, on any surface; erase or you can remove it.",
        subschool=None),
    "bleed": record(
        ["V", "S"], CLOSE, {"type": "creature", "count": 1, "filter": "living, at -1 hit points or fewer"}, INSTANT,
        save("will", "negates"), True,
        [rule("resume-dying", "A stable target begins dying again and loses 1 hit point per round until stabilized"),
         {"type": "damage", "value": 1, "when": "target-already-dying"}],
        "A living creature at -1 hp or fewer starts dying again; a dying one takes 1 damage."),
    "create-water": record(
        ["V", "S"], CLOSE, {"type": "effect", "name": "up to 2 gallons of water per level"}, INSTANT, None, False,
        [rule("create-water", "Clean drinkable water, 2 gallons per caster level, in a container or an area up to three "
                              "times its size; it evaporates after 1 day if not drunk", gallons="2 * level"),
         rule("not-inside-creatures", "Cannot be created inside a creature")],
        "Creates 2 gallons of drinkable water per level; unused water vanishes after a day.",
        descriptors=["water"], subschool="creation"),
    "dancing-lights": record(
        ["V", "S"], MEDIUM, {"type": "effect", "name": "up to four lights within a 2-hex radius"},
        minutes(1, dismissible=True), None, False,
        [rule("lights", "Four torch-like lights, four glowing spheres or one faint humanoid shape; each sheds light as a "
                        "torch", count=4, areaRadius=2),
         rule("movement", "They move as you wish, no concentration, up to 20 hexes a round; a light out of range winks "
                          "out", hexesPerRound=20),
         rule("one-at-a-time", "A new casting ends the previous one (unless made permanent)")],
        "Up to four torch-like lights or a glowing shape that you move up to 20 hexes a round.",
        descriptors=["light"]),
    "detect-poison": record(
        ["V", "S"], CLOSE, {"type": "creature-or-object", "count": 1, "alternative": "one 1-hex cube"}, INSTANT, None,
        False,
        [rule("detect", "Tells whether the creature, object or hex is poisoned or poisonous"),
         rule("identify", "A DC 20 Wisdom check (or Craft (alchemy) DC 20, also after a failed Wisdom check) names the "
                          "poison", dc=20),
         rule("blocked-by", "1 ft. of stone, 1 in. of common metal, a thin sheet of lead or 3 ft. of wood or dirt")],
        "Tells whether a creature, object or hex is poisoned; a DC 20 Wisdom check names the poison."),
    "ghost-sound": record(
        ["V", "S", "M"], CLOSE, {"type": "effect", "name": "illusory sounds"}, rounds(dismissible=True),
        save("will", "disbelief"), False,
        [rule("sounds", "Any sound up to the noise of four normal humans per level (max 40), fixed or moving; the kind is "
                        "chosen when casting", humans="min(40, 4 * level)"),
         rule("disbelief", "Anyone who hears it can save to disbelieve")],
        "Sounds of your choice up to four humans' noise per level (max 40); a Will save disbelieves.",
        subschool="figment"),
    "know-direction": record(
        ["V", "S"], PERSONAL, SELF, INSTANT, None, False,
        [rule("know-north", "You know where north is at the moment of casting (may fail on other planes)")],
        "You know which way is north at the moment of casting."),
    "lullaby": record(
        ["V", "S"], MEDIUM, {"type": "area", "filter": "living", "originalForm": "2-hex-radius burst"},
        {"unit": "concentration", "afterConcentration": rounds(), "dismissible": True}, save("will", "negates"), True,
        [mod("perception", -5, "penalty"), mod("will", -2, "penalty", when="vs-sleep-effects")],
        "Living creatures in a 2-hex burst become drowsy: -5 Perception and -2 on Will saves against sleep.",
        descriptors=["mind-affecting"], subschool="compulsion"),
    "mage-hand": record(
        ["V", "S"], CLOSE, {"type": "object", "count": 1, "filter": "nonmagical, unattended, up to 5 lb."},
        {"unit": "concentration"}, None, False,
        [rule("telekinesis", "Move action: move the object up to 3 hexes in any direction; the spell ends if it leaves "
                             "range", hexes=3, action="move", maxWeightLb=5)],
        "Moves a nonmagical unattended object of up to 5 lb. up to 3 hexes as a move action."),
    "mending": record(
        ["V", "S"], TEN_FEET, {"type": "object", "count": 1, "maxWeightLb": "level"}, INSTANT,
        save("will", "negates", harmless=True, object=True), True,
        [{"type": "heal", "dice": "1d4", "targets": "object"},
         rule("unbreak", "The broken condition ends when the object is back to at least half its hit points; all pieces "
                         "must be present"),
         rule("magic-items", "Magic items need caster level at least the item's; a destroyed one is mended without its "
                             "magic"),
         rule("not-creatures", "No effect on creatures, constructs included")],
        "Restores 1d4 hit points to an object of up to 1 lb. per level, ending broken at half hit points.",
        casting="10-minute"),
    "message": record(
        ["V", "S", "F"], MEDIUM, {"type": "creatures", "count": "level"}, minutes("10 * level"), None, False,
        [rule("whisper", "Whisper to the targets and hear their whispered replies; a path around barriers works if it "
                         "stays in range"),
         rule("overhear", "Others overhear with a DC 25 Perception check", dc=25),
         rule("blocked-by", "Magical silence, 1 ft. of stone, 1 in. of common metal, thin lead, 3 ft. of wood or dirt")],
        "Whispered two-way messages with one creature per level; DC 25 Perception overhears.",
        descriptors=["language-dependent"]),
    "open-close": record(
        ["V", "S", "F"], CLOSE, {"type": "object", "count": 1, "maxWeightLb": 30, "note": "or a portal"}, INSTANT,
        OBJECT_SAVE, True,
        [rule("open-or-close", "Opens or closes a door, chest, box, window, bag, bottle or other container; fails "
                               "against a bar, lock or other resistance")],
        "Opens or closes a door or container of up to 30 lb.; it fails if anything holds it."),
    "prestidigitation": record(
        ["V", "S"], TEN_FEET, {"type": "effect", "name": "see text"}, {"unit": "hours", "value": 1}, None, False,
        [rule("minor-tricks", "Slowly lift 1 lb.; color, clean or soil a 1-ft. cube each round; chill, warm or flavor "
                              "1 lb. of nonliving matter; make crude fragile trinkets", maxWeightLb=1),
         rule("limits", "No damage, no effect on concentration, no copying other spells; changes last 1 hour")],
        "Minor tricks: lift, clean, soil, color, warm, chill or flavor small things for an hour.",
        subschool=None),
    "purify-food-and-drink": record(
        ["V", "S"], TEN_FEET, {"type": "object", "volumeCubicFeet": "level", "note": "contaminated food and water"},
        INSTANT, OBJECT_SAVE, True,
        [rule("purify", "Spoiled, rotten, diseased, poisonous or contaminated food and water become safe; unholy water "
                        "is spoiled; no effect on creatures or potions")],
        "Makes 1 cubic foot per level of tainted food and water safe; spoils unholy water."),
    "putrefy-food-and-drink": record(
        ["V", "S"], TEN_FEET, {"type": "object", "volumeCubicFeet": "level", "alternative": "one potion"}, INSTANT,
        OBJECT_SAVE, True,
        [rule("putrefy", "Food rots and liquids become brackish; holy water is spoiled; no effect on creatures or unholy "
                         "water"),
         rule("destroy-potion", "Aimed at one potion or elixir, it is destroyed if it fails the save")],
        "Spoils 1 cubic foot per level of food and drink, or destroys one potion that fails a save."),
    "read-magic": record(
        ["V", "S", "F"], PERSONAL, SELF, minutes("10 * level"), None, False,
        [rule("read-magic", "Read magical inscriptions (one page a minute) without setting them off, except cursed or "
                            "trapped writing; once read, it stays readable"),
         rule("identify-glyphs", "Spellcraft DC 13 for glyph of warding, DC 16 for greater glyph of warding, DC 10 + "
                                 "spell level for a symbol")],
        "Lets you read magical writing, one page a minute; once read it stays readable.",
        subschool=None),
    "spark": record(
        ["V", "S"], CLOSE, {"type": "object", "count": 1, "filter": "unattended, Fine, flammable"}, INSTANT,
        save("fortitude", "negates", object=True), True,
        [rule("ignite", "Lights the object as flint and steel would, faster and in any weather"),
         rule("components-either", "Needs only a verbal or a somatic component")],
        "Ignites an unattended Fine flammable object in any weather.",
        descriptors=["fire"], componentsEither=True),
    "summon-instrument": record(
        ["V", "S"], {"type": "fixed", "hexes": 0}, {"type": "effect", "name": "one handheld musical instrument"},
        minutes(dismissible=True), None, False,
        [rule("instrument", "A typical handheld instrument of your choice appears in your hands or at your feet; it "
                            "plays only for you")],
        "A handheld instrument of your choice appears; it plays only for you.",
        casting="1-round", subschool="summoning"),
}

if __name__ == "__main__":
    with open(PATH, encoding="utf-8") as f:
        data = json.load(f)
    by_id = {s["id"]: s for s in data["spells"]}
    for sid, rec in RECORDS.items():
        rec = {k: v for k, v in rec.items() if not (k == "subschool" and v is None)}
        by_id[sid].update(rec)
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"spells: {sum(s.get('detail') == 'full' for s in data['spells'])} full records (+{len(RECORDS)} in this batch)")
