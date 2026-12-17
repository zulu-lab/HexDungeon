"""Blocco 1, parte 1: regole di creazione, abilità, lingue, razze base.
Fonte: Pathfinder Roleplaying Game Core Rulebook (OGL 1.0a), letto da d20pfsrd.com il 17-12-2026.
Distanze in esagoni (1 esagono = 5 piedi = 1,5 m), pesi in libbre, costi in monete di rame (mr)."""
import json, os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "dati", "personaggio")
CORE = "pf1-core"


def n(en, it):
    return {"en": en, "it": it}


def salva(nome, dati):
    with open(os.path.join(OUT, nome), "w", encoding="utf-8") as f:
        json.dump(dati, f, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------- regole
CARATTERISTICHE = [
    {"id": "for", "nome": n("Strength", "Forza")},
    {"id": "des", "nome": n("Dexterity", "Destrezza")},
    {"id": "cos", "nome": n("Constitution", "Costituzione")},
    {"id": "int", "nome": n("Intelligence", "Intelligenza")},
    {"id": "sag", "nome": n("Wisdom", "Saggezza")},
    {"id": "car", "nome": n("Charisma", "Carisma")},
]

ALLINEAMENTI = [
    {"id": "lb", "nome": n("Lawful Good", "Legale Buono")},
    {"id": "nb", "nome": n("Neutral Good", "Neutrale Buono")},
    {"id": "cb", "nome": n("Chaotic Good", "Caotico Buono")},
    {"id": "ln", "nome": n("Lawful Neutral", "Legale Neutrale")},
    {"id": "n", "nome": n("Neutral", "Neutrale")},
    {"id": "cn", "nome": n("Chaotic Neutral", "Caotico Neutrale")},
    {"id": "lm", "nome": n("Lawful Evil", "Legale Malvagio")},
    {"id": "nm", "nome": n("Neutral Evil", "Neutrale Malvagio")},
    {"id": "cm", "nome": n("Chaotic Evil", "Caotico Malvagio")},
]

LINGUE = [
    ("comune", "Common", "Comune"), ("abissale", "Abyssal", "Abissale"), ("aklo", "Aklo", "Aklo"),
    ("aquan", "Aquan", "Aquan"), ("auran", "Auran", "Auran"), ("celestiale", "Celestial", "Celestiale"),
    ("draconico", "Draconic", "Draconico"), ("druidico", "Druidic", "Druidico"), ("nanico", "Dwarven", "Nanico"),
    ("elfico", "Elven", "Elfico"), ("gigante", "Giant", "Gigante"), ("gnoll", "Gnoll", "Gnoll"),
    ("gnomesco", "Gnome", "Gnomesco"), ("goblin", "Goblin", "Goblin"), ("halfling", "Halfling", "Halfling"),
    ("ignan", "Ignan", "Ignan"), ("infernale", "Infernal", "Infernale"), ("orchesco", "Orc", "Orchesco"),
    ("silvano", "Sylvan", "Silvano"), ("terran", "Terran", "Terran"), ("sottocomune", "Undercommon", "Sottocomune"),
]
LINGUE_JSON = [
    {"id": i, "nome": n(en, it), **({"segreta": True} if i == "druidico" else {})}
    for i, en, it in LINGUE
]

XP = {
    "lenta": [0, 3000, 7500, 14000, 23000, 35000, 53000, 77000, 115000, 160000, 235000, 330000,
              475000, 665000, 955000, 1350000, 1900000, 2700000, 3850000, 5350000],
    "media": [0, 2000, 5000, 9000, 15000, 23000, 35000, 51000, 75000, 105000, 155000, 220000,
              315000, 445000, 635000, 890000, 1300000, 1800000, 2550000, 3600000],
    "veloce": [0, 1300, 3300, 6000, 10000, 15000, 23000, 34000, 50000, 71000, 105000, 145000,
               210000, 295000, 425000, 600000, 850000, 1200000, 1700000, 2400000],
}

REGOLE = {
    "versione": 1,
    "fonti": [CORE],
    "unita": {"distanza": "esagoni (1 = 5 piedi = 1,5 m)", "peso": "libbre", "costo": "monete di rame (100 mr = 1 mo)"},
    "caratteristiche": {
        "elenco": CARATTERISTICHE,
        "generazione": {
            "metodo": "point-buy",
            "punti": 20,
            "punteggioMin": 7,
            "punteggioMax": 18,
            "nota": "Limiti prima dei modificatori razziali",
            "costi": {"7": -4, "8": -2, "9": -1, "10": 0, "11": 1, "12": 2, "13": 3,
                      "14": 5, "15": 7, "16": 10, "17": 13, "18": 17},
        },
        "modificatore": "floor((punteggio - 10) / 2)",
        "aumenti": {"livelli": [4, 8, 12, 16, 20], "valore": 1},
    },
    "puntiFerita": {
        "primoLivello": "massimo del dado vita",
        "livelliSuccessivi": "dadoVita / 2 + 1",
        "aggiungiModCostituzione": True,
        "minimoPerLivello": 1,
    },
    "classePreferita": {
        "numero": 1,
        "bonusPerLivello": [{"id": "pf", "valore": 1}, {"id": "grado-abilita", "valore": 1}],
        "nota": "A ogni livello nella classe preferita si sceglie +1 PF o +1 grado di abilità",
    },
    "talenti": {"livelli": [1, 3, 5, 7, 9, 11, 13, 15, 17, 19]},
    "abilita": {
        "gradiPerLivello": "gradiClasse + modInt, minimo 1",
        "gradiMax": "dadi vita totali",
        "bonusAbilitaDiClasse": 3,
    },
    "progressioni": {
        "bab": {"pieno": "livello", "medio": "floor(livello * 3 / 4)", "scarso": "floor(livello / 2)"},
        "tiriSalvezza": {"buono": "2 + floor(livello / 2)", "scarso": "floor(livello / 3)"},
        "attacchiMultipli": "un attacco in più per ogni 5 punti di BAB oltre +5, con -5 ciascuno",
    },
    "allineamenti": ALLINEAMENTI,
    "taglie": {
        "piccola": {"ca": 1, "attacco": 1, "bmcDmc": -1, "volare": 2, "furtivita": 4,
                    "pesoArmiEArmature": 0.5},
        "media": {"ca": 0, "attacco": 0, "bmcDmc": 0, "volare": 0, "furtivita": 0,
                  "pesoArmiEArmature": 1},
    },
    "dannoArmiPiccole": {"1d2": "1", "1d3": "1d2", "1d4": "1d3", "1d6": "1d4", "1d8": "1d6",
                         "1d10": "1d8", "1d12": "1d10", "2d4": "1d6", "2d6": "1d10",
                         "2d8": "2d6", "2d10": "2d8"},
    "velocitaConArmaturaMediaOPesante": {"6": 4, "4": 3},
    "esperienza": {"traccia": "media", "tracce": XP,
                   "nota": "Soglia per raggiungere ogni livello, dal 1° al 20°"},
    "lingue": LINGUE_JSON,
    "equipaggiamentoIniziale": "kit fisso per classe; l'oro avanzato resta all'eroe",
}

# ---------------------------------------------------------------- abilità
ABILITA = [
    ("acrobazia", "Acrobatics", "Acrobazia", "des", False, True),
    ("valutare", "Appraise", "Valutare", "int", False, False),
    ("raggirare", "Bluff", "Raggirare", "car", False, False),
    ("scalare", "Climb", "Scalare", "for", False, True),
    ("artigianato", "Craft", "Artigianato", "int", False, False),
    ("diplomazia", "Diplomacy", "Diplomazia", "car", False, False),
    ("disattivare-congegni", "Disable Device", "Disattivare Congegni", "des", True, True),
    ("camuffare", "Disguise", "Camuffare", "car", False, False),
    ("artista-della-fuga", "Escape Artist", "Artista della Fuga", "des", False, True),
    ("volare", "Fly", "Volare", "des", False, True),
    ("addestrare-animali", "Handle Animal", "Addestrare Animali", "car", True, False),
    ("guarire", "Heal", "Guarire", "sag", False, False),
    ("intimidire", "Intimidate", "Intimidire", "car", False, False),
    ("conoscenze-arcane", "Knowledge (arcana)", "Conoscenze (arcane)", "int", True, False),
    ("conoscenze-dungeon", "Knowledge (dungeoneering)", "Conoscenze (dungeon)", "int", True, False),
    ("conoscenze-ingegneria", "Knowledge (engineering)", "Conoscenze (ingegneria)", "int", True, False),
    ("conoscenze-geografia", "Knowledge (geography)", "Conoscenze (geografia)", "int", True, False),
    ("conoscenze-storia", "Knowledge (history)", "Conoscenze (storia)", "int", True, False),
    ("conoscenze-locali", "Knowledge (local)", "Conoscenze (locali)", "int", True, False),
    ("conoscenze-natura", "Knowledge (nature)", "Conoscenze (natura)", "int", True, False),
    ("conoscenze-nobilta", "Knowledge (nobility)", "Conoscenze (nobiltà)", "int", True, False),
    ("conoscenze-piani", "Knowledge (planes)", "Conoscenze (piani)", "int", True, False),
    ("conoscenze-religioni", "Knowledge (religion)", "Conoscenze (religioni)", "int", True, False),
    ("linguistica", "Linguistics", "Linguistica", "int", True, False),
    ("percezione", "Perception", "Percezione", "sag", False, False),
    ("intrattenere", "Perform", "Intrattenere", "car", False, False),
    ("professione", "Profession", "Professione", "sag", True, False),
    ("cavalcare", "Ride", "Cavalcare", "des", False, True),
    ("intuizione", "Sense Motive", "Intuizione", "sag", False, False),
    ("rapidita-di-mano", "Sleight of Hand", "Rapidità di Mano", "des", True, True),
    ("sapienza-magica", "Spellcraft", "Sapienza Magica", "int", True, False),
    ("furtivita", "Stealth", "Furtività", "des", False, True),
    ("sopravvivenza", "Survival", "Sopravvivenza", "sag", False, False),
    ("nuotare", "Swim", "Nuotare", "for", False, True),
    ("utilizzare-congegni-magici", "Use Magic Device", "Utilizzare Congegni Magici", "car", True, False),
]
CONOSCENZE = [a[0] for a in ABILITA if a[0].startswith("conoscenze-")]

ABILITA_JSON = []
for i, en, it, car, addestr, pen in ABILITA:
    voce = {"id": i, "nome": n(en, it), "caratteristica": car,
            "soloAddestrato": addestr, "penalitaArmatura": pen, "fonte": CORE}
    if i == "intrattenere":
        voce["specialita"] = ["recitazione", "commedia", "danza", "strumenti-a-tastiera", "oratoria",
                              "percussioni", "strumenti-a-corda", "strumenti-a-fiato", "canto"]
    if i in ("artigianato", "professione"):
        voce["specialita"] = "libera"
    if i.startswith("conoscenze-"):
        voce["gruppo"] = "conoscenze"
    ABILITA_JSON.append(voce)

# ---------------------------------------------------------------- razze
def mod(a, valore, tipo_bonus, quando=None):
    e = {"tipo": "modificatore", "a": a, "valore": valore, "tipoBonus": tipo_bonus}
    if quando:
        e["quando"] = quando
    return e


def tratto(i, en, it, categoria, testo, effetti=None):
    t = {"id": i, "nome": n(en, it), "categoria": categoria, "testo": testo}
    if effetti:
        t["effetti"] = effetti
    return t


SENSI_ACUTI = tratto("sensi-acuti", "Keen Senses", "Sensi acuti", "senso",
                     "+2 racial bonus on Perception checks.", [mod("percezione", 2, "razziale")])
IMMUNITA_ELFICHE = tratto(
    "immunita-elfiche", "Elven Immunities", "Immunità elfiche", "difesa",
    "Immune to magic sleep effects; +2 racial bonus on saves against enchantment spells and effects.",
    [{"tipo": "immunita", "a": "sonno-magico"},
     mod("tiri-salvezza", 2, "razziale", "contro-ammaliamento")])
ADDESTRAMENTO_DIFENSIVO = tratto(
    "addestramento-difensivo", "Defensive Training", "Addestramento difensivo", "difesa",
    "+4 dodge bonus to AC against monsters of the giant subtype.",
    [mod("ca", 4, "schivare", "contro-sottotipo-gigante")])

RAZZE = [
    {
        "id": "nano", "nome": n("Dwarf", "Nano"), "fonte": CORE,
        "caratteristiche": {"cos": 2, "sag": 2, "car": -2},
        "tipo": "umanoide", "sottotipi": ["nano"], "taglia": "media", "velocita": 4,
        "sensi": {"scurovisione": 12},
        "lingue": {"iniziali": ["comune", "nanico"],
                   "bonus": ["gigante", "gnomesco", "goblin", "orchesco", "terran", "sottocomune"]},
        "tratti": [
            tratto("lento-e-costante", "Slow and Steady", "Lento e costante", "movimento",
                   "Base speed 4 hexes (20 ft), never reduced by armor or encumbrance.",
                   [{"tipo": "regola", "id": "velocita-non-ridotta-da-armatura-e-carico"}]),
            tratto("scurovisione", "Darkvision", "Scurovisione", "senso",
                   "Sees in the dark up to 12 hexes (60 ft)."),
            ADDESTRAMENTO_DIFENSIVO,
            tratto("tempra-nanica", "Hardy", "Tempra nanica", "difesa",
                   "+2 racial bonus on saves against poison, spells and spell-like abilities.",
                   [mod("tiri-salvezza", 2, "razziale", "contro-veleno-incantesimi-capacita-magiche")]),
            tratto("stabilita", "Stability", "Stabilità", "difesa",
                   "+4 racial bonus to CMD against bull rush and trip while standing on the ground.",
                   [mod("dmc", 4, "razziale", "contro-spingere-o-sbilanciare-a-terra")]),
            tratto("avidita", "Greed", "Avidità", "abilita",
                   "+2 racial bonus on Appraise checks for nonmagical goods with precious metals or gems.",
                   [mod("valutare", 2, "razziale", "beni-non-magici-con-metalli-preziosi-o-gemme")]),
            tratto("esperto-della-pietra", "Stonecunning", "Esperto della pietra", "abilita",
                   "+2 bonus on Perception checks to notice unusual stonework; checks automatically within 2 hexes (10 ft).",
                   [mod("percezione", 2, "nessuno", "notare-lavorazioni-insolite-della-pietra"),
                    {"tipo": "regola", "id": "prova-automatica-entro-2-esagoni"}]),
            tratto("odio", "Hatred", "Odio", "attacco",
                   "+1 racial bonus on attack rolls against humanoids of the orc and goblinoid subtypes.",
                   [mod("attacco", 1, "razziale", "contro-sottotipo-orco-o-goblinoide")]),
            tratto("familiarita-armi", "Weapon Familiarity", "Familiarità con le armi", "armi",
                   "Proficient with battleaxes, heavy picks and warhammers; weapons with 'dwarven' in the name count as martial."),
        ],
        "familiaritaArmi": {"competenze": ["ascia-da-battaglia", "piccone-pesante", "martello-da-guerra"],
                            "comeDaGuerra": "nanico"},
    },
    {
        "id": "elfo", "nome": n("Elf", "Elfo"), "fonte": CORE,
        "caratteristiche": {"des": 2, "int": 2, "cos": -2},
        "tipo": "umanoide", "sottotipi": ["elfo"], "taglia": "media", "velocita": 6,
        "sensi": {"visioneCrepuscolare": True},
        "lingue": {"iniziali": ["comune", "elfico"],
                   "bonus": ["celestiale", "draconico", "gnoll", "gnomesco", "goblin", "orchesco", "silvano"]},
        "tratti": [
            tratto("visione-crepuscolare", "Low-Light Vision", "Visione crepuscolare", "senso",
                   "Sees twice as far as a human in dim light."),
            IMMUNITA_ELFICHE,
            SENSI_ACUTI,
            tratto("magia-elfica", "Elven Magic", "Magia elfica", "magia",
                   "+2 racial bonus on caster level checks to overcome spell resistance and on Spellcraft checks to identify magic item properties.",
                   [mod("prova-livello-incantatore", 2, "razziale", "superare-resistenza-incantesimi"),
                    mod("sapienza-magica", 2, "razziale", "identificare-oggetti-magici")]),
            tratto("familiarita-armi", "Weapon Familiarity", "Familiarità con le armi", "armi",
                   "Proficient with longbows, longswords, rapiers and shortbows (composite included); weapons with 'elven' in the name count as martial."),
        ],
        "familiaritaArmi": {"competenze": ["arco-lungo", "arco-lungo-composito", "spada-lunga", "stocco",
                                           "arco-corto", "arco-corto-composito"],
                            "comeDaGuerra": "elfico"},
    },
    {
        "id": "gnomo", "nome": n("Gnome", "Gnomo"), "fonte": CORE,
        "caratteristiche": {"cos": 2, "car": 2, "for": -2},
        "tipo": "umanoide", "sottotipi": ["gnomo"], "taglia": "piccola", "velocita": 4,
        "sensi": {"visioneCrepuscolare": True},
        "lingue": {"iniziali": ["comune", "gnomesco", "silvano"],
                   "bonus": ["draconico", "nanico", "elfico", "gigante", "goblin", "orchesco"]},
        "tratti": [
            tratto("visione-crepuscolare", "Low-Light Vision", "Visione crepuscolare", "senso",
                   "Sees twice as far as a human in dim light."),
            ADDESTRAMENTO_DIFENSIVO,
            tratto("resistenza-alle-illusioni", "Illusion Resistance", "Resistenza alle illusioni", "difesa",
                   "+2 racial bonus on saves against illusion spells and effects.",
                   [mod("tiri-salvezza", 2, "razziale", "contro-illusioni")]),
            SENSI_ACUTI,
            tratto("ossessivo", "Obsessive", "Ossessivo", "abilita",
                   "+2 racial bonus on one Craft or Profession skill of your choice.",
                   [mod("artigianato-o-professione-a-scelta", 2, "razziale")]),
            tratto("magia-gnomesca", "Gnome Magic", "Magia gnomesca", "magia",
                   "+1 to the DC of illusion spells you cast. With Cha 11+, once per day each: dancing lights, ghost sound, prestidigitation, speak with animals (caster level = your level, DC 10 + spell level + Cha modifier).",
                   [mod("cd-illusioni-lanciate", 1, "nessuno"),
                    {"tipo": "capacita-magiche", "requisito": {"car": 11}, "usi": "1/giorno ciascuna",
                     "incantesimi": ["luci-danzanti", "suono-fantasma", "prestidigitazione", "parlare-con-gli-animali"],
                     "livelloIncantatore": "livello", "cd": "10 + livello incantesimo + modCar"}]),
            tratto("odio", "Hatred", "Odio", "attacco",
                   "+1 racial bonus on attack rolls against humanoids of the reptilian and goblinoid subtypes.",
                   [mod("attacco", 1, "razziale", "contro-sottotipo-rettile-o-goblinoide")]),
            tratto("familiarita-armi", "Weapon Familiarity", "Familiarità con le armi", "armi",
                   "Weapons with 'gnome' in the name count as martial."),
        ],
        "familiaritaArmi": {"competenze": [], "comeDaGuerra": "gnomesco"},
    },
    {
        "id": "mezzelfo", "nome": n("Half-Elf", "Mezzelfo"), "fonte": CORE,
        "caratteristiche": {"scelta": 2},
        "tipo": "umanoide", "sottotipi": ["umano", "elfo"], "taglia": "media", "velocita": 6,
        "sensi": {"visioneCrepuscolare": True},
        "lingue": {"iniziali": ["comune", "elfico"], "bonus": "qualsiasi-tranne-segrete"},
        "tratti": [
            tratto("visione-crepuscolare", "Low-Light Vision", "Visione crepuscolare", "senso",
                   "Sees twice as far as a human in dim light."),
            tratto("adattabilita", "Adaptability", "Adattabilità", "talento",
                   "Gains Skill Focus as a bonus feat at 1st level.",
                   [{"tipo": "talento-bonus", "talento": "abilita-focalizzata", "livello": 1}]),
            tratto("sangue-elfico", "Elf Blood", "Sangue elfico", "razza",
                   "Counts as both elf and human for any effect related to race."),
            IMMUNITA_ELFICHE,
            SENSI_ACUTI,
            tratto("multitalento", "Multitalented", "Multitalento", "classe",
                   "Chooses two favored classes at 1st level.",
                   [{"tipo": "regola", "id": "due-classi-preferite"}]),
        ],
    },
    {
        "id": "mezzorco", "nome": n("Half-Orc", "Mezzorco"), "fonte": CORE,
        "caratteristiche": {"scelta": 2},
        "tipo": "umanoide", "sottotipi": ["umano", "orco"], "taglia": "media", "velocita": 6,
        "sensi": {"scurovisione": 12},
        "lingue": {"iniziali": ["comune", "orchesco"],
                   "bonus": ["abissale", "draconico", "gigante", "gnoll", "goblin"]},
        "tratti": [
            tratto("scurovisione", "Darkvision", "Scurovisione", "senso",
                   "Sees in the dark up to 12 hexes (60 ft)."),
            tratto("minaccioso", "Intimidating", "Minaccioso", "abilita",
                   "+2 racial bonus on Intimidate checks.", [mod("intimidire", 2, "razziale")]),
            tratto("ferocia-orchesca", "Orc Ferocity", "Ferocia orchesca", "difesa",
                   "Once per day, when brought below 0 hit points but not killed, fights on for one more round as if disabled; then falls unconscious and starts dying unless healed above 0.",
                   [{"tipo": "regola", "id": "continua-un-round-sotto-zero", "usi": "1/giorno"}]),
            tratto("familiarita-armi", "Weapon Familiarity", "Familiarità con le armi", "armi",
                   "Proficient with greataxes and falchions; weapons with 'orc' in the name count as martial."),
            tratto("sangue-orchesco", "Orc Blood", "Sangue orchesco", "razza",
                   "Counts as both human and orc for any effect related to race."),
        ],
        "familiaritaArmi": {"competenze": ["ascia-bipenne", "falchion"], "comeDaGuerra": "orchesco"},
    },
    {
        "id": "halfling", "nome": n("Halfling", "Halfling"), "fonte": CORE,
        "caratteristiche": {"des": 2, "car": 2, "for": -2},
        "tipo": "umanoide", "sottotipi": ["halfling"], "taglia": "piccola", "velocita": 4,
        "sensi": {},
        "lingue": {"iniziali": ["comune", "halfling"], "bonus": ["nanico", "elfico", "gnomesco", "goblin"]},
        "tratti": [
            tratto("impavido", "Fearless", "Impavido", "difesa",
                   "+2 racial bonus on saves against fear; stacks with Halfling Luck.",
                   [mod("tiri-salvezza", 2, "razziale-cumulabile", "contro-paura")]),
            tratto("fortuna-halfling", "Halfling Luck", "Fortuna halfling", "difesa",
                   "+1 racial bonus on all saving throws.", [mod("tiri-salvezza", 1, "razziale")]),
            tratto("piede-sicuro", "Sure-Footed", "Piede sicuro", "abilita",
                   "+2 racial bonus on Acrobatics and Climb checks.",
                   [mod("acrobazia", 2, "razziale"), mod("scalare", 2, "razziale")]),
            tratto("familiarita-armi", "Weapon Familiarity", "Familiarità con le armi", "armi",
                   "Proficient with slings; weapons with 'halfling' in the name count as martial."),
            SENSI_ACUTI,
        ],
        "familiaritaArmi": {"competenze": ["fionda"], "comeDaGuerra": "halfling"},
    },
    {
        "id": "umano", "nome": n("Human", "Umano"), "fonte": CORE,
        "caratteristiche": {"scelta": 2},
        "tipo": "umanoide", "sottotipi": ["umano"], "taglia": "media", "velocita": 6,
        "sensi": {},
        "lingue": {"iniziali": ["comune"], "bonus": "qualsiasi-tranne-segrete"},
        "tratti": [
            tratto("talento-bonus", "Bonus Feat", "Talento bonus", "talento",
                   "Gains one extra feat at 1st level.",
                   [{"tipo": "talento-bonus", "talento": "a-scelta", "livello": 1}]),
            tratto("abile", "Skilled", "Abile", "abilita",
                   "Gains one extra skill rank at 1st level and at every new level.",
                   [{"tipo": "regola", "id": "grado-abilita-extra-per-livello", "valore": 1}]),
        ],
    },
]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    salva("regole.json", REGOLE)
    salva("abilita.json", ABILITA_JSON)
    salva("razze.json", RAZZE)
    print("regole, abilita, razze: ok")
