import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  MVP_CLASSES, autoFight, autoHeroAction, beginFight, castableSpells, cellEvent, chooseLevelUp, createHero, generateFloor, heroAct,
  heroActions, levelUpChoices, monster, pregeneratedBuild, spell, spellSupport, startRun, gainXp, type Fight,
} from '../src/index.ts';

const hero = (cls: string) => createHero(pregeneratedBuild(cls, 'Test'));

test('phase 3 check: 100 simulated fights without rule errors', () => {
  let fights = 0;
  const results: Record<string, number> = {};
  for (let seed = 1; fights < 100; seed++) {
    for (let depth = 1; depth <= 5 && fights < 100; depth++) {
      const floor = generateFloor(seed, depth);
      const enc = Object.keys(floor.cells).map((k) => cellEvent(floor, k, seed)).find((e) => e?.type === 'encounter');
      if (!enc || enc.type !== 'encounter') continue;
      const h = hero(MVP_CLASSES[fights % 4]!);
      let f: Fight = beginFight(seed * 10 + depth, h, [{ creature: enc.creature, count: enc.count }]);
      for (let i = 0; i < 2000 && f.combat.status === 'active'; i++) {
        const options = heroActions(f);
        assert.ok(options.length > 0, 'the hero always has something to do on its turn');
        const a = autoHeroAction(f);
        f = heroAct(f, a);
        for (const x of f.combat.fighters) assert.ok(x.hp <= x.maxHp, `${x.name} above its maximum`);
        assert.ok(f.hero.hp >= 0 && f.hero.hp <= f.hero.maxHp);
      }
      assert.notEqual(f.combat.status, 'active', 'the fight ends');
      // every roll is shown: lines that tell of a hit or a miss carry their dice
      for (const l of f.combat.log) if (/ (hits|misses) /.test(l.text)) assert.ok(l.rolls?.length, l.text);
      if (f.combat.status === 'victory') {
        assert.equal(f.combat.xp, monster(enc.creature).xp * enc.count);
      }
      results[f.combat.status] = (results[f.combat.status] ?? 0) + 1;
      fights++;
    }
  }
  assert.ok(results.victory! > 0 && results.defeat! > 0, JSON.stringify(results));
});

test('a fight is a state: same seed, same fight; a saved fight plays on the same way', () => {
  const run = () => autoFight(beginFight(42, hero('fighter'), [{ creature: 'goblin', count: 3 }]));
  assert.deepEqual(run(), run());
  let a = beginFight(43, hero('rogue'), [{ creature: 'kobold', count: 2 }]);
  a = heroAct(a, autoHeroAction(a));
  const b = JSON.parse(JSON.stringify(a)) as Fight;
  assert.deepEqual(autoFight(b), autoFight(a));
});

test('only legal actions: no melee attack from afar, no second standard action', () => {
  let f = beginFight(5, hero('fighter'), [{ creature: 'human-zombie', count: 1 }]);
  const far = f.combat.fighters.find((x) => x.side === 'foe')!;
  if (Math.abs(far.pos) > 1) {
    assert.throws(() => heroAct(f, { type: 'attack', target: far.id, weapon: 'longsword', mode: 'melee' }), /Not a legal action/);
  }
  f = heroAct(f, { type: 'total-defense' });
  if (f.combat.status === 'active' && f.combat.order[f.combat.current] === 'hero' && !f.combat.turn.standard) {
    assert.ok(!heroActions(f).some((o) => o.action.type === 'total-defense'));
  }
});

test('first round: creatures that have not acted are flat-footed', () => {
  // seed chosen so that the hero acts first; the goblin's AC drops from 16 to 14 (Dex +2)
  for (let seed = 1; seed < 50; seed++) {
    const f = beginFight(seed, hero('fighter'), [{ creature: 'goblin', count: 1 }]);
    if (f.combat.order[0] !== 'hero') continue;
    const goblin = f.combat.fighters.find((x) => x.side === 'foe')!;
    const charge = heroActions(f).find((o) => o.action.type === 'charge');
    if (!charge) continue;
    const after = heroAct(f, charge.action);
    const line = after.combat.log.find((l) => l.text.includes('longsword') && l.text.includes(goblin.name))!;
    assert.match(line.text, /vs AC 14\)/);
    return;
  }
  assert.fail('no seed where the hero acts first');
});

test('damage reduction, immunities and spell support come from the data', () => {
  // a longsword slashes: the skeleton's DR 5/bludgeoning applies; a mace bludgeons through it
  let f = beginFight(11, hero('fighter'), [{ creature: 'human-skeleton', count: 1 }]);
  f = autoFight(f);
  if (f.combat.log.some((l) => /longsword (critically )?hits Human Skeleton/.test(l.text))) {
    assert.ok(f.combat.log.some((l) => l.text.includes('damage reduction stops')));
  }
  const s = spellSupport(spell('magic-missile'));
  assert.ok(s.castable);
  assert.equal(spellSupport(spell('summon-monster-i')).castable, false);
  assert.equal(spellSupport(spell('web')).castable, false);
  assert.ok(spellSupport(spell('bless')).ignored.length > 0);
  // the wizard's spells: cantrips at will, 1st level from the slots
  const w = beginFight(3, hero('wizard'), [{ creature: 'goblin', count: 1 }]);
  const ids = castableSpells(w).map((x) => x.spell.id);
  for (const id of ['magic-missile', 'ray-of-frost', 'sleep', 'mage-armor']) assert.ok(ids.includes(id), id);
  assert.ok(!ids.includes('cure-light-wounds'));
});

test('sleep: mindless undead are immune; goblins fall asleep or save', () => {
  const wizard = { ...hero('wizard'), hp: 500, maxHp: 500 };
  for (let seed = 1; seed < 40; seed++) {
    let f = beginFight(seed, wizard, [{ creature: 'human-zombie', count: 1 }]);
    const cast = heroActions(f).find((o) => o.action.type === 'cast' && o.action.spell === 'sleep');
    if (!cast) continue;
    f = heroAct(f, cast.action);
    assert.ok(f.combat.log.some((l) => l.text.includes('immune to Sleep')), 'zombies are mindless');
    break;
  }
  for (let seed = 1; seed < 40; seed++) {
    let f = beginFight(seed, wizard, [{ creature: 'goblin', count: 2 }]);
    const cast = heroActions(f).find((o) => o.action.type === 'cast' && o.action.spell === 'sleep');
    if (!cast) continue;
    f = heroAct(f, cast.action);
    assert.ok(f.combat.log.some((l) => /will save .* vs DC 15/.test(l.text)), 'DC 10 + 1 + Int +4');
    assert.equal(f.hero.spellsUsed['1'], 1);
    return;
  }
  assert.fail('sleep was never castable');
});

test('level-up screen: the new feat slot opens and the choice follows the rules', () => {
  let s = startRun(1, hero('fighter'));
  s = { ...s, hero: gainXp(s.hero, 2000).hero };
  assert.equal(s.hero.level, 2);
  assert.deepEqual(levelUpChoices(s.hero).feats, ['Fighter bonus feat (level 2)']);
  assert.ok(levelUpChoices(s.hero).ranks > 0);
  assert.throws(() => chooseLevelUp(s, { feats: { 'class-2': 'toughness' } }), /not a combat feat|taken twice/);
  assert.throws(() => chooseLevelUp(s, { feats: { 'general-3': 'power-attack' } }), /No feat slot/);
  const next = chooseLevelUp(s, { feats: { 'class-2': 'power-attack' }, ranks: { climb: 1, intimidate: 1, perception: 1 } });
  assert.deepEqual(levelUpChoices(next.hero), { feats: [], increases: [], ranks: 0 });
  // level 4: an ability increase; +1 Con on 13 is no new modifier, +1 Str on 18 is
  s = { ...next, hero: gainXp(next.hero, 7000).hero };
  assert.equal(s.hero.level, 4);
  assert.deepEqual(levelUpChoices(s.hero).increases, [4]);
  const up = chooseLevelUp(s, { increases: { 4: 'str' } });
  assert.equal(up.hero.build.increases['4'], 'str');
});
