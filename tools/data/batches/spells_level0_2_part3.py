"""Block I-D, part 3: full records for 26 1st-level spells (disguise self to magic weapon) that were still index
records, verified 19-12-2026 on legacy.aonprd.com/coreRulebook/spells/<name>.html, advancedPlayersGuide/spells/<name>.html
and ultimateMagic/spells/frostbite.html. Flare burst works as flare (dazzled 1 minute, Fortitude negates; sightless and
already dazzled creatures unaffected) on every creature of the burst. Distances in hexes: 5 ft. = 1, 10 ft. = 2,
20 ft. = 4, 30 ft. = 6, 40 ft. = 8, 50 ft. = 10, 60 ft. per round = 12, 15 ft. per level = 3 per level."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spells_level3_part1 import (CLOSE, INSTANT, LONG, MEDIUM, PATH, TOUCH, hours, minutes, mod, record,  # noqa: E402
                                 rounds, rule, save)

SELF = {"type": "self"}
PERSONAL = {"type": "personal"}
HARMLESS = save("will", "negates", harmless=True)
HARMLESS_OBJECT = save("will", "negates", harmless=True, object=True)
ONE_TOUCHED = {"type": "creature", "count": 1}
WARD_ENDS = "Touching or attacking (even with a spell) ends it for every recipient"

RECORDS = {
    "disguise-self": record(
        ["V", "S"], PERSONAL, SELF, minutes("10 * level", dismissible=True),
        save("will", "disbelief", onlyIfInteracted=True), False,
        [rule("disguise", "You look like another person of your type (1 ft. shorter or taller, thin or fat), clothes "
                          "and gear included; touch and sound do not change"),
         mod("disguise", 10, "untyped")],
        "You look different, gear included (1 ft. taller or shorter); +10 on Disguise.", subschool="glamer"),
    "endure-elements": record(
        ["V", "S"], TOUCH, ONE_TOUCHED, {"unit": "hours", "value": 24}, HARMLESS, True,
        [rule("comfortable", "No Fortitude saves against hot or cold environments from -50 to 140 degrees F, gear "
                             "included; no protection from fire or cold damage, smoke or lack of air")],
        "A creature and its gear stay comfortable from -50 to 140 degrees F for 24 hours."),
    "entangle": record(
        ["V", "S", "DF"], LONG, {"type": "area", "originalForm": "8-hex-radius spread of plants"},
        minutes(dismissible=True), save("reflex", "partial"), False,
        [{"type": "condition", "id": "entangled", "when": "failed-save"},
         rule("repeat-save", "Those who save move normally but save again at the end of your turn while in the area; "
                             "entering means an immediate save, and a failure ends the move"),
         rule("break-free", "Move action: Strength or Escape Artist check against the spell's DC", action="move"),
         rule("difficult-terrain", "The whole area is difficult terrain"),
         rule("thorns", "With thorny plants, 1 damage each failed save or break-free check", damage=1)],
        "Plants in an 8-hex radius entangle creatures (Reflex each round); the area is difficult terrain."),
    "entropic-shield": record(
        ["V", "S"], PERSONAL, SELF, minutes(dismissible=True), None, False,
        [rule("miss-chance", "Ranged attacks with an attack roll against you have a 20% miss chance", value=20,
              attacks="ranged")],
        "Ranged attacks against you have a 20% miss chance."),
    "erase": record(
        ["V", "S"], CLOSE, {"type": "object", "count": 1, "filter": "one scroll or two pages"}, INSTANT, None, False,
        [rule("erase", "Removes writing: mundane writing automatically if you touch it and no one holds it (90% "
                       "otherwise); magical writing needs a touch and a caster level check DC 15 (natural 1 fails)",
              dc=15),
         rule("traps", "Can remove explosive runes, glyph of warding, sepia snake sigil or arcane mark (not illusory "
                       "script or symbols); failing on a rune, glyph or sigil sets it off")],
        "Erases writing from a scroll or two pages; magical writing needs a DC 15 caster level check."),
    "faerie-fire": record(
        ["V", "S", "DF"], LONG, {"type": "area", "originalForm": "1-hex-radius burst"}, minutes(dismissible=True), None,
        True,
        [mod("stealth", -20, "penalty"),
         rule("no-concealment", "Outlined creatures shed candlelight and get no concealment from darkness (below 2nd "
                                "level), blur, displacement, invisibility or similar")],
        "Outlines creatures in a 1-hex burst: -20 Stealth and no concealment from darkness or invisibility.",
        descriptors=["light"]),
    "feather-fall": record(
        ["V"], CLOSE, {"type": "creature-or-object", "count": "level", "filter": "Medium or smaller, free-falling",
                       "maxDistanceBetweenTargets": 4, "note": "Large counts as two, Huge as four"},
        rounds(note="or until landing"), HARMLESS_OBJECT, True,
        [rule("slow-fall", "Targets fall 12 hexes a round and take no falling damage while it lasts; a falling object "
                           "deals half its weight damage", hexesPerRound=12)],
        "Up to one falling creature or object per level falls slowly and takes no damage.",
        casting="immediate"),
    "flare-burst": record(
        ["V"], CLOSE, {"type": "area", "originalForm": "2-hex-radius burst"}, INSTANT,
        save("fortitude", "negates"), True,
        [{"type": "condition", "id": "dazzled", "duration": {"unit": "minutes", "value": 1}},
         rule("unaffected", "Sightless and already dazzled creatures are not affected")],
        "A flash dazzles every creature in a 2-hex burst for 1 minute (Fortitude negates).",
        descriptors=["light"]),
    "floating-disk": record(
        ["V", "S", "M"], CLOSE, {"type": "effect", "name": "3-ft.-diameter disk of force"}, hours(), None, False,
        [rule("carry", "Holds 100 lb. per level (2 gallons of liquid), floats 3 ft. up, follows 1 hex from you at your "
                       "speed; it vanishes if you leave range or take it 3 ft. off the surface",
              maxWeightLb="100 * level", followHexes=1)],
        "A disk of force carries 100 lb. per level and follows you.", descriptors=["force"]),
    "frostbite": record(
        ["V", "S"], TOUCH, ONE_TOUCHED, INSTANT, None, True,
        [{"type": "damage", "dice": "1d6", "bonus": "level", "damageType": "cold", "nonlethal": True,
          "attack": "melee-touch", "count": "level"},
         {"type": "condition", "id": "fatigued", "until": "nonlethal-damage-healed", "neverExhausted": True}],
        "Up to one touch per level: 1d6 + level nonlethal cold and fatigued until it heals.",
        descriptors=["cold"]),
    "glide": record(
        ["V", "S", "M/DF"], PERSONAL, SELF, minutes(dismissible=True, note="or until landing"), None, False,
        [rule("no-falling-damage", "As feather fall"),
         rule("glide", "While falling, move 1 hex sideways per foot fallen, 12 hexes a round; no climbing",
              hexesPerRound=12)],
        "You take no falling damage and glide sideways while falling."),
    "goodberry": record(
        ["V", "S", "DF"], TOUCH, {"type": "object", "count": "2d4", "filter": "fresh berries"},
        {"unit": "days", "value": "level"}, None, True,
        [{"type": "heal", "value": 1, "note": "per berry, up to 8 hit points in 24 hours"},
         rule("nourish", "Each berry is a meal for a Medium creature")],
        "2d4 berries each heal 1 hp (max 8 a day) and feed a Medium creature."),
    "hide-from-animals": record(
        ["S", "DF"], TOUCH, {"type": "creatures", "count": "level"}, minutes("10 * level", dismissible=True),
        HARMLESS, True,
        [rule("unsensed", "Animals cannot sense the warded creatures by any sense, blindsight and scent included"),
         rule("ends", WARD_ENDS)],
        "Animals cannot sense one creature per level; touching or attacking ends it for all."),
    "hide-from-undead": record(
        ["V", "S", "DF"], TOUCH, {"type": "creatures", "count": "level"}, minutes("10 * level", dismissible=True),
        save("will", "negates", harmless=True, note="intelligent undead get one save"), True,
        [rule("unsensed", "Undead cannot perceive the warded creatures by any sense; mindless undead are affected "
                          "automatically, intelligent ones save once"),
         rule("ends", "Channeling positive energy, turning or commanding undead, touching an undead or attacking ends "
                      "it for every recipient")],
        "Undead cannot sense one creature per level; mindless undead get no save."),
    "hold-portal": record(
        ["V"], MEDIUM, {"type": "object", "count": 1, "filter": "door, gate, window or shutter, up to 20 sq. ft. per level"},
        minutes(dismissible=True), None, False,
        [rule("held-shut", "The portal counts as closed and locked; +5 to the DC to force it; knock or dispel magic ends "
                           "it", breakDcBonus=5)],
        "Holds a door shut as if locked; +5 to the DC to force it."),
    "hydraulic-push": record(
        ["V", "S"], CLOSE, {"type": "creature-or-object", "count": 1}, INSTANT, None, True,
        [rule("bull-rush", "A bull rush with CMB = caster level + your best of Int, Wis or Cha modifier; no attack of "
                           "opportunity", cmb="casterLevel + castingMod"),
         rule("douse", "Puts out normal fires on the target or in one hex")],
        "A blast of water bull rushes a creature (CMB = level + casting modifier) and douses fires.",
        descriptors=["water"]),
    "hypnotism": record(
        ["V", "S"], CLOSE, {"type": "creatures", "totalHitDice": "2d4", "order": "lowest HD first",
                            "filter": "living, can see or hear you", "maxDistanceBetweenTargets": 6},
        rounds("2d4", dismissible=True), save("will", "negates"), True,
        [{"type": "condition", "id": "fascinated"},
         rule("save-modifiers", "+2 on the save in combat; -2 for a single target out of combat"),
         rule("request", "Fascinated, a target treats you two steps friendlier and may grant one brief reasonable "
                         "request; it does not remember being enspelled")],
        "Fascinates 2d4 HD of creatures, who treat you as friendlier and may grant a brief request.",
        descriptors=["mind-affecting"], casting="1-round", subschool="compulsion"),
    "ill-omen": record(
        ["V", "S", "M"], CLOSE, {"type": "creature", "count": 1}, rounds(note="or until discharged"), None, True,
        [rule("roll-twice-take-worse", "The target's next d20 roll is rolled twice, taking the worse; one more roll per "
                                       "5 levels (max 5)", rolls="min(5, 1 + floor(level / 5))"),
         rule("negate", "A target that knows of it, can speak and has a free hand can spend a move action to negate one "
                        "roll")],
        "The target rolls its next d20 twice and takes the worse (+1 roll per 5 levels).",
        descriptors=["mind-affecting"], subschool="compulsion"),
    "jump": record(
        ["V", "S", "M"], TOUCH, ONE_TOUCHED, minutes(dismissible=True), HARMLESS, True,
        [mod("acrobatics", "10 + 10 * min(2, floor((level - 1) / 4))", "enhancement", when="jump")],
        "+10 enhancement on Acrobatics jumps (+20 at 5th, +30 at 9th)."),
    "keen-senses": record(
        ["V", "M/DF"], TOUCH, ONE_TOUCHED, minutes(dismissible=True), HARMLESS, True,
        [mod("perception", 2, "competence"),
         rule("low-light-vision", "Gains low-light vision, or doubles its range if it already has it")],
        "+2 competence on Perception and low-light vision."),
    "longstrider": record(
        ["V", "S", "M"], PERSONAL, SELF, hours(dismissible=True), None, False,
        [mod("speed", 2, "enhancement", when="base-land-speed")],
        "+2 hexes enhancement bonus to your base land speed."),
    "magic-aura": record(
        ["V", "S", "F"], TOUCH, {"type": "object", "count": 1, "maxWeightLb": "5 * level"},
        {"unit": "days", "value": "level", "dismissible": True}, save("will", "disbelief", onlyIfInteracted=True), False,
        [rule("false-aura", "Detection magic reads the item as nonmagical, as a magic item of your choice or under a "
                            "spell of your choice; identify allows a Will save; no effect on artifacts")],
        "Gives an item a false aura: nonmagical, another magic item, or under a spell.", subschool="glamer"),
    "magic-fang": record(
        ["V", "S", "DF"], TOUCH, {"type": "creature", "count": 1, "filter": "living"}, minutes(), HARMLESS, True,
        [mod("attack", 1, "enhancement", when="one-natural-weapon-or-unarmed-strike"),
         mod("weapon-damage", 1, "enhancement", when="one-natural-weapon-or-unarmed-strike")],
        "One natural weapon or unarmed strike gains +1 enhancement on attack and damage."),
    "magic-mouth": record(
        ["V", "S", "M"], CLOSE, {"type": "creature-or-object", "count": 1}, {"unit": "permanent",
                                                                           "untilDischarged": True},
        save("will", "negates", object=True), True,
        [rule("message", "A mouth speaks up to 25 words (over up to 10 minutes) when a visible or audible trigger "
                         "happens within 3 hexes per level", triggerHexes="3 * level", materialCostCp=1000)],
        "A magic mouth speaks your 25-word message when a trigger you set happens.", subschool="glamer"),
    "magic-stone": record(
        ["V", "S", "DF"], TOUCH, {"type": "object", "count": 3, "filter": "pebbles no larger than sling bullets"},
        {"unit": "minutes", "value": 30, "untilDischarged": True}, HARMLESS_OBJECT, True,
        [{"type": "damage", "dice": "1d6", "bonus": 1, "attack": "ranged", "versusUndead": "2d6+2",
          "rangeIncrementHexes": {"thrown": 4, "sling": 10}},
         mod("attack", 1, "enhancement", when="magic-stone")],
        "Three pebbles hit for 1d6+1 (2d6+2 against undead), +1 to attack, thrown or slung."),
    "magic-weapon": record(
        ["V", "S", "DF"], TOUCH, {"type": "object", "count": 1, "filter": "weapon (a monk's unarmed strike counts)"},
        minutes(), HARMLESS_OBJECT, True,
        [mod("attack", 1, "enhancement", when="this-weapon"), mod("weapon-damage", 1, "enhancement", when="this-weapon")],
        "A weapon gains +1 enhancement on attack and damage."),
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
