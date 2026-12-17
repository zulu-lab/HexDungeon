"""Incantesimi, parte B: schede complete degli incantesimi scelti per l'MVP, controllate una per una sulle
pagine di d20pfsrd (17-12-2026). Gittate e aree in esagoni (1 esagono = 5 piedi). Come deciso per l'MVP,
gli incantesimi ad area colpiscono un numero fisso di bersagli; la forma originale resta in formaOriginale
per la mappa tattica della v2. Testi brevi in inglese, riscritti."""

TOCCO = {"tipo": "contatto"}
PERSONALE = {"tipo": "personale"}
VICINA = {"tipo": "vicina", "base": 5, "ogniDueLivelli": 1}
MEDIA = {"tipo": "media", "base": 20, "perLivello": 2}
LUNGA = {"tipo": "lunga", "base": 80, "perLivello": 8}


def fissa(esagoni):
    return {"tipo": "fissa", "esagoni": esagoni}


def dur(unita, valore=1, per_livello=False, congedabile=False, **extra):
    d = {"unita": unita, "valore": valore}
    if per_livello:
        d["perLivello"] = True
    if congedabile:
        d["congedabile"] = True
    d.update(extra)
    return d


ISTANTANEA = {"unita": "istantanea"}


def ts(tipo, esito, innocuo=False):
    t = {"tipo": tipo, "esito": esito}
    if innocuo:
        t["innocuo"] = True
    return t


def mod(a, valore, tipo_bonus, **extra):
    return {"tipo": "modificatore", "a": a, "valore": valore, "tipoBonus": tipo_bonus, **extra}


def cond(i, **extra):
    return {"tipo": "condizione", "id": i, **extra}


def regola(i, testo=None, **extra):
    r = {"tipo": "regola", "id": i, **extra}
    if testo:
        r["testo"] = testo
    return r


def inc(i, lancio="standard", componenti=("V", "S"), gittata=TOCCO, bersagli=None, durata=ISTANTANEA,
        tiro=None, ri=False, effetti=(), testo="", descrittori=(), sottoscuola=None, **extra):
    d = {"lancio": lancio, "componenti": list(componenti), "gittata": gittata,
         "bersagli": bersagli or {"tipo": "creatura", "numero": 1}, "durata": durata,
         "tiroSalvezza": tiro, "resistenzaIncantesimi": ri, "effetti": list(effetti), "testo": testo,
         "descrittori": list(descrittori)}
    if sottoscuola:
        d["sottoscuola"] = sottoscuola
    d.update(extra)
    DETTAGLI[i] = d


DETTAGLI = {}
UNO_TOCCATO = {"tipo": "creatura", "numero": 1}
TE = {"tipo": "te"}

# ------------------------------------------------------------------ gruppo 1
inc("guidance", componenti=("V", "S"), durata=dur("minuti", 1, scaricabile=True), tiro=ts("volonta", "nega", True), ri=True,
    effetti=[mod("tiro-a-scelta", 1, "competenza", usi=1, nota="attacco, tiro salvezza o prova di abilità, scelto prima del tiro")],
    testo="+1 competence bonus on one attack roll, saving throw or skill check within 1 minute.")
inc("resistance", componenti=("V", "S", "M/FD"), durata=dur("minuti", 1), tiro=ts("volonta", "nega", True), ri=True,
    effetti=[mod("tiri-salvezza", 1, "resistenza")], testo="+1 resistance bonus on saving throws for 1 minute.")
inc("stabilize", gittata=VICINA, bersagli={"tipo": "creatura", "numero": 1, "filtro": "vivente-sotto-0-pf"},
    tiro=ts("volonta", "nega", True), ri=True, sottoscuola="guarigione",
    effetti=[regola("stabilizza", "Il bersaglio a -1 PF o meno smette di morire; se subisce danni riprende a morire")],
    testo="A dying creature stops losing hit points.")
inc("light", componenti=("V", "M/FD"), bersagli={"tipo": "oggetto", "numero": 1}, durata=dur("minuti", 10, True),
    descrittori=["luce"], effetti=[regola("luce", raggio=4, raggioPenombra=4, nota="un solo light attivo; contrasta darkness di pari livello o inferiore")],
    testo="An object sheds normal light in 4 hexes and raises the light one step for 4 more.")
inc("detect-magic", gittata=fissa(12), bersagli={"tipo": "area", "formaOriginale": "cono di 12 esagoni"},
    durata=dur("concentrazione", 1, True, congedabile=True, unitaMassima="minuti"),
    effetti=[regola("individua-magia", "In esplorazione rivela oggetti magici e aure nella casella; la CD per riconoscere la scuola è 15 + livello")],
    testo="Senses magic auras nearby: presence, number and strength over three rounds.")
inc("virtue", componenti=("V", "S", "FD"), durata=dur("minuti", 1), ri=True,
    effetti=[{"tipo": "pf-temporanei", "valore": 1}], testo="The target gains 1 temporary hit point for 1 minute.")
inc("bless", componenti=("V", "S", "FD"), gittata=fissa(10),
    bersagli={"tipo": "area", "chi": "alleati", "numero": "tutti", "formaOriginale": "esplosione di 10 esagoni centrata su di te"},
    durata=dur("minuti", 1, True), ri=True, sottoscuola="compulsione", descrittori=["influenza-mentale"],
    effetti=[mod("attacco", 1, "morale"), mod("tiri-salvezza", 1, "morale", quando="contro-paura"), regola("contrasta", incantesimo="bane")],
    testo="You and your allies gain +1 morale on attack rolls and on saves against fear.")
inc("bane", componenti=("V", "S", "FD"), gittata=fissa(10),
    bersagli={"tipo": "area", "chi": "nemici", "numero": "tutti", "formaOriginale": "esplosione di 10 esagoni centrata su di te"},
    durata=dur("minuti", 1, True), tiro=ts("volonta", "nega"), ri=True, sottoscuola="compulsione",
    descrittori=["emozione", "paura", "influenza-mentale"],
    effetti=[mod("attacco", -1, "penalita"), mod("tiri-salvezza", -1, "penalita", quando="contro-paura"), regola("contrasta", incantesimo="bless")],
    testo="Enemies that fail a Will save take -1 on attack rolls and on saves against fear.")
inc("cure-light-wounds", tiro=ts("volonta", "dimezza", True), ri=True, sottoscuola="guarigione",
    effetti=[{"tipo": "cura", "dadi": "1d8", "perLivello": 1, "maxBonus": 5}, regola("inverte-su-non-morti", "Sui non morti infligge danni, Volontà dimezza")],
    testo="Heals 1d8 + caster level (max +5); damages undead instead.")
inc("inflict-light-wounds", tiro=ts("volonta", "dimezza"), ri=True,
    effetti=[{"tipo": "danno", "dadi": "1d8", "perLivello": 1, "maxBonus": 5, "tipoDanno": "energia-negativa", "attacco": "contatto-in-mischia"},
             regola("inverte-su-non-morti", "Sui non morti cura invece di danneggiare")],
    testo="Melee touch: 1d8 + caster level (max +5) negative energy damage; heals undead.")
inc("divine-favor", componenti=("V", "S", "FD"), gittata=PERSONALE, bersagli=TE, durata=dur("minuti", 1),
    effetti=[mod("attacco", "1 ogni 3 livelli (min 1, max 3)", "fortuna"), mod("danni-armi", "1 ogni 3 livelli (min 1, max 3)", "fortuna")],
    testo="+1 luck bonus on attack and weapon damage rolls per 3 caster levels (max +3).")
inc("shield-of-faith", componenti=("V", "S", "M"), durata=dur("minuti", 1, True), tiro=ts("volonta", "nega", True), ri=True,
    effetti=[mod("ca", "2 + 1 ogni 6 livelli (max 5)", "deviazione")],
    testo="+2 deflection bonus to AC, +1 every 6 caster levels (max +5).")
inc("command", componenti=("V",), gittata=VICINA, bersagli={"tipo": "creatura", "numero": 1, "filtro": "vivente"},
    durata=dur("round", 1), tiro=ts("volonta", "nega"), ri=True, sottoscuola="compulsione",
    descrittori=["dipendente-dal-linguaggio", "influenza-mentale"],
    effetti=[regola("comando", opzioni={"avvicinati": "si muove verso di te e non fa altro", "fuggi": "si allontana da te e non fa altro",
                                         "lascia": "lascia cadere ciò che tiene", "cadi": "cade prono", "fermati": "non agisce"})],
    testo="One creature obeys a one-word command for 1 round: approach, flee, drop, fall or halt.")
inc("doom", componenti=("V", "S", "FD"), gittata=MEDIA, bersagli={"tipo": "creatura", "numero": 1, "filtro": "vivente"},
    durata=dur("minuti", 1, True), tiro=ts("volonta", "nega"), ri=True, descrittori=["emozione", "paura", "influenza-mentale"],
    effetti=[cond("scosso")], testo="One creature is shaken (-2 on attacks, saves and checks).")
inc("protection-from-evil", componenti=("V", "S", "M/FD"), durata=dur("minuti", 1, True, congedabile=True),
    tiro=ts("volonta", "nega", True), ri=False, descrittori=["bene"],
    effetti=[mod("ca", 2, "deviazione", quando="contro-creature-malvagie"), mod("tiri-salvezza", 2, "resistenza", quando="contro-creature-malvagie"),
             regola("protezione-dal-controllo-mentale"), regola("respinge-evocati-malvagi")],
    testo="+2 deflection AC and +2 resistance on saves against evil creatures; blocks mental control and evil summoned creatures.")
inc("sanctuary", componenti=("V", "S", "FD"), durata=dur("round", 1, True), tiro=ts("volonta", "nega"), ri=False,
    effetti=[regola("santuario", "Chi vuole attaccare il bersaglio deve superare un TS Volontà o perde l'attacco e non può attaccarlo per la durata; finisce se il bersaglio attacca; le aree lo colpiscono comunque")],
    testo="Foes must pass a Will save to attack the warded creature; ends if it attacks.")
inc("remove-fear", gittata=VICINA, bersagli={"tipo": "creature", "numero": "1 + 1 ogni 4 livelli"},
    durata=dur("minuti", 10), tiro=ts("volonta", "nega", True), ri=True,
    effetti=[mod("tiri-salvezza", 4, "morale", quando="contro-paura"), regola("sopprime-paura"), regola("contrasta", incantesimo="cause-fear")],
    testo="+4 morale on saves against fear; suppresses active fear effects.")
inc("cure-moderate-wounds", tiro=ts("volonta", "dimezza", True), ri=True, sottoscuola="guarigione",
    effetti=[{"tipo": "cura", "dadi": "2d8", "perLivello": 1, "maxBonus": 10}, regola("inverte-su-non-morti", "Sui non morti infligge danni, Volontà dimezza")],
    testo="Heals 2d8 + caster level (max +10); damages undead instead.")
inc("inflict-moderate-wounds", tiro=ts("volonta", "dimezza"), ri=True,
    effetti=[{"tipo": "danno", "dadi": "2d8", "perLivello": 1, "maxBonus": 10, "tipoDanno": "energia-negativa", "attacco": "contatto-in-mischia"},
             regola("inverte-su-non-morti", "Sui non morti cura invece di danneggiare")],
    testo="Melee touch: 2d8 + caster level (max +10) negative energy damage; heals undead.")
inc("bulls-strength", componenti=("V", "S", "M/FD"), durata=dur("minuti", 1, True), tiro=ts("volonta", "nega", True), ri=True,
    effetti=[mod("for", 4, "potenziamento")], testo="+4 enhancement bonus to Strength.")
inc("bears-endurance", componenti=("V", "S", "M/FD"), durata=dur("minuti", 1, True), tiro=ts("volonta", "nega", True), ri=True,
    effetti=[mod("cos", 4, "potenziamento")], testo="+4 enhancement bonus to Constitution.")

# ------------------------------------------------------------------ gruppo 2
# Bersagli fissi per le aree (regola MVP): propagazione o esplosione di 2 esagoni di raggio = 3 bersagli;
# cono di 3 esagoni o quadrato di 2x2 esagoni = 2 bersagli; le aree che scelgono solo alleati o nemici li prendono tutti.
def area(numero, forma, chi="nemici"):
    return {"tipo": "area", "chi": chi, "numero": numero, "formaOriginale": forma}


def danno(dadi, tipo, **extra):
    return {"tipo": "danno", "dadi": dadi, "tipoDanno": tipo, **extra}


inc("hold-person", componenti=("V", "S", "F/FD"), gittata=MEDIA, bersagli={"tipo": "creatura", "numero": 1, "filtro": "umanoide"},
    durata=dur("round", 1, True, congedabile=True), tiro=ts("volonta", "nega"), ri=True, sottoscuola="compulsione",
    descrittori=["influenza-mentale"], effetti=[cond("paralizzato"), regola("nuovo-ts-ogni-round", "Il bersaglio può ritentare il TS ogni round con un'azione di round completo")],
    testo="One humanoid is paralyzed; it can retry the save each round as a full-round action.")
inc("spiritual-weapon", componenti=("V", "S", "FD"), gittata=MEDIA, bersagli={"tipo": "effetto", "nome": "arma di forza"},
    durata=dur("round", 1, True, congedabile=True), ri=True, descrittori=["forza"],
    effetti=[danno("1d8", "forza", bonus="1 ogni 3 livelli (max 5)", attacco="bab + modSag", ripetuto="ogni round"),
             regola("arma-spirituale", "Attacca ogni round il bersaglio scelto; cambiare bersaglio costa un'azione di movimento")],
    testo="A force weapon attacks a foe every round (your BAB + Wis) for 1d8 + 1 per 3 levels.")
inc("sound-burst", componenti=("V", "S", "F/FD"), gittata=VICINA, bersagli=area(3, "propagazione di 2 esagoni di raggio"),
    tiro=ts("tempra", "parziale"), ri=True, descrittori=["sonoro"],
    effetti=[danno("1d8", "sonoro"), cond("stordito", durata=dur("round", 1), soloSeFallisceTs=True)],
    testo="1d8 sonic damage; creatures that fail a Fortitude save are stunned for 1 round.")
inc("aid", componenti=("V", "S", "FD"), bersagli={"tipo": "creatura", "numero": 1, "filtro": "vivente"}, durata=dur("minuti", 1, True),
    ri=True, sottoscuola="compulsione", descrittori=["influenza-mentale"],
    effetti=[mod("attacco", 1, "morale"), mod("tiri-salvezza", 1, "morale", quando="contro-paura"),
             {"tipo": "pf-temporanei", "dadi": "1d8", "perLivello": 1, "maxBonus": 10}],
    testo="+1 morale on attacks and saves against fear, plus 1d8 + caster level temporary hp (max +10).")
inc("restoration-lesser", lancio="3-round", tiro=ts("volonta", "nega", True), ri=True, sottoscuola="guarigione",
    effetti=[regola("ripristina-caratteristica", "Dissolve un effetto magico che riduce una caratteristica o cura 1d4 danni temporanei a una caratteristica"),
             regola("rimuove-affaticamento", "Rimuove affaticato; esausto diventa affaticato")],
    testo="Removes a magical ability penalty or 1d4 ability damage, and eases fatigue.")
inc("find-traps", gittata=PERSONALE, bersagli=TE, durata=dur("minuti", 1, True),
    effetti=[mod("percezione", "metà livello (max 10)", "intuizione", quando="trovare-trappole"),
             regola("prova-automatica-trappole", "Prova automatica per notare le trappole entro 2 esagoni")],
    testo="Insight bonus on Perception to find traps (half caster level, max +10) and automatic checks within 2 hexes.")
inc("resist-energy", componenti=("V", "S", "FD"), durata=dur("minuti", 10, True), tiro=ts("tempra", "nega", True), ri=True,
    effetti=[regola("resistenza-energia", "Resistenza a un tipo di energia scelto", valori={"1": 10, "7": 20, "11": 30})],
    testo="Resistance 10 to one energy type (20 at 7th level, 30 at 11th).")
inc("delay-poison", componenti=("V", "S", "FD"), durata=dur("ore", 1, True), tiro=ts("tempra", "nega", True), ri=True,
    sottoscuola="guarigione", effetti=[{"tipo": "immunita", "a": "veleno", "temporanea": True}],
    testo="The target ignores poison for the duration; damage already done stays.")
inc("acid-splash", gittata=VICINA, bersagli={"tipo": "effetto", "nome": "dardo d'acido"}, sottoscuola="creazione", descrittori=["acido"],
    effetti=[danno("1d3", "acido", attacco="contatto-a-distanza")], testo="Ranged touch: 1d3 acid damage.")
inc("ray-of-frost", gittata=VICINA, bersagli={"tipo": "effetto", "nome": "raggio"}, ri=True, descrittori=["freddo"],
    effetti=[danno("1d3", "freddo", attacco="contatto-a-distanza")], testo="Ranged touch: 1d3 cold damage.")
inc("daze", componenti=("V", "S", "M"), gittata=VICINA, bersagli={"tipo": "creatura", "numero": 1, "filtro": "umanoide-fino-a-4-dv"},
    durata=dur("round", 1), tiro=ts("volonta", "nega"), ri=True, sottoscuola="compulsione", descrittori=["influenza-mentale"],
    effetti=[cond("frastornato", durata=dur("round", 1)), regola("immune-per", durata=dur("minuti", 1))],
    testo="A humanoid of 4 HD or less is dazed for 1 round, then immune for 1 minute.")
inc("disrupt-undead", gittata=VICINA, bersagli={"tipo": "effetto", "nome": "raggio"}, ri=True,
    effetti=[danno("1d6", "energia-positiva", attacco="contatto-a-distanza", soloContro="non-morti")],
    testo="Ranged touch: 1d6 positive energy damage to an undead creature.")
inc("flare", componenti=("V",), gittata=VICINA, tiro=ts("tempra", "nega"), ri=True, descrittori=["luce"],
    effetti=[cond("abbagliato", durata=dur("minuti", 1))], testo="One creature is dazzled for 1 minute.")
inc("touch-of-fatigue", componenti=("V", "S", "M"), durata=dur("round", 1, True), tiro=ts("tempra", "nega"), ri=True,
    effetti=[cond("affaticato", attacco="contatto-in-mischia")], testo="Melee touch: the target is fatigued.")
inc("magic-missile", gittata=MEDIA, bersagli={"tipo": "creature", "max": 5, "distanzaTraBersagli": 3}, ri=True, descrittori=["forza"],
    effetti=[danno("1d4+1", "forza", colpisceSempre=True, ripetizioni={"base": 1, "ogniLivelli": 2, "dopoIlLivello": 1, "max": 5})],
    testo="Missiles that never miss: 1d4+1 force each; one missile, +1 every two levels beyond 1st (max 5).")
inc("burning-hands", gittata=fissa(3), bersagli=area(2, "cono di 3 esagoni"), tiro=ts("riflessi", "dimezza"), ri=True, descrittori=["fuoco"],
    effetti=[danno("1d4", "fuoco", dadiPerLivello=True, maxDadi=5)], testo="1d4 fire damage per caster level (max 5d4); Reflex half.")
inc("shocking-grasp", bersagli={"tipo": "creatura-o-oggetto", "numero": 1}, ri=True, descrittori=["elettricita"],
    effetti=[danno("1d6", "elettricita", dadiPerLivello=True, maxDadi=5, attacco="contatto-in-mischia"),
             mod("attacco", 3, "nessuno", quando="bersaglio-con-armatura-o-arma-di-metallo")],
    testo="Melee touch: 1d6 electricity per caster level (max 5d6); +3 to hit against metal.")
inc("color-spray", componenti=("V", "S", "M"), gittata=fissa(3), bersagli=area(2, "cono di 3 esagoni"), tiro=ts("volonta", "nega"), ri=True,
    sottoscuola="schema", descrittori=["influenza-mentale"],
    effetti=[regola("spruzzo-colorato", perDadiVita={
        "fino-a-2": "privo di sensi, accecato e stordito 2d4 round, poi accecato e stordito 1d4 round, poi stordito 1 round",
        "3-4": "accecato e stordito 1d4 round, poi stordito 1 round",
        "5-o-piu": "stordito 1 round"})],
    testo="Creatures that fail a Will save are stunned; weaker ones are also blinded or knocked out.")
inc("sleep", lancio="round-completo", componenti=("V", "S", "M"), gittata=MEDIA,
    bersagli={"tipo": "area", "chi": "nemici", "numero": 3, "dadiVitaTotali": 4, "ordine": "dai DV più bassi", "filtro": "vivente",
              "formaOriginale": "esplosione di 2 esagoni di raggio"},
    durata=dur("minuti", 1, True), tiro=ts("volonta", "nega"), ri=True, sottoscuola="compulsione", descrittori=["influenza-mentale"],
    effetti=[cond("addormentato"), regola("risveglio", "Un colpo o un'azione standard di un alleato lo sveglia")],
    testo="Up to 4 HD of creatures fall asleep, lowest HD first; a hit wakes them.")
inc("grease", componenti=("V", "S", "M"), gittata=VICINA, bersagli={"tipo": "area-o-oggetto", "chi": "nemici", "numero": 2,
    "formaOriginale": "quadrato di 2x2 esagoni o un oggetto"}, durata=dur("minuti", 1, True, congedabile=True),
    tiro=ts("riflessi", "nega"), ri=False, sottoscuola="creazione",
    effetti=[cond("prono", soloSeFallisceTs=True), regola("superficie-scivolosa", "Chi resta nell'area ripete il TS; un oggetto unto si lascia cadere se il portatore fallisce il TS Riflessi")],
    testo="Creatures in the area must pass a Reflex save or fall prone; a greased object can slip from a foe's hands.")
inc("ray-of-enfeeblement", gittata=VICINA, bersagli={"tipo": "effetto", "nome": "raggio"}, durata=dur("round", 1, True),
    tiro=ts("tempra", "dimezza"), ri=True,
    effetti=[mod("for", "-(1d6 + 1 ogni 2 livelli, max +5)", "penalita", attacco="contatto-a-distanza", minimo=1)],
    testo="Ranged touch: Strength penalty of 1d6 + 1 per two levels (max +5); Fortitude half.")
inc("chill-touch", bersagli={"tipo": "creature", "max": "1 per livello", "nota": "un tocco per livello"},
    tiro=ts("tempra", "parziale"), ri=True,
    effetti=[danno("1d6", "energia-negativa", attacco="contatto-in-mischia"), {"tipo": "danno-caratteristica", "a": "for", "valore": 1, "tsNega": "tempra"},
             regola("non-morti-in-fuga", "I non morti non subiscono danni ma con un TS Volontà fallito fuggono per 1d4 round + 1 per livello")],
    testo="Each touch: 1d6 negative energy and 1 Str damage (Fortitude negates the Str damage); undead may flee.")
inc("mage-armor", componenti=("V", "S", "F"), durata=dur("ore", 1, True, congedabile=True), tiro=ts("volonta", "nega", True), ri=False,
    sottoscuola="creazione", descrittori=["forza"], effetti=[mod("ca", 4, "armatura")],
    testo="+4 armor bonus to AC, with no penalties, also against incorporeal attacks.")
inc("shield", gittata=PERSONALE, bersagli=TE, durata=dur("minuti", 1, True, congedabile=True), descrittori=["forza"],
    effetti=[mod("ca", 4, "scudo"), {"tipo": "immunita", "a": "magic-missile"}], testo="+4 shield bonus to AC; blocks magic missile.")
inc("enlarge-person", lancio="round-completo", componenti=("V", "S", "M"), gittata=VICINA,
    bersagli={"tipo": "creatura", "numero": 1, "filtro": "umanoide"}, durata=dur("minuti", 1, True, congedabile=True),
    tiro=ts("tempra", "nega"), ri=True,
    effetti=[mod("for", 2, "taglia"), mod("des", -2, "taglia", minimo=1), mod("attacco", -1, "taglia"), mod("ca", -1, "taglia"),
             regola("taglia-grande", "Taglia Grande: armi da mischia di un passo più forti, portata 2 esagoni")],
    testo="A humanoid grows to Large: +2 Str, -2 Dex, -1 attack and AC, bigger weapon damage.")
inc("true-strike", componenti=("V", "F"), gittata=PERSONALE, bersagli=TE, durata=dur("speciale", nota="fino al primo attacco entro il round successivo"),
    effetti=[mod("prossimo-attacco", 20, "intuizione"), regola("ignora-occultamento")],
    testo="+20 insight bonus on your next attack roll this or next round; ignores concealment.")
inc("expeditious-retreat", gittata=PERSONALE, bersagli=TE, durata=dur("minuti", 1, True, congedabile=True),
    effetti=[mod("velocita", 6, "potenziamento")], testo="+6 hexes (30 ft) to your land speed.")
inc("identify", componenti=("V", "S", "M"), gittata=fissa(12), bersagli={"tipo": "area", "formaOriginale": "cono di 12 esagoni"},
    durata=dur("round", 3, True, congedabile=True),
    effetti=[regola("individua-magia"), mod("sapienza-magica", 10, "potenziamento", quando="identificare-oggetti-magici")],
    testo="As detect magic, plus +10 on Spellcraft checks to identify magic items.")

# ------------------------------------------------------------------ gruppo 3
inc("scorching-ray", gittata=VICINA, bersagli={"tipo": "effetto", "nome": "uno o più raggi"}, ri=True, descrittori=["fuoco"],
    effetti=[danno("4d6", "fuoco", attacco="contatto-a-distanza", ripetizioni={"base": 1, "ogniLivelli": 4, "dopoIlLivello": 3, "max": 3})],
    testo="Ranged touch rays of 4d6 fire each: one ray, two at 7th level, three at 11th.")
inc("acid-arrow", componenti=("V", "S", "M", "F"), gittata=LUNGA, bersagli={"tipo": "effetto", "nome": "freccia d'acido"},
    durata=dur("round", 1, nota="+1 round ogni 3 livelli (max 6 round extra)"), ri=False, sottoscuola="creazione", descrittori=["acido"],
    effetti=[danno("2d4", "acido", attacco="contatto-a-distanza", continuato={"roundExtra": "1 ogni 3 livelli", "max": 6})],
    testo="Ranged touch: 2d4 acid now and 2d4 each following round (1 extra round per 3 levels, max 6).")
inc("flaming-sphere", componenti=("V", "S", "M/FD"), gittata=MEDIA, bersagli={"tipo": "effetto", "nome": "sfera di fuoco"},
    durata=dur("round", 1, True), tiro=ts("riflessi", "nega"), ri=True, descrittori=["fuoco"],
    effetti=[danno("3d6", "fuoco", ripetuto="ogni round sul bersaglio scelto"),
             regola("sfera-guidata", "Con un'azione di movimento la sfera colpisce un nemico diverso; senza ordini resta sul bersaglio precedente")],
    testo="A rolling sphere deals 3d6 fire to a foe each round (Reflex negates); a move action redirects it.")
inc("glitterdust", componenti=("V", "S", "M"), gittata=MEDIA, bersagli=area(3, "propagazione di 2 esagoni di raggio"),
    durata=dur("round", 1, True), tiro=ts("volonta", "nega"), ri=False, sottoscuola="creazione",
    effetti=[cond("accecato", soloSeFallisceTs=True, nuovoTsOgniRound=True), regola("rivela-invisibili", "Le creature invisibili nell'area diventano visibili"),
             mod("furtivita", -40, "penalita")],
    testo="Blinds creatures that fail a Will save (new save each round) and reveals invisible ones.")
inc("web", componenti=("V", "S", "M"), gittata=MEDIA, bersagli=area(3, "propagazione di 4 esagoni di raggio"),
    durata=dur("minuti", 10, True, congedabile=True), tiro=ts("riflessi", "nega"), ri=False, sottoscuola="creazione",
    effetti=[cond("in-lotta", soloSeFallisceTs=True),
             regola("liberarsi", "Azione standard: manovra in combattimento o Artista della Fuga contro la CD dell'incantesimo"),
             regola("terreno-difficile", "L'area è terreno difficile; attraversarla richiede una prova contro la CD")],
    testo="Sticky webs grapple creatures that fail a Reflex save; escaping takes a check against the spell DC.")
inc("hideous-laughter", componenti=("V", "S", "M"), gittata=VICINA, tiro=ts("volonta", "nega"), ri=True, durata=dur("round", 1, True),
    sottoscuola="compulsione", descrittori=["influenza-mentale"],
    effetti=[cond("prono"), regola("non-agisce", "Non può agire ma non è indifeso; ogni round può ritentare il TS con un'azione di round completo"),
             regola("immuni-int-2"), mod("ts-bersaglio", 4, "nessuno", quando="tipo-di-creatura-diverso-dall-incantatore")],
    testo="One creature falls prone laughing and cannot act; it may retry the save each round.")
inc("scare", componenti=("V", "S", "M"), gittata=MEDIA, bersagli={"tipo": "creature", "max": "1 ogni 3 livelli", "filtro": "vivente-sotto-6-dv",
    "distanzaTraBersagli": 6}, durata=dur("round", 1, True), tiro=ts("volonta", "parziale"), ri=True,
    descrittori=["emozione", "paura", "influenza-mentale"],
    effetti=[cond("spaventato", soloSeFallisceTs=True), cond("scosso", durata=dur("round", 1), soloSeSuperaTs=True)],
    testo="Creatures under 6 HD are frightened; on a successful save, shaken for 1 round.")
inc("blindness-deafness", componenti=("V",), gittata=MEDIA, bersagli={"tipo": "creatura", "numero": 1, "filtro": "vivente"},
    durata=dur("permanente"), tiro=ts("tempra", "nega"), ri=True, descrittori=["maledizione"],
    effetti=[regola("scelta", opzioni={"accecato": cond("accecato"), "assordato": cond("assordato")})],
    testo="One creature is permanently blinded or deafened, your choice.")
inc("mirror-image", gittata=PERSONALE, bersagli=TE, durata=dur("minuti", 1, True), sottoscuola="finzione",
    effetti=[regola("immagini-speculari", immagini="1d4 + 1 ogni 3 livelli (max 8)",
                    testo="Un attacco che colpisce sceglie a caso tra te e le immagini; un'immagine colpita svanisce")],
    testo="1d4 + 1 per 3 levels illusory doubles (max 8) soak attacks at random.")
inc("blur", componenti=("V",), durata=dur("minuti", 1, True, congedabile=True), tiro=ts("volonta", "nega", True), ri=True, sottoscuola="mascheramento",
    effetti=[regola("occultamento", probabilita=20)], testo="Attacks against the target miss 20% of the time.")
inc("invisibility", componenti=("V", "S", "M/FD"), bersagli={"tipo": "creatura", "numero": 1, "nota": "te o una creatura toccata"},
    durata=dur("minuti", 1, True, congedabile=True), tiro=ts("volonta", "nega", True), ri=True, sottoscuola="mascheramento",
    effetti=[cond("invisibile"), regola("finisce-se-attacca", "Termina se il bersaglio attacca direttamente una creatura")],
    testo="The target turns invisible until it attacks.")
inc("false-life", componenti=("V", "S", "M"), gittata=PERSONALE, bersagli=TE, durata=dur("ore", 1, True, scaricabile=True),
    effetti=[{"tipo": "pf-temporanei", "dadi": "1d10", "perLivello": 1, "maxBonus": 10}],
    testo="1d10 + caster level temporary hit points (max +10).")
inc("protection-from-arrows", componenti=("V", "S", "F"), durata=dur("ore", 1, True, scaricabile=True), tiro=ts("volonta", "nega", True), ri=True,
    effetti=[regola("riduzione-danno", valore="10/magia", controllo="armi-a-distanza", assorbeMax="10 per livello (max 100)")],
    testo="DR 10/magic against ranged weapons until it has blocked 10 damage per level (max 100).")
inc("cats-grace", componenti=("V", "S", "M"), durata=dur("minuti", 1, True), tiro=ts("volonta", "nega", True), ri=True,
    effetti=[mod("des", 4, "potenziamento")], testo="+4 enhancement bonus to Dexterity.")
inc("knock", componenti=("V",), gittata=MEDIA, bersagli={"tipo": "oggetto", "numero": 1, "nota": "porta, scrigno o cassa"},
    effetti=[regola("apre-serrature", "Prova di livello dell'incantatore +10 contro la CD della serratura (semplice 20, media 25, buona 30, eccellente 40)")],
    testo="Opens a locked door or chest: caster level check +10 against the lock DC.")
