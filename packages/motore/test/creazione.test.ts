import { test } from 'node:test';
import assert from 'node:assert/strict';
import { CLASSI_MVP, classe, costoPointBuy, modificatore, pointBuyValido, puntiFerita, razza } from '../src/index.ts';

test('le classi dell\'MVP esistono nei dati, con la tabella 1-20', () => {
  for (const id of CLASSI_MVP) assert.equal(classe(id).tabella.length, 20, id);
  assert.equal(razza('nano').caratteristiche.cos, 2);
});

test('point buy da 20', () => {
  const base = { for: 10, des: 10, cos: 10, int: 10, sag: 10, car: 10 };
  assert.equal(costoPointBuy(base), 0);
  assert.equal(costoPointBuy({ ...base, for: 16, des: 14, cos: 14, car: 7 }), 10 + 5 + 5 - 4);
  assert.ok(pointBuyValido({ ...base, for: 18, des: 12, car: 9 }));  // 17 + 2 - 1 = 18
  assert.ok(!pointBuyValido({ ...base, for: 18, des: 14 }));         // 22
  assert.ok(!pointBuyValido({ ...base, for: 19 }));
  assert.ok(!pointBuyValido({ ...base, int: 6 }));
});

test('modificatori di caratteristica', () => {
  assert.deepEqual([7, 8, 9, 10, 11, 12, 18].map(modificatore), [-2, -1, -1, 0, 0, 1, 4]);
});

test('punti ferita: massimo al 1°, poi metà dado + 1', () => {
  assert.equal(puntiFerita('guerriero', 1, 14), 12);           // 10 + 2
  assert.equal(puntiFerita('guerriero', 4, 14), 12 + 3 * 8);   // (5 + 1 + 2) per livello
  assert.equal(puntiFerita('mago', 2, 10), 6 + 4);
  assert.equal(puntiFerita('mago', 2, 3), 2 + 1);              // Cos 3 (-4): 6-4 al 1°, poi minimo 1
});
