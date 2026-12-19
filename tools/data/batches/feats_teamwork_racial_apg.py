"""Teamwork feats and racial feats of the Advanced Player's Guide, verified 19-12-2026 on
legacy.aonprd.com/advancedPlayersGuide/advancedFeats.html (feat table and descriptions).
Teamwork feats work only with an ally who has the same feat (prerequisites.ally lists the condition: "adjacent",
"flanking", "same-effect"); the AI companion can take them. Racial feats need one of the races in
prerequisites.races (orc counts for the half-orc feats that name orcs; a half-orc counts as orc by Orc Blood).
Distances in hexes (30 ft. = 6)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from class_kit import upsert  # noqa: E402


def feat(id_, name, types, prereq, benefit, effects=None, **extra):
    f = {"id": id_, "name": {"en": name, "it": None}, "types": types, "source": "pf1-apg", "prerequisites": prereq,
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


TEAMWORK = [
    feat("allied-spellcaster", "Allied Spellcaster", ["teamwork"], {"casterLevel": 1, "ally": "adjacent"},
         "Adjacent to an ally with the feat: +2 competence on caster level checks against spell resistance; +4 and +1 "
         "caster level for the spell's effects if the ally has the same spell prepared or known.",
         [mod("caster-level-check", 2, "competence", when="vs-spell-resistance-ally-adjacent")]),
    feat("coordinated-defense", "Coordinated Defense", ["combat", "teamwork"], {"ally": "adjacent"},
         "Adjacent to an ally with the feat: +2 competence to CMD, +4 if the foe is larger than both of you.",
         [mod("cmd", 2, "competence", when="ally-with-feat-adjacent")]),
    feat("coordinated-maneuvers", "Coordinated Maneuvers", ["combat", "teamwork"], {"ally": "adjacent"},
         "Adjacent to an ally with the feat: +2 competence on combat maneuver checks, +4 to break free of a grapple.",
         [rule("cmb-bonus", value=2, bonusType="competence", when="ally-with-feat-adjacent", grappleEscape=4)]),
    feat("duck-and-cover", "Duck and Cover", ["teamwork"], {"ally": "same-effect"},
         "When you and an adjacent ally with the feat both save on Reflex against the same effect, you may use either "
         "roll (with your modifiers); using the ally's knocks you prone (or staggers you next turn). +2 cover to AC "
         "against ranged attacks if the ally has a shield.",
         [rule("use-ally-roll", roll="reflex", cost={"condition": "prone"})]),
    feat("lookout", "Lookout", ["combat", "teamwork"], {"ally": "adjacent"},
         "Adjacent to an ally with the feat: you act in the surprise round if it can (initiative: the lower of yours "
         "and its minus 1); if both of you could act, a standard and a move action in the surprise round.",
         [rule("surprise-round-with-ally")]),
    feat("outflank", "Outflank", ["combat", "teamwork"], {"bab": 4, "ally": "flanking"},
         "Flanking a foe with an ally with the feat: flanking bonus +4 instead of +2; your critical hit on it provokes "
         "an attack of opportunity from that ally.",
         [rule("flanking-bonus", value=4), rule("critical-provokes-ally-attack")]),
    feat("paired-opportunists", "Paired Opportunists", ["combat", "teamwork"], {"ally": "adjacent"},
         "Adjacent to an ally with the feat: +4 circumstance on attacks of opportunity against foes you both "
         "threaten; foes that provoke from the ally provoke from you (one attack per creature per action).",
         [mod("attack", 4, "circumstance", when="attack-of-opportunity-ally-adjacent")]),
    feat("precise-strike", "Precise Strike", ["combat", "teamwork"],
         {"abilityScores": {"dex": 13}, "bab": 1, "ally": "flanking"},
         "Flanking a foe with an ally with the feat: +1d6 precision damage on each melee hit (stacks with sneak "
         "attack, not multiplied on a critical hit).",
         [{"type": "damage", "dice": "1d6", "damageType": "precision", "when": "flanking-with-ally"}]),
    feat("shield-wall", "Shield Wall", ["combat", "teamwork"], {"feats": ["shield-proficiency"], "ally": "adjacent"},
         "With a shield, adjacent to an ally with the feat and a shield: your shield bonus +1 (ally's buckler or "
         "light shield) or +2 (heavy or tower).", [mod("shield-ac", 1, "untyped", when="ally-light-shield-adjacent"),
                                                   mod("shield-ac", 2, "untyped", when="ally-heavy-shield-adjacent")]),
    feat("shielded-caster", "Shielded Caster", ["teamwork"], {"ally": "adjacent"},
         "Adjacent to an ally with the feat: +4 competence on concentration checks (+1 more if it has a light shield, "
         "+2 with a heavy one); increases to concentration DCs by foes threatening you both are halved.",
         [mod("concentration", 4, "competence", when="ally-with-feat-adjacent")]),
    feat("swap-places", "Swap Places", ["combat", "teamwork"], {"ally": "adjacent"},
         "Adjacent to a willing ally of your size with the feat: move into its hex while it takes yours (immediate "
         "action, it does not provoke, you do).", [rule("swap-hexes-with-ally")]),
]

RACIAL = [
    feat("arcane-talent", "Arcane Talent", ["general"], {"abilityScores": {"cha": 10}, "races": ["elf", "half-elf",
                                                                                                "gnome"]},
         "Choose a 0-level spell: cast it 3 times a day as a spell-like ability.",
         [rule("spell-like-abilities", uses="3/day", spellLevel=0, choice=True)]),
    feat("breadth-of-experience", "Breadth of Experience", ["general"],
         {"races": ["dwarf", "elf", "gnome"], "other": "at least 100 years old"},
         "+2 on all Knowledge and Profession checks, which can be made untrained.",
         [mod("profession", 2, "untyped"), rule("knowledge-bonus", value=2, untrained=True)]),
    feat("childlike", "Childlike", ["general"], {"abilityScores": {"cha": 13}, "races": ["halfling"]},
         "Take 10 on Bluff to seem innocent; +2 on Disguise to pass as a human child, without the race and age "
         "penalties.", [mod("disguise", 2, "untyped", when="pass-as-human-child")]),
    feat("eclectic", "Eclectic", ["general"], {"races": ["human"]},
         "One more favored class (its bonus also for levels already taken).", [rule("extra-favored-class")]),
    feat("elven-accuracy", "Elven Accuracy", ["combat"], {"races": ["elf"]},
         "With a longbow or shortbow (composite too), reroll a miss chance from concealment once.",
         [rule("reroll-concealment-miss", weapons=["longbow", "shortbow", "composite-longbow", "composite-shortbow"])]),
    feat("fight-on", "Fight On", ["general"], {"abilityScores": {"con": 13}, "races": ["dwarf", "half-orc", "orc"]},
         "Once a day, immediate action at 0 hp or less: temporary hit points equal to Con modifier for 1 minute.",
         [{"type": "temp-hp", "value": "conMod", "uses": "1/day", "when": "at-0-hp-or-less"}]),
    feat("gnome-trickster", "Gnome Trickster", ["general"],
         {"abilityScores": {"cha": 13}, "races": ["gnome"], "racialTraits": ["gnome-magic"]},
         "Mage hand and prestidigitation once a day each as spell-like abilities.",
         [rule("spell-like-abilities", uses="1/day", each=True, spells=["mage-hand", "prestidigitation"])]),
    feat("groundling", "Groundling", ["general"],
         {"abilityScores": {"cha": 13}, "races": ["gnome"], "racialTraits": ["gnome-magic"]},
         "Speak with animals at will, only with burrowing animals.",
         [rule("spell-like-abilities", uses="at-will", spells=["speak-with-animals"], limit="burrowing animals")]),
    feat("improved-stonecunning", "Improved Stonecunning", ["general"],
         {"abilityScores": {"wis": 13}, "races": ["dwarf"], "racialTraits": ["stonecunning"]},
         "+4 on Perception to notice unusual stonework (instead of the +2 of stonecunning).",
         [mod("perception", 4, "racial", when="notice-unusual-stonework")]),
    feat("ironguts", "Ironguts", ["general"], {"abilityScores": {"con": 13}, "races": ["dwarf", "half-orc", "orc"]},
         "+2 racial on saves against nauseated, sickened and ingested poisons; +2 on Survival to find food for "
         "yourself.", [mod("saves", 2, "racial", when="vs-nausea-sickness-ingested-poison")]),
    feat("ironhide", "Ironhide", ["general"], {"abilityScores": {"con": 13}, "races": ["dwarf", "half-orc", "orc"]},
         "+1 natural armor bonus to AC.", [mod("ac", 1, "natural-armor")]),
    feat("keen-scent", "Keen Scent", ["general"], {"abilityScores": {"wis": 13}, "races": ["half-orc", "orc"]},
         "The scent special ability.", [rule("special-ability", ability="scent")]),
    feat("smell-fear", "Smell Fear", ["general"], {"feats": ["keen-scent"], "races": ["half-orc", "orc"]},
         "+4 on Perception to notice shaken, frightened or panicked creatures by scent; Perception instead of Sense "
         "Motive against them.", [mod("perception", 4, "untyped", when="detect-frightened-by-scent")]),
    feat("leaf-singer", "Leaf Singer", ["general"],
         {"abilityScores": {"cha": 13}, "features": ["bardic-performance"], "races": ["elf", "half-elf"]},
         "In a forest, audible bardic performances have double range or area; your performances get +2 "
         "DC against fey anywhere.", [rule("performance-range-doubled", where="forest")]),
    feat("light-step", "Light Step", ["general"], {"feats": ["acrobatic-steps", "nimble-moves"], "races": ["elf"]},
         "Ignores difficult terrain in natural environments.", [rule("ignore-natural-difficult-terrain")]),
    feat("lucky-halfling", "Lucky Halfling", ["general"], {"races": ["halfling"]},
         "Once a day, when an ally within 6 hexes saves, roll the same save; the ally may use your roll.",
         [rule("share-save-roll", uses="1/day", rangeHexes=6)]),
    feat("pass-for-human", "Pass for Human", ["general"], {"races": ["half-elf", "half-orc", "halfling"],
                                                          "other": "a halfling also needs Childlike"},
         "+10 on Disguise to pass as human, no race penalty; take 10 in human lands.",
         [mod("disguise", 10, "untyped", when="pass-as-human")]),
    feat("racial-heritage", "Racial Heritage", ["general"], {"races": ["human"]},
         "Choose another humanoid race: you count as human and that race for race-related effects.",
         [rule("counts-as-race", choice=True)]),
    feat("razortusk", "Razortusk", ["general"], {"races": ["half-orc"]},
         "A bite for 1d4 + Str modifier (proficient); in a full attack it is secondary (base attack -5, half Str).",
         [rule("natural-attack", attack={"name": "bite", "damage": "1d4", "damageTypes": ["bludgeoning", "piercing",
                                                                                         "slashing"]})]),
    feat("shared-insight", "Shared Insight", ["general"], {"abilityScores": {"wis": 13}, "races": ["half-elf"]},
         "Move action: friendly creatures within 6 hexes that see or hear you get +2 on Perception for Wis modifier "
         "rounds (min 1).", [rule("ally-skill-bonus", skill="perception", value=2, rounds="max(1, wisMod)")]),
    feat("sociable", "Sociable", ["general"], {"abilityScores": {"cha": 13}, "races": ["half-elf"]},
         "Move action: you and friendly creatures within 6 hexes get +2 on Diplomacy for Cha modifier rounds (min 1).",
         [rule("ally-skill-bonus", skill="diplomacy", value=2, rounds="max(1, chaMod)")]),
    feat("smash", "Smash", ["combat"], {"feats": ["power-attack"], "races": ["half-orc"]},
         "Ignores the first 5 hardness of unattended objects; +5 on Strength checks to break doors.",
         [rule("ignore-hardness", value=5), mod("str-dex-checks", 5, "untyped", when="break-doors")]),
    feat("steel-soul", "Steel Soul", ["general"], {"races": ["dwarf"], "racialTraits": ["hardy"]},
         "+4 racial on saves against spells and spell-like abilities (instead of hardy's +2).",
         [mod("saves", 4, "racial", when="vs-spells-and-spell-like-abilities")]),
    feat("stone-faced", "Stone-Faced", ["general"], {"races": ["dwarf"]},
         "+4 on Bluff to lie or hide feelings or motives (not feints or secret messages); Sense Motive hunches about "
         "you are DC 25.", [mod("bluff", 4, "untyped", when="lie-or-hide-motives")]),
    feat("stone-singer", "Stone Singer", ["general"],
         {"abilityScores": {"cha": 13}, "features": ["bardic-performance"], "races": ["dwarf"]},
         "Underground, audible bardic performances have double range or area and reach deaf creatures with "
         "tremorsense; your performances get +2 DC against earth creatures anywhere.",
         [rule("performance-range-doubled", where="underground")]),
    feat("war-singer", "War Singer", ["general"],
         {"abilityScores": {"cha": 13}, "features": ["bardic-performance"], "races": ["half-orc", "orc"]},
         "On a battlefield with a dozen or more fighters, audible bardic performances have double range or area; your "
         "performances get +2 DC against orcs anywhere.", [rule("performance-range-doubled", where="battlefield")]),
    feat("well-prepared", "Well-Prepared", ["general"], {"races": ["halfling"]},
         "Once a day, a Sleight of Hand check (DC 10 + the item's gp cost) produces a mundane portable item, paid for "
         "normally.", [rule("produce-item", uses="1/day", dc="10 + price / 100")]),
]

if __name__ == "__main__":
    upsert("feats.json", None, TEAMWORK + RACIAL)
    print(f"feats: {len(TEAMWORK)} teamwork and {len(RACIAL)} racial feats of the Advanced Player's Guide")
