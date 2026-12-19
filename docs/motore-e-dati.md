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
- Mostri, incantesimi e poteri sono **file JSON dentro il codice** (`data/`, in inglese), versionati e verificati dai test.
  Postgres serve solo per giocatori e partite: il motore è veloce e funziona anche offline.
- Il fornitore del modello si cambia con una riga di configurazione.

Nel repository: le regole pure stanno in `packages/engine/` (nessuna dipendenza da browser o server, così le usano
entrambi), il client in `apps/game/`, il server in `apps/server/`.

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

## Mappa del dungeon

Codice in `packages/engine/src/` (`hex.ts`, `dungeon.ts`, `run.ts`), tabelle in `data/dungeon.json` (regole della casa,
fonte `nethrune`): un evento o una trappola nuovi sono dati, non codice.

- **Esagoni:** coordinate assiali `(q, r)`, esagoni a punta in su; la chiave di una casella è `"q,r"`. Ci si sposta
  solo in una casella vicina.
- **Piani dal seme:** `generateFloor(seme, piano)` fa crescere il piano dall'ingresso una casella alla volta,
  preferendo le caselle con pochi vicini: corridoi che si ramificano, non una macchia tonda. Le caselle sono
  `min(40, 28 + 2 * depth)`. La scala sta lontano dall'ingresso (almeno il 70% della distanza massima) e si trova
  esplorando. Ogni casella ha un id per il narratore (`f2-c14`, numerate per distanza dall'ingresso), un terreno e una
  luce (più buio scendendo). Stesso seme, stesso piano, nel browser e sul server.
- **Eventi:** `cellEvent` sceglie l'evento di una casella dal seme della partita, dal piano e dalla casella: ricaricare
  non lo cambia. L'ingresso non ne ha; ogni altra casella nuova ne ha uno (scontro, tesoro, trappola, incontro
  fortuito, imprevisto); una casella già visitata non ne ha. Il tipo di evento dipende solo dal seme; i mostri di
  uno scontro dipendono anche dal gruppo (livelli) e dagli scontri vinti sul piano: vedi «Scontri: budget e zone».
- **Esito:** `resolveEvent` tira i dadi da un flusso dedicato al turno (`seedFrom(seme, "turn", turno)`) e restituisce
  un registro in cui ogni riga porta i suoi tiri. Uno scontro non si risolve qui: `moveTo` apre la schermata di
  scontro (`beginFight`, vedi «Schermata di scontro») e la partita resta in stato `fighting` finché lo scontro finisce.
  Chi fugge torna nella casella da cui veniva, e la casella dello scontro torna inesplorata con i suoi nemici.
- **Prove di abilità negli eventi** (`skillChecks` in `dungeon.json`, regola della casa): d20 + il totale dell'abilità
  della scheda (gradi, caratteristica, abilità di classe, penalità dell'armatura, talenti, e incantesimi e oggetti che
  durano, con `skillBonus`) contro una CD che è una formula su `depth`. Una prova elenca le abilità che servono
  (`skills`; anche una caratteristica, per una prova di caratteristica) e usa la migliore; con `by: party` tira il
  membro del gruppo con il totale più alto (il compagno può trovare una trappola o aprire una serratura per l'eroe),
  con `by: hero` solo l'eroe, per ciò che succede al suo corpo. Un'abilità solo con addestramento non si tenta senza
  gradi. Niente prendere 10 o 20: ogni prova si tira e si vede.
  - Trappole: Percezione (`spot`) per notarla; una trappola notata si disattiva con Disattivare Congegni (`disarm`,
    la runa anche con Sapienza Magica) e dà PE (`xp`, divisi nel gruppo come in uno scontro); fallire di 5 o più
    (`springsOnFailureBy`) la fa scattare, e allora l'eroe tira il suo salvataggio; altrimenti il gruppo la aggira.
  - Tesoro: a volte uno scrigno chiuso (`lockedChest`), che si apre con Disattivare Congegni o Forza e aggiunge monete e oggetti.
  - Imprevisti: Acrobazia, Scalare, Nuotare o Rapidità di Mano dell'eroe evitano il danno o ne dimezzano la perdita
    (`check.outcome`); i detriti restano un tiro salvezza.
  - Incontri fortuiti: Diplomazia o Intimidire (CD 15 indifferente, 20 ostile, come nel manuale) migliorano
    l'atteggiamento di un passo; un amico cura 1d8 e, con una prova di Guarire CD 15, un altro 1d8; chi resta ostile
    porta via qualche moneta.
  - L'esito porta le prove in `outcome.checks` (chi, quale abilità, totale, CD, riuscita): la mappa le mostra sotto il
    titolo dell'evento, il narratore le riceve in `event.skill_checks` con `disarmed`, `set_off`, `locked_chest`,
    l'atteggiamento dopo la prova (`attitude`, con `was` se è cambiato) e `avoided` per gli imprevisti.
- **Partita e salvataggio:** `RunState` (versione 5, con gli scontri vinti sul piano in `floorWins`; con lo scontro in corso in `combat`) è il file di salvataggio (seme, piano, turno, posizione, caselle
  visitate, eroe con la sua build, ultimi due eventi); il piano non si salva, si rigenera dal seme. Le funzioni sono pure (`moveTo`, `descend`,
  `usePotion`): il server può rigiocare una mossa e confrontarla. Scendendo le scale l'eroe recupera `4 * level` punti
  ferita e gli incantesimi del giorno; oltre l'ultimo piano (`lastFloor`, 7) la partita è vinta.
- **Narratore:** `narratorFacts(stato)` costruisce l'oggetto FACTS del prompt v1 (vale anche per la v2, che aggiunge
  solo `quests` e gli eventi di quest) (piano, casella, evento, evento
  precedente con esito, condizione dell'eroe a parole; con il compagno anche nome, classe, carattere, condizione e
  `speak`). Il prompt v1 scrive `chance_encounter` con il trattino basso:
  i dati usano `chance-encounter`, e la conversione sta solo lì, finché il prompt passa alla v2.
- **Bilanciamento con il budget provvisorio `100 * depth` (prima delle zone):** su 200 semi per classe, con l'autopilota, nessun eroe arriva in fondo, con o senza
  compagno. Il compagno (quello predefinito per la classe) riduce molto le cadute al 1° piano: ladro da 74 a 29, chierico
  da 40 a 11, mago da 179 a 52. Il guerriero resta simile, perché divide i PE e sale di livello più piano. Il limite
  vero è l'usura: circa 9 scontri per piano senza riposo, e il livello medio a fine partita resta sotto 1,4. Il budget
  degli scontri per ora non cresce con il compagno: raddoppiandolo, la partita diventava più dura che da soli. Il
  test `phase 2 check` esplora 5 piani casella per casella con un eroe che non cade, per controllare le regole e non
  la difficoltà.

## Scontri: budget e zone

Codice in `dungeon.ts` (`partyLevel`, `encounterBudget`, zone in `generateFloor`, `cellEvent`), tabelle in
`data/dungeon.json` (`encounter`). Sostituisce il budget provvisorio `100 * depth` e il campo `floors` dei mostri, che
il motore non usa più.

- **Livello del gruppo (regola del Core Rulebook):** APL = media dei livelli degli eroi, −1 con tre membri o meno,
  +1 con sei o più. Eroe e compagno al 1° livello: APL 0.
- **Budget:** i PE del GS = APL + offset della difficoltà: facile −1, medio 0, impegnativo +1, difficile +2, epico +3.
  Sotto il GS 1 si scende per la serie 1/2, 1/3, 1/4, 1/6, 1/8 (APL 0: facile GS 1/3 = 135 PE, medio GS 1/2 = 200,
  epico GS 3 = 800). Si riempie con un solo tipo di creatura, al massimo `maxCreatures` (4), che riempia almeno metà del
  budget; più lo riempie, più è probabile.
- **Zone (regola della casa: i «villaggi» di un piano):** ogni piano ha 3–4 zone (`2 + 1d2`), con un covo lontano
  dall'ingresso e dagli altri covi. Ogni casella appartiene al covo più vicino (passi sul piano) e ha una vicinanza
  al covo da 0 (bordo della zona) a 1. Ogni zona ha un ordine di temi (tipi di creatura, pesati per quante creature ha
  il tipo): uno scontro usa il primo tema che ha creature adatte al budget, quindi una zona resta coerente (orchi con
  orchi) e cambia tema solo quando il suo non ha creature di quel GS.
- **Difficoltà non crescente, ma coerente:** la vicinanza al covo sceglie l'anello e i suoi pesi:

  | Anello | Vicinanza | Facile | Medio | Impegnativo | Difficile |
  | --- | --- | --- | --- | --- | --- |
  | Bordo | 0–0,33 | 50 | 40 | 10 | – |
  | Mezzo | 0,34–0,66 | 20 | 45 | 30 | 5 |
  | Vicino al covo | 0,67–1 | – | 30 | 45 | 25 |

  Andando verso il covo la difficoltà tende a salire, ma un tiro può dare uno scontro facile anche vicino.
- **Covo e scontro epico:** il covo è uno scontro difficile; diventa **epico** solo dopo `climaxAfter` (3) scontri
  vinti in quella zona (`RunState.floorWins`). Le zone grandi danno serie più lunghe; uno scontro epico non capita mai
  fuori da un covo.
- **Mostro errante:** fuori dai covi, con il 5% uno scontro diventa difficile con un tipo di creatura qualsiasi
  (`wandering` nell'evento).
- **Da soli:** senza compagno, con il 50% lo scontro scende di un gradino (non l'epico), come chiede il piano.
- **L'evento** porta `difficulty`, `cr` e `wandering`, e la mappa li mostra («Fight: 3 × Goblin · hard (CR 2)»).
- **Simulazione (200 semi per classe, compagno predefinito, autopilota che esplora il 90% di ogni piano senza
  riposo):** il 1° piano è molto più duro di prima, perché uno scontro medio a livello 1 vale 200 PE invece di 100 e
  ogni piano ha 3–4 covi. Partite finite al 1° piano: guerriero 98 (prima 4), ladro 103 (29), chierico 94 (11), mago
  136 (52); livello medio a fine partita 1,15–1,44. Abbassare i pesi degli anelli cambia poco: contano i covi e la
  mancanza di riposo, che arriverà con la lobby (riposo) e con l'uscita dal dungeon. Da rivedere con la lobby.

## Schermata di scontro

Codice in `packages/engine/src/combat.ts`, numeri in `data/dungeon.json` (`combat`: distanza iniziale `1 + 1d4`
esagoni, `4 + 1d4` se tutti i nemici sono arcieri, fuga a 12 esagoni, al massimo 50 round). Lo scontro è uno stato
puro (`Fight` = `Combat` + eroe); ogni azione tira dal suo flusso (`seedFrom(seme, "step", passo)`), quindi lo stesso
seme dà gli stessi tiri nel browser e sul server.

- **Linea senza griglia:** ogni creatura ha una posizione in esagoni sulla linea; l'eroe parte da 0, i nemici dal
  lato positivo. Portata e gittata si contano in esagoni; i nemici sbarrano la strada.
- **Turni:** iniziativa (d20 + bonus; a parità il bonus più alto, poi l'eroe). L'eroe ha un'azione standard, una di
  movimento (o una seconda di movimento al posto della standard), le azioni di round completo e il passo di 1,5 m.
  `heroActions` elenca solo le azioni legali in quel momento, con costo e avvertenze («provokes attacks of
  opportunity»); `heroAct` rifiuta tutto il resto. Dopo l'azione dell'eroe giocano i nemici finché torna il suo turno.
- **Attacchi:** colto alla sprovvista finché non si agisce, critici con conferma, carica (+2 / −2 CA), difesa totale,
  attacchi di opportunità (uno per round) per movimento, tiro e lancio, bevuta e lancio non difensivo; ritirata di
  round completo con il primo esagono che non provoca. Riduzione del danno (`5/bludgeoning`), resistenze, immunità
  (anche quelle dei tratti: non morti, costrutti, melme, vegetali, elementali), attacco furtivo entro 6 esagoni con i
  valori della classe, occultamento se accecati, −2 per ogni incremento di gittata.
- **Condizioni:** si leggono le primitive di `data/conditions.json` (modificatori per tipo di bonus, niente azioni,
  indifeso…); quelle applicate fino in fondo sono in `COMBAT_CONDITIONS`.
  Effetti di un incantesimo: `when: "successful-save"` o `"failed-save"` vale solo con quell'esito del tiro salvezza; un
  altro `when` su danni o condizioni rende l'incantesimo non lanciabile (`spellSupport`), come le cariche tenute per
  più round (`uses`, `byUse`). Se il tocco o il raggio manca, il resto dell'incantesimo non raggiunge il bersaglio. I
  dadi senza `diceCount` restano come sono scritti (4d6); le durate con dadi si tirano. Un'area senza `count` colpisce
  2 bersagli se è un cono, 3 altrimenti (regola dell'MVP).
  Una condizione di N round dura N turni di chi la porta: a inizio turno si fa il tiro salvezza ripetuto, si tolgono
  quelle finite e poi si scala di un round; chi la mette su un altro gli dà un round in più, perché il round in corso
  non conti.
- **Poteri di dominio e di scuola** (`powers.ts`): scritti nei dati come incantesimi più `ability` (`sp`, `su`,
  `ex`), `activation` (`standard`, `free`, `passive`) e `uses` (formula). `powerSupport` dice se il motore li gioca e
  come; quelli attivi sono un'azione `power` con gli usi rimasti (`combatPowersOf`, `powersUsed` sull'eroe, azzerato
  da `restSpells`), lanciati come incantesimi di livello `floor(level / 2)`; i soprannaturali senza prova di
  concentrazione. I passivi (`passivePowerEffects`) entrano nella scheda. Regole con codice: `empowered-cure`,
  `evocation-damage-bonus`, `channel-undead-bonus`. Filtri dei bersagli: `below-0-hp`, `hd-up-to-level`,
  `hd-below-level`.
- **Capacità dei mostri:** soffio (`breathWeapon`, cono sui 2 nemici più vicini, linea su tutti quelli davanti entro
  la lunghezza, ricarica), veleni e paralisi sul colpo (`afflictions` del combattente, tiro salvezza a ogni turno e
  cura dopo N successi di fila), `abilityDamage` dei colpi (la Costituzione toglie anche punti ferita), aure con
  `effects` (un tiro per mostro e scontro), guarigione rapida, rigenerazione, ferocia, `vulnerability-to-…`,
  `permanentConditions`, resistenza a incanalare. I tiri salvezza leggono i modificatori razziali `vs-…` con i
  descrittori dell'effetto (`poison`, `fear`, `enchantment`…); in attacco e in CA contano odio e addestramento
  difensivo contro i sottotipi del mostro. Elenco di ciò che manca in `docs/regole-inattive.md`.
- **Incantesimi:** si leggono le primitive della scheda (`damage`, `heal`, `condition`, `modifier`, `temp-hp`…);
  `spellSupport` dice se è lanciabile e quali parti non sono ancora applicate (la schermata le mostra). Tiro salvezza
  CD 10 + livello + modificatore, resistenza agli incantesimi, aree con il numero fisso di bersagli dell'MVP, cure che
  feriscono i non morti. Minacciato, l'eroe lancia sulla difensiva (CD 15 + 2 × livello). Incantesimi al giorno dalla
  tabella della classe con i bonus della caratteristica (dal 1° livello in su).
- **Trucchetti e orazioni:** non sono incantesimi al giorno ma un **numero preciso** di incantesimi di livello 0, ognuno
  lanciabile a volontà (`cantripCount`): per chi prepara (chierico, druido, mago) è la colonna 0 della tabella degli
  incantesimi al giorno, cioè quanti ne prepara (3 al 1° livello, 4 dal 2°); per chi lancia spontaneamente (stregone,
  bardo) è la colonna 0 degli incantesimi conosciuti (`known.minLevel` vale 0: la tabella dei conosciuti parte dal
  livello 0, quella al giorno dal 1°). Si scelgono nella build (`cantrips`), fra le schede complete della classe
  (`cantripOptions`). Chi lancia spontaneamente li conosce per sempre (scheda e passaggio di livello); chi prepara
  li prepara di nuovo a ogni riposo, come gli altri incantesimi (vedi sotto), e quelli della scheda sono la prima preparazione.
- **Preparati e spontanei** (`spellcasting.ts`; tutto si ricarica col riposo: scale e lobby, `restSpells`):
  - *Chi prepara* (chierico, druido, mago) sceglie **una volta dopo ogni riposo**, prima di lanciare, gli incantesimi
    di ogni livello (`prepareSpells`, `prepareRunSpells`): tanti quanti gli incantesimi al giorno con il bonus della
    caratteristica, lo stesso anche più volte, più lo slot di dominio (chierico, `domainSlot`) o di scuola (mago
    specialista, `schoolSlot`) solo per un incantesimo del dominio o della scuola. Ogni incantesimo preparato si
    consuma quando si lancia (`spellsUsed` conta per livello e per incantesimo, `"1:bless"`). Il chierico prepara da
    tutta la lista della classe più gli incantesimi dei suoi domini (lanciati al livello del dominio, `spellLevelFor`);
    il mago dal **grimorio** (`build.spellbook`): 3 + modificatore di Intelligenza incantesimi di 1° livello alla
    creazione, 2 a ogni livello nuovo, di un livello che sa lanciare (`spellbookCapacity`, dati `book`), gratis; gli altri
    li impara nella lobby (vedi «Lobby», *Grimorio*). Il chierico conosce tutta la lista, il mago tutti i trucchetti
    (come nel manuale): sono gli incantesimi di 1° livello e oltre che il mago deve scrivere nel grimorio. Chi non sceglie
    usa la preparazione del gioco (`defaultPlan`: tiene quella di prima e riempie gli slot nuovi, prima gli incantesimi
    con un effetto); lanciare un incantesimo prima di preparare la accetta fino al riposo successivo. Il compagno prepara così.
  - *Lancio spontaneo del chierico* (dati `spontaneous` della classe): un incantesimo preparato, non quello di dominio,
    si può perdere per lanciare la cura del suo livello (infliggere per un chierico malvagio). Il guaritore così resta
    tale anche senza cure preparate. **Energia** (`energyOf`, `build.energy`): positiva per il chierico buono, negativa
    per il malvagio; il chierico né buono né malvagio (LN, N, CN) la sceglie una volta nella scheda (`choosesEnergy`;
    senza scelta la build ha un errore) e la tiene per sempre, per le cure o gli infliggi e per incanalare energia.
  - *Scuole opposte* (`build.opposition`, `hasOpposition`): il mago specialista sceglie nella scheda due scuole diverse
    dalla sua. Un loro incantesimo occupa **due slot** del suo livello nella preparazione (`slotCost`, `opposed`;
    `preparationProblems` conta gli slot), la preparazione del gioco le lascia per ultime, e i trucchetti di quelle
    scuole non sono nel grimorio (`cantripOptions(classe, opposte)`, dati `book.starting.cantrips`). Il mago
    universalista non ne ha.
  - *Salvataggi vecchi* (`migrateBuild`, `migrateRun`): una build salvata prima di queste scelte gioca come prima. Il
    chierico neutrale senza `energy` incanala energia positiva (la vecchia regola della casa); il mago specialista senza
    `opposition` riceve le due scuole con meno incantesimi nel suo libro. Una build che ha il campo, anche vuoto,
    deve scegliere. Una partita salvata ricalcola la preparazione se non è più valida (un trucchetto ora opposto).
  - *Chi lancia spontaneamente* (stregone, bardo) sceglie gli **incantesimi conosciuti** a ogni livello nuovo
    (`build.spellsKnown`, quanti dice la tabella dei conosciuti, `knownCount`) e li lancia con gli slot del giorno.
  - Lasciato per dopo: il druido (fuori dall'MVP), i poteri dei domini e delle scuole (in grigio nella scheda).
- **Incanalare energia** (chierico, `channelOf`; dati `uses`, `saveDc` e `values` di `channel-energy`): 3 + mod. di
  Carisma usi al giorno (+2 con Incanalare extra), d6 dalla tabella. Azione standard che non provoca:
  - energia positiva: cura tutto il gruppo, anche chi è a terra (MVP: «solo alleati = tutti»), oppure ferisce i
    non morti nemici;
  - energia negativa: ferisce i nemici viventi.
  I nemici colpiti fanno un tiro salvezza su Volontà, CD 10 + metà livello + mod. di Carisma (+2 con Incanalare
  migliorato), per dimezzare. Fra gli scontri l'energia positiva cura il gruppo (`spellsBetweenFights`, scelta
  `CHANNEL`). Il compagno guaritore la usa quando almeno due del gruppo sono sotto metà dei PF. Gli usi tornano col
  riposo (`Hero.channelUsed`).
- **Talenti in combattimento** (`combat.ts`; effetti in `data/feats.json`, vedi «Talenti che funzionano»):
  - *opzioni di combattimento* (regola `combat-option`): Attacco poderoso, Maestria in combattimento, Mira letale e
    Colpo arcano sono un'azione gratuita nel gruppo «Feats and powers». Valgono fino al turno successivo, come buff
    `feat:<id>`: penalità all'attacco, danni (Attacco poderoso con l'arma a due mani usa `twoHandedDamage`) e CA di
    schivata, per gli attacchi elencati in `modes`. I numeri crescono con il BAB o il livello dell'incantatore;
  - *Incalzare* e *Incalzare superiore* (regola `cleave`): un attacco che, se colpisce, prosegue su un altro nemico
    adiacente (il superiore continua finché colpisce), con −2 alla CA fino al turno dopo. Compare solo se ci sono
    almeno due nemici a 1 esagono;
  - *Tiro rapido* (regola `extra-attack`): azione di round completo con un tiro in più, tutti a −2; se il bersaglio
    cade, il colpo successivo va al nemico più vicino;
  - *passivi*: Tiro ravvicinato (+1 a colpire e ai danni entro 6 esagoni), Tiro preciso, Mobilità (+4 di schivata
    contro gli attacchi di opportunità provocati muovendosi), Riflessi in combattimento (tanti attacchi di
    opportunità in più quanto il mod. di Destrezza), Critico focalizzato (+4 per confermare), Arma focalizzata e
    Specializzazione in un'arma (sull'arma scelta), Incantesimi focalizzati (+1 alla CD della scuola scelta).
- **Privilegi di classe nel dungeon:**
  - guerriero: addestramento nelle armature, cioè −1 alla penalità, +1 al Des massimo e velocità piena in armatura
    media dal 3° livello (`featureValue`);
  - ladro, scoprire trappole: metà livello (minimo 1) a Percezione per trovare trappole e a Disattivare congegni;
  - ladro, eludere: niente danni con un TS su Riflessi riuscito «a metà», in armatura leggera o senza;
  - ladro, percepire trappole: bonus ai TS su Riflessi contro le trappole;
  - ladro, schivare prodigioso: mai colto alla sprovvista.
  Gli altri privilegi (aura, legame arcano, coraggio, talenti del ladro) sono in grigio nella scheda.
- **Mostri:** seguono il loro profilo tattico (vedi «Profili tattici»): l'arciere tiene la distanza e si ritira, il
  codardo fugge ferito, il branco punta il più debole, il predatore carica. `caster` per ora gioca come `aggressive`.
  Il bersaglio dipende dal profilo, tra chi il mostro può raggiungere in questo turno: il predatore punta chi ha
  meno PF, il codardo il più ferito, il branco chi i suoi alleati stanno già attaccando, gli altri il più vicino. A
  parità decide un dado.
- **La linea fa da fronte:** nessuno supera un nemico, quindi chi sta dietro l'eroe non si raggiunge in mischia
  finché l'eroe resiste. Si può tirare oltre, ma tirare a un nemico che ha accanto un alleato del tiratore costa −4
  (tiro nella mischia), salvo il talento Tiro Preciso.
- **Effetti che durano:** i modificatori di un incantesimo (`Mage Armor`, `Bless`, `Bull's Strength`…) restano
  sull'eroe con i round che mancano (`Hero.effects`, modulo `effects.ts`), insieme ai PF temporanei (`Hero.tempHp`).
  Entrano nello scontro successivo, ne escono con i round rimasti e scendono di `floor.roundsPerMove` round (10 = 1
  minuto) a ogni mossa sulla mappa; il riposo sulle scale li chiude. Le azioni che durano fino al turno dopo (difesa
  totale, carica) finiscono con lo scontro.
- **Regole di cumulo** (`effects.ts`, le stesse per scontro, mappa e pannelli): bonus dello stesso tipo non si
  sommano (vale il più alto), schivata, bonus senza tipo e penalità sì. Un bonus di armatura o di scudo da un
  incantesimo conta solo per quanto supera l'armatura o lo scudo indossati: `Mage Armor` dà +4 a un mago senza
  armatura e niente a un guerriero in cotta di maglia. `heroStats` dà i numeri con gli effetti (CA, contatto, colto
  alla sprovvista, attacco, danni, tiri salvezza) e la lista degli effetti con il tempo che resta; in uno scontro
  `fighterStats(scontro, id)`.
- **Incantesimi fra gli scontri:** `spellsBetweenFights(eroe, compagno, chi)` elenca gli incantesimi benefici che
  curano o durano, con i bersagli; `castSpellBetweenFights(stato, chi, scelta)` usa lo slot e mette gli effetti (lo
  stesso `castSpell` dello scontro, con il gruppo da solo sulla linea).
- **Morente (regola della casa: si muore a −10 PF, `combat.deathAt`):** a 0 PF un eroe è inabile (un'azione per
  turno; un'azione standard costa 1 PF); sotto 0 è privo di sensi e morente: a ogni suo turno una prova di
  Costituzione CD 10 con i PF negativi come penalità (20 naturale riesce sempre); se fallisce perde 1 PF, se riesce
  è stabile. Una cura che lo lascia sotto 0 lo stabilizza; un colpo a un eroe stabile lo fa sanguinare di nuovo. A
  −10 muore. I mostri muoiono a 0. Chi era a terra ma vivo, dopo una vittoria o una fuga, si rialza con `recoverHp`
  PF.
- **Fine:** vittoria (XP dei mostri, divisi fra gli eroi; con un nuovo livello PF pieni e scelte sulla schermata di
  passaggio di livello), sconfitta (l'eroe muore a −10 PF, oppure nessun eroe resta in piedi: i nemici finiscono chi
  è a terra; da solo, quindi, l'eroe sotto 0 perde lo scontro), fuga (dopo una ritirata, quando tutti i
  nemici sono ad almeno 12 esagoni; il compagno fugge con l'eroe).
- **Semplificazioni della prima versione:** i lanciatori preparati lanciano qualsiasi incantesimo lanciabile della
  lista con gli slot del giorno (niente slot di dominio o di scuola); gli effetti con una condizione (`when`, per
  esempio «contro il male») e quelli su statistiche fuori da `MODIFIER_STATS` (Costituzione, abilità) non sono
  ancora applicati; niente incantesimi che si ripetono a ogni round, evocazioni, ragnatela
  e simili; le capacità magiche, i veleni, le malattie e i danni alle caratteristiche dei mostri non colpiscono
  ancora l'eroe; munizioni e ricariche ignorate; un solo attacco per round per l'eroe (BAB sotto +6 nell'MVP).
- **Arena di prova:** `startPractice(seme, eroe, gruppi, compagno)` apre lo stesso scontro fuori dal dungeon, contro
  qualsiasi creatura con scheda completa (nel prototipo, pulsante «Practice fight»).

### Compagno AI

Il compagno (`Companion` in `hero.ts`, `createCompanion`) è un eroe come quello del giocatore, di una delle 4 classi
dell'MVP, costruito nella scheda o pronto, con un profilo tattico e un carattere per il narratore. Regole e
impostazioni stanno in `data/dungeon.json` (`companion`) e in `data/tactics.json`. In ordine di priorità:

| Profilo | Regole |
| --- | --- |
| `defender` | Colpisce il nemico che minaccia l'eroe; carica o avanza per raggiungerlo; sotto il 35% dei PF beve una pozione |
| `healer` | Cura l'alleato più ferito sotto il 50%; resta entro 1 esagono dall'eroe (dietro, dove i nemici non arrivano); tiene gli slot per le cure; se nessuno è ferito benedice il gruppo e attacca da dove sta |
| `archer` | Esce dalla mischia con un passo di 1,5 m e tira; senza armi a distanza lancia incantesimi o fa il difensore |

- **Solo azioni legali:** il compagno sceglie (`companionAction`) dalla stessa lista che il motore calcola per
  l'eroe (`memberActions`), e il motore rifiuta qualsiasi altra mossa. È il principio 2 di CLAUDE.md, applicato già
  alle regole scritte.
- **Sulla linea:** il difensore parte accanto all'eroe, il guaritore e l'arciere un esagono dietro. Gioca i suoi turni
  da solo, in ordine di iniziativa.
- **Incantesimi sugli alleati:** cure e protezioni (`Cure Light Wounds`, `Shield of Faith`…) vanno su chi si
  sceglie entro la gittata (contatto = esagono accanto o stesso esagono); gli incantesimi «solo alleati»
  (`Bless`) prendono tutto il gruppo.
- **Partita:** PE divisi in parti uguali; ognuno ha le sue pozioni (`usePotion(stato, "companion")`), i suoi
  incantesimi del giorno e il suo passaggio di livello (`chooseLevelUp(stato, scelte, "companion")`). Riposa con
  l'eroe sulle scale.
- **Se cade:** segue le regole del morente come l'eroe, e il guaritore può curarlo (o curare l'eroe a terra). Dopo
  lo scontro, se è vivo, si rialza con `recoverHp` PF (1, regola della casa); se è arrivato a −10 è morto e la
  partita continua senza di lui.
- **Narratore:** `speak` è vero dopo uno scontro e quando il compagno è gravemente ferito, così non commenta ogni
  casella. Il carattere si sceglie da `companion.personalities`.
- **Predefiniti:** la classe del compagno segue quella dell'eroe (`defaultClass`: guerriero → chierico, ladro, chierico e
  mago → guerriero), il profilo segue la classe (`defaultTactic`).
- **Fuori dagli scontri:** fa le prove di abilità del gruppo quando ha il totale migliore (trappole, serrature,
  stranieri, cure: vedi «Prove di abilità negli eventi»).
- **Lasciato per dopo:** le trappole e gli imprevisti colpiscono solo l'eroe; il compagno non incanala energia e
  non porge pozioni ad altri.

### Schermata di passaggio di livello

`levelUpChoices(eroe)` elenca le scelte aperte al livello dell'eroe (talenti degli slot vuoti, aumenti di
caratteristica, gradi di abilità non spesi); `chooseLevelUp(stato, scelte)` le applica fra uno scontro e l'altro,
anche in parte, e rifiuta slot o livelli non raggiunti e build con errori di regola. Un aumento di Costituzione o
Robustezza alza sia i PF massimi sia quelli attuali. I talenti per ogni slot vengono da `featOptions` (la stessa lista
della scheda), con i prerequisiti mancanti spiegati.

**Una scelta fatta è definitiva.** Le scelte non sono obbligatorie (si possono rimandare e la partita va avanti), ma
`applyLevelChoices` rifiuta un talento per uno slot già riempito e un aumento per un livello già scelto, e i gradi si
possono solo aggiungere, entro il budget del livello. La schermata mostra solo le scelte aperte. Allo stesso modo la
build con cui comincia una partita non cambia: la scheda (`apps/sheet/`) lo dice quando c'è una partita in corso, e
ciò che si costruisce lì vale per la partita successiva.

### Scheda del compagno

La scheda temporanea costruisce l'eroe o il compagno (pulsanti «1 · Your hero» e «2 · Your companion», due
salvataggi: `nethrune-sheet-v2` e `nethrune-sheet-companion`; `?for=companion` apre il compagno), con le stesse regole
e i modelli pronti delle quattro classi (`pregeneratedBuild`) da cui partire e cambiare. Il compagno della scheda si
può assumere anche nella lobby, dove arriva al livello dell'eroe e fa poi le sue scelte di livello.

### Ordine di una nuova avventura

**Nuova avventura → scheda dell'eroe e del compagno → discesa nel dungeon.** La mappa senza partita mostra la
schermata d'avvio con «New adventure»; lo stesso pulsante, a partita in corso, chiede conferma. Porta alla scheda
(`?new=1`), che parte dall'eroe (passo 1), passa al compagno (passo 2: profilo in combattimento, carattere, o nessun
compagno) e scende: la scheda lascia il gruppo in `nethrune-new-adventure`, la mappa avvia la partita con un seme nuovo e
cancella il passaggio. Una partita in corso finisce solo spuntando «End the adventure in progress» al passo 2. La
finestra con eroi pronti, codici, seme e modalità test resta in modalità sviluppo («Quick run»).

## Quest e progressione

Decisioni del 18 dicembre 2026 (piano, scheda «Motore e dati»). **Non ancora nel codice:** oggi la partita ha 7 piani
fissi e il budget provvisorio `100 * depth`. Il motore tiene la struttura e i numeri, l'AI racconta.

### Progressione

- **Un gruppo di piani per ogni livello.** I piani di un gruppo hanno la stessa difficoltà. Quando eroe e compagno
  hanno i PE per il livello successivo, la quest principale porta al boss; battuto il boss si scende al gruppo dopo.
  Il numero di piani per gruppo è variabile.
- **PE:** traccia media di `rules.json` (2.000, 5.000, 9.000, 15.000, 23.000 per i livelli 2–6). I PE di ogni scontro si
  dividono tra eroe e compagno, come nel PF1, quindi salgono di livello insieme (già nel motore, `partySize`).
- **Difficoltà e scontri:** **fatto nel motore** (vedi «Scontri: budget e zone»): APL del Core Rulebook, budget pari ai
  PE del GS scelto, zone con covi per una difficoltà coerente, epico solo alla fine di una serie. Al livello 1 uno
  scontro medio (GS 1/2, 200 PE) dà 100 PE a testa: circa 20 scontri per salire.
- **Campo `floors` dei mostri:** il motore non lo usa più; l'agent dei dati lo toglie dalle schede (restano `cr` e
  `xp`).
- **Tesoro:** monete, oggetti e materiali, da scontri e quest, tarati sulle tabelle del PF1 (tesoro per scontro e
  ricchezza per livello, ritmo medio), così che a ogni livello eroe e compagno abbiano l'equipaggiamento adatto.

### Quest

- **Principale:** una sola attiva per gruppo di piani, con il bersaglio finale (un boss o un luogo) nel gruppo.
- **Secondaria:** al massimo una attiva. Il giocatore può accettarla o rifiutarla. Non ha scadenza: finisce solo
  quando è completata o fallita, e cambiare piano non la chiude.
- **Morte dell'eroe:** si riparte da zero, registro delle quest compreso.
- **Morte del compagno:** l'eroe prosegue da solo (già nel motore: a −10 PF il compagno lascia il gruppo) e se ne crea
  uno nuovo al ritorno alla lobby.
- **Lobby:** l'eroe può tornarci quando vuole, tranne durante uno scontro. Da solo prende tutti i PE (nel PF1 si
  dividono solo tra i presenti) e il motore gli propone più spesso scontri facili (già nel motore). Offre (decisione
  del 18 dicembre): nuovo compagno, riposo, mercante di pozioni, mercante di oggetti magici e mercante di pergamene,
  con merce sempre adatta al livello del personaggio.
- **Fine della partita:** battendo il boss (nell'MVP, quello del gruppo del 4° livello).
- **Ricompense:** solo oggetti, monete e materiali, mai PE.
- **Crafting** (piano del 18 dicembre, seconda versione): la creazione degli oggetti segue il manuale
  (`data/crafting.json`: prova di Artigianato con CD, materie prime a 1/3 del prezzo e avanzamento settimanale per gli
  oggetti comuni; per quelli magici talento di creazione, costo a metà del prezzo base, 8 ore ogni 1.000 mo, CD di
  Sapienza Magica 5 + LI e formule dei prezzi). Due regole della casa, in `houseRules`:
  - i materiali del dungeon (`data/materials.json`: uno per talento di creazione, piccolo 100 mo, medio 300 mo,
    grande 500 mo) si vendono al loro valore e valgono il doppio quando pagano un oggetto magico del loro tipo
    (`craftingValueFactor: 2`); per gli altri tipi si possono solo vendere, e gli oggetti comuni si pagano solo in
    monete;
  - il lavoro avanza a periodi di 36 ore reali (un timer dell'app): ciascuno vale un tiro pieno del manuale per gli
    oggetti comuni (`checkResult * dc * 10` mr) o un giorno da 8 ore per quelli magici (`magicPeriodsNeeded`). Le
    regole del manuale che accorciano o allungano i tempi (lavoro accelerato, avventura, luogo che distrae) si
    applicano.
- **Uscita dal dungeon:** il dungeon che si lascia non esiste più. Alla discesa successiva il motore ne genera uno
  nuovo, che parte dal gruppo di piani del livello attuale dell'eroe; livello, PE ed equipaggiamento restano. La
  principale continua (stessa storia e stesso canone, bersaglio ripiazzato nel nuovo dungeon), la secondaria in corso
  fallisce.

### Chi fa cosa

- **Motore:** sceglie uno schema leggero (tipo, bersaglio che esiste sulla mappa, condizione di chiusura,
  ricompensa), segue l'avanzamento e chiude la quest.
- **AI:** sviluppa la storia in base alla situazione (chi la affida, perché, nomi, colpi di scena) e restituisce pochi
  fatti nuovi in `[CANON]`, che il motore salva come canone. Non cambia bersaglio, condizione o ricompensa: descrive
  quella scelta dal motore. Il motore accetta al massimo 2 fatti per risposta e 6 per quest, una riga ciascuno
  ([narratore.md](narratore.md)).
- **Memoria:** a ogni chiamata il motore passa al narratore solo le quest attive con il loro riassunto e i fatti di
  canone (`quests` nei fatti).

### Formato dei dati (proposta per l'integratore)

Uno schema di quest, in `data/quest-schemas.json` (lo scrive l'agent dei dati):

```json
{
  "id": "rescue",
  "kinds": ["main", "side"],
  "target": { "type": "npc", "guardedBy": "encounter" },
  "complete": { "event": "npc-reached-exit" },
  "fail": ["npc-dies"],
  "reward": { "tier": "side" }
}
```

Una voce del registro nel salvataggio (costi in monete di rame, come nel resto dei dati):

```json
{
  "questId": "q-0003",
  "schema": "rescue",
  "kind": "side",
  "state": "active",
  "floorGroup": 1,
  "target": { "npc": "npc-0012", "floor": 2, "hex": [4, 7] },
  "reward": { "coins": 15000, "items": [], "materials": ["arms-and-armor-material-small"] },
  "summary": "Find Doran, Mirela's brother, before the boggards move him.",
  "canon": ["giver: Mirela, a dwarf smith", "Doran vanished on floor 2", "the boggards keep him in a flooded cell"]
}
```

Note del Master sull'integrazione: nel registro la ricompensa in monete andrà chiamata `coinsCp`, come `costCp` e
`coinsCp` nel resto dei dati e nel salvataggio; il bersaglio sulla mappa userà la chiave di casella del motore
(`"q,r"`) invece di `[4, 7]`; i materiali sono le voci di `data/materials.json` (`saleValueCp` per la vendita; nel PDF
l'id dell'esempio è scritto `arms-and-armormaterial-small`, quello vero è `arms-and-armor-material-small`). Gli id `npc-…` sono generati dal motore, non stanno nei dati.

### Lavori nel motore

1. `RunState` versione 7: gruppo di piani, registro delle quest con il canone, `story_so_far` (la versione 6 ha già
   lo stato «lobby» e il contatore dei dungeon).
2. Gruppi di piani al posto dei 7 piani fissi; casella del boss (fatti: budget per APL e difficoltà, zone, scelta dei
   mostri senza `floors`).
3. Eventi `quest_offer` e `quest_update`; bersagli delle quest sulla mappa; accettare o rifiutare una secondaria.
4. Fatti per il narratore v2 (`quests`, `quest_id`), controllo e salvataggio di `[CANON]`.
5. Tesoro tarato su ricchezza per livello; materiali (`materials.json`) da vendere o da usare nel crafting.
6. ~~Lobby~~: fatta (vedi «Lobby» sotto); restano gli oggetti magici del manuale al posto dei provvisori e la
   secondaria che fallisce all'uscita, quando ci saranno le quest.
7. Crafting con il timer di 36 ore reali (`crafting.json` e le sue `houseRules`), dopo la lobby.
8. Soffio dei draghi e degli altri mostri (`breathWeapon`): oggi il motore lo legge ma i mostri in scontro usano solo
   gli attacchi.

### Lobby

Nel motore (`packages/engine/src/lobby.ts`, `items.ts`; regole in `data/dungeon.json` → `lobby`):

- **Andata e ritorno.** `enterLobby` porta il gruppo alla lobby da qualunque casella, tranne durante uno scontro. Gli
  incantesimi che duravano finiscono e il dungeon lasciato sparisce. `leaveLobby` apre un dungeon nuovo: il
  salvataggio conta i dungeon (`RunState.dungeon`, versione 6), ognuno ha un seme proprio (`dungeonSeed`) e parte dal
  piano `newDungeonDepth` (oggi `"level"`, il livello dell'eroe; finché non ci sono i gruppi di piani, il piano vale
  come gruppo).
- **Riposo.** `restInLobby` ridà tutti i punti ferita e gli incantesimi del giorno. Per ora è gratuito
  (`rest.costCp: 0`): con un costo diventa una locanda.
- **Nuovo compagno.** `recruitCompanion` funziona solo se il gruppo non ne ha uno. Parte da una scheda pronta, sale al
  livello dell'eroe con i suoi PE, e le scelte di livello restano aperte sulla schermata solita.
- **Creare oggetti** (`craftableItems`, `craftItem`; regole in `crafting.json` → `magic`): con Scrivere pergamene
  (il mago lo ha come privilegio) o Mescere pozioni, chi ha il talento fa pozioni e pergamene degli incantesimi che
  può lanciare adesso. Le pozioni vanno solo per incantesimi che aiutano chi beve, come quelle del mercante. Il
  livello dell'incantatore è quello degli oggetti della lobby. Il resto:
  - **costo:** metà del prezzo (`creationCost`), pagato subito;
  - **incantesimo:** lanciarlo lo consuma (`spendSpell`); un trucchetto non consuma nulla;
  - **prova:** Sapienza Magica contro CD 5 + livello dell'incantatore (`checkDc`); se fallisce, i materiali sono persi;
  - **limite:** un oggetto al giorno (`itemsPerDay`, `Hero.craftedToday`, che torna col riposo).
  Bacchette, verghe, bastoni, armi e anelli chiedono un livello dell'incantatore da 5 in su: sono in grigio.
- **Grimori trovati:** a volte in uno scrigno aperto c'è un grimorio (dati `treasure.lockedChest.spellbook`: 15%, 1d3
  incantesimi del mago fino al livello `min(2, floor((depth + 1) / 2))`). È l'oggetto `spellbook:grease+sleep`, che
  vale il costo di scrittura dei suoi incantesimi e si vende a metà. Un mago del gruppo ricopia quegli incantesimi
  nella lobby come da una pergamena (`from: 'book'`): stessa prova e stesso costo, ma il libro resta.
- **Grimorio** (solo il mago; dati `lobby.spellLearning`). Oltre agli incantesimi gratuiti di ogni livello, il mago ne
  ricopia altri nel grimorio: da una pergamena nello zaino (che si consuma se riesce) o dal grimorio del **maestro di
  incantesimi** (`teacher`, che chiede in più metà del costo di scrittura). `learnableSpells` elenca le scelte, solo
  incantesimi con la scheda completa di un livello che il mago sa lanciare; `learnSpell` tira Sapienza Magica contro
  CD 15 + livello (`check.dc`), col seme del turno. Se riesce paga il costo di scrittura della tabella dei grimori
  (livello² × 10 mo, `writingCostCp`) più l'eventuale compenso e scrive l'incantesimo in `Hero.learned`, che
  `repertoire` aggiunge al grimorio; se fallisce non paga nulla e quell'incantesimo si ritenta solo con un nuovo grado
  in Sapienza Magica (`copyFailed`).
- **Mercanti.** `lobbyStock` dà la merce che segue il livello dell'eroe:
  - **pozioni e pergamene** degli incantesimi dell'MVP, fino al livello di incantesimo che un incantatore pieno del
    livello dell'eroe sa lanciare (`spellItems.maxSpellLevel`: 1° ai livelli 1–2, 2° ai livelli 3–4), al livello
    dell'incantatore più basso (`casterLevel`: 1, 3, 5);
    - prezzi dalle formule di `crafting.json`: la pozione di cura ferite leggere costa 50 mo come in `equipment.json`;
    - pozioni solo di incantesimi che aiutano chi beve e non sono personali (niente bless, che vale su un'area, né
      bane);
    - pergamene solo di incantesimi della lista di una classe del gruppo;
  - **oggetti magici** con `minLevel`.
    - La lista è **provvisoria**, scritta dal Master finché l'agent dei dati non manda quelli del manuale: mantelli
      della resistenza, anello di protezione, amuleto dell'armatura naturale, cinture +2, arma e armatura +1.
    - Il prezzo viene dalla tabella dei prezzi di `crafting.json`, e `validate.py` lo ricontrolla. Arma e armatura si
      comprano per un'arma o un'armatura del gruppo (`plus-1-weapon:longsword`): al prezzo si aggiungono il costo da
      perfetta e quello dell'oggetto base.
  - **Vendita** a metà prezzo (`crafting.json` `sellPrice`), i materiali al loro valore. L'arma, l'armatura e lo scudo
    in uso non si vendono. Ognuno paga e incassa con le sue monete.
- **Oggetti in uso.**
  - **Oggetti magici:** valgono quelli indossati, uno per slot (due anelli) e i più preziosi. I loro `modifier` si
    sommano come gli incantesimi (`effects.ts`), sulla mappa e in scontro; arma e armatura +1 contano solo finché
    l'eroe usa quella base. L'armatura +1 è un bonus di potenziamento alla CA e non conta contro gli attacchi di
    contatto.
  - **Pozioni e pergamene:** si usano tra uno scontro e l'altro (con gli incantesimi, nel riquadro «Use») e in
    scontro. Bere provoca, leggere si fa sulla difensiva come lanciare. Una pergamena la legge solo chi ha
    l'incantesimo nella lista della sua classe: Usare Oggetti Magici arriva dopo l'MVP. Contano il livello
    dell'incantatore dell'oggetto e la CD della caratteristica minima (10 + livello + livello/2).

### Risposte di Federico (18 dicembre 2026)

- **Fine della partita:** battendo il boss.
- **Piani per gruppo** e prova gratuita: non ci si pensa adesso.
- **Lobby:** nuovo compagno, riposo, mercanti di pozioni, oggetti magici e pergamene, tutto allineato al livello del
  personaggio.
- **GS e difficoltà:** il GS segue la regola del livello medio del gruppo; la difficoltà con un algoritmo che renda gli
  scontri sensati e consequenziali (le zone e i covi di «Scontri: budget e zone»), con mostri difficili casuali e lo
  scontro epico solo alla fine di una serie.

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
Le schede sono in `data/monsters.json`: l'indice del Bestiary 1 fino a GS 5 (200 voci, con i 10 draghi
giovani) e le schede complete verificate pagina per pagina (`"detail": "full"`, `"verified": true`): oggi lo sono tutte e 200, GS da
1/8 a 5; una voce ancora da completare ha `"detail": "index"`. Esempio reale:

```json
{
  "id": "goblin",
  "name": {
    "en": "Goblin",
    "it": null
  },
  "cr": "1/3",
  "xp": 135,
  "type": "humanoid",
  "source": "pf1-bestiary",
  "verified": true,
  "detail": "full",
  "size": "small",
  "subtypes": [
    "goblinoid"
  ],
  "alignment": "ne",
  "initiative": 6,
  "senses": {
    "darkvision": 12
  },
  "perception": -1,
  "ac": {
    "normal": 16,
    "touch": 13,
    "flatFooted": 14
  },
  "hp": {
    "dice": "1d10+1",
    "average": 6
  },
  "saves": {
    "fortitude": 3,
    "reflex": 2,
    "will": -1
  },
  "speed": {
    "land": 6
  },
  "attacks": [
    {
      "name": "short sword",
      "type": "melee",
      "bonus": 2,
      "damage": "1d4",
      "critical": {
        "from": 19,
        "x": 2
      }
    },
    {
      "name": "shortbow",
      "type": "ranged",
      "bonus": 4,
      "damage": "1d4",
      "critical": {
        "from": 20,
        "x": 3
      },
      "rangeIncrement": 12
    }
  ],
  "abilityScores": {
    "str": 11,
    "dex": 15,
    "con": 12,
    "int": 10,
    "wis": 9,
    "cha": 6
  },
  "bab": 1,
  "cmb": 0,
  "cmd": 12,
  "feats": [
    "improved-initiative"
  ],
  "skills": {
    "ride": 10,
    "stealth": 10,
    "swim": 4
  },
  "tactic": "cowardly-archer",
  "floors": [
    1,
    3
  ],
  "equipment": [
    "leather-armor",
    "light-wooden-shield",
    "short-sword",
    "shortbow"
  ]
}
```

- `cr` è una stringa come sul manuale (`"1/3"`, `"2"`); `speed` è un oggetto (`land`, `fly`, `swim`, `climb`,
  `burrow`); `tactic` rimanda a `data/tactics.json`; `floors` è il primo e l'ultimo piano in cui compare (da sostituire: vedi «Quest e progressione»).
- **Soffio** (draghi, segugio infernale, lupo invernale, mefiti): `breathWeapon` con `recharge` (una durata in round,
  `"1d4"`) e `forms`, ciascuna `{ shape: "line" | "cone", length, damage, damageType, save: { type, dc, onSave },
  onFail }`: il drago d'ottone ha due forme, fuoco in linea e sonno in cono (`damage: null` e la condizione `asleep`
  in `onFail`). I veri draghi hanno `ageCategory` (`wyrmling`, `very-young`…) e una CD del soffio pari a
  10 + DV/2 + mod. Cos, che `validate.py` ricontrolla.
- Le schede complete possono avere anche `defenses`, `damageReduction`, `immunities`, `resistances`, `weaknesses`,
  `specialAbilities`, `spellLikeAbilities`, `poisons`, `diseases`, `auras`, `alternateAttacks`.
- Attacchi: `type` tra `melee`, `ranged`, `melee-touch`, `ranged-touch`, `swarm` (`bonus: null`, colpisce da
  sé); `damage` dadi, intero o `null`, tipo in `damageType`; `defenses` come id (`fast-healing:2`); la classe di
  volo in `flyManeuverability`. I dadi misti dei punti ferita (`"2d8+1d10+3"`) sono una formula.
- Campi nostri (non dalle regole): `tactic`, `floors`, poi sprite e descrizione.
- Nuove schede: un lotto in `tools/data/batches/` che importa `tools/data/monster_kit.py` (controlla GS e tipo
  contro l'indice); `validate.py` ricontrolla la media dei punti ferita e la Percezione.

**Come si riempiono:** prima dal pacchetto npm **psrd-db** (dati del PRD Paizo in formato adatto ai programmi), poi da
d20pfsrd per ciò che manca, con uno script lento (solo pagine Paizo, una pagina ogni qualche secondo, rispettando
robots.txt). L'AI converte ogni scheda nel formato del gioco e un test controlla i numeri.

## Database incantesimi

Si separa il testo (mostrato al giocatore) dagli effetti (eseguiti dal motore). Gli incantesimi sono in
`data/spells.json`: l'indice dei 623 del Core Rulebook (scuola e livello per classe, `"detail": "index"`)
e 66 schede complete per l'MVP (`"detail": "full"`). `name.it` arriva dopo.

```json
{
  "id": "magic-missile",
  "name": {
    "en": "Magic Missile",
    "it": null
  },
  "school": "evocation",
  "descriptors": [
    "force"
  ],
  "levels": {
    "sorcerer": 1,
    "wizard": 1
  },
  "castingTime": "standard",
  "components": [
    "V",
    "S"
  ],
  "range": {
    "type": "medium",
    "hexes": "20 + 2 * level"
  },
  "targets": {
    "type": "creatures",
    "max": 5,
    "distanceBetweenTargets": 3
  },
  "duration": {
    "unit": "instantaneous"
  },
  "savingThrow": null,
  "spellResistance": true,
  "effects": [
    {
      "type": "damage",
      "dice": "1d4+1",
      "damageType": "force",
      "alwaysHits": true,
      "count": "max(1, min(5, 1 + floor((level - 1) / 2)))"
    }
  ],
  "text": "Missiles that never miss: 1d4+1 force each; one missile, +1 every two levels beyond 1st (max 5).",
  "descriptors": ["force"],
  "detail": "full",
  "source": "pf1-core"
}
```

- `range.type`: touch, personal, close, medium, long, fixed; le ultime quattro hanno `hexes`, un numero o una formula
  (vicino `"5 + floor(level / 2)"`, medio `"20 + 2 * level"`, lungo `"80 + 8 * level"`). `duration` è un oggetto
  (`unit`, `value` numero o formula come `"level"` o `"10 * level"`, `dismissible`, `dischargeable`; la concentrazione
  può avere `max`, a sua volta una durata). `savingThrow`: `{ type, outcome, harmless }` oppure `null`. `text` al massimo 160 caratteri.
- **Aree:** colpiscono un numero fisso di bersagli (raggio di 2 esagoni = 3; cono di 3 esagoni o quadrato 2x2 = 2;
  solo alleati o solo nemici = tutti). La forma originale resta in `targets.originalForm` per la mappa tattica v2.
- Tutto ciò che cresce con il livello è una formula, mai una tabella di chiavi: `"value": "min(5, 2 + floor(level / 6))"`
  in shield of faith, `"targets": { "max": "level" }` in chill touch, `"bonus": "min(5, level)"` in cure light wounds
  (1d8 + 1 per livello, massimo +5), `"diceCount": "min(5, level)"` in burning hands (1d4 per livello, massimo 5d4),
  `"count": …` per i proiettili di magic missile e i raggi di scorching ray, `"repeats": "every-round"` per i danni che
  tornano a ogni round (acid arrow, flaming sphere). `validate.py` rifiuta le vecchie chiavi (`perLevel`, `maxBonus`,
  `dicePerLevel`, `maxDice`, `repetitions`, `ongoing`); `attack` è sempre un tipo d'attacco e il bonus calcolato
  va in `attackBonus` (`"bab + wisMod"` in spiritual weapon).
- Le evocazioni (summon monster I e II) usano la primitiva `summon` e i modelli di `data/templates.json`.

### Primitive di effetto

Linguaggio comune a incantesimi, poteri, talenti, tratti e capacità dei mostri:

| Primitiva | Significato |
| --- | --- |
| `damage` | dadi, tipo di danno; la crescita col livello è una formula (`bonus`, `diceCount`, `count`) |
| `heal` | dadi più un `bonus` che può essere una formula |
| `condition` | applica o rimuove uno stato (frightened, prone, blinded…) con durata |
| `modifier` | bonus o penalità a CA, tiri per colpire, tiri salvezza… per una durata |
| `temp-hp` | punti ferita temporanei |
| `ability-damage` | danno o risucchio di caratteristica: `stat` e `value` (le stesse chiavi in `abilityDamage` degli attacchi dei mostri) |
| `immunity` | immunità a condizioni, danni o effetti |
| `rule` | regola speciale descritta a testo, da implementare a mano |
| `summon` | evoca una creatura alleata scelta da `options` (id del mostro e modelli applicabili, `celestial` o `fiendish` da `data/templates.json`) |
| `area` | (in arrivo) numero fisso di bersagli; la forma sugli esagoni arriva con la mappa tattica |
| `movement` | (in arrivo) spinta o teletrasporto di una creatura |

Le 66 schede dell'MVP usano le prime nove (tutte tranne `area` e `movement`); `tools/data/validate.py` rifiuta primitive sconosciute.

## Database poteri e capacità

Capacità di classe, talenti, tratti razziali e poteri dei mostri usano le stesse primitive. Schema proposto:

```json
{
  "id": "sneak-attack",
  "name": { "en": "Sneak Attack", "it": "Attacco furtivo" },
  "origin": { "class": "rogue", "level": 1 },
  "category": "class",
  "activation": "passive",
  "conditions": {
    "anyOf": ["target-denied-dex", "flanked"],
    "maxRangedDistance": 6
  },
  "effects": [
    { "type": "damage", "dice": "1d6", "damageType": "precision",
      "diceCount": "floor((level + 1) / 2)", "multipliesOnCritical": false }
  ],
  "immune": ["elemental-traits", "ooze-traits", "precision"],
  "uses": "at-will",
  "source": "pf1-core"
}
```

Campi: `origin` (chi e quando), `category` (class, race, feat, monster, item), `kind` (extraordinary, spell-like,
supernatural: conta nelle zone antimagia), `activation` (passive, standard, move, reaction), `conditions`, `effects`,
`immune` (id di `IMMUNITIES`), `uses` (`at-will`, `constant`, `N/day`… come nel resto dei dati), `prerequisites`.

## Profili tattici

`data/tactics.json`: per ogni profilo un elenco breve di regole in ordine di priorità, condiviso tra mostri e
compagno (`aggressive`, `archer`, `coward`, `cowardly-archer`, `pack`, `predator`, `mindless`, `caster`, e per il
compagno `defender` e `healer`). Le regole sono frasi; il motore le traduce in scelte (`combat.ts`). `data/conditions.json` contiene le 35 condizioni del Core Rulebook
con i loro effetti nelle primitive.

## Database creazione del personaggio

Blocchi 1–3 e incantesimi pronti e controllati in `data/`, in inglese (vedi `CLAUDE.md`):
regole, 26 abilità (Conoscenze divisa in 10), 7 razze, 11 classi base 1–20 con kit, 174 talenti (più 4 del Bestiary usati dai mostri), domini, stirpi,
scuole arcane, poteri d'ira, talenti del ladro, compagni animali e famigli. Le pagine delle classi su d20pfsrd mostrano
anche regole di altri manuali: restano fuori e arrivano con il loro blocco.

### Scheda del personaggio nel motore

Codice in `packages/engine/src/character.ts`. Una sola fonte per i numeri: la scheda temporanea (`apps/sheet`) e la
partita (`run.ts`) leggono gli stessi calcoli.

- **Build:** `CharacterBuild` contiene solo le scelte del giocatore: razza, classe, livello, allineamento,
  caratteristica del bonus razziale libero, punteggi del point buy, aumenti ai livelli 4, 8…, bonus della classe
  preferita, talenti, gradi nelle abilità, domini o scuola, arma usata nel dungeon.
- **Talenti per casella:** ogni talento sta in una casella con un id stabile (`general-3`, `race`, `class-2`), così
  cambiando livello resta dov'era. Una scelta si scrive `talento:scelta` (`weapon-focus:longsword`,
  `skill-focus:perception`).
- **Scheda:** `deriveCharacter(build)` calcola punteggi finali, PF (con classe preferita e Robustezza), CA normale, di
  contatto e colta alla sprovvista, iniziativa, velocità in esagoni (ridotta dall'armatura media o pesante, salvo i
  nani), BAB, BMC, DMC, tiri salvezza, penalità di armatura, abilità, e gli attacchi con le armi del kit (taglia
  piccola, Arma accurata, Arma focalizzata, due mani). I talenti contano dai loro effetti (`featEffects` della scheda):
  i modificatori sempre attivi (abilità, anche con `valueWith10Ranks`; CA di schivata, iniziativa, tiri salvezza,
  CA dello scudo, velocità in armatura leggera, arma, abilità o scuola scelta) e le regole `extra-hp`, `weapon-finesse`.
- **Talenti che funzionano** (`support.ts`): `featSupport(talento)` dice se un talento ha effetto nel dungeon e come
  (`passive`, `combat`, `crafting`): funziona se ogni suo effetto è una primitiva che il motore gioca (`FEAT_RULES`,
  statistiche e situazioni note); i talenti di creazione se fanno pozioni o pergamene. Allo stesso modo
  `featureWorks` (privilegi di classe) e `skillWorks` (abilità usate da una prova del dungeon o da una ricetta). La
  scheda e il passaggio di livello mostrano il resto **in grigio** («no effect in the dungeon yet»), come gli
  incantesimi senza effetto (`spellSupport`). I talenti con una scelta (`FEAT_CHOICES`: arma, abilità, scuola)
  chiedono i prerequisiti per la stessa scelta (Specializzazione in un'arma con l'arma di Arma focalizzata).
- **Controlli:** `buildProblems` elenca gli errori di regola (point buy, prerequisiti dei talenti, talenti da
  combattimento del guerriero, gradi, allineamento); `pendingChoices` le scelte ancora aperte, che non sono errori;
  `playProblems` aggiunge i limiti dell'MVP (4 classi, livello 4). Un eroe con errori non entra nel dungeon.
- **Nel dungeon:** `createHero(build)` dà all'eroe il kit della classe e le monete avanzate; `heroStats` legge la
  scheda al livello attuale dell'eroe, e un nuovo livello la ricalcola. Le scelte dei livelli nuovi (talenti, aumenti,
  gradi) restano aperte finché non arriva la schermata di passaggio di livello.
- **Codice eroe:** `encodeBuild` e `decodeBuild` trasformano una build in testo (`NH1.` + base64 del JSON), per
  portare l'eroe dalla scheda alla mappa quando le due pagine non condividono il salvataggio del browser.
- **Eroi pronti:** `pregeneratedBuild(classe, nome)` dà un umano valido per ogni classe dell'MVP.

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
- **Terminologia dei dati:** tutto in inglese, comprese chiavi, id, valori e nomi dei file; gli id vengono dal nome
  inglese (`magic-missile`, `power-attack`). In italiano resta solo `name.it`, il nome tradotto per l'interfaccia.
- **Mostri:** Bestiario 1 fino a GS 5; i GS dell'indice diventano definitivi quando la scheda completa li conferma
  sulla pagina del PRD.
- **Quest e progressione** (18 dicembre 2026): un gruppo di piani per livello con un boss, difficoltà dal livello medio
  del gruppo, una quest principale per gruppo e al massimo una secondaria, lobby, ricompense senza PE (vedi «Quest e
  progressione»).
