"""Blocco 1, parte 3: equipaggiamento usato nei kit e kit iniziali per le 11 classi.
Statistiche del Core Rulebook (taglia Media); per la taglia Piccola il motore usa regole.dannoArmiPiccole
e dimezza il peso di armi e armature. Costi in monete di rame (100 mr = 1 mo)."""
from build_base import n, salva, CORE

MO, MA = 100, 10  # mr per moneta d'oro e d'argento


def arma(i, en, it, tipo, impugnatura, costo, danno, critico, incremento, peso, tipo_danno, gruppi, speciale=None, quantita=1):
    a = {"id": i, "nome": n(en, it), "categoria": "arma", "fonte": CORE, "tipo": tipo, "impugnatura": impugnatura,
         "costoMr": costo, "danno": danno, "critico": critico, "pesoLb": peso, "tipoDanno": tipo_danno,
         "gruppi": gruppi}
    if incremento:
        a["incremento"] = incremento
    if speciale:
        a["speciale"] = speciale
    return a


def armatura(i, en, it, cat, costo, bonus, des_max, penalita, fallimento, peso):
    return {"id": i, "nome": n(en, it), "categoria": "armatura" if cat != "scudo" else "scudo", "fonte": CORE,
            "tipo": cat, "costoMr": costo, "bonusCa": bonus, "desMax": des_max, "penalitaArmatura": penalita,
            "fallimentoArcano": fallimento, "pesoLb": peso}


def oggetto(i, en, it, costo, peso, testo=None, effetti=None, quantita=1):
    o = {"id": i, "nome": n(en, it), "categoria": "oggetto", "fonte": CORE, "costoMr": costo, "pesoLb": peso}
    if quantita != 1:
        o["quantitaPerAcquisto"] = quantita
    if testo:
        o["testo"] = testo
    if effetti:
        o["effetti"] = effetti
    return o


C = lambda da, x: {"da": da, "x": x}

EQUIPAGGIAMENTO = [
    # Armi semplici
    arma("pugnale", "Dagger", "Pugnale", "semplice", "leggera", 2 * MO, "1d4", C(19, 2), 2, 1, ["perforante", "tagliente"], ["lame-leggere", "da-lancio"]),
    arma("randello", "Club", "Randello", "semplice", "a-una-mano", 0, "1d6", C(20, 2), 2, 3, ["contundente"], ["martelli", "da-lancio"]),
    arma("mazza-pesante", "Heavy mace", "Mazza pesante", "semplice", "a-una-mano", 12 * MO, "1d8", C(20, 2), None, 8, ["contundente"], ["martelli"]),
    arma("bastone-ferrato", "Quarterstaff", "Bastone ferrato", "semplice", "a-due-mani", 0, "1d6/1d6", C(20, 2), None, 4, ["contundente"], ["doppie", "monaco"], ["doppia", "monaco"]),
    arma("giavellotto", "Javelin", "Giavellotto", "semplice", "a-distanza", 1 * MO, "1d6", C(20, 2), 6, 2, ["perforante"], ["lance", "da-lancio"]),
    arma("balestra-leggera", "Light crossbow", "Balestra leggera", "semplice", "a-distanza", 35 * MO, "1d8", C(19, 2), 16, 4, ["perforante"], ["balestre"]),
    arma("fionda", "Sling", "Fionda", "semplice", "a-distanza", 0, "1d4", C(20, 2), 10, 0, ["contundente"], ["da-lancio"]),
    # Armi da guerra
    arma("spada-corta", "Short sword", "Spada corta", "da-guerra", "leggera", 10 * MO, "1d6", C(19, 2), None, 2, ["perforante"], ["lame-leggere"]),
    arma("scimitarra", "Scimitar", "Scimitarra", "da-guerra", "a-una-mano", 15 * MO, "1d6", C(18, 2), None, 4, ["tagliente"], ["lame-pesanti"]),
    arma("spada-lunga", "Longsword", "Spada lunga", "da-guerra", "a-una-mano", 15 * MO, "1d8", C(19, 2), None, 4, ["tagliente"], ["lame-pesanti"]),
    arma("stocco", "Rapier", "Stocco", "da-guerra", "a-una-mano", 20 * MO, "1d6", C(18, 2), None, 2, ["perforante"], ["lame-leggere"], ["accuratezza"]),
    arma("ascia-bipenne", "Greataxe", "Ascia bipenne", "da-guerra", "a-due-mani", 20 * MO, "1d12", C(20, 3), None, 12, ["tagliente"], ["asce"]),
    arma("arco-corto", "Shortbow", "Arco corto", "da-guerra", "a-distanza", 30 * MO, "1d6", C(20, 3), 12, 2, ["perforante"], ["archi"]),
    arma("arco-lungo", "Longbow", "Arco lungo", "da-guerra", "a-distanza", 75 * MO, "1d8", C(20, 3), 20, 3, ["perforante"], ["archi"]),
    # Munizioni
    oggetto("dardi-da-balestra", "Crossbow bolts (10)", "Dardi da balestra (10)", 1 * MO, 1, quantita=10),
    oggetto("frecce", "Arrows (20)", "Frecce (20)", 1 * MO, 3, quantita=20),
    oggetto("proiettili-da-fionda", "Sling bullets (10)", "Proiettili da fionda (10)", 1 * MA, 5, quantita=10),
    # Armature e scudi
    armatura("armatura-di-cuoio", "Leather armor", "Armatura di cuoio", "leggera", 10 * MO, 2, 6, 0, 10, 15),
    armatura("armatura-di-cuoio-borchiato", "Studded leather", "Armatura di cuoio borchiato", "leggera", 25 * MO, 3, 5, -1, 15, 20),
    armatura("armatura-di-pelle", "Hide armor", "Armatura di pelle", "media", 15 * MO, 4, 4, -3, 20, 25),
    armatura("corazza-a-scaglie", "Scale mail", "Corazza a scaglie", "media", 50 * MO, 5, 3, -4, 25, 30),
    armatura("scudo-leggero-di-legno", "Light wooden shield", "Scudo leggero di legno", "scudo", 3 * MO, 1, None, -1, 5, 5),
    armatura("scudo-pesante-di-legno", "Heavy wooden shield", "Scudo pesante di legno", "scudo", 7 * MO, 2, None, -2, 15, 10),
    armatura("scudo-pesante-di-metallo", "Heavy steel shield", "Scudo pesante di metallo", "scudo", 20 * MO, 2, None, -2, 15, 15),
    # Oggetti
    oggetto("zaino", "Backpack", "Zaino", 2 * MO, 2),
    oggetto("giaciglio", "Bedroll", "Giaciglio", 1 * MA, 5),
    oggetto("acciarino", "Flint and steel", "Acciarino", 1 * MO, 0),
    oggetto("torcia", "Torch", "Torcia", 1, 1, "Burns for 1 hour: normal light in 4 hexes, dim light 4 hexes beyond."),
    oggetto("razioni-da-viaggio", "Trail rations (1 day)", "Razioni da viaggio (1 giorno)", 5 * MA, 1),
    oggetto("otre", "Waterskin", "Otre", 1 * MO, 4),
    oggetto("borsa-da-cintura", "Belt pouch", "Borsa da cintura", 1 * MO, 0.5),
    oggetto("borsa-per-componenti", "Spell component pouch", "Borsa per componenti", 5 * MO, 2,
            "Holds the material components without a listed cost."),
    oggetto("simbolo-sacro-di-legno", "Wooden holy symbol", "Simbolo sacro di legno", 1 * MO, 0,
            "Divine focus of the ideal served."),
    oggetto("attrezzi-da-scasso", "Thieves' tools", "Attrezzi da scasso", 30 * MO, 1,
            "Needed for Disable Device without the -2 penalty for improvised tools."),
    oggetto("strumento-musicale", "Musical instrument (common)", "Strumento musicale comune", 5 * MO, 3),
    oggetto("libro-degli-incantesimi", "Spellbook", "Libro degli incantesimi", 15 * MO, 3,
            "Holds the wizard's spells; every wizard starts with one for free."),
    oggetto("pozione-cura-ferite-leggere", "Potion of cure light wounds", "Pozione di cura ferite leggere", 50 * MO, 0,
            "Drinking it heals 1d8+1 hit points.", [{"tipo": "cura", "dadi": "1d8+1"}]),
]

# Dotazione comune a tutti i kit
BASE = [("zaino", 1), ("giaciglio", 1), ("acciarino", 1), ("torcia", 5), ("razioni-da-viaggio", 5),
        ("otre", 1), ("borsa-da-cintura", 1)]


def kit(classe, armi, armatura=None, scudo=None, altro=(), gratuiti=()):
    return {"classe": classe, "armi": [{"id": i, "quantita": q} for i, q in armi],
            "armatura": armatura, "scudo": scudo,
            "oggetti": [{"id": i, "quantita": q} for i, q in list(altro) + BASE],
            "gratuiti": [{"id": i, "quantita": q} for i, q in gratuiti]}


POZIONE = ("pozione-cura-ferite-leggere", 1)

KIT = [
    kit("barbaro", [("ascia-bipenne", 1), ("giavellotto", 3)], "armatura-di-pelle", altro=[POZIONE]),
    kit("bardo", [("stocco", 1), ("pugnale", 1), ("arco-corto", 1)], "armatura-di-cuoio-borchiato",
        altro=[("frecce", 1), ("strumento-musicale", 1), ("borsa-per-componenti", 1)]),
    kit("chierico", [("mazza-pesante", 1), ("balestra-leggera", 1)], "corazza-a-scaglie", "scudo-pesante-di-legno",
        altro=[("dardi-da-balestra", 1), ("simbolo-sacro-di-legno", 1), ("borsa-per-componenti", 1)]),
    kit("druido", [("scimitarra", 1), ("fionda", 1)], "armatura-di-pelle", "scudo-leggero-di-legno",
        altro=[("proiettili-da-fionda", 1), ("borsa-per-componenti", 1)]),
    kit("guerriero", [("spada-lunga", 1), ("balestra-leggera", 1)], "corazza-a-scaglie", "scudo-pesante-di-legno",
        altro=[("dardi-da-balestra", 1), POZIONE]),
    kit("monaco", [("bastone-ferrato", 1), ("fionda", 1)], altro=[("proiettili-da-fionda", 1)]),
    kit("paladino", [("spada-lunga", 1), ("giavellotto", 3)], "corazza-a-scaglie", "scudo-pesante-di-metallo",
        altro=[("simbolo-sacro-di-legno", 1), POZIONE]),
    kit("ranger", [("arco-lungo", 1), ("spada-corta", 1)], "armatura-di-cuoio-borchiato",
        altro=[("frecce", 2), POZIONE]),
    kit("ladro", [("spada-corta", 1), ("arco-corto", 1), ("pugnale", 2)], "armatura-di-cuoio",
        altro=[("frecce", 1), ("attrezzi-da-scasso", 1)]),
    kit("stregone", [("balestra-leggera", 1), ("pugnale", 1), ("bastone-ferrato", 1)],
        altro=[("dardi-da-balestra", 1)]),
    kit("mago", [("bastone-ferrato", 1), ("balestra-leggera", 1), ("pugnale", 1)],
        altro=[("dardi-da-balestra", 1), ("borsa-per-componenti", 1)], gratuiti=[("libro-degli-incantesimi", 1)]),
]


def costo_kit(k, prezzi):
    voci = k["armi"] + k["oggetti"]
    totale = sum(prezzi[v["id"]] * v["quantita"] for v in voci)
    for pezzo in (k["armatura"], k["scudo"]):
        if pezzo:
            totale += prezzi[pezzo]
    return totale


if __name__ == "__main__":
    import json, os
    prezzi = {e["id"]: e["costoMr"] for e in EQUIPAGGIAMENTO}
    classi = {c["id"]: c for c in json.load(open(os.path.join(os.path.dirname(__file__), "dati", "classi.json")))}
    for k in KIT:
        tot = costo_kit(k, prezzi)
        media = classi[k["classe"]]["ricchezzaIniziale"]["mediaMo"] * MO
        k["costoMr"] = tot
        k["oroAvanzatoMr"] = media - tot
    salva("equipaggiamento.json", EQUIPAGGIAMENTO)
    salva("kit.json", KIT)
    print("equipaggiamento e kit: ok")
