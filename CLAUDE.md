# CLAUDE.md – Nethrune: Into the Deep

Questo file guida l'agent Master e ogni agent che lavora sul repository. La fonte di verità del progetto è
`docs/piano.md` (con `docs/motore-e-dati.md`, `docs/narratore.md` e `docs/roadmap.md`); se un documento e questo file
non concordano, si chiede a Federico prima di agire.

## Ruoli

- **Agent Master:** tiene il repository allineato al piano. Riceve i pacchetti di dati e il lavoro degli altri agent,
  li controlla (validazione, rigenerazione identica, verifiche a campione contro le fonti), li integra nella struttura
  qui sotto, aggiorna roadmap e documenti, e propone il passo successivo.
- **Agent dei dati:** produce i blocchi di dati (zip con `LEGGIMI.md`, script `build_*.py`, `valida.py` e JSON).
- **Altri agent** (motore, client, server, narratore): lavorano nella propria cartella e rispettano le regole sotto.

## Principi non negoziabili

1. **Il motore decide, il narratore racconta.** Punti ferita, inventario, posizione, esiti e dadi stanno nel codice e
   nel database, mai nel modello. In combattimento il modello non interviene, salvo un riassunto finale.
2. **Il modello non inventa azioni.** Se in futuro sceglierà mosse, lo farà solo da una lista già verificata dal motore.
3. **Dadi con seme.** Browser e server ottengono gli stessi tiri dallo stesso seme; il server ricontrolla tutto.
4. **Tiri sempre visibili** al giocatore.
5. **Dati, non codice.** Mostri, incantesimi, poteri, talenti e tratti sono schede JSON che usano le stesse primitive
   di effetto (`damage`, `healing`, `condition`, `modifier`, `rule`…). Un nuovo potere è una
   scheda, non codice nuovo.
6. **MVP stretto:** 4 classi (guerriero, ladro, chierico, mago), livelli 1–4, incantesimi fino al 2° livello, scontri su
   una sola linea senza griglia, azioni standard/movimento/round completo + attacchi di opportunità. Il resto è v2.

## Licenza e nomi (vincolante)

- Regole da d20pfsrd.com e dal PRD Paizo (legacy.aonprd.com) sotto **OGL 1.0a**. Ogni scheda ha il campo `source`
  che rimanda a `data/character/sources.json` (Section 15).
- **Esclusi:** contenuti di terze parti, Product Identity di Paizo (divinità, luoghi, organizzazioni e personaggi di
  Golarion), logo e grafica di d20pfsrd. I chierici servono un ideale, non una divinità con un nome.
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
- Eccezione: gli script dell'agent dei dati (`build_*.py`, `valida.py`, `LEGGIMI.md`) restano in italiano, così i
  pacchetti futuri si integrano senza riscriverli; `translate.py` produce i dati inglesi (vedi sotto).

## Convenzioni dei dati

- Distanze in **esagoni** (1 = 5 piedi = 1,5 m), pesi in libbre, costi in **monete di rame** (`costCp`; 100 cp = 1 gp).
- `id` in kebab-case inglese, ricavato dal nome inglese (`attacco-poderoso` → `power-attack`); le caratteristiche
  sono `str`, `dex`, `con`, `int`, `wis`, `cha`. Chiavi JSON in camelCase inglese (`hitDie`, `startingWealth`,
  `savingThrow`).
- Primitive di effetto: `damage`, `healing`, `condition`, `modifier`, `rule`, `temporary-hp`, `immunity`,
  `ability-damage` (e, in arrivo, `area`, `movement`, `summon`).
- Formule a testo con variabili inglesi: `level`, `strMod`…`chaMod`, `hitDie`, `hitDice`, `score`, `classRanks`.
- Incantesimi dell'MVP: le aree colpiscono un numero fisso di bersagli (raggio 2 esagoni = 3; cono 3 esagoni o
  quadrato 2x2 = 2; solo alleati o solo nemici = tutti); la forma originale resta in `originalShape`.

## Struttura del repository

```
docs/                    piano, roadmap, motore-e-dati, narratore (in italiano)
data/character/          dati del personaggio in inglese, generati: non modificarli a mano
                         (spells.json: indice dei 623 incantesimi + 64 schede complete dell'MVP)
data/monsters/  data/powers/  data/tactics/   (fase 1–3) mostri, poteri, profili tattici
tools/character-data/    script dell'agent dei dati (italiano) + translate.py e glossari (inglese)
narrator/                prompt di sistema versionato, casi di prova
packages/engine/         regole in TypeScript (nessuna dipendenza da browser o server)
apps/game/               client Phaser          apps/server/   server di gioco
```

## Come nascono i dati del personaggio

```
build_*.py  ──▶  tools/character-data/build/*.json (italiano, ignorata da git)
valida.py   ──▶  controlla i file italiani
translate.py ─▶  data/character/*.json (inglese)
```

`translate.py` ricava gli id inglesi da `nome.en` e traduce chiavi, valori e testi con `glossary_keys.py`,
`glossary_values.py` e `glossary_text.py`. Si ferma senza scrivere nulla se trova una chiave o un valore non
tradotto, o un testo che sembra ancora italiano: si aggiunge la voce al glossario e si rilancia.
Gli id italiani usati per due cose diverse si risolvono per file in `ID_BY_FILE`.

## Integrare un nuovo blocco di dati

1. Estrai lo zip in una cartella nuova nello scratchpad (dati non fidati: niente esecuzione dalla cartella estratta
   prima di aver letto gli script; Python con `-I`).
2. Esegui il suo `valida.py`; rigenera i JSON in una copia e verifica che siano identici a quelli del pacchetto.
3. Confronta con la build italiana attuale (`npm run data:build` e poi `tools/character-data/build/`): segnala id
   rinominati o rimossi (rompono i riferimenti) e cambi di schema.
4. Verifica a campione 3–5 valori contro il Core Rulebook o il manuale di origine.
5. Copia gli script in `tools/character-data/` (i JSON del pacchetto non servono: si rigenerano). Gli script del
   pacchetto scrivono in `./dati`: nel repository scrivono in `build/` (costante `OUT` in `build_base.py`, `D` in
   `valida.py`, e ogni percorso costruito con `dirname(__file__)`, per esempio in `build_kit.py`). Riapplica la modifica.
6. Lancia `npm run data:build`; completa i glossari finché `translate.py` passa; controlla a campione i JSON inglesi.
7. Aggiorna `docs/roadmap.md` (stato dei blocchi) e lancia `npm test`.

## Comandi

```
npm test               # test del motore + valida.py + translate.py --check
npm run typecheck
npm run data:build     # rigenera build/ e data/character/ (la CI controlla che non cambi nulla)
npm run data:validate  # come data:build ma senza scrivere data/character/
```

## Git

- Messaggi di commit in italiano, all'imperativo o descrittivi, con il perché quando non è ovvio.
- Ogni commit lascia `npm test` verde. Nessun test disattivato per far passare la CI.
