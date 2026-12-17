import { test } from 'node:test';
import assert from 'node:assert/strict';
import { MVP_CLASSES, abilityModifier, characterClass, hitPoints, isValidPointBuy, pointBuyCost, race } from '../src/index.ts';

test('the MVP classes exist in the data, with the 1-20 table', () => {
  for (const id of MVP_CLASSES) assert.equal(characterClass(id).table.length, 20, id);
  assert.equal(race('dwarf').abilityScores.con, 2);
});

test('20-point buy', () => {
  const base = { str: 10, dex: 10, con: 10, int: 10, wis: 10, cha: 10 };
  assert.equal(pointBuyCost(base), 0);
  assert.equal(pointBuyCost({ ...base, str: 16, dex: 14, con: 14, cha: 7 }), 10 + 5 + 5 - 4);
  assert.ok(isValidPointBuy({ ...base, str: 18, dex: 12, cha: 9 })); // 17 + 2 - 1 = 18
  assert.ok(!isValidPointBuy({ ...base, str: 18, dex: 14 }));        // 22
  assert.ok(!isValidPointBuy({ ...base, str: 19 }));
  assert.ok(!isValidPointBuy({ ...base, int: 6 }));
});

test('ability modifiers', () => {
  assert.deepEqual([7, 8, 9, 10, 11, 12, 18].map(abilityModifier), [-2, -1, -1, 0, 0, 1, 4]);
});

test('hit points: maximum at 1st, then half the die + 1', () => {
  assert.equal(hitPoints('fighter', 1, 14), 12);          // 10 + 2
  assert.equal(hitPoints('fighter', 4, 14), 12 + 3 * 8);  // (5 + 1 + 2) per level
  assert.equal(hitPoints('wizard', 2, 10), 6 + 4);
  assert.equal(hitPoints('wizard', 2, 3), 2 + 1);         // Con 3 (-4): 6-4 at 1st, then at least 1
});
