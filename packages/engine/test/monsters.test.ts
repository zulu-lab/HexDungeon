import { test } from 'node:test';
import assert from 'node:assert/strict';
import { condition, monster, monsters, parseDice, spells, tactic } from '../src/index.ts';

const full = monsters.filter((m) => m.detail === 'full');

/** Attacks that deal no dice damage: a fixed amount ("1") or none ("none", "entangled"). To be normalised. */
const isFixedOrNoDamage = (d: string) => /^\d+$/.test(d) || d === 'none' || d === 'entangled';

test('full monster records are complete and use valid dice', () => {
  assert.ok(full.length >= 10);
  for (const m of full) {
    assert.ok(m.verified, m.id);
    assert.doesNotThrow(() => parseDice(m.hp!.dice), `${m.id}: ${m.hp!.dice}`);
    assert.ok(m.attacks && m.attacks.length > 0, m.id);
    for (const a of m.attacks) {
      if (!isFixedOrNoDamage(a.damage)) assert.doesNotThrow(() => parseDice(a.damage), `${m.id}: ${a.damage}`);
    }
    assert.ok(m.floors && m.floors[0] <= m.floors[1], m.id);
  }
});

test('monster tactics exist', () => {
  for (const m of full) if (m.tactic) assert.doesNotThrow(() => tactic(m.tactic!), `${m.id}: ${m.tactic}`);
});

test('the goblin matches the Bestiary', () => {
  const g = monster('goblin');
  assert.equal(g.cr, '1/3');
  assert.deepEqual(g.ac, { normal: 16, touch: 13, flatFooted: 14 });
  assert.equal(g.hp!.average, 6);
  assert.equal(g.tactic, 'cowardly-archer');
});

test('conditions applied by spells exist', () => {
  const ids = spells.flatMap((s) => s.effects ?? []).filter((e) => e.type === 'condition').map((e) => e.id as string);
  assert.ok(ids.length > 0);
  for (const id of ids) assert.doesNotThrow(() => condition(id), id);
});
