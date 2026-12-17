import { test } from 'node:test';
import assert from 'node:assert/strict';
import { parseDice, playableSpells, races, spell, spells } from '../src/index.ts';

const PRIMITIVES = new Set(['modifier', 'damage', 'healing', 'condition', 'rule', 'temporary-hp', 'immunity', 'ability-damage']);

test('cleric and wizard have playable spells at MVP levels 0-2', () => {
  for (const id of ['cleric', 'wizard']) {
    for (let l = 0; l <= 2; l++) assert.ok(playableSpells(id, l).length >= 5, `${id} level ${l}`);
  }
});

test('complete entries use only known primitives and valid dice', () => {
  const complete = spells.filter((s) => s.entry === 'complete');
  assert.equal(complete.length, 64);
  for (const s of complete) {
    assert.ok(s.effects && s.effects.length > 0, s.id);
    for (const e of s.effects) {
      assert.ok(PRIMITIVES.has(e.type), `${s.id}: ${e.type}`);
      if (typeof e.dice === 'string') assert.doesNotThrow(() => parseDice(e.dice as string), `${s.id}: ${e.dice}`);
    }
  }
});

test('spells referenced by races exist in the index', () => {
  const referenced = races.flatMap((r) => r.traits).flatMap((t) => t.effects ?? []).flatMap((e) => e.spells ?? []);
  assert.ok(referenced.includes('dancing-lights'));
  for (const id of referenced) assert.doesNotThrow(() => spell(id), id);
  assert.equal(spell('magic-missile').levels.wizard, 1);
});
