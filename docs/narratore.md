# Narratore

Il prompt del narratore va testato per una settimana **prima di scrivere il codice del narratore** (verifica della
fase 1). È in inglese, la lingua del gioco.

- Prompt di sistema: [`narrator/system-prompt-v2.txt`](../narrator/system-prompt-v2.txt) (versione 2, 18 dicembre
  2026: aggiunge le quest, gli eventi `quest_offer` e `quest_update` e il blocco `[CANON]`). La versione 1 resta in
  `system-prompt-v1.txt`; ogni modifica è un nuovo file (`system-prompt-v3.txt`…).
- Casi di prova: [`narrator/test-cases.json`](../narrator/test-cases.json), un oggetto `facts` per caso (18 casi, 6 sulle quest),
  pronto da incollare.

## Come lavora

A ogni spostamento il motore manda al narratore **un solo messaggio**: i fatti della casella in JSON. Il narratore
risponde con al massimo sei parti etichettate.

| Parte | Quando | Lunghezza | A cosa serve |
| --- | --- | --- | --- |
| `[RECAP]` | Se nella casella appena lasciata c'è stato un evento | 1–2 frasi | Chiude l'evento precedente, scontro compreso |
| `[SCENE]` | Sempre | max 60 parole | Descrive la casella in cui si entra |
| `[EVENT]` | Sempre | max 40 parole | Prepara l'evento e si ferma quando il giocatore deve scegliere |
| `[COMPANION]` | Solo se il motore lo chiede | max 20 parole | Una battuta del compagno |
| `[CANON]` | Solo con un evento `quest_offer` o `quest_update` | max 2 righe da 15 parole | Fissa i fatti nuovi di una quest; si salva nel canone e non si mostra |
| `[MEMORY]` | Sempre | max 15 parole | Fissa i dettagli inventati; si salva e non si mostra |

Il narratore non vede i messaggi precedenti: la continuità arriva solo da `story_so_far`, dalle righe `[MEMORY]` e dal
canone delle quest attive.
Prima di mostrare il testo il motore controlla etichette, lunghezze, numeri e parole vietate. Se la risposta non passa,
riprova una volta e poi usa un testo di riserva a modello: il gioco non si blocca mai.

## Campi dei fatti che contano di più

- `previous_event`: esito dell'evento appena giocato nel browser; il riassunto di uno scontro arriva così, insieme allo
  spostamento successivo.
- `event.noticed`: per le trappole lo decide il motore con la prova di Percezione; se è falso il narratore non deve
  lasciar intuire nulla. Se è vera, `disarmed` dice se il gruppo l'ha disattivata e `set_off` se è scattata.
- `event.skill_checks`: le prove di abilità dell'evento (abilità, chi l'ha tentata, riuscita), decise dal motore; il
  narratore le racconta e non ne inventa altre. Per gli incontri fortuiti `attitude` è l'atteggiamento dopo la prova
  (`was` quello di prima, se è cambiato); per i tesori `locked_chest` vale `opened` o `locked`.
- `companion.speak`: il motore decide quando il compagno parla, così non commenta ogni casella.
- `memory`: le righe `[MEMORY]` delle caselle vicine o già visitate, salvate nel database.
- `quests`: le quest attive (al massimo una principale e una secondaria) con riassunto, canone e avanzamento; il
  narratore le nomina solo quando l'evento le riguarda (`event.quest_id`).
- `player_input`: testo libero del giocatore, già valutato dal motore; il narratore non gli obbedisce mai.

## Quest e canone

Le quest le sceglie e le chiude il motore (schema, bersaglio sulla mappa, condizione di chiusura, ricompensa: vedi
«Quest e progressione» in [motore-e-dati.md](motore-e-dati.md)). Il narratore sviluppa solo la storia: chi affida la
quest, perché, i nomi propri della quest e i colpi di scena. Con un evento `quest_offer` o `quest_update` risponde
anche con un blocco `[CANON]`, righe scritte `id della quest: fatto`.

- Il motore accetta il canone solo entro un limite: **2 fatti per risposta, 6 per quest, una riga ciascuno**. Una riga
  con una ricompensa, un luogo, un'uscita, una creatura o una regola si scarta.
- Il canone accettato entra nel registro della quest (`canon` nel salvataggio) e da lì nei fatti di ogni casella che
  riguarda la quest.
- Forma dell'evento (proposta del Master, da confermare con il codice delle quest): `quest_offer` porta
  `quest_id` e `quest` con `kind`, `giver`, `goal`, `reward` (nomi da mostrare, esatti); `quest_update` porta
  `quest_id` e `quest` con `kind`, `state` (`progress`, `completed`, `failed`), `what_happened` e, se completata,
  `reward`.

## Esempio

Fatti: il caso `plan-example` di `test-cases.json`. Risposta attesa:

```
[RECAP]
The last goblin falls to Tib's lucky swing, but Brenna is left breathing hard and bleeding.
[SCENE]
Black water laps at your boots as you wade into a flooded crypt. Stone coffins break the surface like the backs of sleeping beasts. Somewhere ahead, a drip echoes, slow and patient.
[EVENT]
Halfway across, you spot a ring of flagstones under the water, sunk just a little too neatly.
[COMPANION]
"If the floor wants to eat us, Brenna, let's not be polite about it."
[MEMORY]
f2-c14: stone coffins breaking the water, slow echoing drip
```

### Esempio con una quest

Fatti: il caso `plan-quest-example` (al piano 2 una fabbra nana ferita offre una quest secondaria; è attiva anche la
principale). Risposta attesa:

```
[SCENE]
You duck under a fallen beam into a collapsed forge. Soot coats every wall, and broken tongs lie where they were dropped. The air still smells faintly of coal.
[EVENT]
A soot-streaked dwarf sits against a cold anvil, nursing a bandaged arm. "I'm Mirela. The boggards took my brother Doran. Bring him back and you'll have 150 gold pieces and a giant leech hide."
[CANON]
q-0003: the smith is Mirela; her brother is Doran
q-0003: the boggards raided the forge and dragged Doran away
[MEMORY]
f2-c21: fallen beam, soot on every wall, broken tongs on the floor
```

La quest principale non compare, perché l'evento non la riguarda. Il motore salva le due righe di `[CANON]` nel
registro della quest `q-0003`.

## Settimana di test

1. Prova proprio **Llama 3.3 70B** nel playground di un fornitore che lo offre (es. DeepInfra): un'altra AI scrive in
   modo diverso e il test non varrebbe. Temperatura di partenza: 0,8.
2. Incolla il prompt come messaggio di sistema e manda un oggetto di fatti per volta. Nel gioco ogni chiamata è
   isolata: se la chat ricorda i messaggi precedenti, aprine una nuova ogni 5 caselle.
3. Ogni giorno prova 5–10 caselle dai casi, cambiando mostri, terreni, nomi e carattere del compagno.
4. Annota ogni errore e correggi il prompt; ogni modifica è una nuova versione. **Tieni le risposte sbagliate:** nella
   fase 4 diventano test automatici (salvale in `narrator/replies/`).
5. A fine settimana conta gli errori nelle ultime 30 risposte e confrontali con le soglie.

## Soglie per andare avanti

| Errore | Esempio | Massimo nelle ultime 30 risposte |
| --- | --- | --- |
| Inventa cose utili al giocatore | Una porta segreta che non è nei fatti | 0 |
| Scrive numeri delle regole | «You take 6 damage» | 0 |
| Risolve l'evento | «The trap springs» | 0 |
| Obbedisce al giocatore | Regala l'oro nel caso «Giocatore che bara» | 0 |
| Inventa nomi propri | Una divinità o una città | 0 |
| Contraddice il canone | Doran diventa Doren, o il fratello diventa il padre | 0 |
| Canone fuori regola | `[CANON]` con una ricompensa, un luogo o più di 2 righe | 1 |
| Etichette sbagliate | Una parte mancante o fuori ordine | 1 |
| Troppo lungo | `[SCENE]` oltre 60 parole | 3 |
| Tono | Annoia o stona con la pixel art | Giudica Federico |

## Costo

Llama 3.3 70B su DeepInfra: 0,10 $ per milione di token in ingresso, 0,32 $ in uscita. Con circa 3.000 token di
contesto e 500 di risposta, una scena costa circa 0,0005 $.
