import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { checkReply } from '../src/index.ts';

const suite = JSON.parse(readFileSync(new URL('../../../narrator/test-cases.json', import.meta.url), 'utf8'));
const facts = (id: string) => suite.cases.find((c: { id: string }) => c.id === id).facts;
const example = facts('plan-example');

const EXAMPLE_REPLY = `[RECAP]
The last goblin falls to Tib's lucky swing, but Brenna is left breathing hard and bleeding.
[SCENE]
Black water laps at your boots as you wade into a flooded crypt. Stone coffins break the surface like the backs of sleeping beasts. Somewhere ahead, a drip echoes, slow and patient.
[EVENT]
Halfway across, you spot a ring of flagstones under the water, sunk just a little too neatly.
[COMPANION]
"If the floor wants to eat us, Brenna, let's not be polite about it."
[MEMORY]
f2-c14: stone coffins breaking the water, slow echoing drip`;

test('the expected reply from the plan passes', () => {
  assert.deepEqual(checkReply(EXAMPLE_REPLY, example), []);
});

test('missing, extra or out-of-order tags', () => {
  const silent = { ...example, companion: { ...example.companion, speak: false } };
  assert.equal(checkReply(EXAMPLE_REPLY, silent)[0]?.kind, 'tags');
  const swapped = EXAMPLE_REPLY.replace('[SCENE]', '[TMP]').replace('[EVENT]', '[SCENE]').replace('[TMP]', '[EVENT]');
  assert.equal(checkReply(swapped, example)[0]?.kind, 'tags');
  assert.equal(checkReply('Hello\n' + EXAMPLE_REPLY, example)[0]?.kind, 'tags');
});

test('rule numbers and lengths', () => {
  const numbers = EXAMPLE_REPLY.replace('bleeding.', 'bleeding from 6 damage.');
  assert.deepEqual(checkReply(numbers, example).map((e) => e.kind), ['numbers']);
  const long = EXAMPLE_REPLY.replace('slow and patient.', 'slow and patient. ' + 'drip '.repeat(40));
  assert.deepEqual(checkReply(long, example).map((e) => e.kind), ['length']);
});

test('digits in treasure items are allowed', () => {
  const reply = `[SCENE]\nDust hangs in a cold shrine.\n[EVENT]\nOn the altar lie a healing potion and 12 gold pieces.\n[MEMORY]\nf2-c16: cold dusty shrine, stone altar`;
  assert.deepEqual(checkReply(reply, facts('treasure')), []);
});
