# apps/map

Prototipo **temporaneo** della mappa a esagoni (fase 2), per vedere il motore all'opera prima del client Phaser:
piani generati dal seme, ci si sposta di casella in casella, ogni casella nuova innesca un evento con tutti i tiri
visibili, la scala porta al piano successivo. La partita si salva nel browser a ogni mossa e riprende al ricaricamento.
Gli scontri si giocano a turni sulla schermata di scontro, e un nuovo livello apre la schermata di passaggio di
livello.

Tutte le regole stanno in `packages/engine/` e le tabelle in `data/dungeon.json`: questa pagina disegna e basta.
Il motore si compila in JavaScript per il browser in `dist/web/engine/` (non versionato) con
`tsc -p packages/engine/tsconfig.web.json`.

```
npm run map   # compila e apre http://localhost:8765/apps/map/
```

- **Racconto in cima:** il riquadro in cima alla pagina dice dove si trova il gruppo e ha due schede. «Narrator» è
  il diario dell'avventura in frasi brevi, senza dadi (una voce per evento, per piano e per la lobby, salvata con la
  partita in `journal`): tiene il posto del narratore AI, che non è ancora collegato. «Full log (every roll)» è il
  registro completo, con tutti i tiri.
- **Nuova avventura:** «New adventure» (o la schermata d'avvio) porta alla scheda: prima l'eroe, poi il compagno,
  poi la discesa, che torna qui e avvia la partita. In modalità sviluppo «Quick run» apre la finestra con eroi pronti,
  codici, seme e modalità test.
- **Eroe:** quello costruito nella scheda; in «Quick run» anche un codice eroe incollato, oppure
  uno degli eroi pronti per le 4 classi dell'MVP. Ha il kit della classe (`data/kits.json`) e i numeri della scheda;
  un eroe con errori di regola o fuori dai limiti dell'MVP non parte. Le partite salvate prima della schermata di
  scontro (versioni 1 e 2) non si riprendono; le altre ricevono i campi aggiunti dopo (`migrateRun`: energia del
  chierico neutrale, scuole opposte del mago specialista), anche quelle dell'arena.
- **Compagno AI:** al passo 2 della scheda (o in «Quick run») si sceglie il compagno (pronto, dalla scheda, da un codice o nessuno),
  il nome, il profilo in combattimento (difensore, guaritore, arciere) e il carattere per il narratore. Gioca i suoi
  turni da solo; nel riquadro «Party» ha i suoi PF, le sue pozioni, i suoi incantesimi e le sue scelte di livello.
- **Preparare gli incantesimi:** chierico e mago scelgono dopo ogni riposo, una volta e prima di lanciare, gli
  incantesimi del giorno (pulsante «Prepare spells», finestra con uno slot per riga e lo slot di dominio o di scuola).
  Il riquadro mostra cosa resta fino al prossimo riposo; il passaggio di livello aggiunge le pagine gratuite del grimorio
  o gli incantesimi conosciuti. Nella lobby il mago ricopia altri incantesimi da una pergamena («Copy») o dal maestro di
  incantesimi («Learn»), con un tiro di Sapienza Magica mostrato nel messaggio, e anche dai grimori trovati negli
  scrigni (che restano nello zaino).
- **Talenti e poteri:** nel riquadro «Party» ogni membro ha l'elenco dei suoi talenti (in grigio quelli senza effetto
  nel dungeon) e gli usi di incanalare energia del chierico. Nella lobby chi ha Scrivere pergamene o Mescere pozioni
  sceglie l'oggetto e preme «Make» (uno al giorno, il tiro nel messaggio). Nella schermata di scontro il gruppo
  «Feats and powers» raccoglie le opzioni dei talenti (Attacco poderoso…, gratuite, fino al turno dopo) e incanalare
  energia e i poteri di dominio e di scuola con gli usi rimasti (tornano col riposo); Incalzare e Tiro rapido stanno
  fra gli attacchi.
- **Incantesimi ed effetti:** fra uno scontro e l'altro l'eroe (e il compagno lanciatore) può lanciare incantesimi
  che curano o durano, scelti da un elenco del motore (pulsante «Cast»). CA, attacco, danni e tiri salvezza dei
  pannelli contano gli effetti attivi, mostrati con il tempo che resta; durano oltre lo scontro e finiscono col
  riposo sulle scale. Sotto 0 PF un eroe è morente; muore a −10.
- **Modalità di prova:** l'eroe non cade, per esplorare tutti i piani (la verifica della fase 2).
- **Fatti per il narratore:** l'oggetto FACTS della casella attuale, da usare nella settimana di prova del prompt.
- **Schermata di scontro:** la linea con le pedine (esagoni numerati, PF sopra ogni pedina), l'ordine di
  iniziativa (un clic su un nemico lo sceglie come bersaglio), cosa resta del turno, le sole azioni legali raggruppate
  in Attack, Spells, Move e Other, e il registro con tutti i tiri. «Autopilot: one action» fa giocare l'eroe al motore
  per un'azione.
- **Passaggio di livello:** talenti per gli slot nuovi, aumenti di caratteristica e gradi di abilità; si può
  lasciare una scelta per dopo (pulsante «Level-up choices» nel riquadro dell'eroe).
- **Arena di prova** («Practice fight»): l'eroe della partita (a PF pieni), quello della scheda o uno pronto, con o
  senza compagno, contro
  1–4 creature di qualsiasi scheda completa, ordinate per GS. Ha un suo salvataggio e non tocca la partita.
- Gli sprite pixel stanno in `apps/shared/sprites.js`, in comune con la scheda: ogni sprite è fatto di livelli di
  righe di testo (una lettera per pixel) e riceve la stessa rifinitura: luce dall'alto a sinistra (bordi illuminati e bordi in ombra, tre toni da un colore) e contorno selettivo, cioè un tono profondo del colore che tocca, più scuro dal lato dell'ombra, invece del nero uniforme. L'eroe si compone dalla classe e
  dall'equipaggiamento (`sprite(classe, gearOf(eroe))`): armatura (cuoio, cuoio borchiato, pelle, scaglie con
  elmo), arma o bastone in mano, scudo al braccio, e mantello, cintura o amuleto comprati nella lobby; un'arma o
  un'armatura +1 brilla. Lo stesso eroe sta sulla casella della mappa, nel riquadro del gruppo, nello scontro e nella
  scheda. Le caselle hanno icone pixel (`cellIcon`): scrigno di legno con fasce di ferro, spade incrociate, tagliola,
  straniero con lanterna, crollo, scale in un arco di pietra, «?» per le stanze non esplorate; la legenda usa le stesse.
  Ogni tipo di creatura ha il suo sprite 16 x 16 (`monsterSprite(tipo, nome, id)`): umanoide, non morto, animale,
  parassita, esterno, bestia magica, drago, umanoide mostruoso, aberrazione, vegetale, folletto, costrutto, melma, più
  le forme di uccello, pesce, serpente, elementale e cubo. L'id sceglie forma e colori (`foeLook`): il colore del drago,
  l'elemento di elementali e mefiti, goblin, coboldi, orchi, zombi, mummie e così via. Nello scontro le creature
  grandi o più grosse stanno un po' più alte.
- Il bilanciamento è ancora provvisorio: anche con il compagno nessuno arriva in fondo (`docs/motore-e-dati.md`).
