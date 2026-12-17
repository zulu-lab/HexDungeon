# dati/

Dati di gioco in JSON, dentro il codice: versionati, verificati dai test e letti dal motore così come sono.
Convenzioni in `CLAUDE.md`, schemi in `docs/motore-e-dati.md`.

| Cartella | Contenuto | Stato |
| --- | --- | --- |
| `personaggio/` | Creazione del personaggio: regole, abilità, razze, classi, kit, talenti, opzioni di classe, fonti OGL | Blocchi 1–3 |
| `mostri/` | Schede mostro | Fase 1 |
| `incantesimi/` | Incantesimi fino al 2° livello per l'MVP | Fase 1 |
| `poteri/` | Capacità di classe, tratti, poteri dei mostri con le primitive di effetto | Fase 1–3 |
| `tattiche/` | Profili tattici di mostri e compagno | Fase 3 |

I file di `personaggio/` sono generati da `strumenti/dati-personaggio/` (`npm run dati:rigenera`): non modificarli a
mano, cambia lo script e rigenera.
