"""Blocco 1, parte 2: le 11 classi base del Core Rulebook, livelli 1-20.
Letto da d20pfsrd.com il 17-12-2026; testi riscritti in breve, numeri dalle tabelle di classe.
Esclusi i contenuti di altri manuali presenti sulle stesse pagine (capstone alternativi, scoperte arcane,
addestramento avanzato nelle armi, indulgenze extra): arriveranno nei blocchi successivi."""
import os
from build_base import n, salva, CONOSCENZE, OUT, CORE


def priv(i, en, it, livelli, testo, valori=None):
    p = {"id": i, "nome": n(en, it), "livelli": livelli, "testo": testo}
    if valori:
        p["valori"] = valori
    return p


def bab(tipo, L):
    return {"pieno": L, "medio": (3 * L) // 4, "scarso": L // 2}[tipo]


def ts(tipo, L):
    return 2 + L // 2 if tipo == "buono" else L // 3


def attacchi(b):
    serie = [b]
    while serie[-1] - 5 > 0:
        serie.append(serie[-1] - 5)
    return serie


def ogni(da, passo, a=20):
    return list(range(da, a + 1, passo))


# Tabelle incantesimi al giorno. Indice 0 = livello di classe 1.
PIENO_0_9 = [[3, 1], [4, 2], [4, 2, 1], [4, 3, 2], [4, 3, 2, 1], [4, 3, 3, 2], [4, 4, 3, 2, 1],
             [4, 4, 3, 3, 2], [4, 4, 4, 3, 2, 1], [4, 4, 4, 3, 3, 2], [4, 4, 4, 4, 3, 2, 1],
             [4, 4, 4, 4, 3, 3, 2], [4, 4, 4, 4, 4, 3, 2, 1], [4, 4, 4, 4, 4, 3, 3, 2],
             [4, 4, 4, 4, 4, 4, 3, 2, 1], [4, 4, 4, 4, 4, 4, 3, 3, 2], [4, 4, 4, 4, 4, 4, 4, 3, 2, 1],
             [4, 4, 4, 4, 4, 4, 4, 3, 3, 2], [4, 4, 4, 4, 4, 4, 4, 4, 3, 3], [4] * 10]
MEZZO_1_4 = [[], [], [], [0], [1], [1], [1, 0], [1, 1], [2, 1], [2, 1, 0], [2, 1, 1], [2, 2, 1],
             [3, 2, 1, 0], [3, 2, 1, 1], [3, 2, 2, 1], [3, 3, 2, 1], [4, 3, 2, 1], [4, 3, 2, 2],
             [4, 3, 3, 2], [4, 4, 3, 3]]
BARDO_1_6 = [[1], [2], [3], [3, 1], [4, 2], [4, 3], [4, 3, 1], [4, 4, 2], [5, 4, 3], [5, 4, 3, 1],
             [5, 4, 4, 2], [5, 5, 4, 3], [5, 5, 4, 3, 1], [5, 5, 4, 4, 2], [5, 5, 5, 4, 3],
             [5, 5, 5, 4, 3, 1], [5, 5, 5, 4, 4, 2], [5, 5, 5, 5, 4, 3], [5, 5, 5, 5, 5, 4], [5] * 6]
BARDO_CONOSCIUTI_0_6 = [[4, 2], [5, 3], [6, 4], [6, 4, 2], [6, 4, 3], [6, 4, 4], [6, 5, 4, 2],
                        [6, 5, 4, 3], [6, 5, 4, 4], [6, 5, 5, 4, 2], [6, 6, 5, 4, 3], [6, 6, 5, 4, 4],
                        [6, 6, 5, 5, 4, 2], [6, 6, 6, 5, 4, 3], [6, 6, 6, 5, 4, 4], [6, 6, 6, 5, 5, 4, 2],
                        [6, 6, 6, 6, 5, 4, 3], [6, 6, 6, 6, 5, 4, 4], [6, 6, 6, 6, 5, 5, 4],
                        [6, 6, 6, 6, 6, 5, 5]]
STREGONE_1_9 = [[3], [4], [5], [6, 3], [6, 4], [6, 5, 3], [6, 6, 4], [6, 6, 5, 3], [6, 6, 6, 4],
                [6, 6, 6, 5, 3], [6, 6, 6, 6, 4], [6, 6, 6, 6, 5, 3], [6, 6, 6, 6, 6, 4],
                [6, 6, 6, 6, 6, 5, 3], [6, 6, 6, 6, 6, 6, 4], [6, 6, 6, 6, 6, 6, 5, 3],
                [6, 6, 6, 6, 6, 6, 6, 4], [6, 6, 6, 6, 6, 6, 6, 5, 3], [6, 6, 6, 6, 6, 6, 6, 6, 4], [6] * 9]
STREGONE_CONOSCIUTI_0_9 = [[4, 2], [5, 2], [5, 3], [6, 3, 1], [6, 4, 2], [7, 4, 2, 1], [7, 5, 3, 2],
                           [8, 5, 3, 2, 1], [8, 5, 4, 3, 2], [9, 5, 4, 3, 2, 1], [9, 5, 5, 4, 3, 2],
                           [9, 5, 5, 4, 3, 2, 1], [9, 5, 5, 4, 4, 3, 2], [9, 5, 5, 4, 4, 3, 2, 1],
                           [9, 5, 5, 4, 4, 4, 3, 2], [9, 5, 5, 4, 4, 4, 3, 2, 1],
                           [9, 5, 5, 4, 4, 4, 3, 3, 2], [9, 5, 5, 4, 4, 4, 3, 3, 2, 1],
                           [9, 5, 5, 4, 4, 4, 3, 3, 3, 2], [9, 5, 5, 4, 4, 4, 3, 3, 3, 3]]

TUTTE_CONOSCENZE = CONOSCENZE

CLASSI = []


def classe(**c):
    c.setdefault("fonte", CORE)
    tipi = c["progressione"]
    tabella = []
    for L in range(1, 21):
        b = bab(tipi["bab"], L)
        tabella.append({
            "livello": L,
            "bab": attacchi(b),
            "tempra": ts(tipi["tempra"], L),
            "riflessi": ts(tipi["riflessi"], L),
            "volonta": ts(tipi["volonta"], L),
            "speciale": [p["id"] for p in c["privilegi"] if L in p["livelli"]],
        })
    c["tabella"] = tabella
    CLASSI.append(c)


# ------------------------------------------------------------------ Barbaro
classe(
    id="barbaro", nome=n("Barbarian", "Barbaro"),
    allineamento={"vietati": ["lb", "ln", "lm"]},
    dadoVita=12, gradiAbilita=4,
    progressione={"bab": "pieno", "tempra": "buono", "riflessi": "scarso", "volonta": "scarso"},
    ricchezzaIniziale={"dadi": "3d6", "moltiplicatore": 10, "mediaMo": 105},
    abilitaDiClasse=["acrobazia", "scalare", "artigianato", "addestrare-animali", "intimidire",
                     "conoscenze-natura", "percezione", "cavalcare", "sopravvivenza", "nuotare"],
    competenze={"armi": ["semplici", "da-guerra"], "armature": ["leggere", "medie"], "scudi": ["tranne-torre"]},
    privilegi=[
        priv("movimento-veloce", "Fast Movement", "Movimento veloce", [1],
             "Land speed +2 hexes (10 ft) in light, medium or no armor and without a heavy load.",
             {"velocita": 2}),
        priv("ira", "Rage", "Ira", [1],
             "Rage for 4 + Con modifier rounds per day, +2 rounds per level after 1st: +4 morale to Str and Con, +2 morale on Will saves, -2 AC. Afterwards fatigued for twice the rounds spent raging.",
             {"roundBase": "4 + modCos", "roundPerLivello": 2, "forCos": 4, "volonta": 2, "ca": -2}),
        priv("potere-d-ira", "Rage Power", "Potere d'ira", ogni(2, 2),
             "Choose one rage power (list in a later data block)."),
        priv("schivare-prodigioso", "Uncanny Dodge", "Schivare prodigioso", [2],
             "Cannot be caught flat-footed and keeps the Dex bonus to AC against invisible attackers."),
        priv("percepire-trappole", "Trap Sense", "Percepire trappole", ogni(3, 3, 18),
             "Bonus on Reflex saves against traps and dodge bonus to AC against trap attacks.",
             {str(L): i + 1 for i, L in enumerate(ogni(3, 3, 18))}),
        priv("schivare-prodigioso-migliorato", "Improved Uncanny Dodge", "Schivare prodigioso migliorato", [5],
             "Cannot be flanked, except by a rogue with at least four more rogue levels than your barbarian levels."),
        priv("riduzione-del-danno", "Damage Reduction", "Riduzione del danno", [7, 10, 13, 16, 19],
             "Damage reduction against every weapon and natural attack.",
             {"7": "1/-", "10": "2/-", "13": "3/-", "16": "4/-", "19": "5/-"}),
        priv("ira-superiore", "Greater Rage", "Ira superiore", [11],
             "Rage bonuses become +6 to Str and Con and +3 on Will saves.", {"forCos": 6, "volonta": 3}),
        priv("volonta-indomabile", "Indomitable Will", "Volontà indomabile", [14],
             "+4 on Will saves against enchantment spells while raging."),
        priv("ira-instancabile", "Tireless Rage", "Ira instancabile", [17],
             "No longer fatigued when a rage ends."),
        priv("ira-possente", "Mighty Rage", "Ira possente", [20],
             "Rage bonuses become +8 to Str and Con and +4 on Will saves.", {"forCos": 8, "volonta": 4}),
    ],
)

# ------------------------------------------------------------------ Bardo
classe(
    id="bardo", nome=n("Bard", "Bardo"),
    allineamento={"vietati": []},
    dadoVita=8, gradiAbilita=6,
    progressione={"bab": "medio", "tempra": "scarso", "riflessi": "buono", "volonta": "buono"},
    ricchezzaIniziale={"dadi": "3d6", "moltiplicatore": 10, "mediaMo": 105},
    abilitaDiClasse=["acrobazia", "valutare", "raggirare", "scalare", "artigianato", "diplomazia",
                     "camuffare", "artista-della-fuga", "intimidire", *TUTTE_CONOSCENZE, "linguistica",
                     "percezione", "intrattenere", "professione", "intuizione", "rapidita-di-mano",
                     "sapienza-magica", "furtivita", "utilizzare-congegni-magici"],
    competenze={"armi": ["semplici", "spada-lunga", "stocco", "manganello", "spada-corta", "arco-corto", "frusta"],
                "armature": ["leggere"], "scudi": ["tranne-torre"],
                "note": "Lancia senza fallimento arcano in armatura leggera e con lo scudo"},
    incantesimi={"tipo": "arcano", "caratteristica": "car", "modo": "spontaneo", "lista": "bardo",
                 "livelloMinimo": 1, "giornalieri": BARDO_1_6,
                 "conosciuti": {"livelloMinimo": 0, "tabella": BARDO_CONOSCIUTI_0_6},
                 "livelloIncantatore": "livello"},
    privilegi=[
        priv("conoscenze-bardiche", "Bardic Knowledge", "Conoscenze bardiche", [1],
             "Adds half bard level (min 1) to all Knowledge checks and can make them untrained."),
        priv("esibizione-bardica", "Bardic Performance", "Esibizione bardica", [1],
             "Perform for 4 + Cha modifier rounds per day, +2 rounds per level after 1st; one performance at a time.",
             {"roundBase": "4 + modCar", "roundPerLivello": 2}),
        priv("trucchetti", "Cantrips", "Trucchetti", [1], "Known 0-level spells can be cast at will."),
        priv("controcanto", "Countersong", "Controcanto", [1],
             "Allies within 6 hexes may use your Perform check instead of their save against sonic or language-dependent magic."),
        priv("distrazione", "Distraction", "Distrazione", [1],
             "Allies within 6 hexes may use your Perform check instead of their save against illusions (pattern and figment)."),
        priv("affascinare", "Fascinate", "Affascinare", [1],
             "Creatures within 18 hexes that fail a Will save (DC 10 + half level + Cha modifier) sit still and listen; one more target every 3 levels after 1st."),
        priv("ispirare-coraggio", "Inspire Courage", "Ispirare coraggio", [1, 5, 11, 17],
             "Allies gain a morale bonus on saves against charm and fear and a competence bonus on attack and damage rolls.",
             {"1": 1, "5": 2, "11": 3, "17": 4}),
        priv("esibizione-versatile", "Versatile Performance", "Esibizione versatile", [2, 6, 10, 14, 18],
             "Choose a Perform type: its bonus replaces two related skills."),
        priv("versato", "Well-Versed", "Versato", [2],
             "+4 on saves against bardic performance, sonic and language-dependent effects."),
        priv("ispirare-competenza", "Inspire Competence", "Ispirare competenza", [3, 7, 11, 15, 19],
             "One ally within 6 hexes gains a competence bonus on one skill.",
             {"3": 2, "7": 3, "11": 4, "15": 5, "19": 6}),
        priv("maestro-del-sapere", "Lore Master", "Maestro del sapere", [5, 11, 17],
             "Can take 10 on Knowledge checks and take 20 a limited number of times per day.",
             {"5": "1/giorno", "11": "2/giorno", "17": "3/giorno"}),
        priv("suggestione", "Suggestion", "Suggestione", [6],
             "Plants a suggestion in a fascinated creature (Will DC 10 + half level + Cha modifier)."),
        priv("canto-funebre", "Dirge of Doom", "Canto funebre", [8],
             "Enemies within 6 hexes are shaken while they can hear you."),
        priv("ispirare-grandezza", "Inspire Greatness", "Ispirare grandezza", [9],
             "One ally gains 2 bonus Hit Dice (d10) as temporary hp, +2 on attacks and +1 on Fortitude saves; one more ally every 3 levels after 9th."),
        priv("tuttofare", "Jack-of-All-Trades", "Tuttofare", [10, 16, 19],
             "10th: use any skill untrained. 16th: all skills are class skills. 19th: take 10 on any skill check."),
        priv("esibizione-rasserenante", "Soothing Performance", "Esibizione rasserenante", [12],
             "Heals allies within 6 hexes as mass cure serious wounds, using 4 rounds of performance."),
        priv("melodia-spaventosa", "Frightening Tune", "Melodia spaventosa", [14],
             "Enemies within 6 hexes that fail a Will save (DC 10 + half level + Cha modifier) become frightened."),
        priv("ispirare-eroismo", "Inspire Heroics", "Ispirare eroismo", [15],
             "One ally gains +4 morale on saves and +4 dodge to AC; one more ally every 3 levels after 15th."),
        priv("suggestione-di-massa", "Mass Suggestion", "Suggestione di massa", [18],
             "Suggestion works on any number of fascinated creatures."),
        priv("esibizione-letale", "Deadly Performance", "Esibizione letale", [20],
             "After a full round of performance, one creature within 6 hexes must save (Will DC 10 + half level + Cha modifier) or die."),
    ],
)

# ------------------------------------------------------------------ Chierico
classe(
    id="chierico", nome=n("Cleric", "Chierico"),
    allineamento={"regola": "entro un passo dall'allineamento dell'ideale servito"},
    note="In Nethrune i chierici servono un ideale (giustizia, guerra, conoscenza...) e non divinità con un nome: il Core Rulebook lo permette e così si evitano i nomi propri di Paizo.",
    dadoVita=8, gradiAbilita=2,
    progressione={"bab": "medio", "tempra": "buono", "riflessi": "scarso", "volonta": "buono"},
    ricchezzaIniziale={"dadi": "4d6", "moltiplicatore": 10, "mediaMo": 140},
    abilitaDiClasse=["valutare", "artigianato", "diplomazia", "guarire", "conoscenze-arcane", "conoscenze-storia",
                     "conoscenze-nobilta", "conoscenze-piani", "conoscenze-religioni", "linguistica",
                     "professione", "intuizione", "sapienza-magica"],
    competenze={"armi": ["semplici"], "armature": ["leggere", "medie"], "scudi": ["tranne-torre"]},
    lingueBonus=["celestiale", "abissale", "infernale"],
    incantesimi={"tipo": "divino", "caratteristica": "sag", "modo": "preparato", "lista": "chierico",
                 "livelloMinimo": 0, "giornalieri": PIENO_0_9, "slotDominio": 1,
                 "livelloIncantatore": "livello"},
    privilegi=[
        priv("aura", "Aura", "Aura", [1],
             "Radiates an aura matching the ideal's alignment if it is chaotic, evil, good or lawful."),
        priv("incanalare-energia", "Channel Energy", "Incanalare energia", ogni(1, 2, 19),
             "3 + Cha modifier times per day, a 6-hex burst that heals the living or harms undead (positive) or the reverse (negative). Will save DC 10 + half level + Cha modifier for half.",
             {str(L): f"{i + 1}d6" for i, L in enumerate(ogni(1, 2, 19))}),
        priv("domini", "Domains", "Domini", [1],
             "Choose two domains: each grants powers and one extra domain spell slot per spell level."),
        priv("orazioni", "Orisons", "Orazioni", [1], "Prepared 0-level spells are not used up when cast."),
        priv("lancio-spontaneo", "Spontaneous Casting", "Lancio spontaneo", [1],
             "Swap a prepared spell for a cure spell (positive energy) or an inflict spell (negative energy) of the same level."),
    ],
)

# ------------------------------------------------------------------ Druido
classe(
    id="druido", nome=n("Druid", "Druido"),
    allineamento={"ammessi": ["nb", "ln", "n", "cn", "nm"]},
    dadoVita=8, gradiAbilita=4,
    progressione={"bab": "medio", "tempra": "buono", "riflessi": "scarso", "volonta": "buono"},
    ricchezzaIniziale={"dadi": "2d6", "moltiplicatore": 10, "mediaMo": 70},
    abilitaDiClasse=["scalare", "artigianato", "volare", "addestrare-animali", "guarire", "conoscenze-geografia",
                     "conoscenze-natura", "percezione", "professione", "cavalcare", "sapienza-magica",
                     "sopravvivenza", "nuotare"],
    competenze={"armi": ["randello", "pugnale", "dardo", "bastone-ferrato", "scimitarra", "falce",
                         "falcetto", "lancia-corta", "fionda", "lancia"],
                "armature": ["leggere", "medie"], "scudi": ["tranne-torre"],
                "note": "Niente armature né scudi di metallo: in caso contrario niente incantesimi e capacità soprannaturali per 24 ore"},
    lingueBonus=["silvano"], lingueAutomatiche=["druidico"],
    incantesimi={"tipo": "divino", "caratteristica": "sag", "modo": "preparato", "lista": "druido",
                 "livelloMinimo": 0, "giornalieri": PIENO_0_9, "livelloIncantatore": "livello"},
    privilegi=[
        priv("legame-naturale", "Nature Bond", "Legame naturale", [1],
             "Choose an animal companion or one domain among Air, Animal, Earth, Fire, Plant, Water and Weather."),
        priv("senso-della-natura", "Nature Sense", "Senso della natura", [1],
             "+2 on Knowledge (nature) and Survival checks."),
        priv("orazioni", "Orisons", "Orazioni", [1], "Prepared 0-level spells are not used up when cast."),
        priv("empatia-selvatica", "Wild Empathy", "Empatia selvatica", [1],
             "Improves an animal's attitude with 1d20 + druid level + Cha modifier (-4 against magical beasts with Int 1 or 2)."),
        priv("andatura-nel-bosco", "Woodland Stride", "Andatura nel bosco", [2],
             "Moves through natural undergrowth at normal speed and without damage."),
        priv("passo-senza-tracce", "Trackless Step", "Passo senza tracce", [3],
             "Leaves no trail in natural surroundings and cannot be tracked."),
        priv("resistere-al-richiamo-della-natura", "Resist Nature's Lure", "Resistere al richiamo della natura", [4],
             "+4 on saves against the spell-like and supernatural abilities of fey and against effects targeting plants."),
        priv("forma-selvatica", "Wild Shape", "Forma selvatica", [4, 6, 8, 10, 12, 14, 16, 18, 20],
             "Turns into an animal, later also an elemental or a plant, for 1 hour per druid level.",
             {"usi": {"4": 1, "6": 2, "8": 3, "10": 4, "12": 5, "14": 6, "16": 7, "18": 8, "20": "a volontà"},
              "forme": {"4": "animale Piccolo o Medio",
                        "6": "anche animale Grande o Minuscolo, elementale Piccolo",
                        "8": "anche animale Enorme o Minuto, elementale Medio, vegetale Piccolo o Medio",
                        "10": "anche elementale o vegetale Grande",
                        "12": "anche elementale o vegetale Enorme"}}),
        priv("immunita-al-veleno", "Venom Immunity", "Immunità al veleno", [9], "Immune to all poisons."),
        priv("mille-volti", "A Thousand Faces", "Mille volti", [13],
             "Changes appearance at will, as alter self, in normal form only."),
        priv("corpo-senza-tempo", "Timeless Body", "Corpo senza tempo", [15],
             "No penalties from aging and cannot be magically aged."),
    ],
)

# ------------------------------------------------------------------ Guerriero
classe(
    id="guerriero", nome=n("Fighter", "Guerriero"),
    allineamento={"vietati": []},
    dadoVita=10, gradiAbilita=2,
    progressione={"bab": "pieno", "tempra": "buono", "riflessi": "scarso", "volonta": "scarso"},
    ricchezzaIniziale={"dadi": "5d6", "moltiplicatore": 10, "mediaMo": 175},
    abilitaDiClasse=["scalare", "artigianato", "addestrare-animali", "intimidire", "conoscenze-dungeon",
                     "conoscenze-ingegneria", "professione", "cavalcare", "sopravvivenza", "nuotare"],
    competenze={"armi": ["semplici", "da-guerra"], "armature": ["leggere", "medie", "pesanti"],
                "scudi": ["tutti", "torre"]},
    privilegi=[
        priv("talento-bonus", "Bonus Feat", "Talento bonus", [1] + ogni(2, 2),
             "A bonus combat feat. From 4th level, every 4 levels, one earlier bonus feat can be swapped for another."),
        priv("coraggio", "Bravery", "Coraggio", [2, 6, 10, 14, 18],
             "Bonus on Will saves against fear.", {"2": 1, "6": 2, "10": 3, "14": 4, "18": 5}),
        priv("addestramento-nelle-armature", "Armor Training", "Addestramento nelle armature", [3, 7, 11, 15],
             "Armor check penalty -1 and maximum Dex bonus +1 at each step (max 4). Normal speed in medium armor from 3rd, in heavy armor from 7th.",
             {"3": 1, "7": 2, "11": 3, "15": 4}),
        priv("addestramento-nelle-armi", "Weapon Training", "Addestramento nelle armi", [5, 9, 13, 17],
             "+1 attack and damage with a chosen weapon group; each new group raises the earlier ones by +1.",
             {"gruppi": {"5": 1, "9": 2, "13": 3, "17": 4}}),
        priv("padronanza-delle-armature", "Armor Mastery", "Padronanza delle armature", [19],
             "DR 5/- while wearing armor or using a shield."),
        priv("padronanza-delle-armi", "Weapon Mastery", "Padronanza delle armi", [20],
             "With one chosen weapon: critical threats confirm automatically, damage multiplier +1, cannot be disarmed."),
    ],
)

# ------------------------------------------------------------------ Monaco
MONACO_RAFFICA = [[-1, -1], [0, 0], [1, 1], [2, 2], [3, 3], [4, 4, -1], [5, 5, 0], [6, 6, 1, 1],
                  [7, 7, 2, 2], [8, 8, 3, 3], [9, 9, 4, 4, -1], [10, 10, 5, 5, 0], [11, 11, 6, 6, 1],
                  [12, 12, 7, 7, 2], [13, 13, 8, 8, 3, 3], [14, 14, 9, 9, 4, 4, -1],
                  [15, 15, 10, 10, 5, 5, 0], [16, 16, 11, 11, 6, 6, 1], [17, 17, 12, 12, 7, 7, 2],
                  [18, 18, 13, 13, 8, 8, 3]]


def monaco_extra(L):
    gradino = min((L) // 4, 5) if L < 20 else 5
    danno_m = ["1d6", "1d8", "1d10", "2d6", "2d8", "2d10"]
    danno_p = ["1d4", "1d6", "1d8", "1d10", "2d6", "2d8"]
    idx = 5 if L == 20 else L // 4
    return {"livello": L, "raffica": MONACO_RAFFICA[L - 1],
            "dannoSenzArmi": {"media": danno_m[idx], "piccola": danno_p[idx]},
            "bonusCa": gradino, "movimentoVeloce": 2 * (L // 3)}


classe(
    id="monaco", nome=n("Monk", "Monaco"),
    allineamento={"ammessi": ["lb", "ln", "lm"]},
    dadoVita=8, gradiAbilita=4,
    progressione={"bab": "medio", "tempra": "buono", "riflessi": "buono", "volonta": "buono"},
    ricchezzaIniziale={"dadi": "1d6", "moltiplicatore": 10, "mediaMo": 35},
    abilitaDiClasse=["acrobazia", "scalare", "artigianato", "artista-della-fuga", "intimidire",
                     "conoscenze-storia", "conoscenze-religioni", "percezione", "intrattenere", "professione",
                     "cavalcare", "intuizione", "furtivita", "nuotare"],
    competenze={"armi": ["tirapugni", "cesto", "randello", "balestra-leggera", "balestra-pesante", "pugnale",
                         "ascia", "giavellotto", "kama", "nunchaku", "bastone-ferrato", "sai", "lancia-corta",
                         "spada-corta", "shuriken", "siangham", "fionda", "lancia", "spada-del-tempio"],
                "armature": [], "scudi": [],
                "note": "Con armatura, scudo o carico medio o pesante perde bonus alla CA, movimento veloce e raffica di colpi"},
    tabellaExtra=[monaco_extra(L) for L in range(1, 21)],
    privilegi=[
        priv("bonus-alla-ca", "AC Bonus", "Bonus alla CA", [1, 4, 8, 12, 16, 20],
             "When unarmored, adds Wis bonus to AC and CMD, plus +1 at 4th and every 4 levels after."),
        priv("raffica-di-colpi", "Flurry of Blows", "Raffica di colpi", [1, 8, 15],
             "As a full attack, one extra attack using monk level as base attack bonus; more extra attacks at 8th and 15th (see tabellaExtra)."),
        priv("colpo-senz-armi", "Unarmed Strike", "Colpo senz'armi", [1, 4, 8, 12, 16, 20],
             "Gains Improved Unarmed Strike; unarmed damage grows with level (see tabellaExtra).",
             {"talento": "colpo-senz-armi-migliorato"}),
        priv("pugno-stordente", "Stunning Fist", "Pugno stordente", [1, 4, 8, 12, 16, 20],
             "Gains Stunning Fist, usable once per monk level per day; new conditions at 4th (fatigued), 8th (sickened), 12th (staggered), 16th (blinded or deafened), 20th (paralyzed).",
             {"talento": "pugno-stordente"}),
        priv("talento-bonus", "Bonus Feat", "Talento bonus", [1, 2, 6, 10, 14, 18],
             "A bonus feat from the monk list; the list grows at 6th and 10th.",
             {"lista": {"1": ["cogliere-alla-sprovvista", "riflessi-in-combattimento", "deviare-frecce", "schivare",
                              "lottare-migliorato", "stile-dello-scorpione", "lanciare-oggetti"],
                        "6": ["pugno-della-gorgone", "spingere-migliorato", "disarmare-migliorato",
                              "fintare-migliorato", "sbilanciare-migliorato", "mobilita"],
                        "10": ["critico-migliorato", "ira-della-medusa", "afferrare-frecce", "attacco-rapido"]}}),
        priv("eludere", "Evasion", "Eludere", [2],
             "No damage on a successful Reflex save against effects that deal half damage on a save (light or no armor)."),
        priv("movimento-veloce", "Fast Movement", "Movimento veloce", ogni(3, 3, 18),
             "Speed bonus when unarmored (see tabellaExtra)."),
        priv("addestramento-alle-manovre", "Maneuver Training", "Addestramento alle manovre", [3],
             "Uses monk level instead of base attack bonus for CMB."),
        priv("mente-lucida", "Still Mind", "Mente lucida", [3], "+2 on saves against enchantment spells and effects."),
        priv("riserva-ki", "Ki Pool", "Riserva ki", [4, 7, 10, 16],
             "Ki points equal to half monk level + Wis modifier: spend 1 for an extra flurry attack, +4 dodge AC or +4 hexes of speed for a round. Unarmed strikes count as magic (4th), cold iron and silver (7th), lawful (10th), adamantine (16th)."),
        priv("caduta-lenta", "Slow Fall", "Caduta lenta", ogni(4, 2),
             "Near a wall, falls take less damage.",
             {"4": "4 esagoni", "6": "6 esagoni", "8": "8 esagoni", "10": "10 esagoni", "12": "12 esagoni",
              "14": "14 esagoni", "16": "16 esagoni", "18": "18 esagoni", "20": "qualsiasi distanza"}),
        priv("salto-in-alto", "High Jump", "Salto in alto", [5],
             "Adds monk level on jump checks; 1 ki point gives +20 for one round."),
        priv("purezza-del-corpo", "Purity of Body", "Purezza del corpo", [5], "Immune to all diseases."),
        priv("integrita-del-corpo", "Wholeness of Body", "Integrità del corpo", [7],
             "Spend 2 ki points to heal hit points equal to monk level."),
        priv("eludere-migliorato", "Improved Evasion", "Eludere migliorato", [9],
             "Half damage even on a failed Reflex save against such effects."),
        priv("corpo-di-diamante", "Diamond Body", "Corpo di diamante", [11], "Immune to poisons."),
        priv("passo-abbondante", "Abundant Step", "Passo abbondante", [12],
             "Spend 2 ki points to teleport as dimension door."),
        priv("anima-di-diamante", "Diamond Soul", "Anima di diamante", [13],
             "Spell resistance equal to monk level + 10."),
        priv("palmo-tremante", "Quivering Palm", "Palmo tremante", [15],
             "Once per day, an unarmed hit can later kill the target if it fails a Fortitude save (DC 10 + half level + Wis modifier)."),
        priv("corpo-senza-tempo", "Timeless Body", "Corpo senza tempo", [17],
             "No penalties from aging and cannot be magically aged."),
        priv("lingua-del-sole-e-della-luna", "Tongue of the Sun and Moon", "Lingua del sole e della luna", [17],
             "Can speak with any living creature."),
        priv("corpo-vuoto", "Empty Body", "Corpo vuoto", [19],
             "Spend 3 ki points to become ethereal for 1 minute."),
        priv("perfezione-interiore", "Perfect Self", "Perfezione interiore", [20],
             "Becomes an outsider and gains DR 10/chaotic."),
    ],
)

# ------------------------------------------------------------------ Paladino
classe(
    id="paladino", nome=n("Paladin", "Paladino"),
    allineamento={"ammessi": ["lb"]},
    dadoVita=10, gradiAbilita=2,
    progressione={"bab": "pieno", "tempra": "buono", "riflessi": "scarso", "volonta": "buono"},
    ricchezzaIniziale={"dadi": "5d6", "moltiplicatore": 10, "mediaMo": 175},
    abilitaDiClasse=["artigianato", "diplomazia", "addestrare-animali", "guarire", "conoscenze-nobilta",
                     "conoscenze-religioni", "professione", "cavalcare", "intuizione", "sapienza-magica"],
    competenze={"armi": ["semplici", "da-guerra"], "armature": ["leggere", "medie", "pesanti"],
                "scudi": ["tranne-torre"]},
    incantesimi={"tipo": "divino", "caratteristica": "car", "modo": "preparato", "lista": "paladino",
                 "livelloMinimo": 1, "giornalieri": MEZZO_1_4, "livelloIncantatore": "livello - 3",
                 "nota": "0 = solo incantesimi bonus da Carisma alto"},
    privilegi=[
        priv("codice-di-condotta", "Code of Conduct", "Codice di condotta", [1],
             "Must stay lawful good and act with honor; breaking the code removes paladin powers until atonement."),
        priv("aura-del-bene", "Aura of Good", "Aura del bene", [1], "Aura of good with power equal to paladin level."),
        priv("individuare-il-male", "Detect Evil", "Individuare il male", [1], "Detect evil at will."),
        priv("punire-il-male", "Smite Evil", "Punire il male", ogni(1, 3, 19),
             "Against a chosen evil target: + Cha bonus on attacks, + paladin level on damage (double on the first hit against evil outsiders, evil dragons and undead), deflection AC equal to Cha bonus, ignores its DR.",
             {str(L): f"{i + 1}/giorno" for i, L in enumerate(ogni(1, 3, 19))}),
        priv("grazia-divina", "Divine Grace", "Grazia divina", [2], "Adds Cha bonus on all saving throws."),
        priv("imposizione-delle-mani", "Lay On Hands", "Imposizione delle mani", [2],
             "Half paladin level + Cha modifier times per day, heals 1d6 every two paladin levels (swift action on yourself) or harms undead.",
             {"usi": "floor(livello / 2) + modCar", "dadi": "1d6 ogni 2 livelli"}),
        priv("aura-di-coraggio", "Aura of Courage", "Aura di coraggio", [3],
             "Immune to fear; allies within 2 hexes gain +4 morale on saves against fear."),
        priv("salute-divina", "Divine Health", "Salute divina", [3], "Immune to all diseases."),
        priv("indulgenza", "Mercy", "Indulgenza", ogni(3, 3, 18),
             "Lay on hands also removes one chosen condition.",
             {"lista": {"3": ["affaticato", "scosso", "infermo"], "6": ["frastornato", "malato", "barcollante"],
                        "9": ["maledetto", "esausto", "spaventato", "nauseato", "avvelenato"],
                        "12": ["accecato", "assordato", "paralizzato", "stordito"]}}),
        priv("incanalare-energia-positiva", "Channel Positive Energy", "Incanalare energia positiva", [4],
             "Spend two uses of lay on hands to channel positive energy as a cleric of your paladin level."),
        priv("legame-divino", "Divine Bond", "Legame divino", [5],
             "A bonded weapon (enhancement +1 at 5th, +1 every 3 levels after) or a celestial mount, a limited number of times per day."),
        priv("aura-di-risolutezza", "Aura of Resolve", "Aura di risolutezza", [8],
             "Immune to charm; allies within 2 hexes gain +4 morale against charm."),
        priv("aura-di-giustizia", "Aura of Justice", "Aura di giustizia", [11],
             "Spend two uses of smite evil to grant it to allies within 2 hexes for 1 minute."),
        priv("aura-di-fede", "Aura of Faith", "Aura di fede", [14],
             "Your weapons, and allies' attacks within 2 hexes, count as good to overcome DR."),
        priv("aura-di-rettitudine", "Aura of Righteousness", "Aura di rettitudine", [17],
             "DR 5/evil and immune to compulsion; allies within 2 hexes gain +4 morale against compulsion."),
        priv("campione-sacro", "Holy Champion", "Campione sacro", [20],
             "DR 10/evil; smiting an evil outsider can banish it; lay on hands and channel heal the maximum."),
    ],
)

# ------------------------------------------------------------------ Ranger
NEMICI_PRESCELTI = ["aberrazione", "animale", "costrutto", "drago", "folletto", "umanoide-acquatico",
                    "umanoide-elfo", "umanoide-gigante", "umanoide-gnoll", "umanoide-gnomo",
                    "umanoide-goblinoide", "umanoide-halfling", "umanoide-nano", "umanoide-orco",
                    "umanoide-rettile", "umanoide-umano", "umanoide-altro-sottotipo", "bestia-magica",
                    "umanoide-mostruoso", "melma", "esterno-acqua", "esterno-aria", "esterno-buono",
                    "esterno-caotico", "esterno-fuoco", "esterno-legale", "esterno-malvagio", "esterno-nativo",
                    "esterno-terra", "vegetale", "non-morto", "parassita"]
TERRENI_PRESCELTI = ["freddo", "deserto", "foresta", "giungla", "montagna", "pianura", "piani",
                     "palude", "sotterraneo", "urbano", "acqua"]

classe(
    id="ranger", nome=n("Ranger", "Ranger"),
    allineamento={"vietati": []},
    dadoVita=10, gradiAbilita=6,
    progressione={"bab": "pieno", "tempra": "buono", "riflessi": "buono", "volonta": "scarso"},
    ricchezzaIniziale={"dadi": "5d6", "moltiplicatore": 10, "mediaMo": 175},
    abilitaDiClasse=["scalare", "artigianato", "addestrare-animali", "guarire", "intimidire", "conoscenze-dungeon",
                     "conoscenze-geografia", "conoscenze-natura", "percezione", "professione", "cavalcare",
                     "sapienza-magica", "furtivita", "sopravvivenza", "nuotare"],
    competenze={"armi": ["semplici", "da-guerra"], "armature": ["leggere", "medie"], "scudi": ["tranne-torre"]},
    incantesimi={"tipo": "divino", "caratteristica": "sag", "modo": "preparato", "lista": "ranger",
                 "livelloMinimo": 1, "giornalieri": MEZZO_1_4, "livelloIncantatore": "livello - 3",
                 "nota": "0 = solo incantesimi bonus da Saggezza alta"},
    privilegi=[
        priv("nemico-prescelto", "Favored Enemy", "Nemico prescelto", [1, 5, 10, 15, 20],
             "+2 on attack and damage rolls and on Bluff, Knowledge, Perception, Sense Motive and Survival against a chosen creature type; a new type at each step, and one bonus rises by +2.",
             {"tipi": NEMICI_PRESCELTI}),
        priv("seguire-tracce", "Track", "Seguire tracce", [1], "Adds half level (min 1) on Survival checks to follow tracks."),
        priv("empatia-selvatica", "Wild Empathy", "Empatia selvatica", [1],
             "Improves an animal's attitude with 1d20 + ranger level + Cha modifier."),
        priv("stile-di-combattimento", "Combat Style Feat", "Stile di combattimento", [2, 6, 10, 14, 18],
             "Choose archery or two-weapon combat at 2nd level; bonus feats from that style ignore prerequisites (light, medium or no armor).",
             {"stili": {
                 "tiro-con-l-arco": {"2": ["tiro-lontano", "tiro-ravvicinato", "tiro-preciso", "tiro-rapido"],
                                     "6": ["tiro-preciso-migliorato", "tiro-multiplo"],
                                     "10": ["mirare-con-precisione", "tirare-in-movimento"]},
                 "combattere-con-due-armi": {"2": ["doppio-taglio", "attacco-con-lo-scudo-migliorato",
                                                   "estrazione-rapida", "combattere-con-due-armi"],
                                             "6": ["combattere-con-due-armi-migliorato", "difendere-con-due-armi"],
                                             "10": ["combattere-con-due-armi-superiore", "squarciare-con-due-armi"]}}}),
        priv("resistenza-fisica", "Endurance", "Resistenza fisica", [3], "Gains Endurance as a bonus feat.",
             {"talento": "resistenza-fisica"}),
        priv("terreno-prescelto", "Favored Terrain", "Terreno prescelto", [3, 8, 13, 18],
             "+2 on initiative and on Knowledge (geography), Perception, Stealth and Survival in a chosen terrain; a new terrain at each step, and one bonus rises by +2.",
             {"terreni": TERRENI_PRESCELTI}),
        priv("legame-del-cacciatore", "Hunter's Bond", "Legame del cacciatore", [4],
             "Either share half the favored enemy bonus with allies within 6 hexes, or gain an animal companion (effective druid level = ranger level - 3)."),
        priv("andatura-nel-bosco", "Woodland Stride", "Andatura nel bosco", [7],
             "Moves through natural undergrowth at normal speed and without damage."),
        priv("inseguitore-rapido", "Swift Tracker", "Inseguitore rapido", [8],
             "Tracks at normal speed with no penalty, or at double speed with -10."),
        priv("eludere", "Evasion", "Eludere", [9],
             "No damage on a successful Reflex save against effects that deal half damage on a save (light, medium or no armor)."),
        priv("preda", "Quarry", "Preda", [11],
             "Marks a favored enemy as quarry: +2 insight on attacks, critical threats confirm automatically."),
        priv("mimetismo", "Camouflage", "Mimetismo", [12], "Can use Stealth without cover or concealment in a favored terrain."),
        priv("eludere-migliorato", "Improved Evasion", "Eludere migliorato", [16],
             "Half damage even on a failed Reflex save against such effects."),
        priv("nascondersi-in-piena-vista", "Hide in Plain Sight", "Nascondersi in piena vista", [17],
             "Can use Stealth while observed in a favored terrain."),
        priv("preda-migliorata", "Improved Quarry", "Preda migliorata", [19],
             "Marks quarry as a free action; the insight bonus rises to +4."),
        priv("cacciatore-provetto", "Master Hunter", "Cacciatore provetto", [20],
             "Once per day per favored enemy, an attack that can kill the target outright on a failed Fortitude save (DC 10 + half level + Wis modifier)."),
    ],
)

# ------------------------------------------------------------------ Ladro
classe(
    id="ladro", nome=n("Rogue", "Ladro"),
    allineamento={"vietati": []},
    dadoVita=8, gradiAbilita=8,
    progressione={"bab": "medio", "tempra": "scarso", "riflessi": "buono", "volonta": "scarso"},
    ricchezzaIniziale={"dadi": "4d6", "moltiplicatore": 10, "mediaMo": 140},
    abilitaDiClasse=["acrobazia", "valutare", "raggirare", "scalare", "artigianato", "diplomazia",
                     "disattivare-congegni", "camuffare", "artista-della-fuga", "intimidire", "conoscenze-dungeon",
                     "conoscenze-locali", "linguistica", "percezione", "intrattenere", "professione", "intuizione",
                     "rapidita-di-mano", "furtivita", "nuotare", "utilizzare-congegni-magici"],
    competenze={"armi": ["semplici", "balestra-a-mano", "stocco", "manganello", "arco-corto", "spada-corta"],
                "armature": ["leggere"], "scudi": []},
    privilegi=[
        priv("attacco-furtivo", "Sneak Attack", "Attacco furtivo", ogni(1, 2, 19),
             "Extra damage when the target is denied its Dex bonus to AC or is flanked; ranged only within 6 hexes; not multiplied on a critical.",
             {str(L): f"{i + 1}d6" for i, L in enumerate(ogni(1, 2, 19))}),
        priv("scoprire-trappole", "Trapfinding", "Scoprire trappole", [1],
             "Adds half level (min 1) on Perception checks to find traps and on Disable Device checks; can disarm magic traps."),
        priv("eludere", "Evasion", "Eludere", [2],
             "No damage on a successful Reflex save against effects that deal half damage on a save (light or no armor)."),
        priv("talento-del-ladro", "Rogue Talent", "Talento del ladro", ogni(2, 2),
             "Choose one rogue talent (list in a later data block)."),
        priv("percepire-trappole", "Trap Sense", "Percepire trappole", ogni(3, 3, 18),
             "Bonus on Reflex saves against traps and dodge bonus to AC against trap attacks.",
             {str(L): i + 1 for i, L in enumerate(ogni(3, 3, 18))}),
        priv("schivare-prodigioso", "Uncanny Dodge", "Schivare prodigioso", [4],
             "Cannot be caught flat-footed and keeps the Dex bonus to AC against invisible attackers."),
        priv("schivare-prodigioso-migliorato", "Improved Uncanny Dodge", "Schivare prodigioso migliorato", [8],
             "Cannot be flanked, except by a rogue with at least four more rogue levels."),
        priv("talenti-avanzati", "Advanced Talents", "Talenti avanzati", [10],
             "From 10th level, an advanced talent can replace a rogue talent."),
        priv("colpo-da-maestro", "Master Strike", "Colpo da maestro", [20],
             "A sneak attack can put the target to sleep, paralyze it or kill it if it fails a Fortitude save (DC 10 + half level + Int modifier)."),
    ],
)

# ------------------------------------------------------------------ Stregone
classe(
    id="stregone", nome=n("Sorcerer", "Stregone"),
    allineamento={"vietati": []},
    dadoVita=6, gradiAbilita=2,
    progressione={"bab": "scarso", "tempra": "scarso", "riflessi": "scarso", "volonta": "buono"},
    ricchezzaIniziale={"dadi": "2d6", "moltiplicatore": 10, "mediaMo": 70},
    abilitaDiClasse=["valutare", "raggirare", "artigianato", "volare", "intimidire", "conoscenze-arcane",
                     "professione", "sapienza-magica", "utilizzare-congegni-magici"],
    competenze={"armi": ["semplici"], "armature": [], "scudi": []},
    incantesimi={"tipo": "arcano", "caratteristica": "car", "modo": "spontaneo", "lista": "mago-stregone",
                 "livelloMinimo": 1, "giornalieri": STREGONE_1_9,
                 "conosciuti": {"livelloMinimo": 0, "tabella": STREGONE_CONOSCIUTI_0_9},
                 "livelloIncantatore": "livello"},
    privilegi=[
        priv("stirpe", "Bloodline", "Stirpe", [1],
             "Choose a bloodline: it adds a class skill, bonus spells, bonus feats and powers (details in a later data block)."),
        priv("potere-della-stirpe", "Bloodline Power", "Potere della stirpe", [1, 3, 9, 15, 20],
             "Gains the bloodline power for this level."),
        priv("incantesimo-della-stirpe", "Bloodline Spell", "Incantesimo della stirpe", ogni(3, 2, 19),
             "Adds the bloodline spell to spells known."),
        priv("talento-della-stirpe", "Bloodline Feat", "Talento della stirpe", [7, 13, 19],
             "A bonus feat from the bloodline list."),
        priv("trucchetti", "Cantrips", "Trucchetti", [1], "Known 0-level spells can be cast at will."),
        priv("escludere-materiali", "Eschew Materials", "Escludere materiali", [1],
             "Gains Eschew Materials as a bonus feat.", {"talento": "escludere-materiali"}),
        priv("scambio-incantesimi", "Spell Swap", "Scambio di incantesimi", ogni(4, 2),
             "May swap one known spell for another of the same level."),
    ],
)

# ------------------------------------------------------------------ Mago
classe(
    id="mago", nome=n("Wizard", "Mago"),
    allineamento={"vietati": []},
    dadoVita=6, gradiAbilita=2,
    progressione={"bab": "scarso", "tempra": "scarso", "riflessi": "scarso", "volonta": "buono"},
    ricchezzaIniziale={"dadi": "2d6", "moltiplicatore": 10, "mediaMo": 70},
    abilitaDiClasse=["valutare", "artigianato", "volare", *TUTTE_CONOSCENZE, "linguistica", "professione",
                     "sapienza-magica"],
    competenze={"armi": ["randello", "pugnale", "balestra-pesante", "balestra-leggera", "bastone-ferrato"],
                "armature": [], "scudi": []},
    lingueBonus=["draconico"],
    incantesimi={"tipo": "arcano", "caratteristica": "int", "modo": "preparato", "lista": "mago-stregone",
                 "livelloMinimo": 0, "giornalieri": PIENO_0_9, "slotScuola": 1, "livelloIncantatore": "livello",
                 "libro": {"iniziali": "tutti i trucchetti (tranne le scuole opposte) + 3 incantesimi di 1° livello + modInt incantesimi di 1° livello",
                           "perLivello": 2}},
    privilegi=[
        priv("legame-arcano", "Arcane Bond", "Legame arcano", [1],
             "A familiar or a bonded object (amulet, ring, staff, wand or weapon) that can cast one spell from the spellbook once per day."),
        priv("scuola-arcana", "Arcane School", "Scuola arcana", [1],
             "Specialize in a school (two opposition schools) for one extra slot per spell level, or stay universalist."),
        priv("trucchetti", "Cantrips", "Trucchetti", [1], "Prepared 0-level spells are not used up when cast."),
        priv("scrivere-pergamene", "Scribe Scroll", "Scrivere pergamene", [1],
             "Gains Scribe Scroll as a bonus feat.", {"talento": "scrivere-pergamene"}),
        priv("talento-bonus", "Bonus Feat", "Talento bonus", [5, 10, 15, 20],
             "A metamagic feat, an item creation feat or Spell Mastery."),
    ],
)

if __name__ == "__main__":
    salva("classi.json", CLASSI)
    print(f"classi: {len(CLASSI)} ok")
