# Nethrune: Into the Deep

Dungeon crawler in pixel art 8-bit con un Game Master AI e regole di gioco di ruolo d20 sotto licenza OGL 1.0a.
Un eroe e un compagno AI scendono, piano dopo piano, in un dungeon a esagoni: ogni casella innesca almeno un evento
(scontro, tesoro, trappola, incontro fortuito, imprevisto). Il codice applica le regole e tira i dadi, sempre visibili;
il narratore AI scrive solo i testi.

- **Piattaforme:** web (Phaser), installabile come app su telefono, tablet e PC; store in un secondo momento.
- **Lingua:** gioco, dati e codice in inglese; documentazione in italiano.
- **Lancio sul web:** circa 14 mesi, in 6 fasi con una verifica alla fine di ciascuna.

> Il nome del repository (HexDungeon) è provvisorio: il nome del gioco è **Nethrune** (vedi `docs/piano.md`).

## Struttura

| Percorso | Contenuto |
| --- | --- |
| `CLAUDE.md` | Istruzioni per l'agent Master e per gli agent che lavorano sul progetto |
| `docs/` | Piano, roadmap, architettura «Motore e dati», narratore, decisioni |
| `data/` | Dati di gioco in JSON, in inglese, versionati e verificati dai test (personaggio, incantesimi, condizioni, mostri, tattiche) |
| `tools/` | Script dell'agent dei dati: validazione e aiuto per le schede mostro |
| `narrator/` | Prompt di sistema del narratore, casi di prova e soglie |
| `packages/engine/` | Motore delle regole in TypeScript: dadi con seme, regole, eventi, scontri |
| `apps/game/` | Client Phaser (fase 2 in poi) |
| `apps/sheet/` | Scheda del personaggio temporanea: costruisce l'eroe con i calcoli del motore ed esplora i dati (`npm run sheet`) |
| `apps/map/` | Prototipo temporaneo della mappa a esagoni: piani, eventi, schermata di scontro, passaggio di livello, arena di prova (`npm run map`) |
| `apps/server/` | Server di gioco TypeScript: spostamenti, salvataggi, chiamate al narratore (fase 2 in poi) |

## Comandi

```
npm install          # dipendenze di sviluppo (TypeScript)
npm test             # test del motore + validazione dei dati
npm run typecheck    # controllo dei tipi
npm run data:validate # valida i dati (tools/data/validate.py)
npm run sheet        # compila il motore per il browser, scheda temporanea: http://localhost:8765/apps/sheet/
npm run map          # compila il motore per il browser e apre il prototipo: http://localhost:8765/apps/map/
```

Richiede Node.js 22.18 o successivo (esegue TypeScript direttamente) e Python 3 per gli script dei dati.

## Licenza delle regole

Le regole sono Open Game Content sotto OGL 1.0a; le fonti e la Section 15 sono in `data/sources.json`.
Nessun nome proprio di Paizo, nessuna dichiarazione di compatibilità e la parola «Pathfinder» non compare
nell'app né nel marketing. Codice, pixel art e ambientazione di Nethrune non sono Open Game Content.
