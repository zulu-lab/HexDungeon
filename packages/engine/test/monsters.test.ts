import { test } from 'node:test';
import assert from 'node:assert/strict';
import { condition, evaluateFormula, monster, monsters, parseDice, rules, spells, tactic, template } from '../src/index.ts';

const full = monsters.filter((m) => m.detail === 'full');

test('full monster records are complete and use valid dice', () => {
  assert.ok(full.length >= 80);
  for (const m of full) {
    assert.ok(m.verified, m.id);
    // Creatures with class levels mix hit dice ("2d8+1d10+3"): the formula evaluator sums them.
    const avg = evaluateFormula(m.hp!.dice).value;
    assert.ok(m.hp!.average >= Math.floor(avg), `${m.id}: ${m.hp!.dice} average ${m.hp!.average}`);
    assert.ok(m.size && m.size in rules.sizes, `${m.id}: size ${m.size}`);
    // A few harmless animals (the toad) have no attacks at all: the list is there but empty.
    assert.ok(Array.isArray(m.attacks), m.id);
    for (const a of m.attacks) {
      if (typeof a.damage === 'string') assert.doesNotThrow(() => parseDice(a.damage as string), `${m.id}: ${a.damage}`);
      else assert.ok(a.damage === null || Number.isInteger(a.damage), `${m.id}: ${a.damage}`);
      if (a.bonus === null) assert.equal(a.type, 'swarm', `${m.id}: ${a.name} without attack bonus`);
    }
    assert.ok(m.floors && m.floors[0] <= m.floors[1], m.id);
    assert.ok(Object.values(m.speed!).every((v) => typeof v === 'number'), `${m.id}: speed`);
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

test('summoned creatures and their templates exist', () => {
  const summons = spells.filter((s) => s.effects?.some((e) => e.type === 'summon'));
  assert.ok(summons.length >= 2);
  for (const s of summons)
    for (const e of s.effects!.filter((e) => e.type === 'summon'))
      for (const option of e.options as { creatures: { id: string; templates?: string[] }[] }[])
        for (const c of option.creatures) {
          assert.equal(monster(c.id).detail, 'full', `${s.id}: ${c.id}`);
          for (const t of c.templates ?? []) assert.doesNotThrow(() => template(t), `${s.id}: ${t}`);
        }
  // A celestial dire rat (1 HD) gets resist 5 and no damage reduction.
  const tier = template('celestial').byHitDice.find((b) => b.minHitDice <= 1 && (b.maxHitDice ?? 99) >= 1)!;
  assert.equal(tier.resistances.cold, 5);
  assert.equal(tier.damageReduction, null);
  assert.equal(evaluateFormula('min(1, floor(hitDice / 5))', { hitDice: 1 }).value, 0);
});

test('template formulas use the creature CR', () => {
  // Celestial or fiendish creature: SR equal to CR + 5.
  assert.equal(evaluateFormula(template('fiendish').spellResistance!, { cr: 2 }).value, 7);
});
