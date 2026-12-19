# Roadmap

Lancio sul web in circa 14 mesi (5–10 ore a settimana): prima dungeon e regole, poi il narratore AI.
Si passa alla fase successiva solo se la verifica della fase è superata.

| Fase | Mesi | Contenuto | Verifica per andare avanti | Stato |
| --- | --- | --- | --- | --- |
| 1 · Fondamenta e dati | 1–3 | Nome, dominio, strumenti; schema dei dati; schermata Licenze (OGL + Section 15); 4 classi, mostri e incantesimi fino al 2° livello in JSON | I dati passano i test e il prompt del narratore regge una settimana | **In corso** |
| 2 · Mappa del dungeon ed eventi | 3–5 | Piani a esagoni sempre più difficili; ogni casella con i suoi eventi (scontro, tesoro, trappola, incontro fortuito, imprevisto); salvataggio a ogni spostamento | 5 piani di fila esplorati senza errori, con scontri semplificati | **In corso** (insieme alla fine della fase 1) |
| 3 · Scontri in stile retrò | 5–7 | Schermata di scontro a turni: iniziativa, attacchi, incantesimi fino al 2° livello, condizioni; mostri e compagno con regole scritte; esperienza dai mostri, PF pieni al nuovo livello | 100 scontri simulati senza errori di regole | **In corso** (motore, schermata, compagno e test dei 100 scontri fatti; manca il bilanciamento) |
| 4 · Narratore AI | 7–8 | Descrizioni di caselle ed eventi, riassunti di fine scontro, dialoghi del compagno; moderazione; costo per sessione | 20 sessioni coerenti e costo sotto budget | Da fare |
| 5 · Pixel art e beta | 8–11 | Sprite e tileset 8-bit, UI retrò, chiptune, app web installabile; beta chiusa in inglese | 10 tester arrivano al piano 3 e tornano dopo una settimana | Da fare |
| 6 · Abbonamento e lancio | 11–14 | Account, salvataggi online, abbonamento web, lancio; poi App Store e Google Play | — | Da fare |

## Fase 1 – lavori

- [x] Struttura del repository allineata al piano (questo commit)
- [x] Dati di creazione del personaggio, blocchi 1–3 (`data/`)
- [x] Dati e codice in inglese; da dicembre 2026 l'agent dei dati consegna direttamente i JSON inglesi
- [x] Prompt del narratore v1 e casi di prova (`narrator/`)
- [x] Prompt del narratore v2 con quest e `[CANON]` (18 dicembre 2026) e 6 casi di prova sulle quest
- [x] Scheletro del motore: dadi con seme e caricamento dei dati (`packages/engine/`)
- [ ] Settimana di test del prompt v2 su Llama 3.3 70B (vedi `docs/narratore.md`)
- [x] Indice dei 623 incantesimi del Core Rulebook e 66 schede complete per l'MVP (livelli 0–2 di chierico e mago, evocazioni comprese),
      con effetti nelle primitive (`data/spells.json`)
- [x] 35 condizioni con effetti (`data/conditions.json`) e 8 profili tattici (`data/tactics.json`)
- [x] Indice del Bestiary 1 fino a GS 5 (200 voci: i mefiti divisi nei 10 tipi, i 10 draghi giovani) e tutte le 200 schede complete verificate (fino a GS 5, famigli e animali acquatici compresi) (`data/monsters.json`), con test
- [x] Vocabolario unico tra i file (attacchi, danni, difese, immunità, taglie) e formule al posto delle frasi,
      controllati da `validate.py`; formule calcolate dal motore (`evaluateFormula`)
- [x] Evocazione mostri I e II (primitiva `summon`) con i modelli celestiale e immondo (`data/templates.json`)
- [x] Draghi giovani: cucciolo e molto giovane di nero, bianco e ottone, cucciolo di blu, verde, bronzo e rame,
      con `ageCategory` e il soffio strutturato (`breathWeapon`, anche per segugio infernale, lupo invernale e mefiti)
- [x] Regole di creazione degli oggetti (`data/crafting.json`, con le regole della casa) e 24 materiali di crafting
      (`data/materials.json`: 8 tipi in 3 grandezze)
- [ ] Soffio usato in scontro dai mostri (oggi il motore ne legge i dati, ma i mostri attaccano soltanto)
- [ ] Schema dei poteri (capacità di classe, tratti, poteri dei mostri) con test
- [ ] Profili tattici come regole eseguibili dal motore, non solo frasi
- [x] Scheda del personaggio temporanea per esplorare i dati (`apps/sheet/`)
- [x] Section 15 completa in `data/sources.json`: OGL, System Reference Document, PRD, Core Rulebook, Bestiary e le righe
  delle 9 creature del Tome of Horrors presenti nei dati (mite, vegepygmy, cave fisher, dark creeper, dark stalker,
  iron cobra, yellow musk creeper, yeti, basidirond); `validate.py` le richiede
- [x] Pacchetto dati del 19 dicembre (sera): tutti gli incantesimi del Core fino al 3° livello completi (323), 4 classi
      dell'APG e di Ultimate Magic con le loro opzioni, 15 archetipi, 9 razze dell'Advanced Race Guide, 311 talenti con
      prerequisiti strutturati, effetti per privilegi, tratti e opzioni fino al 4° livello, modelli acquisiti. Classi e
      razze oltre l'MVP solo in modalità sviluppo
- [ ] Testo completo dell'OGL 1.0a e schermata Licenze
- [ ] Dominio e marchio

## Fase 2 – lavori

- [x] Coordinate esagonali, generatore di piani con seme, eventi delle caselle (`packages/engine/src/hex.ts`,
      `dungeon.ts`), tabelle in `data/dungeon.json`
- [x] Partita come stato puro e salvabile: spostamenti, eventi con tiri visibili, scontri (ora sulla schermata di scontro), pozioni,
      discesa, esperienza e livelli fino al 4° (`run.ts`); fatti per il narratore (`narratorFacts`)
- [x] Test della verifica: 5 piani esplorati casella per casella senza errori, su 10 semi
- [x] Prototipo temporaneo nel browser (`apps/map/`, `npm run map`)
- [x] Scheda del personaggio nel motore (`character.ts`): la scheda temporanea e la mappa usano gli stessi calcoli,
      e l'eroe costruito nella scheda gioca sulla mappa
- [x] Schermata di passaggio di livello: talenti, aumenti e gradi dei livelli guadagnati nel dungeon
      (`levelUpChoices`, `chooseLevelUp`; si apre da sola dopo lo scontro che porta al nuovo livello)
- [x] Scontri per livello medio del gruppo (regola del Core Rulebook) e difficoltà coerente: zone con covi, epico solo
      dopo una serie vinta nella zona, mostri erranti, scontri più facili da soli (`dungeon.ts`, `dungeon.test.ts`)
- [x] Interfaccia ripulita per il giocatore: arena di prova, autopilota, seme, modalità test, codici dell'eroe, fatti
      per il narratore, id delle caselle, GS degli scontri, note su ciò che il motore non applica, elenco dei mostri,
      classi e livelli oltre l'MVP compaiono solo in modalità sviluppo (`?dev=1`, `apps/shared/dev.js`); la scheda crea
      un eroe di 1° livello di una classe dell'MVP
- [x] Lobby (`lobby.ts`, `items.ts`): ritorno da qualunque casella tranne in scontro, riposo, nuovo compagno al livello
      dell'eroe, mercanti di pozioni, pergamene e oggetti magici adatti al livello (prezzi da `crafting.json`), vendita
      a metà prezzo, nuovo dungeon alla discesa successiva; pozioni e pergamene usabili tra gli scontri e in scontro,
      oggetti magici indossati che contano sulla mappa e in scontro. Gli oggetti magici sono provvisori
- [x] Scheda del compagno con modelli pronti, modificabile come quella dell'eroe e usabile nella nuova partita e nella
      lobby; scelte di livello facoltative ma definitive una volta fatte (`applyLevelChoices`)
- [x] Prove di abilità negli eventi (`skillChecks` in `dungeon.json`, `skillBonus`): Percezione e Disattivare Congegni
      per le trappole (PE se disattivata), scrigni chiusi, Acrobazia/Scalare/Nuotare/Rapidità di Mano negli
      imprevisti, Diplomazia/Intimidire con gli stranieri, Guarire; il compagno tira quando è il migliore. Restano da
      collegare Conoscenze (riconoscere i mostri) e Furtività (evitare o sorprendere)
- [x] Trucchetti come numero preciso di incantesimi a volontà, scelti nella build e al passaggio di livello
      (`cantripCount`, `cantripOptions`); ordine fisso della nuova avventura: avvio → scheda di eroe e compagno → discesa
- [x] Incantesimi preparati e spontanei (`spellcasting.ts`): chi prepara sceglie una volta dopo ogni riposo (dalla lista
      il chierico, dal grimorio il mago), con lo slot di dominio o di scuola; il chierico converte un incantesimo
      preparato in una cura; chi lancia spontaneamente sceglie i conosciuti a ogni livello; tutto torna col riposo
- [x] Grimorio del mago: gratis 3 + Int alla creazione e 2 a ogni livello, gli altri ricopiati nella lobby da pergamene
      o dal maestro di incantesimi con Sapienza Magica (`learnableSpells`, `learnSpell`, dati `lobby.spellLearning`)
- [x] Talenti con un tasto: opzioni di combattimento (Attacco poderoso, Maestria, Mira letale, Colpo arcano),
      Incalzare, Tiro rapido e i passivi dai loro effetti; Scrivere pergamene e Mescere pozioni nella lobby
- [x] Chierico: energia scelta una volta dal neutrale, incanalare energia in scontro e fra gli scontri; mago: scuole
      opposte (due slot) e grimori trovati negli scrigni da ricopiare; privilegi di guerriero e ladro nel dungeon
- [x] In grigio nella scheda e al passaggio di livello ciò che non ha effetto nel dungeon (talenti, privilegi,
      abilità, incantesimi, poteri di dominio e di scuola)
- [x] Poteri di dominio e di scuola come tasti di scontro con usi al giorno, o passivi nella scheda (`powers.ts`):
      17 su 34 di dominio e 11 su 17 di scuola fino al 4° livello; registro di ciò che resta in `docs/regole-inattive.md`
- [ ] Le orazioni Guidance, Stabilize, Light e Detect Magic, i poteri che restano, i talenti del ladro, il legame
      arcano, le manovre e il combattimento con due armi sono ancora in grigio (`docs/regole-inattive.md`)
- [ ] Quest e progressione (decisioni del 18 dicembre 2026, `docs/motore-e-dati.md`): gruppi di piani per livello
      con il boss (la partita finisce battendolo), quest principale e secondaria con registro e canone,
      tesoro tarato sulla ricchezza per livello, materiali (`materials.json`). Serve `data/quest-schemas.json` dall'agent dei dati
- [ ] Crafting nella lobby: regole del manuale e della casa (`crafting.json`), timer di 36 ore reali per periodo
- [ ] Bilanciamento con le nuove regole degli scontri: oggi il 1° piano è troppo duro senza riposo (vedi
      «Scontri: budget e zone»)
- [ ] Server: una chiamata per spostamento, verifica della mossa col seme, punto di ripresa (`apps/server/`)
- [ ] Bilanciamento con compagno e incantesimi (insieme alla fase 3)

## Fase 3 – lavori

- [x] Motore dello scontro (`packages/engine/src/combat.ts`): una linea senza griglia, iniziativa, azioni standard,
      di movimento, di round completo e passo di 1,5 m, attacchi di opportunità, colto alla sprovvista, critici con
      conferma, riduzione del danno, resistenze e immunità, attacco furtivo, condizioni da `conditions.json`
- [x] Incantesimi letti dalle primitive di effetto (`spellSupport` dice cosa è lanciabile), resistenza agli
      incantesimi, tiri salvezza, lancio sulla difensiva; incantesimi al giorno con i bonus della caratteristica
- [x] Profili tattici eseguibili per i mostri (`aggressive`, `archer`, `coward`, `cowardly-archer`, `pack`,
      `predator`, `mindless`; `caster` per ora come `aggressive`)
- [x] Schermata di scontro nel prototipo (`apps/map/`): linea con le pedine, ordine di iniziativa, bersaglio, azioni
      legali raggruppate, registro con tutti i tiri; arena di prova contro qualsiasi creatura
- [x] Test della verifica: 100 scontri simulati senza errori di regole (`combat.test.ts`), stesso seme stessi tiri
- [x] Compagno con il suo profilo (difensore, guaritore, arciere): sceglie solo tra le azioni legali, PE divisi,
      passaggio di livello e pozioni suoi, si rialza dopo lo scontro; 100 scontri simulati con il compagno
      (`combat.test.ts`)
- [x] Morente e stabilizzarsi, con la morte a −10 PF (regola della casa, `combat.deathAt`); il compagno può curare
      chi è a terra
- [x] Effetti degli incantesimi nelle statistiche (CA, attacco, tiri salvezza, con le regole di cumulo e l'armatura
      indossata) e oltre lo scontro: durano sulla mappa, scendono a ogni mossa, finiscono col riposo; incantesimi
      fra gli scontri (`effects.test.ts`)
- [x] Capacità dei mostri sull'eroe: soffio con ricarica, veleno e paralisi con tiri ripetuti, danni alle
      caratteristiche, aure, guarigione rapida, rigenerazione, ferocia, vulnerabilità, condizioni permanenti;
      tiri salvezza situazionali e tratti razziali in scontro (`abilities.test.ts`)
- [x] Durata delle condizioni: N round valgono N turni di chi le porta (prima quelle di 1 round non avevano effetto)
- [ ] Capacità magiche, malattie, manovre (afferrare, stritolare, sbilanciare, balzo, artigliare) e il resto delle
      capacità dei mostri: elenco e ordine proposto in `docs/regole-inattive.md`
- [ ] Bilanciamento: con l'autopilota nessuna classe arriva in fondo su 200 semi, anche con il compagno. Da decidere:
      riposi o cure tra gli scontri, numero di scontri per piano, traccia di esperienza, budget con il compagno

## Piano dei blocchi di dati del personaggio

| Blocco | Contenuto | Stato |
| --- | --- | --- |
| 1 | Regole di creazione, 26 abilità, 7 razze base, 11 classi base (livelli 1–20), kit iniziali | Fatto |
| 2 | Opzioni delle classi base: domini, scuole arcane, stirpi, poteri d'ira, talenti del ladro, compagni animali, famigli | Fatto |
| 3 | Talenti del Core Rulebook (174) | Fatto |
| 4 | Equipaggiamento completo del Core Rulebook | Da fare |
| 5 | Advanced Player's Guide: alchimista, cavaliere, inquisitore, oracolo, evocatore, strega; archetipi, talenti, tratti | Da fare |
| 6 | Advanced Race Guide: altre razze, tratti alternativi, opzioni della classe preferita | Da fare |
| 7 | Ultimate Magic e Ultimate Combat: magus, pistolero, ninja, samurai; archetipi e talenti | Da fare |
| 8 | Advanced Class Guide: 10 classi ibride | Da fare |
| 9 | Occult Adventures: 6 classi occulte | Da fare |
| 10 | Unchained, Ultimate Intrigue, Ultimate Wilderness e altri: classi rivedute, vigilante, shifter | Da fare |
| 11 | Classi di prestigio Paizo, senza nomi di Golarion | Da fare |
| I-A | Indice di tutti gli incantesimi del Core Rulebook: scuola e livello per classe | Fatto |
| I-B | Statistiche ed effetti dei 66 incantesimi dell'MVP, evocazioni comprese | Fatto |
| C | Condizioni del Core Rulebook con effetti | Fatto |
| M-A | Indice dei mostri del Bestiary 1 fino a GS 5 | Fatto |
| M-B | Schede complete dei mostri fino a GS 5, verificate pagina per pagina; draghi giovani; evocazioni | Fatto: 200 mostri (draghi giovani compresi) ed evocazioni |
| I-C | Statistiche ed effetti degli altri incantesimi del Core Rulebook; nomi italiani | Da fare |

Lo stato autorevole dei blocchi è anche in `data/sources.json`.
