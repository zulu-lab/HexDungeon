# Nethrune – dati per la creazione del personaggio, blocco 1

Dati presi dal Pathfinder Roleplaying Game Core Rulebook (OGL 1.0a), letti da d20pfsrd.com il 17 dicembre 2026. Contenuti di terze parti e nomi propri di Golarion esclusi.

## File in `dati/`

| File | Contenuto |
| --- | --- |
| regole.json | Point buy da 20, punti ferita medi, talenti e aumenti per livello, taglie, allineamenti, lingue, esperienza |
| abilita.json | Le 26 abilità (Conoscenze divisa in 10) |
| razze.json | Le 7 razze base con i tratti standard |
| classi.json | Le 11 classi base, livelli 1–20: progressioni, privilegi, incantesimi al giorno |
| equipaggiamento.json | Armi, armature e oggetti usati nei kit |
| kit.json | Un kit fisso per classe, con costo e oro avanzato |
| fonti.json | Section 15 dell'OGL, esclusioni e piano dei blocchi |

## Convenzioni

- Distanze in esagoni (1 esagono = 5 piedi = 1,5 m), pesi in libbre, costi in monete di rame (100 mr = 1 mo).
- Nomi in inglese e italiano; i testi brevi per il giocatore sono in inglese, la lingua del gioco.
- Gli effetti usano le primitive della scheda «Motore e dati» (modificatore, cura, immunità, regola…).

## Rigenerare e controllare

```
python3 build_base.py && python3 build_classi.py && python3 build_kit.py && python3 build_fonti.py
python3 valida.py
```

`valida.py` controlla riferimenti, progressioni confrontate con le tabelle di d20pfsrd, costi dei kit e competenze.
