"""Italian free text and formulas -> English. translate.py fails if a string still looks Italian.
Formula variables: level, strMod, dexMod, conMod, intMod, wisMod, chaMod, hitDie, hitDice, score, classRanks."""

TEXT = {
    # formule
    "10 + livello incantesimo + modCar": "10 + spell level + chaMod",
    "2 + floor(livello / 2)": "2 + floor(level / 2)",
    "4 + modCar": "4 + chaMod", "4 + modCos": "4 + conMod", "bab + modSag": "bab + wisMod",
    "dadoVita / 2 + 1": "hitDie / 2 + 1", "floor((punteggio - 10) / 2)": "floor((score - 10) / 2)",
    "floor(livello * 3 / 4)": "floor(level * 3 / 4)", "floor(livello / 2)": "floor(level / 2)",
    "floor(livello / 2) + modCar": "floor(level / 2) + chaMod", "floor(livello / 3)": "floor(level / 3)",
    "gradiClasse + modInt, minimo 1": "classRanks + intMod, minimum 1", "livello - 3": "level - 3",
    "max(3, dadiVita)": "max(3, hitDice)", "modFor": "strMod",
    # usi e scale
    "+1 round ogni 3 livelli (max 6 round extra)": "+1 round per 3 levels (max 6 extra rounds)",
    "+6 esagoni di velocità": "+6 hexes of speed",
    "-(1d6 + 1 ogni 2 livelli, max +5)": "-(1d6 + 1 per 2 levels, max +5)",
    "1 + 1 ogni 4 livelli": "1 + 1 per 4 levels", "1 ogni 3 livelli": "1 per 3 levels",
    "1 ogni 3 livelli (max 5)": "1 per 3 levels (max 5)", "1 ogni 3 livelli (min 1, max 3)": "1 per 3 levels (min 1, max 3)",
    "1 per livello": "1 per level", "1/giorno": "1/day", "1/giorno ciascuna": "1/day each", "2/giorno": "2/day",
    "3/giorno": "3/day", "4/giorno": "4/day", "5/giorno": "5/day", "6/giorno": "6/day", "7/giorno": "7/day",
    "10 per livello (max 100)": "10 per level (max 100)", "1d4 + 1 ogni 3 livelli (max 8)": "1d4 + 1 per 3 levels (max 8)",
    "1d6 ogni 2 livelli": "1d6 per 2 levels", "2 + 1 ogni 6 livelli (max 5)": "2 + 1 per 6 levels (max 5)",
    "metà livello (max 10)": "half level (max 10)", "a volontà": "at will", "ogni round": "every round",
    "ogni round sul bersaglio scelto": "every round on the chosen target", "un tocco per livello": "one touch per level",
    "4 esagoni": "4 hexes", "6 esagoni": "6 hexes", "8 esagoni": "8 hexes", "10 esagoni": "10 hexes",
    "12 esagoni": "12 hexes", "14 esagoni": "14 hexes", "16 esagoni": "16 hexes", "18 esagoni": "18 hexes",
    "qualsiasi distanza": "any distance",
    # note sulle classi e regole
    "0 = solo incantesimi bonus da Carisma alto": "0 = only bonus spells from high Charisma",
    "0 = solo incantesimi bonus da Saggezza alta": "0 = only bonus spells from high Wisdom",
    "A ogni livello nella classe preferita si sceglie +1 PF o +1 grado di abilità":
        "Each level in the favored class grants +1 hp or +1 skill rank",
    "Con armatura, scudo o carico medio o pesante perde bonus alla CA, movimento veloce e raffica di colpi":
        "With armor, a shield or a medium or heavy load, loses the AC bonus, fast movement and flurry of blows",
    "In Nethrune i chierici servono un ideale (giustizia, guerra, conoscenza...) e non divinità con un nome: il Core Rulebook lo permette e così si evitano i nomi propri di Paizo.":
        "In Nethrune clerics serve an ideal (justice, war, knowledge...) rather than a named deity: the Core Rulebook allows it, and it avoids Paizo proper names.",
    "Lancia senza fallimento arcano in armatura leggera e con lo scudo": "Casts without arcane spell failure in light armor and with a shield",
    "Niente armature né scudi di metallo: in caso contrario niente incantesimi e capacità soprannaturali per 24 ore":
        "No metal armor or shields: otherwise no spells or supernatural abilities for 24 hours",
    "Limiti prima dei modificatori razziali": "Limits apply before racial modifiers",
    "Soglia per raggiungere ogni livello, dal 1° al 20°": "XP threshold to reach each level, 1st to 20th",
    "esagoni (1 = 5 piedi = 1,5 m)": "hexes (1 = 5 feet = 1.5 m)", "monete di rame (100 mr = 1 mo)": "copper pieces (100 cp = 1 gp)",
    "kit fisso per classe; l'oro avanzato resta all'eroe": "fixed kit per class; leftover gold stays with the hero",
    "massimo del dado vita": "maximum of the hit die",
    "un attacco in più per ogni 5 punti di BAB oltre +5, con -5 ciascuno": "one extra attack per 5 points of BAB beyond +5, each at a cumulative -5",
    "tutti i trucchetti (tranne le scuole opposte) + 3 incantesimi di 1° livello + modInt incantesimi di 1° livello":
        "all cantrips (except opposition schools) + 3 1st-level spells + intMod 1st-level spells",
    "Il ratto crudele, tra i compagni del ranger, ha le statistiche nel Bestiario: arriva con il database mostri":
        "The dire rat, a ranger companion, has its statistics in the Bestiary: it arrives with the monster database",
    "Gli incantesimi rimandano agli id di incantesimi.json; limite = restrizione del dominio": "Spells refer to ids in spells.json; limit = domain restriction",
    "tutte le Conoscenze": "all Knowledge skills", "una Conoscenza a scelta": "one Knowledge skill of choice",
    # forme selvatiche del druido
    "animale Piccolo o Medio": "Small or Medium animal",
    "anche animale Grande o Minuscolo, elementale Piccolo": "also Large or Tiny animal, Small elemental",
    "anche animale Enorme o Minuto, elementale Medio, vegetale Piccolo o Medio": "also Huge or Diminutive animal, Medium elemental, Small or Medium plant",
    "anche elementale o vegetale Grande": "also Large elemental or plant", "anche elementale o vegetale Enorme": "also Huge elemental or plant",
    # prerequisiti dei talenti
    "5 gradi in un'abilità di Artigianato o Professione": "5 ranks in a Craft or Profession skill",
    "competenza nell'arma scelta": "proficiency with the chosen weapon", "due talenti di critico qualsiasi": "any two critical feats",
    "livello del personaggio 7": "character level 7", "mago di 1° livello": "1st-level wizard",
    "poter ottenere un nuovo famiglio, allineamento compatibile, livello sufficiente": "ability to acquire a new familiar, compatible alignment, sufficient level",
    "saper lanciare incantesimi arcani": "ability to cast arcane spells",
    # stirpi e movimenti
    "volare 12 esagoni (media)": "fly 12 hexes (average)", "nuotare 12 esagoni": "swim 12 hexes", "scavare 6 esagoni": "burrow 6 hexes",
    "linea di 12 esagoni": "12-hex line", "cono di 6 esagoni": "6-hex cone", "nauseato 1d4 round": "nauseated 1d4 rounds",
    # incantesimi: forme, opzioni, regole
    "cono di 3 esagoni": "3-hex cone", "cono di 12 esagoni": "12-hex cone",
    "esplosione di 10 esagoni centrata su di te": "10-hex burst centered on you", "esplosione di 2 esagoni di raggio": "2-hex-radius burst",
    "propagazione di 2 esagoni di raggio": "2-hex-radius spread", "propagazione di 4 esagoni di raggio": "4-hex-radius spread",
    "quadrato di 2x2 esagoni o un oggetto": "2x2-hex square or one object",
    "accecato e stordito 1d4 round, poi stordito 1 round": "blinded and stunned 1d4 rounds, then stunned 1 round",
    "privo di sensi, accecato e stordito 2d4 round, poi accecato e stordito 1d4 round, poi stordito 1 round":
        "unconscious, blinded and stunned 2d4 rounds, then blinded and stunned 1d4 rounds, then stunned 1 round",
    "stordito 1 round": "stunned 1 round", "si muove verso di te e non fa altro": "moves toward you and does nothing else",
    "si allontana da te e non fa altro": "moves away from you and does nothing else", "cade prono": "falls prone",
    "lascia cadere ciò che tiene": "drops what it is holding", "non agisce": "takes no actions",
    "dai DV più bassi": "lowest HD first", "te o una creatura toccata": "you or a creature touched",
    "attacco, tiro salvezza o prova di abilità, scelto prima del tiro": "attack, saving throw or skill check, chosen before the roll",
    "fino al primo attacco entro il round successivo": "until the first attack before the end of the next round",
    "un solo light attivo; contrasta darkness di pari livello o inferiore": "only one light active; counters darkness of equal or lower level",
    "freccia d'acido": "acid arrow", "dardo d'acido": "acid dart", "sfera di fuoco": "sphere of fire", "uno o più raggi": "one or more rays",
    "arma di forza": "force weapon",
    "Indice del Core Rulebook con id dal nome inglese. scheda = completa per gli incantesimi dell'MVP (statistiche ed effetti verificati), indice per gli altri.":
        "Core Rulebook index with ids from the English name. entry = complete for MVP spells (statistics and effects verified), index for the others.",
    "Attacca ogni round il bersaglio scelto; cambiare bersaglio costa un'azione di movimento": "Attacks the chosen target every round; switching targets costs a move action",
    "Azione standard: manovra in combattimento o Artista della Fuga contro la CD dell'incantesimo": "Standard action: combat maneuver or Escape Artist against the spell DC",
    "Chi resta nell'area ripete il TS; un oggetto unto si lascia cadere se il portatore fallisce il TS Riflessi":
        "Creatures that stay in the area save again; a greased object is dropped if its wielder fails a Reflex save",
    "Chi vuole attaccare il bersaglio deve superare un TS Volontà o perde l'attacco e non può attaccarlo per la durata; finisce se il bersaglio attacca; le aree lo colpiscono comunque":
        "Anyone attacking the target must succeed on a Will save or lose the attack and cannot attack it for the duration; ends if the target attacks; area effects still affect it",
    "Con un'azione di movimento la sfera colpisce un nemico diverso; senza ordini resta sul bersaglio precedente":
        "As a move action the sphere strikes a different enemy; without orders it stays on the previous target",
    "Dissolve un effetto magico che riduce una caratteristica o cura 1d4 danni temporanei a una caratteristica":
        "Dispels a magical effect reducing an ability score or cures 1d4 temporary ability damage",
    "I non morti non subiscono danni ma con un TS Volontà fallito fuggono per 1d4 round + 1 per livello":
        "Undead take no damage but flee for 1d4 rounds + 1 per level on a failed Will save",
    "Il bersaglio a -1 PF o meno smette di morire; se subisce danni riprende a morire":
        "A target at -1 hp or below stops dying; if it takes damage it starts dying again",
    "Il bersaglio può ritentare il TS ogni round con un'azione di round completo": "The target can retry the save each round as a full-round action",
    "In esplorazione rivela oggetti magici e aure nella casella; la CD per riconoscere la scuola è 15 + livello":
        "While exploring, reveals magic items and auras in the cell; the DC to identify the school is 15 + level",
    "L'area è terreno difficile; attraversarla richiede una prova contro la CD": "The area is difficult terrain; crossing it requires a check against the DC",
    "Non può agire ma non è indifeso; ogni round può ritentare il TS con un'azione di round completo":
        "Cannot act but is not helpless; can retry the save each round as a full-round action",
    "Prova automatica per notare le trappole entro 2 esagoni": "Automatic check to notice traps within 2 hexes",
    "Prova di livello dell'incantatore +10 contro la CD della serratura (semplice 20, media 25, buona 30, eccellente 40)":
        "Caster level check +10 against the lock DC (simple 20, average 25, good 30, superior 40)",
    "Resistenza a un tipo di energia scelto": "Resistance to one chosen energy type",
    "Sui non morti cura invece di danneggiare": "Heals undead instead of harming them",
    "Sui non morti infligge danni, Volontà dimezza": "Damages undead instead, Will half",
    "Taglia Grande: armi da mischia di un passo più forti, portata 2 esagoni": "Large size: melee weapons one step stronger, reach 2 hexes",
    "Termina se il bersaglio attacca direttamente una creatura": "Ends if the target directly attacks a creature",
    "Un attacco che colpisce sceglie a caso tra te e le immagini; un'immagine colpita svanisce": "A hit picks at random between you and the images; an image that is hit vanishes",
    "Un colpo o un'azione standard di un alleato lo sveglia": "A hit or an ally's standard action wakes it",
    # fonti e piano dei blocchi
    "da fare": "to do", "Talenti del Core Rulebook": "Core Rulebook feats", "Equipaggiamento completo del Core Rulebook": "Complete Core Rulebook equipment",
    "Regole di creazione, 26 abilità, 7 razze base, 11 classi base (livelli 1-20), kit iniziali": "Creation rules, 26 skills, 7 core races, 11 core classes (levels 1-20), starting kits",
    "Opzioni delle classi base: domini, scuole arcane, stirpi, poteri d'ira, talenti del ladro, compagni animali e famigli":
        "Core class options: domains, arcane schools, bloodlines, rage powers, rogue talents, animal companions and familiars",
    "Advanced Player's Guide: alchimista, cavaliere, inquisitore, oracolo, evocatore, strega; archetipi, talenti, tratti":
        "Advanced Player's Guide: alchemist, cavalier, inquisitor, oracle, summoner, witch; archetypes, feats, traits",
    "Advanced Race Guide: altre razze, tratti alternativi, opzioni della classe preferita": "Advanced Race Guide: more races, alternate traits, favored class options",
    "Ultimate Magic e Ultimate Combat: magus, pistolero, ninja, samurai; archetipi e talenti": "Ultimate Magic and Ultimate Combat: magus, gunslinger, ninja, samurai; archetypes and feats",
    "Advanced Class Guide: 10 classi ibride": "Advanced Class Guide: 10 hybrid classes", "Occult Adventures: 6 classi occulte": "Occult Adventures: 6 occult classes",
    "Pathfinder Unchained, Ultimate Intrigue, Ultimate Wilderness e altri manuali: classi rivedute, vigilante, shifter":
        "Pathfinder Unchained, Ultimate Intrigue, Ultimate Wilderness and other books: revised classes, vigilante, shifter",
    "Classi di prestigio Paizo, senza nomi di Golarion": "Paizo prestige classes, without Golarion names",
    "Indice di tutti gli incantesimi del Core Rulebook: scuola e livello per classe": "Index of all Core Rulebook spells: school and level per class",
    "Statistiche ed effetti degli incantesimi scelti per l'MVP, verificati pagina per pagina (64; evocazioni in attesa del database mostri)":
        "Statistics and effects of the spells chosen for the MVP, checked page by page (64; summons wait for the monster database)",
    "Statistiche ed effetti degli altri incantesimi del Core Rulebook; nomi italiani": "Statistics and effects of the other Core Rulebook spells; Italian names",
    # testi residui
    "Contenuti di altri manuali Paizo mostrati sulle pagine delle classi base (capstone alternativi, scoperte arcane, addestramento avanzato nelle armi, indulgenze extra): entrano nei blocchi successivi":
        "Content from other Paizo books shown on the core class pages (alternate capstones, arcane discoveries, advanced weapon training, extra indulgences): comes in later blocks",
    "Contenuti di terze parti presenti su d20pfsrd": "Third-party content on d20pfsrd",
    "Product Identity di Paizo: divinità, luoghi, organizzazioni e personaggi di Golarion": "Paizo Product Identity: Golarion deities, places, organizations and characters",
    "Talenti e opzioni di altri manuali Paizo (per esempio Following Step, Extra Ki, sottodomini, scuole elementali): entrano nei blocchi successivi":
        "Feats and options from other Paizo books (for example Following Step, Extra Ki, subdomains, elemental schools): come in later blocks",
    "legacy.aonprd.com (PRD ufficiale Paizo)": "legacy.aonprd.com (official Paizo PRD)",
    "ira 6 round al giorno": "rage 6 rounds per day", "trattenere il respiro": "hold breath",
    "resistenza-agli-incantesimi (livello del padrone + 5)": "spell-resistance (master level + 5)",
    "scrutare-sul-famiglio (1/giorno)": "scry-on-familiar (1/day)",
    "porta, scrigno o cassa": "door, chest or box",
    "visione-crepuscolare (potere o tratto razziale)": "low-light-vision (rage power or racial trait)",
    "entro un passo dall'allineamento dell'ideale servito": "within one step of the alignment of the ideal served",
}
