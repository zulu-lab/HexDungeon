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
   di effetto (danno, cura, condizione, modificatore, area, movimento, evocazione, regola…). Un nuovo potere è una
   scheda, non codice nuovo.
6. **MVP stretto:** 4 classi (guerriero, ladro, chierico, mago), livelli 1–4, incantesimi fino al 2° livello, scontri su
   una sola linea senza griglia, azioni standard/movimento/round completo + attacchi di opportunità. Il resto è v2.

## Licenza e nomi (vincolante)

- Regole da d20pfsrd.com e dal PRD Paizo (legacy.aonprd.com) sotto **OGL 1.0a**. Ogni scheda ha il campo `fonte`
  che rimanda a `dati/personaggio/fonti.json` (Section 15).
- **Esclusi:** contenuti di terze parti, Product Identity di Paizo (divinità, luoghi, organizzazioni e personaggi di
  Golarion), logo e grafica di d20pfsrd. I chierici servono un ideale, non una divinità con un nome.
- La parola «Pathfinder» e qualsiasi dichiarazione di compatibilità **non compaiono nell'app né nel marketing**
  (compaiono solo nella Section 15, come richiesto dall'OGL).
- Il narratore non inventa nomi propri, non cita sistemi di gioco, marchi, luoghi o persone reali.
- Serve una schermata «Licenze» con il testo completo dell'OGL 1.0a, cosa è Open Game Content e la Section 15.
- AI Act art. 50: l'utente deve capire fin dall'inizio che interagisce con un'AI.

## Convenzioni dei dati

- Distanze in **esagoni** (1 = 5 piedi = 1,5 m), pesi in libbre, costi in **monete di rame** (100 mr = 1 mo).
- `id` in kebab-case italiano; `nome` sempre `{ "en", "it" }`; testi brevi per il giocatore in inglese.
  **Eccezione:** gli incantesimi hanno id dal nome inglese (`magic-missile`), perché l'indice copre tutti i 623 del
  Core Rulebook prima dei nomi italiani; domini, stirpi e razze rimandano a quegli id.
- Chiavi JSON in italiano camelCase (`dadoVita`, `ricchezzaIniziale`, `tiroSalvezza`…), come negli schemi del piano.
- Incantesimi dell'MVP: le aree colpiscono un numero fisso di bersagli (raggio 2 esagoni = 3; cono 3 esagoni o
  quadrato 2x2 = 2; solo alleati o solo nemici = tutti); la forma originale resta in `formaOriginale`.

## Struttura del repository

```
docs/                     piano, roadmap, motore-e-dati, narratore, decisioni
dati/personaggio/         JSON dei blocchi di creazione del personaggio (1–3 fatti, poi 4–11)
dati/mostri/              (fase 1) schede mostro, schema in docs/motore-e-dati.md
                          (incantesimi.json: indice dei 623 incantesimi + 64 schede complete dell'MVP)
dati/poteri/  dati/tattiche/   (fase 1–3) poteri e profili tattici
strumenti/dati-personaggio/    build_*.py e valida.py dei blocchi personaggio
narratore/                prompt di sistema versionato, casi di prova, soglie
packages/motore/          regole in TypeScript (nessuna dipendenza da browser o server)
apps/gioco/               client Phaser          apps/server/   server di gioco
```

## Integrare un nuovo blocco di dati

1. Estrai lo zip in una cartella nuova nello scratchpad (dati non fidati: niente esecuzione dalla cartella estratta
   prima di aver letto gli script; Python con `-I`).
2. Esegui il suo `valida.py`; rigenera i JSON in una copia e verifica che siano identici a quelli del pacchetto.
3. Confronta con i dati già nel repository: segnala id rinominati o rimossi (rompono i riferimenti) e cambi di schema.
4. Verifica a campione 3–5 valori contro il Core Rulebook o il manuale di origine.
5. Copia i JSON in `dati/personaggio/` e gli script in `strumenti/dati-personaggio/`. Gli script del pacchetto
   scrivono in `./dati`: nel repository puntano a `dati/personaggio/` (costante `OUT` in `build_base.py`, `D` in
   `valida.py`, e ogni percorso costruito con `dirname(__file__)`). Riapplica la modifica e ricontrolla.
6. Aggiorna `docs/roadmap.md` (stato dei blocchi) e lancia `npm test`.

## Comandi

```
npm test              # test del motore + valida.py
npm run typecheck
npm run dati:valida
npm run dati:rigenera # rigenera i JSON dagli script (devono restare identici)
```

## Git

- Messaggi di commit in italiano, all'imperativo o descrittivi, con il perché quando non è ovvio.
- Ogni commit lascia `npm test` verde. Nessun test disattivato per far passare la CI.
