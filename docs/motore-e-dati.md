# Motore e dati

In Nethrune il codice applica le regole e il modello da 70B si limita a raccontare. In combattimento il modello non
interviene, se non per un riassunto finale.

## Architettura

```
App di gioco (Phaser, web) ──WebSocket──▶ Motore di gioco (server TypeScript, regole PF1 e dadi) ──HTTPS──▶ Narratore AI
        │ abbonamento                         │ salva lo stato              │ controllo testi          (Llama 3.3 70B o simili,
        ▼                                     ▼                             ▼                         solo testi, mai regole)
Pagamenti (Stripe web, store dopo) ──esito──▶ Database Postgres         Moderazione
                                              (giocatori, partite,       (filtro su azioni
                                               stato, riassunti)          e risposte)
```

- L'app parla solo con il motore. Il motore applica le regole, salva lo stato, chiede al narratore solo i testi, li
  filtra e riceve da Stripe l'esito dei pagamenti.
- Per database, login e tempo reale va bene **Supabase** (tutto in un servizio).
- Mostri, incantesimi e poteri sono **file JSON dentro il codice** (`dati/`), versionati e verificati dai test.
  Postgres serve solo per giocatori e partite: il motore è veloce e funziona anche offline.
- Il fornitore del modello si cambia con una riga di configurazione.

Nel repository: le regole pure stanno in `packages/motore/` (nessuna dipendenza da browser o server, così le usano
entrambi), il client in `apps/gioco/`, il server in `apps/server/`.

## Chi parla con chi

Una chiamata al server per spostamento; gli eventi si giocano nel browser.

1. **Spostamento:** il giocatore conferma la casella successiva. Il browser manda «vado in B» + il registro della
   casella A appena giocata.
2. Il server verifica il registro con il seme dei dadi, salva il punto di ripresa, tira l'evento di B, manda al
   narratore i fatti dell'evento e riceve il testo della scena.
3. Il server risponde con evento, seme e testo.
4. **Evento nella casella:** si gioca nel browser, senza server: mostra testo e grafica, gioca l'evento col seme,
   aggiorna eroe e compagno, attende la scelta.

Il riassunto di uno scontro parte insieme allo spostamento successivo (`previous_event` nei fatti del narratore).

## Combattimento senza il modello

| Opzione | Come funziona | Vantaggi | Svantaggi |
| --- | --- | --- | --- |
| **Regole scritte (scelta)** | Mostri e compagno scelgono per priorità fisse («sotto il 30% dei PF beve una pozione») | Istantanea, gratuita, prevedibile, testabile | Meno sorprese |
| Modello piccolo 3–8B | Sceglie tra azioni legali calcolate dal motore | Varietà, costa pochissimo | Più lenta, scelte strane |
| Modello da 70B | Decide e racconta ogni mossa | Atmosfera | Lenta, costosa, errori di regole |

- **Il modello non inventa azioni:** potrà solo scegliere da una lista di mosse già verificate.
- **Dadi con seme:** a inizio scontro il server fissa il seme; browser e server ottengono gli stessi tiri.
- **Registro di combattimento retrò:** frasi a modello («The goblin hits with the short sword: 3 damage»), scritte una
  volta e tradotte. Niente AI, niente attese.
- **Profili tattici:** ogni mostro ha un profilo (aggressivo, arciere, codardo, incantatore…).
- **Compagno AI:** in combattimento segue un profilo scelto dal giocatore (difensore, guaritore, arciere) e parla solo
  con una frase breve già scritta su critico o fin di vita. Fuori dagli scontri parla con la voce del modello.

## Database mostri

Ogni mostro è una scheda di numeri pronti per i calcoli; il testo serve solo alla descrizione. Distanze in esagoni.

```json
{
  "id": "goblin",
  "nome": "Goblin",
  "gs": 0.33,
  "pe": 135,
  "taglia": "piccola",
  "tipo": "umanoide",
  "sottotipi": ["goblinoide"],
  "iniziativa": 6,
  "sensi": { "scurovisione": 12 },
  "ca": { "normale": 16, "contatto": 13, "sprovvista": 14 },
  "pf": { "dadi": "1d10+1", "medi": 6 },
  "ts": { "tempra": 3, "riflessi": 2, "volonta": -1 },
  "velocita": 6,
  "attacchi": [
    { "nome": "spada corta", "tipo": "mischia", "bonus": 2, "danno": "1d4", "critico": { "da": 19, "x": 2 } },
    { "nome": "arco corto", "tipo": "distanza", "bonus": 4, "danno": "1d4", "critico": { "da": 20, "x": 3 }, "incremento": 12 }
  ],
  "caratteristiche": { "for": 11, "des": 15, "cos": 12, "int": 10, "sag": 9, "car": 6 },
  "bab": 1, "bmc": 0, "dmc": 12,
  "capacita": ["iniziativa-migliorata"],
  "tattica": "arciere-codardo",
  "piani": [1, 3],
  "fonte": "pf1-bestiary"
}
```

Campi nostri (non dalle regole): `tattica`, `piani`, sprite e descrizione. Nota: nei dati del personaggio `nome` è
`{ "en", "it" }`; lo schema definitivo dei mostri va allineato a quella convenzione.

**Come si riempiono:** prima dal pacchetto npm **psrd-db** (dati del PRD Paizo in formato adatto ai programmi), poi da
d20pfsrd per ciò che manca, con uno script lento (solo pagine Paizo, una pagina ogni qualche secondo, rispettando
robots.txt). L'AI converte ogni scheda nel formato del gioco e un test controlla i numeri.

## Database incantesimi

Si separa il testo (mostrato al giocatore) dagli effetti (eseguiti dal motore). Gli incantesimi sono in
`dati/personaggio/incantesimi.json`: l'indice dei 623 del Core Rulebook (scuola e livello per classe, `"scheda": "indice"`)
e 64 schede complete per l'MVP (`"scheda": "completa"`). Gli id vengono dal nome inglese; `nome.it` arriva dopo.

```json
{
  "id": "magic-missile",
  "nome": { "en": "Magic Missile", "it": null },
  "scuola": "invocazione",
  "descrittori": ["forza"],
  "livelli": { "stregone": 1, "mago": 1 },
  "lancio": "standard",
  "componenti": ["V", "S"],
  "gittata": { "tipo": "media", "base": 20, "perLivello": 2 },
  "bersagli": { "tipo": "creature", "max": 5, "distanzaTraBersagli": 3 },
  "durata": { "unita": "istantanea" },
  "tiroSalvezza": null,
  "resistenzaIncantesimi": true,
  "effetti": [
    {
      "tipo": "danno",
      "dadi": "1d4+1",
      "tipoDanno": "forza",
      "colpisceSempre": true,
      "ripetizioni": { "base": 1, "ogniLivelli": 2, "dopoIlLivello": 1, "max": 5 }
    }
  ],
  "testo": "Missiles that never miss: 1d4+1 force each; one missile, +1 every two levels beyond 1st (max 5).",
  "scheda": "completa",
  "fonte": "pf1-core"
}
```

- `gittata.tipo`: contatto, personale, vicina, media, lunga, fissa. `durata` è un oggetto (`unita`, `valore`,
  `perLivello`, `congedabile`). `tiroSalvezza`: `{ tipo, esito, innocuo }` oppure `null`. `testo` al massimo 160 caratteri.
- **Aree:** colpiscono un numero fisso di bersagli (raggio di 2 esagoni = 3; cono di 3 esagoni o quadrato 2x2 = 2;
  solo alleati o solo nemici = tutti). La forma originale resta in `bersagli.formaOriginale` per la mappa tattica v2.
- Le evocazioni dell'MVP aspettano il database mostri.

### Primitive di effetto

Linguaggio comune a incantesimi, poteri, talenti, tratti e capacità dei mostri:

| Primitiva | Significato |
| --- | --- |
| `danno` | dadi, tipo di danno, scala con il livello |
| `cura` | dadi, scala con il livello |
| `condizione` | applica o rimuove uno stato (spaventato, prono, accecato…) con durata |
| `modificatore` | bonus o penalità a CA, tiri per colpire, tiri salvezza… per una durata |
| `area` | numero fisso di bersagli (la forma sugli esagoni arriva con la mappa tattica) |
| `movimento` | spinta o teletrasporto di una creatura |
| `evocazione` | crea una creatura alleata per qualche round |
| `pf-temporanei` | punti ferita temporanei |
| `danno-caratteristica` | danno o penalità a un punteggio di caratteristica |

I dati del personaggio usano anche `immunita` e `regola` (regola speciale descritta a testo, da implementare a mano).
Le 64 schede dell'MVP usano `modificatore`, `danno`, `cura`, `condizione`, `regola`, `pf-temporanei`, `immunita` e
`danno-caratteristica`; `valida.py` rifiuta primitive sconosciute.

## Database poteri e capacità

Capacità di classe, talenti, tratti razziali e poteri dei mostri usano le stesse primitive.

```json
{
  "id": "attacco-furtivo",
  "nome": "Attacco furtivo",
  "origine": { "classe": "ladro", "livello": 1 },
  "categoria": "classe",
  "attivazione": "passiva",
  "condizioni": {
    "oppure": ["bersaglio-senza-destrezza", "fiancheggiato"],
    "distanzaMaxADistanza": 6
  },
  "effetti": [
    { "tipo": "danno", "dadi": "1d6", "tipoDanno": "precisione",
      "scala": { "ogniLivelli": 2, "aggiungi": "1d6" }, "moltiplicaCritico": false }
  ],
  "immuni": ["elementale", "melma", "incorporeo"],
  "usi": "illimitati",
  "fonte": "pf1-core"
}
```

Campi: `origine` (chi e quando), `categoria` (classe, razza, talento, mostro, oggetto), `tipo` (straordinaria, magica,
soprannaturale: conta nelle zone antimagia), `attivazione` (passiva, standard, movimento, reazione), `condizioni`,
`effetti`, `immuni`, `usi` (illimitati, al giorno, per scontro), `prerequisiti`.

## Profili tattici

Quarta tabella: un elenco breve di regole in ordine di priorità, condiviso tra mostri e compagno. Esempio,
`arciere-codardo`: tieni 4 esagoni di distanza, tira con l'arco, fuggi sotto il 25% dei PF.

## Database creazione del personaggio

Blocchi 1–3 pronti e controllati in `dati/personaggio/` (vedi `strumenti/dati-personaggio/LEGGIMI.md`):
regole, 26 abilità (Conoscenze divisa in 10), 7 razze, 11 classi base 1–20 con kit, 174 talenti, domini, stirpi,
scuole arcane, poteri d'ira, talenti del ladro, compagni animali e famigli. Le pagine delle classi su d20pfsrd mostrano
anche regole di altri manuali: restano fuori e arrivano con il loro blocco.

## Decisioni prese

- **Termini:** «casella» è ogni esagono della mappa del dungeon; «piano» è la profondità.
- **Stile e flusso:** pixel art 8-bit; il giocatore si sposta di casella in casella; tutto deve restare snello.
- **Eventi:** entrando in una casella si innesca almeno un evento (scontro, tesoro, trappola, incontro fortuito, imprevisto).
- **Comunicazione:** una sola chiamata per spostamento; gli eventi si risolvono nel browser.
- **Salvataggio:** quando il giocatore conferma lo spostamento; ricaricando si torna a prima di quella scelta.
- **Livelli dell'MVP:** 1–4, in linea con gli incantesimi fino al 2° livello.
- **Azioni nell'MVP:** standard, movimento, round completo, attacchi di opportunità. Le manovre arrivano dopo.
- **Mappa tattica rinviata:** scontri in una schermata a parte, senza griglia, tutti su una sola linea.
- **Attacchi di opportunità:** chi lancia li evita con concentrazione sulla difensiva (CD 15 + 2 × livello
  dell'incantesimo); chi usa armi a distanza li evita con il talento apposito o Acrobazia CD 15.
- **Incantesimi ad area:** colpiscono un numero fisso di bersagli, indicato nella scheda.
- **Dati:** JSON nel codice; Postgres solo per giocatori e partite.
- **Fonte dei dati:** psrd-db, poi d20pfsrd con script lento (solo pagine Paizo).
- **Compagno in combattimento:** non parla, salvo una frase breve già scritta su critico o fin di vita.
- **Creazione del personaggio:** point buy da 20; PF massimi al 1° livello, poi metà dado vita + 1; kit fisso per classe.
- **Dati dei personaggi:** si acquisisce tutto il materiale Paizo, tutte le classi e le razze, a blocchi; terze parti escluse.
- **Chierici:** servono un ideale, non una divinità con un nome.
- **Esperienza:** traccia media del Core Rulebook, provvisoria.
