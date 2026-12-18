import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createRng, evaluateFormula, parseFormula, spell, spells } from '../src/index.ts';

const value = (f: string | number, vars = {}) => evaluateFormula(f, vars).value;

test('formulas with variables, functions and averages of dice', () => {
  assert.equal(value(5), 5);
  assert.equal(value('min(5, floor(level / 3))', { level: 4 }), 1);
  assert.equal(value('min(5, floor(level / 3))', { level: 20 }), 5);
  assert.equal(value('min(3, max(1, floor(level / 3)))', { level: 1 }), 1);
  assert.equal(value('bab + wisMod', { bab: 3, wisMod: 2 }), 5);
  assert.equal(value('-(1d6 + min(5, floor(level / 2)))', { level: 4 }), -5.5);
  assert.equal(value('2d8+1d10+3'), 9 + 5.5 + 3);
});

test('dice are rolled with the seed and returned for display', () => {
  const a = evaluateFormula('min(8, 1d4 + floor(level / 3))', { level: 6 }, createRng(7));
  const b = evaluateFormula('min(8, 1d4 + floor(level / 3))', { level: 6 }, createRng(7));
  assert.deepEqual(a, b);
  assert.equal(a.rolls.length, 1);
  assert.equal(a.value, a.rolls[0]!.total + 2);
});

test('bad formulas are rejected', () => {
  for (const f of ['1 per level', 'half level', 'level +', 'floor(level, 2)', 'casterLevel']) {
    assert.throws(() => parseFormula(f), f);
  }
  assert.throws(() => evaluateFormula('level + 1'), /missing variable level/);
});

test('every formula in the MVP spells parses', () => {
  const keys = ['value', 'bonus', 'attackBonus', 'images', 'absorbMax', 'diceCount', 'count'];
  let seen = 0;
  for (const s of spells.filter((x) => x.detail === 'full')) {
    const fields: unknown[] = [];
    const t = (s as { targets?: { max?: unknown; count?: unknown } }).targets;
    if (t?.max !== undefined) fields.push(t.max);
    if (t?.count !== undefined && t.count !== 'all') fields.push(t.count);
    if (typeof s.range?.hexes === 'string') fields.push(s.range.hexes);
    if (typeof s.duration?.value === 'string') fields.push(s.duration.value);
    for (const e of s.effects ?? []) {
      for (const k of keys) {
        const v = (e as Record<string, unknown>)[k];
        if (typeof v === 'string' && (e.type === 'modifier' || e.type === 'damage' || k !== 'value')) fields.push(v);
      }
    }
    for (const f of fields) {
      if (typeof f === 'string') {
        seen++;
        assert.doesNotThrow(() => parseFormula(f), `${s.id}: ${f}`);
      }
    }
  }
  assert.ok(seen >= 10, `only ${seen} formulas found`);
});

test('spell scaling by level is a formula', () => {
  // Magic missile: one missile, one more every two levels after 1st, at most five.
  const missiles = spell('magic-missile').effects![0]!.count as string;
  assert.deepEqual([1, 2, 3, 5, 9, 11].map((level) => evaluateFormula(missiles, { level }).value), [1, 1, 2, 3, 5, 5]);
  // Cure light wounds: 1d8 + 1 per level, at most +5.
  assert.equal(evaluateFormula(spell('cure-light-wounds').effects![0]!.bonus as string, { level: 7 }).value, 5);
  // Close range: 25 ft + 5 ft per two levels, that is 5 hexes + 1 per two levels.
  assert.equal(evaluateFormula(spell('command').range!.hexes as string, { level: 4 }).value, 7);
  assert.equal(evaluateFormula(spell('bless').duration!.value as string, { level: 3 }).value, 3);
});
