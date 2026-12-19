# data/

Dati di gioco in JSON, **in inglese**: versionati, verificati dai test e letti dal motore così come sono. Sono la fonte
di verità: li consegna l'agent dei dati, il Master li integra (procedura in `CLAUDE.md`). Dopo ogni modifica:
`npm run data:validate`. Schemi in `docs/motore-e-dati.md`.

| File | Contenuto |
| --- | --- |
| `rules.json` | Acquisto a punti 20, punti ferita, talenti e aumenti per livello, taglie, allineamenti, lingue, esperienza |
| `skills.json` | 35 abilità (26, con Conoscenze divisa in 10) |
| `races.json` | 7 razze base e 9 dell'Advanced Race Guide (aasimar, tiefling, goblin, hobgoblin, coboldo, orco, catfolk, ratfolk, tengu), con tratti ed effetti; nella scheda il giocatore vede solo le 7 base |
| `classes.json` | 11 classi base e 4 dell'APG e di Ultimate Magic (oracolo, magus, strega, alchimista), livelli 1–20: progressioni, capacità con effetti fino al 4° livello, incantesimi al giorno e conosciuti; incantesimi spontanei del chierico e incanalare energia (`uses`, `saveDc`) da `tools/data/batches/classes_engine_fields.py` |
| `equipment.json`, `kits.json` | Oggetti dei kit e kit iniziale fisso per classe |
| `feats.json` | 311 talenti: 174 del Core Rulebook, 4 del Bestiary usati dai mostri, talenti di squadra e razziali di APG, Advanced Race Guide e Ultimate Combat fino al 4° livello, con effetti e prerequisiti strutturati (`races`, `racialTraits`, `ally`…); gli effetti dei talenti che il motore gioca in combattimento vengono da `tools/data/batches/feats_engine_effects.py` (regole `combat-option`, `cleave`, `extra-attack`, `extra-attacks-of-opportunity`) |
| `domains.json`, `bloodlines.json`, `arcane-schools.json` | Domini, stirpi, scuole arcane; i poteri giocati dal motore sono scritti come incantesimi con `ability`, `activation`, `uses` (da `tools/data/batches/powers_engine_effects.py`) |
| `rage-powers.json`, `rogue-talents.json` | Poteri d'ira, talenti del ladro e talenti avanzati |
| `animal-companions.json`, `familiars.json` | Compagni animali e famigli con le loro tabelle |
| `spells.json` | Indice di 731 incantesimi (623 del Core Rulebook, 108 di APG e Ultimate Magic); 323 schede complete: tutti gli incantesimi del Core fino al 3° livello |
| `conditions.json` | 35 condizioni con effetti |
| `monsters.json` | Indice del Bestiary 1 fino a GS 5; tutte le 201 schede complete (con la formica gigante operaia), verificate pagina per pagina (10 draghi giovani con `ageCategory`; soffio in `breathWeapon`; effetti delle aure da `tools/data/batches/monsters_aura_effects.py`) |
| `crafting.json` | Creazione degli oggetti dal Core Rulebook (Artigianato con CD e avanzamento; oggetti magici con talenti, costi, tempi e formule dei prezzi) e regole della casa in `houseRules` (materiali al doppio del valore, periodi di 36 ore reali) |
| `materials.json` | 24 materiali di crafting del dungeon: uno per talento di creazione in 3 grandezze (100, 300, 500 mo), con `saleValueCp` |
| `dungeon.json` | Regole della casa del dungeon a esagoni: dimensione dei piani, pesi degli eventi, tesori (con lo scrigno chiuso), trappole, imprevisti, incontri fortuiti, prove di abilità degli eventi (`skillChecks`: `spot`, `disarm`, `check`, `improve`), grimori negli scrigni (`lockedChest.spellbook`), compagno AI (profili, predefiniti, caratteri), budget degli scontri (livello medio del gruppo, PE per GS, difficoltà, zone con covi), schermata di scontro (con la morte a −10 PF, `combat.deathAt`), tempo che passa a ogni mossa (`floor.roundsPerMove`), lobby (`lobby`: piano del nuovo dungeon, riposo, livelli di pozioni e pergamene, mercanti, oggetti magici provvisori con slot, grimorio del mago `spellLearning`: prova, costo di scrittura e maestro di incantesimi) |
| `templates.json` | Modelli semplici (celestiale, immondo, avanzato) e acquisiti (scheletro, zombi, con varianti) |
| `archetypes.json` | 15 archetipi dell'APG |
| `mysteries.json`, `magus-arcana.json`, `witch-options.json`, `alchemist-discoveries.json` | Opzioni delle quattro classi nuove: misteri, arcani, malefici e patroni, scoperte |
| `tactics.json` | Profili tattici di mostri e compagno (`defender` e `healer` sono solo del compagno, `archer` è di entrambi) |
| `sources.json` | Fonti con la loro riga della Section 15 (OGL, SRD, PRD, manuali, creature del Tome of Horrors), esclusioni e piano dei blocchi |

Nuove schede mostro: un lotto in `tools/data/batches/` (esempio `monsters_cr2.py`) che importa `tools/data/monster_kit.py`, dichiara ogni scheda verificata con
`monster(...)` e chiama `save()`; si ferma se GS o tipo non corrispondono all'indice.
