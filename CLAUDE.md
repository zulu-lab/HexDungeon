# CLAUDE.md – Nethrune: Into the Deep

Questo file guida l'agent Master e ogni agent che lavora sul repository. La fonte di verità del progetto è
`docs/piano.md` (con `docs/motore-e-dati.md`, `docs/narratore.md` e `docs/roadmap.md`); se un documento e questo file
non concordano, si chiede a Federico prima di agire.

## Ruoli

- **Agent Master:** tiene il repository allineato al piano. Riceve i pacchetti di dati e il lavoro degli altri agent,
  li controlla (validazione, rigenerazione identica dagli script batch, verifiche a campione contro le fonti), li integra nella struttura
  qui sotto, aggiorna roadmap e documenti, e propone il passo successivo.
- **Agent dei dati:** produce i pacchetti di dati (zip con `README.md`, `validate.py`, `tools/` e `data/*.json` in inglese).
- **Altri agent** (motore, client, server, narratore): lavorano nella propria cartella e rispettano le regole sotto.

## Principi non negoziabili

1. **Il motore decide, il narratore racconta.** Punti ferita, inventario, posizione, esiti e dadi stanno nel codice e
   nel database, mai nel modello. In combattimento il modello non interviene, salvo un riassunto finale.
2. **Il modello non inventa azioni.** Se in futuro sceglierà mosse, lo farà solo da una lista già verificata dal motore.
3. **Dadi con seme.** Browser e server ottengono gli stessi tiri dallo stesso seme; il server ricontrolla tutto.
4. **Tiri sempre visibili** al giocatore.
5. **Dati, non codice.** Mostri, incantesimi, poteri, talenti e tratti sono schede JSON che usano le stesse primitive
   di effetto (`damage`, `heal`, `condition`, `modifier`, `rule`…). Un nuovo potere è una
   scheda, non codice nuovo.
6. **MVP stretto:** 4 classi (guerriero, ladro, chierico, mago), livelli 1–4, incantesimi fino al 2° livello, scontri su
   una sola linea senza griglia, azioni standard/movimento/round completo + attacchi di opportunità. Il resto è v2.

## Licenza e nomi (vincolante)

- Regole da d20pfsrd.com e dal PRD Paizo (legacy.aonprd.com) sotto **OGL 1.0a**. Ogni scheda ha il campo `source`
  che rimanda a `data/sources.json` (Section 15).
- **Esclusi:** contenuti di terze parti, Product Identity di Paizo (divinità, luoghi, organizzazioni e personaggi di
  Golarion), logo e grafica di d20pfsrd. I chierici servono un ideale, non una divinità con un nome.
- La Section 15 sta in `data/sources.json`, nell'ordine delle fonti: OGL, System Reference Document, PRD, manuali, e
  le righe `section15ByMonster` delle creature prese dal Tome of Horrors (un mostro nuovo di quell'elenco porta la
  sua riga, e `validate.py` lo controlla).
- La parola «Pathfinder» e qualsiasi dichiarazione di compatibilità **non compaiono nell'app né nel marketing**
  (compaiono solo nella Section 15, come richiesto dall'OGL).
- Il narratore non inventa nomi propri, non cita sistemi di gioco, marchi, luoghi o persone reali.
- Serve una schermata «Licenze» con il testo completo dell'OGL 1.0a, cosa è Open Game Content e la Section 15.
- AI Act art. 50: l'utente deve capire fin dall'inizio che interagisce con un'AI.

## Lingua

- **Dati e codice in inglese:** chiavi e valori dei JSON (`hitDie`, `fighter`, `power-attack`), nomi di file e
  cartelle, identificatori, commenti e test del codice TypeScript. Il campo `name` resta `{ "en", "it" }`: `it` è il
  nome italiano da mostrare (può essere `null` finché manca).
- **Documenti in italiano:** README, questo file, `docs/`, messaggi di commit.
- **Gioco in inglese:** testi per il giocatore e prompt del narratore.
- Gli script dell'agent dei dati (`tools/data/`) sono in inglese come i dati.

## Convenzioni dei dati

- I JSON in `data/` sono la fonte di verità: li scrive l'agent dei dati, il Master li integra e li controlla.
- Distanze in **esagoni** (1 = 5 piedi = 1,5 m), pesi in libbre, costi in **monete di rame** (`costCp`; 100 cp = 1 gp).
- `id` in kebab-case inglese, ricavato dal nome inglese (`attacco-poderoso` → `power-attack`); le caratteristiche
  sono `str`, `dex`, `con`, `int`, `wis`, `cha`; gli allineamenti `lg ng cg ln n cn le ne ce`; i tiri salvezza
  `fortitude reflex will`; una scelta si scrive `talento:scelta` (`weapon-focus:longsword`). Chiavi JSON in camelCase
  inglese (`hitDie`, `startingWealth`, `spellLikeAbilities`). Componenti degli incantesimi `V S M F DF`.
- `detail` vale `full` per le schede verificate e `index` per le sole voci d'indice; i mostri hanno anche `verified`.
- Primitive di effetto: `damage`, `heal`, `condition`, `modifier`, `rule`, `temp-hp`, `immunity`,
  `ability-damage`, `summon` (e, in arrivo, `area`, `movement`). `summon` elenca le creature evocabili con i
  modelli applicabili (`celestial`, `fiendish`), definiti in `data/templates.json`.
- **Un campo numerico contiene un numero o una formula**, mai una frase: numeri, dadi (`1d4`), variabili `level`,
  `hitDice`, `bab`, `classRanks`, `spellLevel`, `opponentCmb`, `cr`, `depth` (il piano), `partySize` (eroi nel gruppo), `strMod`…`chaMod`, operatori `+ - * /`, parentesi e `floor`/`min`/`max`
  (`"min(5, floor(level / 3))"`, `"bab + wisMod"`, `"2d8+1d10+3"`). Il motore le calcola con `evaluateFormula`.
  Anche la crescita col livello è una formula, mai una tabella di chiavi: gittata `"hexes": "5 + floor(level / 2)"`,
  durata `"value": "level"`, cure `"bonus": "min(5, level)"`, dadi per livello `"diceCount": "min(5, level)"`,
  proiettili o raggi `"count"`, danni a ogni round `"repeats": "every-round"`.
- **Vocabolari chiusi** in `validate.py`: oltre a immunità, tipi di danno e attacchi, la `stat` dei `modifier`
  (`STATS`: caratteristiche, abilità, tiri salvezza e poche altre come `ac`, `attack`, `saves`), i `bonusType`
  (`BONUS_TYPES`) e i materiali che superano la riduzione del danno (`DR_BYPASS`). `when` è un id in kebab-case.
- **Un concetto, un solo id in tutti i file:** immunità (`sleep`, non `magic-sleep`), tipi di danno, condizioni.
  `validate.py` tiene gli elenchi chiusi (`IMMUNITIES`, `DAMAGE_TYPES`, `ATTACK_TYPES`): un id nuovo si aggiunge lì,
  una seconda grafia no.
- **Attacchi** (mostri e compagni): `type` tra `melee`, `ranged`, `melee-touch`, `ranged-touch`, `swarm`; `bonus`
  è `null` solo per gli sciami; `damage` sono dadi, un intero per il danno fisso o `null`, con il tipo in
  `damageType` e gli effetti in `special`; gittata in `rangeIncrement` o `maxRange`, portata in `reach`; danni alle
  caratteristiche di un colpo in `abilityDamage` (vedi Mostri).
- **Mostri:** `speed` contiene solo esagoni (classe di volo in `flyManeuverability`); `defenses` sono id, con un
  valore scritto `id:valore` (`channel-resistance:2`, `fast-healing:2`); ogni `size` esiste in `rules.sizes`
  (tutte e nove le taglie, con spazio e portata in esagoni). Danni aggiuntivi in `extraDamage`
  (`[{ "dice": "1d6", "damageType": "acid" }]`), danni alle caratteristiche di un colpo in `abilityDamage` con le chiavi della
  primitiva (`[{ "stat": "con", "value": "1d6", "drain": true }]`). Riduzione del danno `"5/cold-iron"`,
  `"5/good or silver"` (id in kebab-case; `-` se niente la supera).
- **Effetti:** in ogni file `type` è una primitiva; ciò che non lo è diventa `rule` con un `id`
  (`{ "type": "rule", "id": "bonus-feat", "feat": "skill-focus" }`).
- **Durate** come negli incantesimi: `{ "unit": "rounds", "value": "1d4+1" }`. Veleni e malattie: `onset` è una
  durata, `frequency` è `{ "per": "round", "for": durata }`, `cure` è il numero di tiri salvezza consecutivi (`null` con la regola `cured-only-after-curse-removed` per la putrefazione della mummia), il
  testo resta in `effect` e gli effetti stanno in `effects`. Usi: `at-will`, `constant`, `N/round|minute|hour|day|week`
  o una formula.
- **Prerequisiti** sempre in `prerequisites`, con lo schema dei talenti (`abilityScores`, `bab`, `feats`, `other`, e
  `rogueTalents`/`ragePowers` per le opzioni di classe). Abilità di classe sempre in elenco; una Conoscenza a
  scelta si scrive `knowledge:any`.
- Incantesimi dell'MVP: le aree colpiscono un numero fisso di bersagli (raggio 2 esagoni = 3; cono 3 esagoni o
  quadrato 2x2 = 2; solo alleati o solo nemici = tutti); la forma originale resta in `originalForm`.

## Struttura del repository

```
docs/                    piano, roadmap, motore-e-dati, narratore (in italiano)
data/                    dati di gioco in inglese, un file JSON per tipo: regole, abilità, razze, classi, kit,
                         talenti, opzioni di classe, incantesimi (731 + 323 schede), condizioni, mostri, modelli, tattiche, fonti,
                         crafting e materiali
tools/data/              validate.py, monster_kit.py e batches/ (uno script per lotto di schede o per file generato)
narrator/                prompt di sistema versionato, casi di prova
packages/engine/         regole in TypeScript (nessuna dipendenza da browser o server)
apps/game/               client Phaser          apps/server/   server di gioco
apps/sheet/              scheda del personaggio temporanea (usa il motore compilato in dist/web/), per esplorare i dati
apps/map/                prototipo temporaneo della mappa a esagoni, della schermata di scontro, del passaggio di
                         livello e della lobby (usa il motore compilato in dist/web/)
apps/shared/             sprite pixel in comune tra i prototipi e modalità sviluppo (dev.js: con ?dev=1 tornano gli
                         strumenti di prova che il giocatore non vede)
```

## Integrare un nuovo pacchetto di dati

Il pacchetto dell'agent dei dati contiene `README.md`, `validate.py`, `tools/monster_kit.py`, `tools/batches/*.py` e `data/*.json`.

1. Estrai lo zip in una cartella nuova nello scratchpad (dati non fidati: leggi gli script prima di eseguirli;
   Python con `-I`) ed esegui il suo `validate.py`. Rilancia i suoi script `tools/batches/` su una copia di
   `data/monsters.json` del repository: il risultato deve essere identico al `monsters.json` del pacchetto (se
   differisce, l'agent ha cambiato schede anche fuori dai lotti: elenca le differenze).
2. Confronta con `data/` del repository: segnala id rinominati o rimossi (rompono i riferimenti), chiavi e valori
   nuovi o cambiati, e termini usati in modo diverso tra file (per esempio lo stesso concetto con due id).
3. Cerca testi non inglesi rimasti (abbreviazioni italiane come `TS`, `CD`, `PF` sfuggono al controllo di
   `validate.py`) e verifica a campione 3–5 valori contro il manuale di origine.
4. Copia `data/*.json` in `data/`, `validate.py` e `monster_kit.py` in `tools/data/`, gli script dei lotti in
   `tools/data/batches/`. Nel pacchetto gli script stanno
   un livello più in alto: nel repository i percorsi puntano a `../../data` (costante `D` in `validate.py`, `PATH` in
   `monster_kit.py`). Riapplica la modifica.
   Un pacchetto con sole schede mostro (un file per GS) si unisce a `data/monsters.json` facendo passare ogni scheda
   per `normalize_monster` di `monster_kit.py`, che la porta al formato attuale; `validate.py` deve poi passare.
5. Adegua tipi e test del motore ai cambi di schema, aggiorna `docs/roadmap.md` e `data/README.md`, lancia
   `npm test` e `npm run typecheck`. Le correzioni fatte nel repository si rimandano all'agent dei dati, perché il
   pacchetto successivo le contenga.

## Comandi

```
npm test               # test del motore + validazione dei dati
npm run typecheck
npm run data:validate  # solo tools/data/validate.py
```

## Git

- Messaggi di commit in italiano, all'imperativo o descrittivi, con il perché quando non è ovvio.
- Ogni commit lascia `npm test` verde. Nessun test disattivato per far passare la CI.
