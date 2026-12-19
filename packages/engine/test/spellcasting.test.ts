import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  beginFight, currentFloor, canCast, canPrepare, castableSpells, castSpellBetweenFights, createHero, defaultPlan, descend, enterLobby, heroAct, planOf,
  preparationProblems, preparedSlots, prepareRunSpells, prepareSpells, pregeneratedBuild, repertoire, restInLobby, spell, spellsLeft,
  spendSpell, startRun, learnableSpells, learnSpell, type Hero,
} from '../src/index.ts';

const hero = (cls: string) => createHero(pregeneratedBuild(cls, 'Test'));

test('a cleric prepares from the whole list, plus one domain spell per level', () => {
  const c = hero('cleric'); // Wis 18: 1 + 1 bonus 1st-level spells, plus the domain slot (good, healing)
  const slots = preparedSlots(c);
  assert.deepEqual(slots['0'], { base: 3, extra: 0, eligible: [] });
  assert.equal(slots['1']!.base, 2);
  assert.equal(slots['1']!.extra, 1);
  assert.ok(slots['1']!.eligible.includes('cure-light-wounds'));
  assert.ok(repertoire(c, 1).includes('bless') && repertoire(c, 1).includes('cure-light-wounds'));
  // the same spell twice is fine; a third spell only for the domain slot
  assert.deepEqual(preparationProblems(c, { 1: ['bless', 'bless', 'cure-light-wounds'] }), []);
  assert.match(preparationProblems(c, { 1: ['bless', 'bless', 'bane'] }).join(), /3 spells prepared, 3 slots \(one only/);
  assert.match(preparationProblems(c, { 1: ['magic-missile'] }).join(), /cannot be prepared/);
  assert.match(preparationProblems(c, { 2: ['aid'] }).join(), /No spells of level 2/);
  // the game's preparation fills every slot, the domain one with a domain spell
  const plan = defaultPlan(c);
  assert.equal(plan['1']!.length, 3);
  assert.ok(plan['1']!.some((id) => slots['1']!.eligible.includes(id)));
});

test('a wizard prepares from the spellbook; the school slot takes a spell of the school', () => {
  const w = hero('wizard'); // evocation
  assert.ok(!repertoire(w, 1).includes('grease')); // not in the book
  assert.deepEqual(preparationProblems(w, { 1: ['sleep', 'sleep', 'magic-missile'] }), []);
  assert.match(preparationProblems(w, { 1: ['sleep', 'sleep', 'mage-armor'] }).join(), /3 spells prepared/);
  assert.match(preparationProblems(w, { 1: ['grease'] }).join(), /cannot be prepared/);
});

test('prepared spells: once after each rest, used up when cast, back after the next rest', () => {
  let s = startRun(5, hero('wizard'));
  assert.ok(canPrepare(s.hero));
  s = prepareRunSpells(s, { 0: ['ray-of-frost', 'daze', 'flare'], 1: ['sleep', 'sleep', 'magic-missile'] });
  assert.ok(!canPrepare(s.hero));
  assert.throws(() => prepareRunSpells(s, { 1: ['mage-armor'] }), /once after each rest/);
  // two sleeps and a magic missile: casting one sleep leaves one
  let h: Hero = spendSpell(s.hero, spell('sleep'), 1);
  assert.equal(spellsLeft(h, 1), 2);
  assert.ok(canCast(h, spell('sleep'), 1));
  h = spendSpell(h, spell('sleep'), 1);
  assert.ok(!canCast(h, spell('sleep'), 1));
  assert.ok(canCast(h, spell('magic-missile'), 1));
  assert.ok(!canCast(h, spell('mage-armor'), 1)); // in the book, not prepared
  assert.ok(canCast(h, spell('flare'), 0)); // cantrips never run out
  // the stairs down are a rest: the same preparation comes back, and it can be chosen again
  s = descend({ ...s, hero: h, position: currentFloor(s).stairs });
  assert.equal(spellsLeft(s.hero, 1), 3);
  assert.ok(canPrepare(s.hero));
  assert.deepEqual(planOf(s.hero)['1'], ['sleep', 'sleep', 'magic-missile']);
  // so does the rest in the lobby
  let l = enterLobby(prepareRunSpells(s, { 1: ['mage-armor', 'magic-missile', 'magic-missile'] }));
  l = { ...l, hero: spendSpell(l.hero, spell('mage-armor'), 1) };
  l = restInLobby(l);
  assert.ok(canPrepare(l.hero) && spellsLeft(l.hero, 1) === 3);
  // casting before preparing keeps the game's preparation until the next rest
  const fresh = hero('wizard');
  const first = planOf(fresh)['1']![0]!;
  assert.ok(!canPrepare(spendSpell(fresh, spell(first), 1)));
});

test('a cleric can give up a prepared spell for a cure of the same level, never the domain spell', () => {
  let c = prepareSpells(hero('cleric'), { 1: ['bless', 'bane', 'protection-from-evil'] }); // protection from evil: good domain
  assert.ok(!planOf(c)['1']!.includes('cure-light-wounds'));
  assert.ok(canCast(c, spell('cure-light-wounds'), 1));
  c = spendSpell(c, spell('cure-light-wounds'), 1); // gives up bane (the last one prepared that is not the domain spell)
  assert.equal(c.spellsUsed['1:bane'], 1);
  c = spendSpell(c, spell('cure-light-wounds'), 1); // then bless
  assert.equal(spellsLeft(c, 1), 1);
  assert.ok(canCast(c, spell('protection-from-evil'), 1));
  assert.ok(!canCast(c, spell('cure-light-wounds'), 1)); // only the domain spell is left
  // in a fight the converted cure is on the list and uses the slot
  const f = beginFight(2, { ...prepareSpells(hero('cleric'), { 1: ['bless', 'bane', 'protection-from-evil'] }), hp: 3 }, [{ creature: 'goblin', count: 1 }]);
  assert.ok(castableSpells(f).some((x) => x.spell.id === 'cure-light-wounds'));
});

test('a spontaneous caster casts the spells it knows with the slots of the day', () => {
  const w = hero('wizard');
  const build = { ...w.build, classId: 'sorcerer', raceChoice: 'cha' as const, school: null, spellbook: [], ranks: {},
    cantrips: ['ray-of-frost', 'daze', 'flare', 'acid-splash'], spellsKnown: { 1: ['magic-missile', 'sleep'] } };
  const sorc: Hero = { ...w, classId: 'sorcerer', build };
  assert.deepEqual(preparedSlots(sorc), {});
  assert.ok(canCast(sorc, spell('magic-missile'), 1) && canCast(sorc, spell('sleep'), 1));
  assert.ok(!canCast(sorc, spell('mage-armor'), 1));
  assert.ok(!canPrepare(sorc));
  // Cha 10 + human 2 (+1): 3 slots of level 1 and 1 bonus, any known spell in any of them
  let h = sorc;
  assert.equal(spellsLeft(h, 1), 4);
  for (let i = 0; i < 4; i++) h = spendSpell(h, spell('magic-missile'), 1);
  assert.equal(spellsLeft(h, 1), 0);
  assert.ok(!canCast(h, spell('sleep'), 1));
  assert.ok(canCast(h, spell('daze'), 0));
});

test('between fights the prepared spell is used up like in a fight', () => {
  let s = startRun(6, hero('wizard'));
  s = prepareRunSpells(s, { 1: ['mage-armor', 'magic-missile', 'magic-missile'] });
  const after = castSpellBetweenFights(s, 'hero', { spell: 'mage-armor' });
  assert.ok(!canCast(after.hero, spell('mage-armor'), 1));
  assert.equal(spellsLeft(after.hero, 1), 2);
  const f = beginFight(1, after.hero, [{ creature: 'goblin', count: 1 }]);
  assert.ok(!castableSpells(f).some((x) => x.spell.id === 'mage-armor'));
  void heroAct;
});

test('a wizard learns more spells in the lobby: from a scroll or a teacher, with a Spellcraft check', () => {
  const rich = { ...hero('wizard'), coinsCp: 100000 };
  let s = enterLobby({ ...startRun(8, rich), hero: { ...rich, items: [...rich.items, 'scroll:grease', 'scroll:bless'] } });
  const options = learnableSpells(s);
  // the scroll of grease can be copied; bless is not a wizard spell; the teacher has every 1st-level spell not in the book
  assert.ok(options.some((o) => o.spell === 'grease' && o.from === 'scroll' && o.costCp === 1000 && o.dc === 16));
  assert.ok(!options.some((o) => o.spell === 'bless'));
  assert.ok(options.some((o) => o.spell === 'identify' && o.from === 'teacher' && o.costCp === 1500));
  assert.ok(!options.some((o) => o.spell === 'sleep')); // already in the book
  assert.ok(!options.some((o) => o.level > 1)); // only levels the wizard can cast
  // a success writes the spell, pays and uses up the scroll; a failure costs nothing and waits for a new rank
  let tried = 0, wrote = false, failed = false;
  for (let turn = 0; turn < 40 && !(wrote && failed); turn++) {
    const r = learnSpell({ ...s, turn }, { spell: 'grease', from: 'scroll' });
    tried++;
    if (r.success) {
      wrote = true;
      assert.ok(repertoire(r.state.hero, 1).includes('grease'));
      assert.equal(r.state.hero.coinsCp, 100000 - 1000);
      assert.ok(!r.state.hero.items.includes('scroll:grease'));
    } else {
      failed = true;
      assert.equal(r.state.hero.coinsCp, 100000);
      assert.ok(learnableSpells(r.state).find((o) => o.spell === 'grease')!.blocked);
      assert.throws(() => learnSpell(r.state, { spell: 'grease', from: 'scroll' }), /new rank/);
    }
  }
  assert.ok(wrote && failed, `tried ${tried}`);
  // a spell learned can be prepared after the next rest
  const learned = { ...s.hero, learned: ['grease'] };
  assert.deepEqual(preparationProblems(learned, { 1: ['grease', 'sleep', 'magic-missile'] }), []);
  // a cleric learns nothing: it prepares from the whole list
  assert.deepEqual(learnableSpells(enterLobby(startRun(8, hero('cleric')))), []);
});
