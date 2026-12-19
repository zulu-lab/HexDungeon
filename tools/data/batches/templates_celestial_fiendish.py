"""Writes data/templates.json with the celestial and fiendish creature simple templates (Bestiary pg. 294), verified on
legacy.aonprd.com/bestiary/monsterAdvancement.html (18-12-2026). Summon Monster gives one of them to the creatures
marked with an asterisk. Quick and rebuild rules are the same for both templates.

Rebuild rules: darkvision 60 ft. (12 hexes); DR and energy resistance by hit dice (table below); SR equal to the new
CR + 5; smite 1/day as a swift action: Cha bonus on attack rolls and a damage bonus equal to HD against the target,
until the target is dead or the creature rests. CR +1 only if the base creature has 5 or more HD.
SR with a fractional CR: the page gives no rule; the engine uses floor(cr) + 5 (SR 5 for a CR 1/3 dire rat)."""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "data", "templates.json")


def bands(energies, foe):
    return [
        {"minHitDice": 1, "maxHitDice": 4, "resistances": {e: 5 for e in energies}, "damageReduction": None},
        {"minHitDice": 5, "maxHitDice": 10, "resistances": {e: 10 for e in energies}, "damageReduction": f"5/{foe}"},
        {"minHitDice": 11, "maxHitDice": None, "resistances": {e: 15 for e in energies}, "damageReduction": f"10/{foe}"},
    ]


def smite(foe):
    return {"id": f"smite-{foe}", "uses": "1/day", "action": "swift", "target": foe,
            "effects": [{"type": "modifier", "stat": "attack", "value": "max(0, chaMod)", "bonusType": "untyped",
                         "when": "vs-smite-target"},
                        {"type": "modifier", "stat": "weapon-damage", "value": "hitDice", "bonusType": "untyped",
                         "when": "vs-smite-target"},
                        {"type": "rule", "id": "smite-lasts",
                         "text": f"Only against a {foe} target; lasts until the target is dead or the creature rests"}]}


def template(id_, name_en, name_it, energies, foe, text):
    return {"id": id_, "name": {"en": name_en, "it": name_it}, "source": "pf1-bestiary", "simple": True,
            "usableWithSummons": True, "crIncrease": "min(1, floor(hitDice / 5))", "senses": {"darkvision": 12},
            "spellResistance": "floor(cr) + 5", "byHitDice": bands(energies, foe), "specialAttacks": [smite(foe)],
            "text": text}


DATA = {
    "note": "Simple templates applied on top of a monster record. crIncrease, spellResistance and effect values are "
            "formulas: hitDice and the ability modifiers are the base creature's, cr is the CR after the template. "
            "A sense keeps the larger range when the base creature already has it.",
    "templates": [
        template("celestial", "Celestial Creature", "Creatura celestiale", ["acid", "cold", "electricity"], "evil",
                 "From the higher planes: darkvision, resistance to acid, cold and electricity, SR and smite "
                         "evil once per day."),
        template("fiendish", "Fiendish Creature", "Creatura immonda", ["cold", "fire"], "good",
                 "From the lower planes: darkvision, resistance to cold and fire, SR and smite good once per day."),
    ],
}

if __name__ == "__main__":
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(DATA, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"templates: {len(DATA['templates'])} ({', '.join(t['id'] for t in DATA['templates'])})")
