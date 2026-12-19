# Piano – Nethrune: Into the Deep

Sintesi del documento «Piano per un'app RPG con AI Game Master» (13 dicembre 2026, aggiornato al 18 dicembre 2026).
Dettagli tecnici in [motore-e-dati.md](motore-e-dati.md), prompt in [narratore.md](narratore.md), fasi in [roadmap.md](roadmap.md).

## In sintesi

Dungeon crawler in pixel art 8-bit con Game Master AI e regole d20 (Pathfinder 1ª edizione, OGL 1.0a). Sviluppo serale
con l'aiuto dell'AI; lancio sul web in circa 14 mesi, store dopo. L'AI si usa via API (circa 0,0005 $ a scena) e in
combattimento non si usa.

- **Per chi:** nostalgici dei giochi di ruolo da tavolo e delle vecchie edizioni di D&D, in tutto il mondo.
- **Cosa lo distingue:** mappa a esagoni, regole vere con tiri sempre visibili, discesa a piani sempre più difficili,
  abbonamento senza limiti di round.
- **Budget di avvio:** circa 1.000–3.500 € in 14 mesi, più il marketing del lancio.

## Angolo scelto

| Aspetto | Scelta |
| --- | --- |
| Pubblico | Nostalgici delle vecchie edizioni di D&D e dei regolamenti pubblici |
| Esperienza | Dungeon fantasy a piani, più difficili scendendo; ogni spostamento attiva un evento |
| Regole | Pathfinder 1ª edizione (OGL 1.0a), testi da d20pfsrd.com, in parte, più regole della casa |
| Progressione | Esperienza solo uccidendo mostri; al passaggio di livello si recuperano tutti i PF; tiri sempre visibili |
| Party | Un eroe più un compagno AI, creato dal giocatore o pregenerato |
| Grafica | Pixel art 8-bit tra i vecchi Final Fantasy e i giochi AI moderni; mappa a esagoni; scontri in schermata a parte |
| Piattaforme | Smartphone, tablet e browser su PC |
| Mercato | Internazionale, inglese come lingua principale |
| Prezzo | Abbonamento senza limiti di round, con un tetto di uso ragionevole |
| Sviluppo | Da solo con l'AI, la sera |

**Nome:** *Nethrune: Into the Deep*; i dungeon successivi cambiano solo il sottotitolo (es. *Nethrune: The Sunken Halls*).
Verifica del 17 dicembre 2026: nessun gioco, app o marchio con questo nome; nethrune.com è già registrato.
Scartati perché già usati: HexDelve, UnderHex, Torchdelve, Lord of Dungeons.

## Concorrenti

| Gioco | Cos'è | Piattaforme | Prezzo |
| --- | --- | --- | --- |
| Dungeon Stage | GM AI con combattimenti tattici, regole SRD 5.1 | Windows | 19,99 $ una tantum |
| AI Game Master – Dungeon RPG | GdR testuale con GM su GPT | iPhone, iPad, Android | gettoni, da 0,99 € per 25 |
| DungeonOne | GdR in solitaria con GM AI | Solo iPhone | gratis con abbonamento |

Nessuno unisce mappa a esagoni in pixel art, regole PF1 e abbonamento senza contatori su telefono, tablet e browser.

## Funzioni

| Funzione | Versione | Note |
| --- | --- | --- |
| Creazione dell'eroe | MVP | 4 classi (guerriero, ladro, chierico, mago); livelli 1–4 |
| Compagno AI | MVP | Creato dal giocatore o pregenerato, con un profilo tattico |
| Mappa del dungeon a esagoni | MVP | Ogni esagono è una casella; entrando si innesca almeno un evento |
| Eventi | MVP | Scontro, tesoro, trappola, incontro fortuito, imprevisto |
| Scontri in stile retrò | MVP | Schermata a parte, tutti su una linea; solo regole nel codice; tiri visibili |
| Incantesimi | MVP | Fino al 2° livello per le classi scelte |
| Salvataggio automatico | MVP | A ogni spostamento; ricaricando si torna a prima della scelta |
| Dungeon generato a piani | MVP | Difficoltà crescente scendendo |
| Progressione | MVP | Esperienza solo dai mostri, PF pieni al passaggio di livello |
| Narratore AI | MVP | Descrive casella ed eventi, fa parlare il compagno |
| Pixel art, UI retrò, chiptune | MVP | |
| Account e salvataggi online | MVP | Email, Google o Apple |
| Abbonamento | MVP | Via web, senza limiti di round, tetto giornaliero |
| Schermata Licenze | MVP | OGL 1.0a e Section 15 |
| Inglese | MVP | Altre lingue dopo il lancio |
| Mappa tattica a esagoni negli scontri | v2 | |
| App Store e Google Play | v2 | Stessa app web impacchettata |
| Altre classi e livelli più alti | v2 | |
| Nuovi dungeon con sottotitolo | v2 | |

## Quest e progressione

Decisioni del 18 dicembre 2026; dettagli in [motore-e-dati.md](motore-e-dati.md#quest-e-progressione).

- **Un gruppo di piani per livello**, della stessa difficoltà. Con i PE del livello successivo la quest principale
  porta al boss; battuto il boss si scende al gruppo dopo. Piani per gruppo variabili.
- **Difficoltà dal livello medio del gruppo** (livello − 1, perché il gruppo ha meno di quattro membri): da facile
  (APL − 1) a epico (APL + 3). Il budget di uno scontro sono i PE del GS scelto, come nel PF1.
- **Quest:** una principale per gruppo di piani (un boss o un luogo) e al massimo una secondaria, che si può
  rifiutare e non scade. Il motore sceglie schema, bersaglio, condizione e ricompensa; l'AI racconta e fissa pochi
  fatti nuovi nel canone.
- **Ricompense:** oggetti, monete e materiali, mai PE.
- **Crafting:** regole del manuale (`crafting.json`) più due della casa: i materiali del dungeon (`materials.json`,
  uno per talento di creazione, da 100, 300 o 500 mo) si vendono al loro valore e valgono il doppio per un oggetto
  magico del loro tipo, gli oggetti comuni si pagano solo in monete; il lavoro avanza a periodi di 36 ore reali (un
  timer dell'app), ciascuno pari a un tiro pieno per gli oggetti comuni o a un giorno da 8 ore per quelli magici.
- **Morte:** l'eroe riparte da zero; senza compagno l'eroe prosegue da solo e ne crea uno nuovo nella lobby.
- **Lobby:** ci si torna quando si vuole, tranne durante uno scontro; il dungeon lasciato sparisce e alla discesa
  dopo se ne genera uno nuovo dal gruppo del livello dell'eroe.
  Offre nuovo compagno, riposo e mercanti di pozioni, oggetti magici e pergamene, adatti al livello del personaggio.
- **Fine della partita:** battendo il boss.
- **Scontri coerenti:** il GS segue il livello medio del gruppo (regola del Core Rulebook); un piano ha alcune zone
  con un tema di creature e un covo, la difficoltà tende a salire avvicinandosi al covo, un mostro difficile può
  capitare per caso, lo scontro epico solo al covo dopo una serie di vittorie nella zona.

## Costi stimati

| Voce | Costo | Note |
| --- | --- | --- |
| Strumenti AI per programmare | 20–100 €/mese | |
| Pixel art e audio | 100–400 € | Pacchetti da personalizzare |
| Dominio | 10–40 €/anno | playnethrune.com, nethrune.gg o nethrune.game |
| Server e database | 0–50 €/mese | Piani gratuiti in sviluppo |
| API del narratore | ~0,0005 $ a scena | 100.000 scene/mese ≈ 50 $ |
| Consulenza legale | 500–1.500 € | OGL, privacy, termini, prima del lancio |
| Marketing del lancio | 500–2.000 € | |
| Apple / Google Play | ~99 €/anno, 25 $ una tantum | Solo per gli store |

## Modello di business

- **Prova gratuita:** i primi 3 piani del dungeon, senza richieste di pagamento a metà partita.
- **Abbonamento:** 4,99–7,99 €/mese, con un tetto giornaliero alto che ferma solo gli abusi.
- **Nuovi dungeon:** inclusi nell'abbonamento.
- **Crescita:** creator e community di giochi di ruolo old school.
- Commissioni: sul web solo il servizio di pagamento; negli store UE Apple 26% (15% Small Business), Google 15%.

## Aspetti legali

- **Nome e marchio:** far confermare la ricerca da un legale; deposito EUIPO, classi 9 e 41.
- **Licenza delle regole:** d20pfsrd dichiara Open Game Content (OGL 1.0a) tutto ciò che non è Product Identity;
  WotC ha rinunciato nel 2023 a revocare l'OGL 1.0a.
- **Cosa non usare:** nomi propri di Paizo, logo e grafica di d20pfsrd, contenuti di terzi.
- **Niente compatibilità dichiarata:** la parola «Pathfinder» non compare nell'app né nel marketing.
- **Obblighi OGL nell'app:** schermata «Licenze» con OGL 1.0a completa, indicazione dell'Open Game Content, Section 15.
- **Regole della casa:** diventano Open Game Content; codice, pixel art e ambientazione restano proprietari.
- **AI Act (art. 50, dal 2 agosto 2026):** far capire subito che si interagisce con un'AI.
- **GDPR e minori:** informativa, salvataggi sicuri, cancellazione dell'account; età del consenso digitale 13–16 anni.
- **Contenuti generati:** moderazione sui testi del narratore e dei giocatori.
- **Forma giuridica:** serve almeno una partita IVA; valutare Smart&Start Italia.

## Rischi

- **Complessità delle regole:** si implementa solo ciò che serve al dungeon crawler.
- **Motivazione e continuità:** mostrare il gioco presto, dalla fase 3, a una piccola community di tester.
- **Concorrenza:** Dungeon Stage e simili potrebbero arrivare su telefono.
- **Licenze:** un obbligo OGL dimenticato o un nome Paizo nei dati costa caro → controllo legale prima del lancio.
- **Costi AI e abusi:** tetto giornaliero di scene.

## Prossimi passi

- [x] Scegliere l'angolo del gioco
- [x] Verificare il nome
- [x] Rispondere alle domande aperte di «Motore e dati»
- [x] Scrivere il prompt del narratore
- [ ] Registrare un dominio (playnethrune.com, nethrune.gg o nethrune.game)
- [ ] Depositare il marchio «Nethrune» all'EUIPO, classi 9 e 41
- [ ] Testare il prompt per una settimana con i casi di `narrator/test-cases.json`
- [x] Preparare lo schema JSON e inserire i primi 10 mostri e 10 incantesimi (superato: 200 mostri, 66 incantesimi
  completi e 11 classi, con `validate.py` che controlla tutto)
