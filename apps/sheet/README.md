# apps/sheet

Scheda del personaggio **temporanea**, per costruire l'eroe ed esplorare i dati di `data/` mentre il motore e il
client crescono: razza, classe e livello, acquisto a punti, talenti con i prerequisiti, abilità, incantesimi, domini e
scuole, kit iniziale; più quattro schede per sfogliare incantesimi, mostri, talenti e condizioni.

Tutti i numeri vengono dal motore (`packages/engine/src/character.ts`, compilato in `dist/web/engine/`): la pagina li
disegna e basta. Errori di regola e scelte aperte sono quelli di `buildProblems` e `pendingChoices`.

```
npm run sheet        # compila il motore e apre http://localhost:8765/apps/sheet/
```

- **Verso la mappa:** la scheda è il passo obbligato di una nuova avventura. Il riquadro del passo sta in fondo
  alla scheda, dopo le abilità, perché si compila dall'alto in basso; in cima una riga dice se la build è pronta e
  porta in fondo. «Next: your companion» passa al compagno («Back: your hero» torna indietro),
  «Descend into the dungeon» lascia il gruppo alla mappa (`nethrune-new-adventure`), che avvia la partita. «Copy hero code» dà lo stesso eroe come testo, da incollare nella mappa
  quando le due pagine non condividono il salvataggio (per esempio pubblicate a indirizzi diversi).
- **Eroe e compagno:** i pulsanti «Your hero» e «Your companion» passano da una scheda all'altra (il compagno si
  salva in `nethrune-sheet-companion`, `?for=companion` lo apre subito); «Use template» parte da un personaggio pronto
  di una delle quattro classi. Ogni modifica si salva da sola. I trucchetti si scelgono nel riquadro degli incantesimi:
  un numero preciso, ognuno a volontà. Lì il mago scrive il suo grimorio (3 + Int al 1° livello) e lo stregone sceglie
  i conosciuti; il chierico prepara dalla lista intera, nel dungeon. Con una partita in corso la scheda avvisa che quella
  partita tiene il suo gruppo: ciò che si costruisce vale per la prossima.
- **Energia e scuole opposte:** il chierico né buono né malvagio sceglie una volta l'energia (cure o infliggi, e
  incanalare energia) nel riquadro dei domini; il mago specialista sceglie due scuole opposte nel riquadro della scuola.
- **In grigio:** talenti, privilegi di classe, abilità, incantesimi e poteri di dominio o di scuola che non hanno
  ancora effetto nel dungeon. Gli elenchi dei talenti mettono prima quelli che funzionano; accanto al talento scelto
  un'etichetta dice se gioca nella schermata di scontro o se crea oggetti nella lobby. Accanto a ogni potere di dominio
  o di scuola si legge se è un'azione di scontro (e quante volte al giorno) o sempre attivo.
- **Salvataggi vecchi:** la versione 1 (`nethrune-sheet-v1`) si converte da sola; un talento salvato senza la sua
  scelta (Arma focalizzata senza l'arma) lascia la casella libera. Un chierico neutrale salvato prima della scelta
  dell'energia la riceve positiva, un mago specialista le due scuole opposte con meno incantesimi nel suo libro
  (`migrateBuild`); scegliere una scuola opposta toglie i trucchetti di quella scuola.

Quando il client Phaser avrà la sua scheda, questa cartella si può togliere.
