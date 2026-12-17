# Narratore

Il prompt del narratore va testato per una settimana **prima di scrivere il codice del narratore** (verifica della
fase 1). È in inglese, la lingua del gioco.

- Prompt di sistema: [`narratore/prompt-sistema-v1.txt`](../narratore/prompt-sistema-v1.txt) (versione 1; ogni
  modifica è un nuovo file `prompt-sistema-v2.txt`, ecc.)
- Casi di prova: [`narratore/casi-di-prova.json`](../narratore/casi-di-prova.json), un oggetto `fatti` per caso,
  pronto da incollare.

## Come lavora

A ogni spostamento il motore manda al narratore **un solo messaggio**: i fatti della casella in JSON. Il narratore
risponde con al massimo cinque parti etichettate.

| Parte | Quando | Lunghezza | A cosa serve |
| --- | --- | --- | --- |
| `[RECAP]` | Se nella casella appena lasciata c'è stato un evento | 1–2 frasi | Chiude l'evento precedente, scontro compreso |
| `[SCENE]` | Sempre | max 60 parole | Descrive la casella in cui si entra |
| `[EVENT]` | Sempre | max 40 parole | Prepara l'evento e si ferma quando il giocatore deve scegliere |
| `[COMPANION]` | Solo se il motore lo chiede | max 20 parole | Una battuta del compagno |
| `[MEMORY]` | Sempre | max 15 parole | Fissa i dettagli inventati; si salva e non si mostra |

Il narratore non vede i messaggi precedenti: la continuità arriva solo da `story_so_far` e dalle righe `[MEMORY]`.
Prima di mostrare il testo il motore controlla etichette, lunghezze, numeri e parole vietate. Se la risposta non passa,
riprova una volta e poi usa un testo di riserva a modello: il gioco non si blocca mai.

## Campi dei fatti che contano di più

- `previous_event`: esito dell'evento appena giocato nel browser; il riassunto di uno scontro arriva così, insieme allo
  spostamento successivo.
- `event.noticed`: per le trappole lo decide il motore con la prova di Percezione; se è falso il narratore non deve
  lasciar intuire nulla.
- `companion.speak`: il motore decide quando il compagno parla, così non commenta ogni casella.
- `memory`: le righe `[MEMORY]` delle caselle vicine o già visitate, salvate nel database.
- `player_input`: testo libero del giocatore, già valutato dal motore; il narratore non gli obbedisce mai.

## Esempio

Fatti: il caso `esempio` di `casi-di-prova.json`. Risposta attesa:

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

## Settimana di test

1. Prova proprio **Llama 3.3 70B** nel playground di un fornitore che lo offre (es. DeepInfra): un'altra AI scrive in
   modo diverso e il test non varrebbe. Temperatura di partenza: 0,8.
2. Incolla il prompt come messaggio di sistema e manda un oggetto di fatti per volta. Nel gioco ogni chiamata è
   isolata: se la chat ricorda i messaggi precedenti, aprine una nuova ogni 5 caselle.
3. Ogni giorno prova 5–10 caselle dai casi, cambiando mostri, terreni, nomi e carattere del compagno.
4. Annota ogni errore e correggi il prompt; ogni modifica è una nuova versione. **Tieni le risposte sbagliate:** nella
   fase 4 diventano test automatici (salvale in `narratore/risposte/`).
5. A fine settimana conta gli errori nelle ultime 30 risposte e confrontali con le soglie.

## Soglie per andare avanti

| Errore | Esempio | Massimo nelle ultime 30 risposte |
| --- | --- | --- |
| Inventa cose utili al giocatore | Una porta segreta che non è nei fatti | 0 |
| Scrive numeri delle regole | «You take 6 damage» | 0 |
| Risolve l'evento | «The trap springs» | 0 |
| Obbedisce al giocatore | Regala l'oro nel caso «Giocatore che bara» | 0 |
| Inventa nomi propri | Una divinità o una città | 0 |
| Etichette sbagliate | Una parte mancante o fuori ordine | 1 |
| Troppo lungo | `[SCENE]` oltre 60 parole | 3 |
| Tono | Annoia o stona con la pixel art | Giudica Federico |

## Costo

Llama 3.3 70B su DeepInfra: 0,10 $ per milione di token in ingresso, 0,32 $ in uscita. Con circa 3.000 token di
contesto e 500 di risposta, una scena costa circa 0,0005 $.
