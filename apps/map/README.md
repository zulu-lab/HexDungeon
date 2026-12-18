# apps/map

Prototipo **temporaneo** della mappa a esagoni (fase 2), per vedere il motore all'opera prima del client Phaser:
piani generati dal seme, ci si sposta di casella in casella, ogni casella nuova innesca un evento con tutti i tiri
visibili, la scala porta al piano successivo. La partita si salva nel browser a ogni mossa e riprende al ricaricamento.

Tutte le regole stanno in `packages/engine/` e le tabelle in `data/dungeon.json`: questa pagina disegna e basta.
Il motore si compila in JavaScript per il browser in `dist/web/engine/` (non versionato) con
`tsc -p packages/engine/tsconfig.web.json`.

```
npm run map   # compila e apre http://localhost:8765/apps/map/
```

- **Eroe:** quello costruito nella scheda (`apps/sheet`, pulsante «Play on the map»), un codice eroe incollato, oppure
  uno degli eroi pronti per le 4 classi dell'MVP. Ha il kit della classe (`data/kits.json`) e i numeri della scheda;
  un eroe con errori di regola o fuori dai limiti dell'MVP non parte. Le partite salvate prima della scheda nel motore
  (versione 1) non si riprendono.
- **Modalità di prova:** l'eroe non cade, per esplorare tutti i piani (la verifica della fase 2).
- **Fatti per il narratore:** l'oggetto FACTS della casella attuale, da usare nella settimana di prova del prompt.
- Senza incantesimi né compagno l'eroe da solo fatica: il bilanciamento arriva con la fase 3.
