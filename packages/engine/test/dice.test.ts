import { test } from 'node:test';
import assert from 'node:assert/strict';
import { average, createRng, parseDice, roll } from '../src/index.ts';

test('same seed, same rolls (browser and server agree)', () => {
  const a = createRng(42), b = createRng(42);
  const ra = Array.from({ length: 50 }, () => roll('1d20', a).total);
  const rb = Array.from({ length: 50 }, () => roll('1d20', b).total);
  assert.deepEqual(ra, rb);
  assert.notDeepEqual(ra, Array.from({ length: 50 }, () => roll('1d20', createRng(43)).total));
});

test('parses expressions', () => {
  assert.deepEqual(parseDice('1d4+1'), { count: 1, sides: 4, modifier: 1 });
  assert.deepEqual(parseDice('d20'), { count: 1, sides: 20, modifier: 0 });
  assert.deepEqual(parseDice('2d6 - 1'), { count: 2, sides: 6, modifier: -1 });
  assert.deepEqual(parseDice('3'), { count: 0, sides: 0, modifier: 3 });
  for (const bad of ['', 'abc', '0d6', '1d0', '1d']) assert.throws(() => parseDice(bad), bad);
});

test('rolls stay in range and show each die', () => {
  const rng = createRng(7);
  for (let i = 0; i < 1000; i++) {
    const r = roll('2d6+1', rng);
    assert.equal(r.dice.length, 2);
    assert.ok(r.dice.every((d) => d >= 1 && d <= 6));
    assert.equal(r.total, r.dice[0]! + r.dice[1]! + 1);
  }
});

test('every d20 face comes up with plausible frequency', () => {
  const rng = createRng(2026), counts = new Array<number>(21).fill(0);
  for (let i = 0; i < 20000; i++) counts[roll('1d20', rng).total]!++;
  for (let f = 1; f <= 20; f++) assert.ok(counts[f]! > 850 && counts[f]! < 1150, `face ${f}: ${counts[f]}`);
});

test('average', () => {
  assert.equal(average('1d10+1'), 6.5);
  assert.equal(average('2d6'), 7);
});
