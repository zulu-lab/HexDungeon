import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  MVP_CLASSES, autoFight, autoHeroAction, beginFight, castableSpells, cellEvent, chooseLevelUp, createHero, generateFloor, heroAct,
  heroActions, levelUpChoices, monster, pregeneratedBuild, spell, spellSupport, startRun, gainXp, type Fight,
  companionAction, createCompanion, dungeonRules, fightAction, fightOf, memberActions, moveTo, narratorFacts, startPractice,
  autoResolveFight, usePotion, descend, prepareSpells, type RunState,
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
        assert.ok(f.hero.hp >= dungeonRules.combat.deathAt && f.hero.hp <= f.hero.maxHp);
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
  // the wizard's spells: the cantrips prepared at will, the 1st-level spells prepared after the rest
  const wiz = prepareSpells(hero('wizard'), { 0: ['ray-of-frost', 'daze', 'acid-splash'], 1: ['sleep', 'mage-armor', 'magic-missile'] });
  const w = beginFight(3, wiz, [{ creature: 'goblin', count: 1 }]);
  const ids = castableSpells(w).map((x) => x.spell.id);
  for (const id of ['magic-missile', 'ray-of-frost', 'sleep', 'mage-armor']) assert.ok(ids.includes(id), id);
  assert.ok(!ids.includes('cure-light-wounds'));
});

test('sleep: mindless undead are immune; goblins fall asleep or save', () => {
  const wizard = { ...prepareSpells(hero('wizard'), { 1: ['sleep', 'sleep', 'magic-missile'] }), hp: 500, maxHp: 500 };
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
  assert.deepEqual(levelUpChoices(next.hero), { feats: [], increases: [], ranks: 0, cantrips: 0, spellbook: 0, spellsKnown: {} });
  // a choice made is final: the slot cannot take another feat, and no rank beyond the level's budget
  assert.throws(() => chooseLevelUp(next, { feats: { 'class-2': 'weapon-focus:longsword' } }), /already chosen/);
  assert.throws(() => chooseLevelUp(next, { ranks: { swim: 1 } }), /rank/i);
  // level 4: an ability increase; +1 Con on 13 is no new modifier, +1 Str on 18 is
  s = { ...next, hero: gainXp(next.hero, 7000).hero };
  assert.equal(s.hero.level, 4);
  assert.deepEqual(levelUpChoices(s.hero).increases, [4]);
  const up = chooseLevelUp(s, { increases: { 4: 'str' } });
  assert.equal(up.hero.build.increases['4'], 'str');
  assert.throws(() => chooseLevelUp(up, { increases: { 4: 'con' } }), /already chosen/);
});

const companion = (cls: string, tactic?: 'defender' | 'healer' | 'archer') => createCompanion(pregeneratedBuild(cls, 'Pal'), tactic);

test('companion: 100 simulated fights, every profile and class, only legal actions', () => {
  const tactics = ['defender', 'healer', 'archer'] as const;
  let fights = 0;
  const results: Record<string, number> = {};
  for (let seed = 1; fights < 100; seed++) {
    for (let depth = 1; depth <= 5 && fights < 100; depth++) {
      const floor = generateFloor(seed, depth);
      const enc = Object.keys(floor.cells).map((k) => cellEvent(floor, k, seed)).find((e) => e?.type === 'encounter');
      if (!enc || enc.type !== 'encounter') continue;
      const pal = companion(MVP_CLASSES[(fights + 1) % 4]!, tactics[fights % 3]);
      let f: Fight = beginFight(seed * 10 + depth, hero(MVP_CLASSES[fights % 4]!), [{ creature: enc.creature, count: enc.count }], pal);
      assert.equal(f.combat.fighters.filter((x) => x.side === 'hero').length, 2);
      // the companion's choice is always one of its legal actions (checked again inside the engine on its turns)
      f = autoFight(f);
      assert.notEqual(f.combat.status, 'active');
      assert.ok(f.companion!.hp >= dungeonRules.combat.deathAt && f.companion!.hp <= f.companion!.maxHp);
      assert.equal(f.companion!.tactic, pal.tactic);
      results[f.combat.status] = (results[f.combat.status] ?? 0) + 1;
      fights++;
    }
  }
  assert.ok(results.victory! > 0, JSON.stringify(results));
});

test('companion: takes its turns on its own; the player only sees the hero\'s actions', () => {
  const f = beginFight(8, hero('fighter'), [{ creature: 'goblin', count: 3 }], companion('cleric'));
  assert.equal(f.combat.order[f.combat.current], 'hero');
  assert.deepEqual(memberActions(f, 'companion'), []);
  assert.ok(f.combat.log.some((l) => l.text.startsWith('Initiative: Pal')));
  const after = heroAct(f, { type: 'end-turn' });
  if (after.combat.status === 'active') assert.ok(after.combat.log.slice(f.combat.log.length).some((l) => l.text.startsWith('Pal')), 'the companion acted');
  assert.deepEqual(companionAction(f), { type: 'end-turn' }, 'not the companion\'s turn: nothing to pick from');
});

test('companion: the healer heals a wounded hero', () => {
  let f = beginFight(3, hero('fighter'), [{ creature: 'goblin', count: 1 }], companion('cleric', 'healer'));
  const h = f.combat.fighters.find((x) => x.id === 'hero')!;
  h.hp = 3;
  f = { ...f, hero: { ...f.hero, hp: 3 } };
  f = heroAct(f, { type: 'end-turn' });
  assert.ok(f.combat.log.some((l) => /^Pal casts Cure/.test(l.text)), f.combat.log.map((l) => l.text).join('\n'));
});

test('run with a companion: XP split, the companion gets back up, the narrator hears of it', () => {
  const pal = companion('cleric');
  let s: RunState = startPractice(12, hero('fighter'), [{ creature: 'goblin', count: 2 }], pal);
  assert.equal(s.version, 6);
  s = autoResolveFight(s);
  if (s.last!.outcome.result === 'victory') {
    assert.equal(s.last!.outcome.xpGained, monster('goblin').xp); // 2 goblins split between 2 heroes
    assert.equal(s.hero.xp - hero('fighter').xp, monster('goblin').xp);
    assert.equal(s.companion!.xp - pal.xp, monster('goblin').xp);
    assert.ok(s.companion!.hp >= dungeonRules.companion.recoverHp);
    const facts = narratorFacts(s) as { companion: { name: string; personality: string; speak: boolean } };
    assert.equal(facts.companion.name, 'Pal');
    assert.equal(facts.companion.personality, dungeonRules.companion.personalities[0]);
    assert.equal(facts.companion.speak, true, 'the companion speaks after a fight');
  }
  // a companion down at the end of a fight gets back up
  let t = startPractice(5, hero('fighter'), [{ creature: 'goblin', count: 1 }], pal);
  t = { ...t, companion: { ...t.companion!, hp: 0 }, combat: { ...t.combat!, fighters: t.combat!.fighters.map((x) => (x.id === 'companion' ? { ...x, hp: 0, out: 'dead' as const } : x)) } };
  t = autoResolveFight(t);
  if (t.status === 'exploring') assert.equal(t.companion!.hp, dungeonRules.companion.recoverHp);
  // its own potion, its own rest on the stairs
  const u = startRun(1, hero('cleric'), companion('fighter'));
  const hurt = { ...u, companion: { ...u.companion!, hp: 1 } };
  const drunk = usePotion(hurt, 'companion');
  assert.ok(drunk.companion!.hp > 1 && drunk.companion!.items.length === u.companion!.items.length - 1 && drunk.hero.items.length === u.hero.items.length);
  void descend; void moveTo; void fightAction; void fightOf;
});
