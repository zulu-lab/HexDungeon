# Nethrune – dati per la creazione del personaggio, blocchi 1–3 e indice degli incantesimi

Dati presi dal Pathfinder Roleplaying Game Core Rulebook (OGL 1.0a), letti da d20pfsrd.com e dal PRD ufficiale Paizo (legacy.aonprd.com) il 17 dicembre 2026. Contenuti di terze parti e nomi propri di Golarion esclusi.

## File (nel repository: `dati/personaggio/`)

| File | Contenuto |
| --- | --- |
| regole.json | Point buy da 20, punti ferita medi, talenti e aumenti per livello, taglie, allineamenti, lingue, esperienza |
| abilita.json | Le 26 abilità (Conoscenze divisa in 10) |
| razze.json | Le 7 razze base con i tratti standard |
| classi.json | Le 11 classi base, livelli 1–20: progressioni, privilegi, incantesimi al giorno |
| equipaggiamento.json | Armi, armature e oggetti usati nei kit |
| kit.json | Un kit fisso per classe, con costo e oro avanzato |
| talenti.json | I 174 talenti del Core Rulebook, con prerequisiti ed effetti |
| domini.json | I 33 domini del chierico (e i 7 del druido) |
| stirpi.json | Le 10 stirpi dello stregone |
| scuole-arcane.json | Le 8 scuole del mago e l'universalista |
| poteri-ira.json | I 28 poteri d'ira del barbaro |
| talenti-ladro.json | 15 talenti del ladro e 8 talenti avanzati |
| compagni-animali.json | Tabella di avanzamento e 17 compagni animali |
| famigli.json | 11 famigli e tabella dei poteri per livello |
| incantesimi.json | I 623 incantesimi del Core Rulebook: scuola e livello per classe; scheda completa con effetti per i 64 dell'MVP |
| fonti.json | Section 15 dell'OGL, esclusioni e piano dei blocchi |

## Convenzioni

- Distanze in esagoni (1 esagono = 5 piedi = 1,5 m), pesi in libbre, costi in monete di rame (100 mr = 1 mo).
- Nomi in inglese e italiano; i testi brevi per il giocatore sono in inglese, la lingua del gioco.
- Gli incantesimi hanno id dal nome inglese (magic-missile); domini, stirpi e razze rimandano a questi id. Nomi italiani, statistiche ed effetti arrivano dopo.
- Negli incantesimi dell'MVP le aree colpiscono un numero fisso di bersagli: raggio di 2 esagoni = 3, cono di 3 esagoni o quadrato 2x2 = 2, solo alleati o solo nemici = tutti. La forma originale resta in formaOriginale.
- Gli effetti usano le primitive della scheda «Motore e dati» (modificatore, cura, immunità, regola…).

## Rigenerare e controllare

Nel repository gli script scrivono in `build/` (costante `OUT` in `build_base.py`, `D` in `valida.py`), cartella
ignorata da git. `translate.py` traduce la build in inglese in `data/character/` con i glossari `glossary_*.py`.
Dalla radice del repository:

```
npm run data:build     # build_*.py, valida.py, translate.py
npm run data:validate  # come sopra, senza scrivere data/character/
```

`valida.py` controlla riferimenti, progressioni confrontate con le tabelle di d20pfsrd, costi dei kit, competenze,
l'indice degli incantesimi e le 64 schede dell'MVP (campi, primitive, tiri salvezza, gittate).
