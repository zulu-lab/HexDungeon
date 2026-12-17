# data/

Dati di gioco in JSON, **in inglese**, dentro il codice: versionati, verificati dai test e letti dal motore così
come sono. Convenzioni in `CLAUDE.md`, schemi in `docs/motore-e-dati.md`.

| Cartella | Contenuto | Stato |
| --- | --- | --- |
| `character/` | Creazione del personaggio: regole, abilità, razze, classi, kit, talenti, opzioni di classe, incantesimi, fonti OGL | Blocchi 1–3, incantesimi I-A e I-B |
| `monsters/` | Schede mostro | Fase 1 |
| `powers/` | Capacità di classe, tratti, poteri dei mostri con le primitive di effetto | Fase 1–3 |
| `tactics/` | Profili tattici di mostri e compagno | Fase 3 |

I file di `character/` sono generati (`npm run data:build`): gli script dell'agent dei dati scrivono una build
italiana, `tools/character-data/translate.py` la traduce. Non modificarli a mano: cambia lo script o il glossario e
rigenera.
