"""Blocco 3: i talenti del Core Rulebook (tabella dei talenti del PRD ufficiale Paizo, legacy.aonprd.com,
letta il 17-12-2026). Benefici riscritti in breve; i talenti di altri manuali arrivano con il loro blocco."""
from build_base import n, salva, CORE


def P(t=(), car=None, bab=None, guerriero=None, li=None, gradi=None, priv=(), oppure=(), altro=None):
    p = {}
    if t:
        p["talenti"] = list(t)
    if oppure:
        p["talentiUnoTra"] = list(oppure)
    if car:
        p["caratteristiche"] = car
    if bab:
        p["bab"] = bab
    if guerriero:
        p["livelloClasse"] = {"guerriero": guerriero}
    if li:
        p["livelloIncantatore"] = li
    if gradi:
        p["gradi"] = gradi
    if priv:
        p["privilegi"] = list(priv)
    if altro:
        p["altro"] = altro
    return p


def M(a, v=2, v10=4, tipo="nessuno", quando=None):
    e = {"tipo": "modificatore", "a": a, "valore": v, "tipoBonus": tipo}
    if v10:
        e["valoreCon10Gradi"] = v10
    if quando:
        e["quando"] = quando
    return e


G, C, CR, IO, MM = "generale", "combattimento", "critico", "creazione-oggetti", "metamagia"
TALENTI = []


def T(i, en, it, tipi, prereq, beneficio, effetti=None, **extra):
    t = {"id": i, "nome": n(en, it), "tipi": tipi if isinstance(tipi, list) else [tipi], "fonte": CORE,
         "prerequisiti": prereq, "beneficio": beneficio}
    if effetti:
        t["effetti"] = effetti
    t.update(extra)
    TALENTI.append(t)


# ---------------------------------------------------------------- generali
T("acrobatico", "Acrobatic", "Acrobatico", G, P(), "+2 on Acrobatics and Fly (+4 with 10 ranks).", [M("acrobazia"), M("volare")])
T("allerta", "Alertness", "Allerta", G, P(), "+2 on Perception and Sense Motive (+4 with 10 ranks).", [M("percezione"), M("intuizione")])
T("incanalare-allineamento", "Alignment Channel", "Incanalare allineamento", G, P(priv=["incanalare-energia"]), "Channel energy can heal or harm outsiders of one chosen alignment.")
T("affinita-animale", "Animal Affinity", "Affinità animale", G, P(), "+2 on Handle Animal and Ride (+4 with 10 ranks).", [M("addestrare-animali"), M("cavalcare")])
T("competenza-nelle-armature-leggere", "Armor Proficiency, Light", "Competenza nelle armature leggere", G, P(), "No attack penalty in light armor.")
T("competenza-nelle-armature-medie", "Armor Proficiency, Medium", "Competenza nelle armature medie", G, P(["competenza-nelle-armature-leggere"]), "No attack penalty in medium armor.")
T("competenza-nelle-armature-pesanti", "Armor Proficiency, Heavy", "Competenza nelle armature pesanti", G, P(["competenza-nelle-armature-medie"]), "No attack penalty in heavy armor.")
T("atletico", "Athletic", "Atletico", G, P(), "+2 on Climb and Swim (+4 with 10 ranks).", [M("scalare"), M("nuotare")])
T("potenziare-evocazione", "Augment Summoning", "Potenziare evocazione", G, P(["incantesimi-focalizzati:evocazione"]), "Summoned creatures gain +4 Str and +4 Con.")
T("incantare-in-combattimento", "Combat Casting", "Incantare in combattimento", G, P(), "+4 on concentration checks to cast defensively or while grappled.", [M("concentrazione", 4, None, quando="sulla-difensiva-o-in-lotta")])
T("comandare-non-morti", "Command Undead", "Comandare non morti", G, P(priv=["incanalare-energia-negativa"]), "Channel energy can take control of undead.")
T("ingannevole", "Deceitful", "Ingannevole", G, P(), "+2 on Bluff and Disguise (+4 with 10 ranks).", [M("raggirare"), M("camuffare")])
T("mani-esperte", "Deft Hands", "Mani esperte", G, P(), "+2 on Disable Device and Sleight of Hand (+4 with 10 ranks).", [M("disattivare-congegni"), M("rapidita-di-mano")])
T("resistenza-fisica", "Endurance", "Resistenza fisica", G, P(), "+4 on checks and saves against nonlethal damage, exhaustion and harsh environments; can sleep in light or medium armor.")
T("duro-a-morire", "Diehard", "Duro a morire", G, P(["resistenza-fisica"]), "Stabilizes automatically below 0 hp and can keep acting as if disabled.")
T("escludere-materiali", "Eschew Materials", "Escludere materiali", G, P(), "Cast spells without material components costing 1 gp or less.")
T("incanalare-elementale", "Elemental Channel", "Incanalare elementale", G, P(priv=["incanalare-energia"]), "Channel energy can heal or harm elementals of one chosen element.")
T("incanalare-extra", "Extra Channel", "Incanalare extra", G, P(priv=["incanalare-energia"]), "Channel energy two more times per day.", [{"tipo": "regola", "id": "usi-incanalare", "valore": 2}])
T("imposizione-delle-mani-extra", "Extra Lay On Hands", "Imposizione delle mani extra", G, P(priv=["imposizione-delle-mani"]), "Lay on hands two more times per day.", [{"tipo": "regola", "id": "usi-imposizione", "valore": 2}])
T("indulgenza-extra", "Extra Mercy", "Indulgenza extra", G, P(priv=["imposizione-delle-mani", "indulgenza"]), "Gain one more mercy.")
T("esibizione-extra", "Extra Performance", "Esibizione extra", G, P(priv=["esibizione-bardica"]), "Six more rounds of bardic performance per day.", [{"tipo": "regola", "id": "round-esibizione", "valore": 6}])
T("ira-extra", "Extra Rage", "Ira extra", G, P(priv=["ira"]), "Six more rounds of rage per day.", [{"tipo": "regola", "id": "round-ira", "valore": 6}])
T("piede-lesto", "Fleet", "Piede lesto", G, P(), "+1 hex (5 ft) of base speed in light or no armor.", [M("velocita", 1, None, quando="armatura-leggera-o-nessuna")])
T("tempra-possente", "Great Fortitude", "Tempra possente", G, P(), "+2 on Fortitude saves.", [M("tempra", 2, None)])
T("tempra-possente-migliorata", "Improved Great Fortitude", "Tempra possente migliorata", G, P(["tempra-possente"]), "Once per day, reroll a Fortitude save.")
T("incanalare-migliorato", "Improved Channel", "Incanalare migliorato", G, P(priv=["incanalare-energia"]), "+2 to the DC of channel energy.", [M("cd-incanalare", 2, None)])
T("controincantesimo-migliorato", "Improved Counterspell", "Controincantesimo migliorato", G, P(), "Counterspell with any spell of the same school, one or more levels higher.")
T("famiglio-migliorato", "Improved Familiar", "Famiglio migliorato", G, P(altro="poter ottenere un nuovo famiglio, allineamento compatibile, livello sufficiente"), "Gain a more powerful familiar.")
T("volonta-di-ferro", "Iron Will", "Volontà di ferro", G, P(), "+2 on Will saves.", [M("volonta", 2, None)])
T("volonta-di-ferro-migliorata", "Improved Iron Will", "Volontà di ferro migliorata", G, P(["volonta-di-ferro"]), "Once per day, reroll a Will save.")
T("autorita", "Leadership", "Autorità", G, P(altro="livello del personaggio 7"), "Attract a cohort and followers.")
T("riflessi-fulminei", "Lightning Reflexes", "Riflessi fulminei", G, P(), "+2 on Reflex saves.", [M("riflessi", 2, None)])
T("riflessi-fulminei-migliorati", "Improved Lightning Reflexes", "Riflessi fulminei migliorati", G, P(["riflessi-fulminei"]), "Once per day, reroll a Reflex save.")
T("attitudine-magica", "Magical Aptitude", "Attitudine magica", G, P(), "+2 on Spellcraft and Use Magic Device (+4 with 10 ranks).", [M("sapienza-magica"), M("utilizzare-congegni-magici")])
T("competenza-nelle-armi-da-guerra", "Martial Weapon Proficiency", "Competenza nelle armi da guerra", G, P(), "No penalty on attacks with one chosen martial weapon.", ripetibile=True)
T("artigiano-provetto", "Master Craftsman", "Artigiano provetto", G, P(altro="5 gradi in un'abilità di Artigianato o Professione"), "Craft magic items with a Craft or Profession skill, even without casting spells.")
T("incantesimi-naturali", "Natural Spell", "Incantesimi naturali", G, P(car={"sag": 13}, priv=["forma-selvatica"]), "Cast spells while in wild shape.")
T("passo-agile", "Nimble Moves", "Passo agile", G, P(car={"des": 13}), "Ignore 1 hex (5 ft) of difficult terrain each round.")
T("passi-acrobatici", "Acrobatic Steps", "Passi acrobatici", G, P(["passo-agile"], car={"des": 15}), "Ignore 4 hexes (20 ft) of difficult terrain each round.")
T("persuasivo", "Persuasive", "Persuasivo", G, P(), "+2 on Diplomacy and Intimidate (+4 with 10 ranks).", [M("diplomazia"), M("intimidire")])
T("correre", "Run", "Correre", G, P(), "Run at five times normal speed and keep the Dex bonus to AC while running.")
T("incanalare-selettivo", "Selective Channeling", "Incanalare selettivo", G, P(car={"car": 13}, priv=["incanalare-energia"]), "Exclude a number of targets equal to Cha modifier from channel energy.")
T("autosufficiente", "Self-Sufficient", "Autosufficiente", G, P(), "+2 on Heal and Survival (+4 with 10 ranks).", [M("guarire"), M("sopravvivenza")])
T("competenza-negli-scudi", "Shield Proficiency", "Competenza negli scudi", G, P(), "No attack penalty when using a shield (except tower shields).")
T("competenza-nelle-armi-semplici", "Simple Weapon Proficiency", "Competenza nelle armi semplici", G, P(), "No penalty on attacks with simple weapons.")
T("abilita-focalizzata", "Skill Focus", "Abilità focalizzata", G, P(), "+3 on one chosen skill (+6 with 10 ranks).", [M("abilita-scelta", 3, 6)], ripetibile=True)
T("incantesimi-focalizzati", "Spell Focus", "Incantesimi focalizzati", G, P(), "+1 to the save DC of spells from one chosen school.", [M("cd-scuola-scelta", 1, None)], ripetibile=True)
T("incantesimi-focalizzati-superiori", "Greater Spell Focus", "Incantesimi focalizzati superiori", G, P(["incantesimi-focalizzati"]), "Another +1 to the save DC of spells from that school.", [M("cd-scuola-scelta", 1, None)], ripetibile=True)
T("padronanza-degli-incantesimi", "Spell Mastery", "Padronanza degli incantesimi", G, P(altro="mago di 1° livello"), "Choose spells equal to Int modifier: prepare them without the spellbook.", ripetibile=True)
T("incantesimi-penetranti", "Spell Penetration", "Incantesimi penetranti", G, P(), "+2 on caster level checks to overcome spell resistance.", [M("prova-livello-incantatore", 2, None, quando="superare-resistenza-incantesimi")])
T("incantesimi-penetranti-superiori", "Greater Spell Penetration", "Incantesimi penetranti superiori", G, P(["incantesimi-penetranti"]), "Another +2 on caster level checks to overcome spell resistance.", [M("prova-livello-incantatore", 2, None, quando="superare-resistenza-incantesimi")])
T("furtivo", "Stealthy", "Furtivo", G, P(), "+2 on Escape Artist and Stealth (+4 with 10 ranks).", [M("artista-della-fuga"), M("furtivita")])
T("robustezza", "Toughness", "Robustezza", G, P(), "+3 hit points, +1 per Hit Die beyond 3.", [{"tipo": "regola", "id": "pf-extra", "formula": "max(3, dadiVita)"}])
T("scacciare-non-morti", "Turn Undead", "Scacciare non morti", G, P(priv=["incanalare-energia-positiva"]), "Channel energy can make undead flee.")

# ---------------------------------------------------------------- combattimento
T("manovre-agili", "Agile Maneuvers", "Manovre agili", C, P(), "Use Dex instead of Str for CMB.")
T("addestramento-arcano-nelle-armature", "Arcane Armor Training", "Addestramento arcano nelle armature", C, P(["competenza-nelle-armature-leggere"], li=3), "Swift action: arcane spell failure -10% for the round.")
T("padronanza-arcana-delle-armature", "Arcane Armor Mastery", "Padronanza arcana delle armature", C, P(["addestramento-arcano-nelle-armature", "competenza-nelle-armature-medie"], li=7), "Swift action: arcane spell failure -20% for the round (stacks with Arcane Armor Training).")
T("colpo-arcano", "Arcane Strike", "Colpo arcano", C, P(altro="saper lanciare incantesimi arcani"), "Swift action: weapons deal +1 damage (more at higher caster level) and count as magic for 1 round.")
T("combattere-alla-cieca", "Blind-Fight", "Combattere alla cieca", C, P(), "Reroll concealment miss chances in melee; invisible attackers gain no melee advantage.")
T("cogliere-alla-sprovvista", "Catch Off-Guard", "Cogliere alla sprovvista", C, P(), "No penalty with improvised melee weapons; unarmed foes are flat-footed against them.")
T("punizione-incanalata", "Channel Smite", "Punizione incanalata", C, P(priv=["incanalare-energia"]), "Spend a use of channel energy to add its damage to a melee hit.")
T("maestria-in-combattimento", "Combat Expertise", "Maestria in combattimento", C, P(car={"int": 13}), "Take -1 on melee attacks for +1 dodge AC, more as base attack bonus grows.")
T("disarmare-migliorato", "Improved Disarm", "Disarmare migliorato", C, P(["maestria-in-combattimento"], car={"int": 13}), "+2 on disarm attempts and to CMD against disarm; no attack of opportunity.")
T("disarmare-superiore", "Greater Disarm", "Disarmare superiore", C, P(["maestria-in-combattimento", "disarmare-migliorato"], car={"int": 13}, bab=6), "+2 more on disarm; disarmed weapons land 3 hexes away.")
T("fintare-migliorato", "Improved Feint", "Fintare migliorato", C, P(["maestria-in-combattimento"], car={"int": 13}), "Feint as a move action.")
T("fintare-superiore", "Greater Feint", "Fintare superiore", C, P(["maestria-in-combattimento", "fintare-migliorato"], car={"int": 13}, bab=6), "A feinted foe loses its Dex bonus to AC until your next turn.")
T("sbilanciare-migliorato", "Improved Trip", "Sbilanciare migliorato", C, P(["maestria-in-combattimento"], car={"int": 13}), "+2 on trip attempts and to CMD against trip; no attack of opportunity.")
T("sbilanciare-superiore", "Greater Trip", "Sbilanciare superiore", C, P(["maestria-in-combattimento", "sbilanciare-migliorato"], car={"int": 13}, bab=6), "+2 more on trip; tripped foes provoke attacks of opportunity.")
T("attacco-turbinante", "Whirlwind Attack", "Attacco turbinante", C, P(["maestria-in-combattimento", "schivare", "mobilita", "attacco-rapido"], car={"des": 13, "int": 13}, bab=4), "Full-round action: one melee attack against every foe within reach.")
T("riflessi-in-combattimento", "Combat Reflexes", "Riflessi in combattimento", C, P(), "Extra attacks of opportunity per round equal to Dex modifier; can make them while flat-footed.")
T("fermare", "Stand Still", "Fermare", C, P(["riflessi-in-combattimento"]), "An attack of opportunity can stop a foe's movement with a combat maneuver check.")
T("critico-focalizzato", "Critical Focus", "Critico focalizzato", [C, CR], P(bab=9), "+4 on attack rolls to confirm critical hits.", [M("conferma-critico", 4, None)])
T("critico-sanguinante", "Bleeding Critical", "Critico sanguinante", [C, CR], P(["critico-focalizzato"], bab=11), "Critical hits cause 2d6 bleed.")
T("critico-accecante", "Blinding Critical", "Critico accecante", [C, CR], P(["critico-focalizzato"], bab=15), "Critical hits blind the target permanently (Fortitude save: dazzled for 1d4 rounds).")
T("critico-assordante", "Deafening Critical", "Critico assordante", [C, CR], P(["critico-focalizzato"], bab=13), "Critical hits deafen the target permanently (Fortitude save: 1 round).")
T("critico-infermante", "Sickening Critical", "Critico infermante", [C, CR], P(["critico-focalizzato"], bab=11), "Critical hits sicken the target for 1 minute.")
T("critico-barcollante", "Staggering Critical", "Critico barcollante", [C, CR], P(["critico-focalizzato"], bab=13), "Critical hits stagger the target for 1d4+1 rounds (Fortitude save negates).")
T("critico-stordente", "Stunning Critical", "Critico stordente", [C, CR], P(["critico-focalizzato", "critico-barcollante"], bab=17), "Critical hits stun the target for 1d4 rounds (Fortitude save: staggered).")
T("critico-affaticante", "Tiring Critical", "Critico affaticante", [C, CR], P(["critico-focalizzato"], bab=13), "Critical hits fatigue the target.")
T("critico-sfiancante", "Exhausting Critical", "Critico sfiancante", [C, CR], P(["critico-focalizzato", "critico-affaticante"], bab=15), "Critical hits exhaust the target.")
T("padronanza-dei-critici", "Critical Mastery", "Padronanza dei critici", [C], P(["critico-focalizzato"], guerriero=14, altro="due talenti di critico qualsiasi"), "Apply two critical feats to the same critical hit.")
T("mira-letale", "Deadly Aim", "Mira letale", C, P(car={"des": 13}, bab=1), "Take -1 on ranged attacks for +2 damage, more as base attack bonus grows.")
T("addestramento-difensivo-in-combattimento", "Defensive Combat Training", "Addestramento difensivo in combattimento", C, P(), "Use total Hit Dice instead of base attack bonus for CMD.")
T("disturbatore", "Disruptive", "Disturbatore", C, P(guerriero=6), "Foes casting defensively near you face +4 on the concentration DC.")
T("spezzaincantesimi", "Spellbreaker", "Spezzaincantesimi", C, P(["disturbatore"], guerriero=10), "Foes near you that fail to cast defensively provoke attacks of opportunity.")
T("schivare", "Dodge", "Schivare", C, P(car={"des": 13}), "+1 dodge bonus to AC.", [M("ca", 1, None, tipo="schivare")])
T("mobilita", "Mobility", "Mobilità", C, P(["schivare"], car={"des": 13}), "+4 dodge AC against attacks of opportunity caused by moving.")
T("attacco-rapido", "Spring Attack", "Attacco rapido", C, P(["schivare", "mobilita"], car={"des": 13}, bab=4), "Move, make one melee attack, then keep moving, without provoking from the target.")
T("posizione-del-vento", "Wind Stance", "Posizione del vento", C, P(["schivare"], car={"des": 15}, bab=6), "Moving more than 1 hex in a turn gives 20% concealment against ranged attacks.")
T("posizione-del-fulmine", "Lightning Stance", "Posizione del fulmine", C, P(["schivare", "posizione-del-vento"], car={"des": 17}, bab=11), "Two actions of movement or a withdraw give 50% concealment.")
T("competenza-nelle-armi-esotiche", "Exotic Weapon Proficiency", "Competenza nelle armi esotiche", C, P(bab=1), "No penalty on attacks with one chosen exotic weapon.", ripetibile=True)
T("critico-migliorato", "Improved Critical", "Critico migliorato", C, P(bab=8, altro="competenza nell'arma scelta"), "Doubles the threat range of one chosen weapon.", ripetibile=True)
T("iniziativa-migliorata", "Improved Initiative", "Iniziativa migliorata", C, P(), "+4 on initiative checks.", [M("iniziativa", 4, None)])
T("colpo-senz-armi-migliorato", "Improved Unarmed Strike", "Colpo senz'armi migliorato", C, P(), "Counts as armed when unarmed; can deal lethal damage.")
T("deviare-frecce", "Deflect Arrows", "Deviare frecce", C, P(["colpo-senz-armi-migliorato"], car={"des": 13}), "Once per round, deflect one ranged weapon attack.")
T("afferrare-frecce", "Snatch Arrows", "Afferrare frecce", C, P(["deviare-frecce", "colpo-senz-armi-migliorato"], car={"des": 15}), "Catch a deflected missile and throw it back.")
T("lottare-migliorato", "Improved Grapple", "Lottare migliorato", C, P(["colpo-senz-armi-migliorato"], car={"des": 13}), "+2 on grapple and to CMD against grapple; no attack of opportunity.")
T("lottare-superiore", "Greater Grapple", "Lottare superiore", C, P(["lottare-migliorato", "colpo-senz-armi-migliorato"], car={"des": 13}, bab=6), "+2 more on grapple; maintain a grapple as a move action.")
T("stile-dello-scorpione", "Scorpion Style", "Stile dello scorpione", C, P(["colpo-senz-armi-migliorato"]), "An unarmed hit reduces the target's speed to 1 hex (Fortitude save negates).")
T("pugno-della-gorgone", "Gorgon's Fist", "Pugno della gorgone", C, P(["colpo-senz-armi-migliorato", "stile-dello-scorpione"], bab=6), "An unarmed hit staggers a foe whose speed is reduced (Fortitude save negates).")
T("ira-della-medusa", "Medusa's Wrath", "Ira della medusa", C, P(["colpo-senz-armi-migliorato", "pugno-della-gorgone", "stile-dello-scorpione"], bab=11), "Two extra unarmed attacks in a full attack against a dazed, flat-footed, paralyzed, staggered, stunned or unconscious foe.")
T("pugno-stordente", "Stunning Fist", "Pugno stordente", C, P(["colpo-senz-armi-migliorato"], car={"des": 13, "sag": 13}, bab=8), "Once per day per 4 levels, an unarmed hit stuns the target for 1 round (Fortitude save negates).")
T("maestria-con-armi-improvvisate", "Improvised Weapon Mastery", "Maestria con armi improvvisate", C, P(bab=8, oppure=["cogliere-alla-sprovvista", "lanciare-oggetti"]), "Improvised weapons deal more damage and threaten criticals on 19-20.")
T("prodezza-intimidatoria", "Intimidating Prowess", "Prodezza intimidatoria", C, P(), "Add Str modifier to Intimidate checks.", [M("intimidire", "modFor", None)])
T("affondo", "Lunge", "Affondo", C, P(bab=6), "Take -2 AC until your next turn to extend melee reach by 1 hex.")
T("combattere-in-sella", "Mounted Combat", "Combattere in sella", C, P(gradi={"cavalcare": 1}), "Once per round, a Ride check can negate a hit on your mount.")
T("tirare-in-sella", "Mounted Archery", "Tirare in sella", C, P(["combattere-in-sella"], gradi={"cavalcare": 1}), "Halves the penalty for ranged attacks while mounted.")
T("attacco-in-sella", "Ride-By Attack", "Attacco in sella", C, P(["combattere-in-sella"], gradi={"cavalcare": 1}), "Move before and after a mounted charge.")
T("carica-devastante", "Spirited Charge", "Carica devastante", C, P(["combattere-in-sella", "attacco-in-sella"], gradi={"cavalcare": 1}), "Double damage on a mounted charge (triple with a lance).")
T("travolgere", "Trample", "Travolgere", C, P(["combattere-in-sella"], gradi={"cavalcare": 1}), "Overrun while mounted; the target cannot avoid you and the mount can attack it.")
T("disarcionare", "Unseat", "Disarcionare", C, P(["combattere-in-sella", "attacco-poderoso", "spingere-migliorato"], car={"for": 13}, bab=1, gradi={"cavalcare": 1}), "After a lance hit on a charge, a free bull rush can knock the rider off its mount.")
T("tiro-ravvicinato", "Point-Blank Shot", "Tiro ravvicinato", C, P(), "+1 on ranged attack and damage rolls within 6 hexes.", [M("attacco-e-danni-a-distanza", 1, None, quando="entro-6-esagoni")])
T("tiro-lontano", "Far Shot", "Tiro lontano", C, P(["tiro-ravvicinato"]), "Range increment penalty is -1 instead of -2.")
T("tiro-preciso", "Precise Shot", "Tiro preciso", C, P(["tiro-ravvicinato"]), "No -4 penalty for shooting into melee.")
T("tiro-preciso-migliorato", "Improved Precise Shot", "Tiro preciso migliorato", C, P(["tiro-ravvicinato", "tiro-preciso"], car={"des": 19}, bab=11), "Ranged attacks ignore anything less than total cover and total concealment.")
T("mirare-con-precisione", "Pinpoint Targeting", "Mirare con precisione", C, P(["tiro-preciso-migliorato", "tiro-ravvicinato", "tiro-preciso"], car={"des": 19}, bab=16), "Standard action: one ranged attack that ignores armor, natural armor and shield bonuses.")
T("tiro-rapido", "Rapid Shot", "Tiro rapido", C, P(["tiro-ravvicinato"], car={"des": 13}), "One extra ranged attack in a full attack; all attacks at -2.")
T("tiro-multiplo", "Manyshot", "Tiro multiplo", C, P(["tiro-ravvicinato", "tiro-rapido"], car={"des": 17}, bab=6), "The first attack of a full attack with a bow fires two arrows.")
T("tirare-in-movimento", "Shot on the Run", "Tirare in movimento", C, P(["schivare", "mobilita", "tiro-ravvicinato"], car={"des": 13}, bab=4), "Move, make one ranged attack, then keep moving.")
T("attacco-poderoso", "Power Attack", "Attacco poderoso", C, P(car={"for": 13}, bab=1), "Take -1 on melee attacks for +2 damage (+3 two-handed), more as base attack bonus grows.")
T("incalzare", "Cleave", "Incalzare", C, P(["attacco-poderoso"], car={"for": 13}, bab=1), "Standard action: if the attack hits, attack another adjacent foe; -2 AC until your next turn.")
T("incalzare-potenziato", "Great Cleave", "Incalzare potenziato", C, P(["incalzare", "attacco-poderoso"], car={"for": 13}, bab=4), "Keep making Cleave attacks against new adjacent foes as long as you hit.")
T("spingere-migliorato", "Improved Bull Rush", "Spingere migliorato", C, P(["attacco-poderoso"], car={"for": 13}, bab=1), "+2 on bull rush and to CMD against it; no attack of opportunity.")
T("spingere-superiore", "Greater Bull Rush", "Spingere superiore", C, P(["spingere-migliorato", "attacco-poderoso"], car={"for": 13}, bab=6), "+2 more on bull rush; pushed foes provoke attacks of opportunity.")
T("oltrepassare-migliorato", "Improved Overrun", "Oltrepassare migliorato", C, P(["attacco-poderoso"], car={"for": 13}, bab=1), "+2 on overrun and to CMD against it; no attack of opportunity; targets cannot avoid you.")
T("oltrepassare-superiore", "Greater Overrun", "Oltrepassare superiore", C, P(["oltrepassare-migliorato", "attacco-poderoso"], car={"for": 13}, bab=6), "+2 more on overrun; overrun foes provoke attacks of opportunity.")
T("spezzare-migliorato", "Improved Sunder", "Spezzare migliorato", C, P(["attacco-poderoso"], car={"for": 13}, bab=1), "+2 on sunder and to CMD against it; no attack of opportunity.")
T("spezzare-superiore", "Greater Sunder", "Spezzare superiore", C, P(["spezzare-migliorato", "attacco-poderoso"], car={"for": 13}, bab=6), "+2 more on sunder; extra damage carries over to the wielder.")
T("estrazione-rapida", "Quick Draw", "Estrazione rapida", C, P(bab=1), "Draw a weapon as a free action; throw weapons at full attack rate.")
T("scudo-focalizzato", "Shield Focus", "Scudo focalizzato", C, P(["competenza-negli-scudi"], bab=1), "+1 to the shield bonus to AC.", [M("ca-scudo", 1, None)])
T("scudo-focalizzato-superiore", "Greater Shield Focus", "Scudo focalizzato superiore", C, P(["scudo-focalizzato", "competenza-negli-scudi"], bab=1, guerriero=8), "Another +1 to the shield bonus to AC.", [M("ca-scudo", 1, None)])
T("attacco-con-lo-scudo-migliorato", "Improved Shield Bash", "Attacco con lo scudo migliorato", C, P(["competenza-negli-scudi"]), "Keep the shield bonus to AC when bashing with it.")
T("schianto-con-lo-scudo", "Shield Slam", "Schianto con lo scudo", C, P(["attacco-con-lo-scudo-migliorato", "competenza-negli-scudi", "combattere-con-due-armi"], bab=6), "A shield bash also makes a free bull rush.")
T("maestria-con-lo-scudo", "Shield Master", "Maestria con lo scudo", C, P(["attacco-con-lo-scudo-migliorato", "competenza-negli-scudi", "schianto-con-lo-scudo", "combattere-con-due-armi"], bab=11), "No two-weapon penalties with a shield; its enhancement bonus applies to bash attacks.")
T("competenza-negli-scudi-torre", "Tower Shield Proficiency", "Competenza negli scudi torre", C, P(["competenza-negli-scudi"]), "No attack penalty when using a tower shield.")
T("farsi-avanti", "Step Up", "Farsi avanti", C, P(bab=1), "When an adjacent foe takes a step away, follow with a step of your own.")
T("contrattacco", "Strike Back", "Contrattacco", C, P(bab=11), "Ready an action to attack foes that hit you from beyond your reach.")
T("lanciare-oggetti", "Throw Anything", "Lanciare oggetti", C, P(), "No penalty with improvised ranged weapons; +1 with splash weapons.")
T("combattere-con-due-armi", "Two-Weapon Fighting", "Combattere con due armi", C, P(car={"des": 15}), "Two-weapon penalties drop by 2 (main hand) and 6 (off hand).")
T("doppio-taglio", "Double Slice", "Doppio taglio", C, P(["combattere-con-due-armi"], car={"des": 15}), "Add full Str bonus to off-hand damage.")
T("combattere-con-due-armi-migliorato", "Improved Two-Weapon Fighting", "Combattere con due armi migliorato", C, P(["combattere-con-due-armi"], car={"des": 17}, bab=6), "A second off-hand attack at -5.")
T("combattere-con-due-armi-superiore", "Greater Two-Weapon Fighting", "Combattere con due armi superiore", C, P(["combattere-con-due-armi", "combattere-con-due-armi-migliorato"], car={"des": 19}, bab=11), "A third off-hand attack at -10.")
T("difendere-con-due-armi", "Two-Weapon Defense", "Difendere con due armi", C, P(["combattere-con-due-armi"], car={"des": 15}), "+1 shield bonus to AC when wielding two weapons (+2 when fighting defensively).")
T("squarciare-con-due-armi", "Two-Weapon Rend", "Squarciare con due armi", C, P(["doppio-taglio", "combattere-con-due-armi-migliorato", "combattere-con-due-armi"], car={"des": 17}, bab=11), "Hitting a foe with both weapons in one turn deals 1d10 + 1.5 x Str extra damage once per round.")
T("colpo-vitale", "Vital Strike", "Colpo vitale", C, P(bab=6), "Attack action: roll the weapon damage dice twice.")
T("colpo-vitale-migliorato", "Improved Vital Strike", "Colpo vitale migliorato", C, P(["colpo-vitale"], bab=11), "Roll the weapon damage dice three times.")
T("colpo-vitale-superiore", "Greater Vital Strike", "Colpo vitale superiore", C, P(["colpo-vitale-migliorato", "colpo-vitale"], bab=16), "Roll the weapon damage dice four times.")
T("arma-accurata", "Weapon Finesse", "Arma accurata", C, P(), "Use Dex instead of Str on attack rolls with light weapons, rapiers and similar weapons.")
T("arma-focalizzata", "Weapon Focus", "Arma focalizzata", C, P(bab=1, altro="competenza nell'arma scelta"), "+1 on attack rolls with one chosen weapon.", [M("attacco-arma-scelta", 1, None)], ripetibile=True)
T("esibizione-abbagliante", "Dazzling Display", "Esibizione abbagliante", C, P(["arma-focalizzata"]), "Full-round action: Intimidate check to demoralize every foe within 6 hexes that can see you.")
T("infrangere-difese", "Shatter Defenses", "Infrangere difese", C, P(["arma-focalizzata", "esibizione-abbagliante"], bab=6), "Shaken, frightened or panicked foes you hit are flat-footed against you until the end of your next turn.")
T("colpo-mortale", "Deadly Stroke", "Colpo mortale", C, P(["esibizione-abbagliante", "arma-focalizzata-superiore", "infrangere-difese", "arma-focalizzata"], bab=11), "Standard action against a stunned or flat-footed foe: double damage plus 1 Con bleed.")
T("arma-focalizzata-superiore", "Greater Weapon Focus", "Arma focalizzata superiore", C, P(["arma-focalizzata"], guerriero=8), "Another +1 on attack rolls with that weapon.", [M("attacco-arma-scelta", 1, None)], ripetibile=True)
T("colpo-penetrante", "Penetrating Strike", "Colpo penetrante", C, P(["arma-focalizzata"], bab=1, guerriero=12), "Attacks with the chosen weapon ignore up to 5 points of damage reduction.")
T("colpo-penetrante-superiore", "Greater Penetrating Strike", "Colpo penetrante superiore", C, P(["colpo-penetrante", "arma-focalizzata"], guerriero=16), "Ignore up to 10 points of damage reduction (5 against DR/-).")
T("specializzazione-in-un-arma", "Weapon Specialization", "Specializzazione in un'arma", C, P(["arma-focalizzata"], guerriero=4), "+2 on damage rolls with one chosen weapon.", [M("danni-arma-scelta", 2, None)], ripetibile=True)
T("specializzazione-in-un-arma-superiore", "Greater Weapon Specialization", "Specializzazione in un'arma superiore", C, P(["arma-focalizzata-superiore", "arma-focalizzata", "specializzazione-in-un-arma"], guerriero=12), "Another +2 on damage rolls with that weapon.", [M("danni-arma-scelta", 2, None)], ripetibile=True)

# ---------------------------------------------------------------- creazione oggetti
T("mescere-pozioni", "Brew Potion", "Mescere pozioni", IO, P(li=3), "Create potions of spells up to 3rd level.")
T("creare-armi-e-armature-magiche", "Craft Magic Arms and Armor", "Creare armi e armature magiche", IO, P(li=5), "Create magic weapons, armor and shields.")
T("creare-verghe", "Craft Rod", "Creare verghe", IO, P(li=9), "Create magic rods.")
T("creare-bastoni", "Craft Staff", "Creare bastoni", IO, P(li=11), "Create magic staves.")
T("creare-bacchette", "Craft Wand", "Creare bacchette", IO, P(li=5), "Create wands of spells up to 4th level.")
T("creare-oggetti-meravigliosi", "Craft Wondrous Item", "Creare oggetti meravigliosi", IO, P(li=3), "Create wondrous items.")
T("forgiare-anelli", "Forge Ring", "Forgiare anelli", IO, P(li=7), "Create magic rings.")
T("scrivere-pergamene", "Scribe Scroll", "Scrivere pergamene", IO, P(li=1), "Create scrolls of any spell you know.")

# ---------------------------------------------------------------- metamagia
for i, en, it, aum, testo in [
    ("potenziare-incantesimi", "Empower Spell", "Potenziare incantesimi", 2, "Variable numeric effects are increased by half."),
    ("ingrandire-incantesimi", "Enlarge Spell", "Ingrandire incantesimi", 1, "Doubles the range of close, medium and long range spells."),
    ("estendere-incantesimi", "Extend Spell", "Estendere incantesimi", 1, "Doubles the duration."),
    ("intensificare-incantesimi", "Heighten Spell", "Intensificare incantesimi", "variabile", "Cast the spell as if it were of a higher level, up to 9th."),
    ("massimizzare-incantesimi", "Maximize Spell", "Massimizzare incantesimi", 3, "Variable numeric effects are maximized."),
    ("incantesimi-rapidi", "Quicken Spell", "Incantesimi rapidi", 4, "Cast the spell as a swift action."),
    ("incantesimi-silenziosi", "Silent Spell", "Incantesimi silenziosi", 1, "Cast the spell without verbal components."),
    ("incantesimi-immobili", "Still Spell", "Incantesimi immobili", 1, "Cast the spell without somatic components."),
    ("allargare-incantesimi", "Widen Spell", "Allargare incantesimi", 3, "Doubles the area of the spell."),
]:
    T(i, en, it, MM, P(), testo, aumentoLivello=aum)

if __name__ == "__main__":
    salva("talenti.json", TALENTI)
    print(f"talenti: {len(TALENTI)} ok")
