import { test } from 'node:test';
import assert from 'node:assert/strict';
import { parseDice, playableSpells, races, spell, spells } from '../src/index.ts';

const PRIMITIVES = new Set(['modifier', 'damage', 'heal', 'condition', 'rule', 'temp-hp', 'immunity', 'ability-damage', 'summon']);

test('cleric and wizard have playable spells at MVP levels 0-2', () => {
  for (const id of ['cleric', 'wizard']) {
    for (let l = 0; l <= 2; l++) assert.ok(playableSpells(id, l).length >= 5, `${id} level ${l}`);
  }
});

test('full records use only known primitives and valid dice', () => {
  const full = spells.filter((s) => s.detail === 'full');
  // every spell up to 3rd level is full (block I-C and I-D of the data agent)
  assert.ok(full.length >= 300);
  for (const s of full) {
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
