import { test } from 'node:test';
import assert from 'node:assert/strict';
import { creaRng, interpreta, media, tira } from '../src/index.ts';

test('stesso seme, stessi tiri (browser e server concordano)', () => {
  const a = creaRng(42), b = creaRng(42);
  const ta = Array.from({ length: 50 }, () => tira('1d20', a).totale);
  const tb = Array.from({ length: 50 }, () => tira('1d20', b).totale);
  assert.deepEqual(ta, tb);
  assert.notDeepEqual(ta, Array.from({ length: 50 }, () => tira('1d20', creaRng(43)).totale));
});

test('interpreta le espressioni', () => {
  assert.deepEqual(interpreta('1d4+1'), { numero: 1, facce: 4, modificatore: 1 });
  assert.deepEqual(interpreta('d20'), { numero: 1, facce: 20, modificatore: 0 });
  assert.deepEqual(interpreta('2d6 - 1'), { numero: 2, facce: 6, modificatore: -1 });
  assert.deepEqual(interpreta('3'), { numero: 0, facce: 0, modificatore: 3 });
  for (const male of ['', 'abc', '0d6', '1d0', '1d']) assert.throws(() => interpreta(male), male);
});

test('i tiri restano nei limiti e mostrano i singoli dadi', () => {
  const rng = creaRng(7);
  for (let i = 0; i < 1000; i++) {
    const t = tira('2d6+1', rng);
    assert.equal(t.dadi.length, 2);
    assert.ok(t.dadi.every((d) => d >= 1 && d <= 6));
    assert.equal(t.totale, t.dadi[0]! + t.dadi[1]! + 1);
  }
});

test('ogni faccia del d20 esce con frequenza plausibile', () => {
  const rng = creaRng(2026), conti = new Array<number>(21).fill(0);
  for (let i = 0; i < 20000; i++) conti[tira('1d20', rng).totale]!++;
  for (let f = 1; f <= 20; f++) assert.ok(conti[f]! > 850 && conti[f]! < 1150, `faccia ${f}: ${conti[f]}`);
});

test('media', () => {
  assert.equal(media('1d10+1'), 6.5);
  assert.equal(media('2d6'), 7);
});
