# data/

Dati di gioco in JSON, **in inglese**: versionati, verificati dai test e letti dal motore così come sono. Sono la fonte
di verità: li consegna l'agent dei dati, il Master li integra (procedura in `CLAUDE.md`). Dopo ogni modifica:
`npm run data:validate`. Schemi in `docs/motore-e-dati.md`.

| File | Contenuto |
| --- | --- |
| `rules.json` | Acquisto a punti 20, punti ferita, talenti e aumenti per livello, taglie, allineamenti, lingue, esperienza |
| `skills.json` | 35 abilità (26, con Conoscenze divisa in 10) |
| `races.json` | 7 razze base con tratti ed effetti |
| `classes.json` | 11 classi base, livelli 1–20: progressioni, capacità, incantesimi al giorno e conosciuti; incanalare energia con `uses` e `saveDc` |
| `equipment.json`, `kits.json` | Oggetti dei kit e kit iniziale fisso per classe |
| `feats.json` | 174 talenti del Core Rulebook più 4 del Bestiary usati dai mostri (Multiattack, Flyby Attack, Ability Focus, Hover); gli effetti dei talenti che il motore gioca in combattimento vengono da `tools/data/batches/feats_engine_effects.py` (regole `combat-option`, `cleave`, `extra-attack`, `extra-attacks-of-opportunity`) |
| `domains.json`, `bloodlines.json`, `arcane-schools.json` | Domini, stirpi, scuole arcane; i poteri giocati dal motore sono scritti come incantesimi con `ability`, `activation`, `uses` (da `tools/data/batches/powers_engine_effects.py`) |
| `rage-powers.json`, `rogue-talents.json` | Poteri d'ira, talenti del ladro e talenti avanzati |
| `animal-companions.json`, `familiars.json` | Compagni animali e famigli con le loro tabelle |
| `spells.json` | Indice dei 623 incantesimi del Core Rulebook; 66 schede complete dell'MVP (con Evocazione mostri I e II) |
| `conditions.json` | 35 condizioni con effetti |
| `monsters.json` | Indice del Bestiary 1 fino a GS 5; tutte le 200 schede complete, verificate pagina per pagina (10 draghi giovani con `ageCategory`; soffio in `breathWeapon`; effetti delle aure da `tools/data/batches/monsters_aura_effects.py`) |
| `crafting.json` | Creazione degli oggetti dal Core Rulebook (Artigianato con CD e avanzamento; oggetti magici con talenti, costi, tempi e formule dei prezzi) e regole della casa in `houseRules` (materiali al doppio del valore, periodi di 36 ore reali) |
| `materials.json` | 24 materiali di crafting del dungeon: uno per talento di creazione in 3 grandezze (100, 300, 500 mo), con `saleValueCp` |
| `dungeon.json` | Regole della casa del dungeon a esagoni: dimensione dei piani, pesi degli eventi, tesori (con lo scrigno chiuso), trappole, imprevisti, incontri fortuiti, prove di abilità degli eventi (`skillChecks`: `spot`, `disarm`, `check`, `improve`), grimori negli scrigni (`lockedChest.spellbook`), compagno AI (profili, predefiniti, caratteri), budget degli scontri (livello medio del gruppo, PE per GS, difficoltà, zone con covi), schermata di scontro (con la morte a −10 PF, `combat.deathAt`), tempo che passa a ogni mossa (`floor.roundsPerMove`), lobby (`lobby`: piano del nuovo dungeon, riposo, livelli di pozioni e pergamene, mercanti, oggetti magici provvisori con slot, grimorio del mago `spellLearning`: prova, costo di scrittura e maestro di incantesimi) |
| `templates.json` | Modelli di creatura celestiale e immonda, applicati dalle evocazioni |
| `tactics.json` | Profili tattici di mostri e compagno (`defender` e `healer` sono solo del compagno, `archer` è di entrambi) |
| `sources.json` | Fonti con la loro riga della Section 15 (OGL, SRD, PRD, manuali, creature del Tome of Horrors), esclusioni e piano dei blocchi |

Nuove schede mostro: un lotto in `tools/data/batches/` (esempio `monsters_cr2.py`) che importa `tools/data/monster_kit.py`, dichiara ogni scheda verificata con
`monster(...)` e chiama `save()`; si ferma se GS o tipo non corrispondono all'indice.
