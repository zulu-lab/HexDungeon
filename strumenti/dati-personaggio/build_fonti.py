"""Fonti e copertura dei dati, per la Section 15 dell'OGL e per seguire i blocchi."""
from build_base import salva

FONTI = {
    "fonti": [
        {"id": "pf1-core", "titolo": "Pathfinder Roleplaying Game Core Rulebook",
         "section15": "Pathfinder Roleplaying Game Core Rulebook. © 2009, Paizo Publishing, LLC; Author: Jason Bulmahn, based on material by Jonathan Tweet, Monte Cook, and Skip Williams.",
         "letturaDa": ["d20pfsrd.com", "legacy.aonprd.com (PRD ufficiale Paizo)"], "dataLettura": "2026-12-17"},
    ],
    "esclusi": [
        "Talenti e opzioni di altri manuali Paizo (per esempio Following Step, Extra Ki, sottodomini, scuole elementali): entrano nei blocchi successivi",
        "Contenuti di terze parti presenti su d20pfsrd",
        "Product Identity di Paizo: divinità, luoghi, organizzazioni e personaggi di Golarion",
        "Contenuti di altri manuali Paizo mostrati sulle pagine delle classi base (capstone alternativi, scoperte arcane, addestramento avanzato nelle armi, indulgenze extra): entrano nei blocchi successivi",
    ],
    "blocchi": [
        {"n": 1, "contenuto": "Regole di creazione, 26 abilità, 7 razze base, 11 classi base (livelli 1-20), kit iniziali", "stato": "fatto"},
        {"n": 2, "contenuto": "Opzioni delle classi base: domini, scuole arcane, stirpi, poteri d'ira, talenti del ladro, compagni animali e famigli", "stato": "fatto"},
        {"n": 3, "contenuto": "Talenti del Core Rulebook", "stato": "fatto"},
        {"n": 4, "contenuto": "Equipaggiamento completo del Core Rulebook", "stato": "da fare"},
        {"n": 5, "contenuto": "Advanced Player's Guide: alchimista, cavaliere, inquisitore, oracolo, evocatore, strega; archetipi, talenti, tratti", "stato": "da fare"},
        {"n": 6, "contenuto": "Advanced Race Guide: altre razze, tratti alternativi, opzioni della classe preferita", "stato": "da fare"},
        {"n": 7, "contenuto": "Ultimate Magic e Ultimate Combat: magus, pistolero, ninja, samurai; archetipi e talenti", "stato": "da fare"},
        {"n": 8, "contenuto": "Advanced Class Guide: 10 classi ibride", "stato": "da fare"},
        {"n": 9, "contenuto": "Occult Adventures: 6 classi occulte", "stato": "da fare"},
        {"n": 10, "contenuto": "Pathfinder Unchained, Ultimate Intrigue, Ultimate Wilderness e altri manuali: classi rivedute, vigilante, shifter", "stato": "da fare"},
        {"n": 11, "contenuto": "Classi di prestigio Paizo, senza nomi di Golarion", "stato": "da fare"},
        {"n": "I-A", "contenuto": "Indice di tutti gli incantesimi del Core Rulebook: scuola e livello per classe", "stato": "fatto"},
        {"n": "I-B", "contenuto": "Statistiche ed effetti degli incantesimi scelti per l'MVP, verificati pagina per pagina (64; evocazioni in attesa del database mostri)", "stato": "fatto"},
        {"n": "I-C", "contenuto": "Statistiche ed effetti degli altri incantesimi del Core Rulebook; nomi italiani", "stato": "da fare"},
    ],
}

if __name__ == "__main__":
    salva("fonti.json", FONTI)
    print("fonti: ok")
