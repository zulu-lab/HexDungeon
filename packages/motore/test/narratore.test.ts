import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { controllaRisposta } from '../src/index.ts';

const casi = JSON.parse(readFileSync(new URL('../../../narratore/casi-di-prova.json', import.meta.url), 'utf8'));
const esempio = casi.casi.find((c: { id: string }) => c.id === 'esempio').fatti;

const RISPOSTA_ESEMPIO = `[RECAP]
The last goblin falls to Tib's lucky swing, but Brenna is left breathing hard and bleeding.
[SCENE]
Black water laps at your boots as you wade into a flooded crypt. Stone coffins break the surface like the backs of sleeping beasts. Somewhere ahead, a drip echoes, slow and patient.
[EVENT]
Halfway across, you spot a ring of flagstones under the water, sunk just a little too neatly.
[COMPANION]
"If the floor wants to eat us, Brenna, let's not be polite about it."
[MEMORY]
f2-c14: stone coffins breaking the water, slow echoing drip`;

test('la risposta attesa del piano passa il controllo', () => {
  assert.deepEqual(controllaRisposta(RISPOSTA_ESEMPIO, esempio), []);
});

test('etichette mancanti, in più o fuori ordine', () => {
  const senzaCompagno = { ...esempio, companion: { ...esempio.companion, speak: false } };
  assert.equal(controllaRisposta(RISPOSTA_ESEMPIO, senzaCompagno)[0]?.tipo, 'etichette');
  const scambiate = RISPOSTA_ESEMPIO.replace('[SCENE]', '[TMP]').replace('[EVENT]', '[SCENE]').replace('[TMP]', '[EVENT]');
  assert.equal(controllaRisposta(scambiate, esempio)[0]?.tipo, 'etichette');
  assert.equal(controllaRisposta('Hello\n' + RISPOSTA_ESEMPIO, esempio)[0]?.tipo, 'etichette');
});

test('numeri delle regole e lunghezze', () => {
  const numeri = RISPOSTA_ESEMPIO.replace('bleeding.', 'bleeding from 6 damage.');
  assert.deepEqual(controllaRisposta(numeri, esempio).map((e) => e.tipo), ['numeri']);
  const lunga = RISPOSTA_ESEMPIO.replace('slow and patient.', 'slow and patient. ' + 'drip '.repeat(40));
  assert.deepEqual(controllaRisposta(lunga, esempio).map((e) => e.tipo), ['lunghezza']);
});

test('le cifre degli oggetti del tesoro sono ammesse', () => {
  const tesoro = casi.casi.find((c: { id: string }) => c.id === 'tesoro').fatti;
  const r = `[SCENE]\nDust hangs in a cold shrine.\n[EVENT]\nOn the altar lie a healing potion and 12 gold pieces.\n[MEMORY]\nf2-c16: cold dusty shrine, stone altar`;
  assert.deepEqual(controllaRisposta(r, tesoro), []);
});
