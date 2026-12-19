# Regole inattive

Registro di ciò che i dati descrivono ma il motore non gioca ancora. Si aggiorna a ogni consolidamento; i numeri
vengono da un inventario sui dati (domini, scuole, privilegi di classe, talenti, incantesimi completi, tratti razziali,
capacità dei mostri). Il criterio di «attivo» è quello della scheda: `powerSupport`, `featSupport`, `spellSupport` e
`FEATURES` in `packages/engine/src/support.ts`; ciò che non è attivo compare in grigio.

## Consolidamento del 19 dicembre 2026

### Ora attivo

- **Poteri di dominio e di scuola** (`packages/engine/src/powers.ts`, dati da
  `tools/data/batches/powers_engine_effects.py`). Un potere è scritto come un incantesimo (gittata, bersagli,
  durata, tiro salvezza, effetti) con `ability` (`sp`, `su`, `ex`), `activation` (`standard`, `free`, `passive`) e
  `uses` (formula, per esempio `"3 + wisMod"`). In scontro è un tasto con gli usi rimasti (azione `power`): il motore
  lo lancia come un incantesimo di livello `floor(level / 2)`, quindi CD 10 + ½ livello + modificatore; i poteri
  soprannaturali non chiedono la prova di concentrazione. Gli usi tornano col riposo (`powersUsed`). I passivi
  entrano nella scheda (velocità, tiri salvezza, abilità, iniziativa). Il compagno e l'autopilota li usano.
  - Domini, fino al 4° livello: 17 su 34 (Lightning Arc, Acid Dart, Fire Bolt, Icicle, Artificer's Touch, Dazing
    Touch, Touch of Evil, Gentle Rest, Destructive Smite, Touch of Good, Rebuke Death, Inspiring Word, Resistant
    Touch, Strength Surge, Agile Feet, Battle Rage e altri); oltre il 4°: Healer's Blessing.
  - Scuole, fino al 4° livello: 11 su 17 (Protective Ward, Acid Dart, Forewarned, Diviner's Fortune, Enchanting
    Smile, Dazing Touch, Intense Spells, Force Missile, Blinding Ray, Grave Touch, Telekinetic Fist).
  - Regole passive con codice: `empowered-cure` (Healer's Blessing, cure ×1,5), `evocation-damage-bonus` (Intense
    Spells, una volta per bersaglio), `channel-undead-bonus` (Sun's Blessing, ignora la resistenza a incanalare).
- **Capacità dei mostri** (`combat.ts`):
  - soffio (`breathWeapon`): cono sui 2 nemici più vicini davanti, linea su tutti i nemici davanti entro la
    lunghezza; un tiro di danno, un tiro salvezza a testa, effetti sul fallimento, ricarica in round;
  - veleno e paralisi sul colpo (`poisons`, `paralysis`): tiro salvezza a ogni turno, cura dopo N salvezze di fila,
    immunità razziali (gli elfi alla paralisi del ghoul);
  - danni alle caratteristiche di un colpo (`abilityDamage`): l'ombra toglie Forza, lo spettro Costituzione e con lei
    punti ferita;
  - aure con effetti (`auras[].effects`, da `tools/data/batches/monsters_aura_effects.py`): fetore del troglodita e
    del ghast, aura minacciosa degli arconti, aspetto orrendo della megera marina, disperazione della mummia; un tiro
    salvezza per mostro e per scontro;
  - guarigione rapida e rigenerazione, ferocia (resta in piedi barcollante fino a −Cos), vulnerabilità (×1,5),
    condizioni permanenti (lo zombi sempre barcollante), resistenza a incanalare.
- **Tiri salvezza situazionali:** i modificatori razziali `vs-…` (contro veleno, paura, incantamento, illusioni),
  il coraggio del guerriero contro la paura, Costituzione per la Tempra e Saggezza per la Volontà quando cambiano.
- **Tratti razziali in scontro:** addestramento difensivo (+4 schivare contro i giganti), odio (+1 contro orchi e
  goblinoidi, o rettili e goblinoidi per lo gnomo), immunità degli elfi al sonno.
- **Durata delle condizioni (correzione):** una condizione di N round dura N turni di chi la porta. Prima una
  condizione di 1 round finiva prima che il bersaglio agisse (il Dazing Touch non aveva effetto) e i potenziamenti
  di 1 round sugli alleati sparivano subito.

### Domanda: il potere del dominio della Guarigione

Nei dati il secondo potere del dominio della Guarigione, **Healer's Blessing**, è di **6° livello** (non 8°): le cure
lanciate sono potenziate (+50%). Ora è attivo come regola passiva (`empowered-cure`), ma l'MVP si ferma al 4° livello,
quindi in partita non si vede ancora.

## Cosa resta inattivo

### Classi (livelli 1–4)

- Talenti del ladro (`rogue-talent`, 2° e 4° livello): si scelgono ma non hanno effetto.
- Aura del chierico: conta solo contro gli incantesimi di individuazione, fuori dall'MVP.
- Legame arcano del mago (oggetto o famiglio).
- Poteri di dominio fino al 4° livello: Speak with Animals, Animal Companion, Touch of Chaos, Calming Touch, Touch of
  Darkness, Bleeding Touch, Touch of Glory, Lore Keeper, Touch of Law, Liberation, Bit of Luck, Vision of Madness, Hand
  of the Acolyte, Wooden Fist, Blast Rune, Copycat, Storm Burst. Servono: tiri ripetuti col migliore (Chaos, Law,
  Luck), sanguinamento, armi a distanza a volontà, immagini illusorie, un compagno animale, prove di Conoscenze.
- Poteri di scuola fino al 4° livello: Resistance, Summoner's Charm, Extended Illusions, Power over Undead, Physical
  Enhancement, Hand of the Apprentice.
- Oltre il 4° livello: 31 poteri di dominio e 9 di scuola (v2).

### Talenti

265 su 311 senza effetto nel dungeon (134 su 178 prima del pacchetto del 19 dicembre sera; i talenti di squadra e
razziali nuovi hanno effetti nei dati ma regole che il motore non gioca ancora): le manovre (Sbilanciare, Disarmare, Spingere, Lottare…), due armi, i
metamagici, i talenti di creazione oltre Scrivere pergamene e Mescere pozioni, quelli legati a regole che il motore non
ha (Combattere alla cieca, Tiro ravvicinato in mischia, Schivare in movimento…).

### Incantesimi completi

Con il pacchetto del 19 dicembre sera le schede complete sono 323 (tutto il Core fino al 3° livello). Per chierico e
mago fino al 2° livello sono 181, di cui 40 lanciabili; le altre restano in grigio. Prima erano 36 su 66; i 30 che
mancavano, con la regola che serve:

| Regola che manca | Incantesimi |
| --- | --- |
| Danni a ogni round | Acid Arrow, Flaming Sphere, Spiritual Weapon |
| Occultamento e immagini | Blur, Mirror Image, Invisibility |
| Evocazioni | Summon Monster I e II |
| Condizioni e azioni negate | Web (in lotta), Color Spray (tabella per DV), Command, Hideous Laughter, Sanctuary |
| Taglia e resistenze | Enlarge Person, Resist Energy, Protection from Arrows, Protection from Evil |
| Cure speciali | Lesser Restoration, Remove Fear, Stabilize, Delay Poison, Bear's Endurance |
| Fuori dallo scontro | Detect Magic, Identify, Find Traps, Grease, Knock, Light, Guidance |
| Scelta del giocatore | Blindness/Deafness |

### Tratti razziali

Stabilità del nano (manovre), avidità e conoscenza della pietra (non c'è terreno), magia gnomesca (capacità magiche e
CD delle illusioni), ferocia del mezzorco, multitalento del mezzelfo.

### Mostri

- Attacchi speciali dei colpi: afferrare (27 mostri), sbilanciare (9), malattie (5), distrazione degli sciami (6),
  attaccarsi, bruciare, intralciare, pietrificazione, ruggine, energia negativa.
- `specialAttacks` (100 mostri): stritolare (10), balzo (7), attacco furtivo (6), artigliare (5), travolgere,
  squartare, inglobare, inghiottire, i vortici e le trombe degli elementali.
- Capacità magiche (`spellLikeAbilities`, 37 mostri): servono le schede degli incantesimi oltre l'MVP; si possono
  attivare subito quelle che usano schede già complete (Magic Missile, Scorching Ray, Sleep, Daze, Doom, Shield, Cure
  Light Wounds, Sound Burst, Glitterdust…).
- Malattie (`diseases`, 8 mostri), licantropia, forma ibrida, attacchi alternativi.
- Difese: tratti degli sciami, incorporeo, invisibilità, nube d'inchiostro, amorfo, scissione, passo etereo, eludere.
- Debolezze: sensibilità e accecamento alla luce, luce del sole (manca la luce nel dungeon).
- Aure senza effetti: cerchio magico, aura innaturale.

## Prossimi passi proposti

1. **Manovre in combattimento** (afferrare, stritolare, sbilanciare, balzo, artigliare): sono le capacità dei mostri
   più comuni e sbloccano i talenti di manovra.
2. **Capacità magiche dei mostri** con le schede già complete, e il profilo tattico `caster`.
3. **Danni a ogni round e occultamento** (Acid Arrow, Flaming Sphere, Spiritual Weapon, Blur, Mirror Image,
   Invisibility), poi le evocazioni.
4. **Talenti del ladro e legame arcano**, poi i poteri di dominio che mancano fino al 4° livello.
5. Malattie, metamagici e il resto dei talenti.
