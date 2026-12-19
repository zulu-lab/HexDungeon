import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  acShift, autoResolveFight, beginFight, castSpellBetweenFights, createCompanion, createHero, descend, dungeonRules, fighterStats,
  heroCondition, heroStats, pregeneratedBuild, spellsBetweenFights, startPractice, startRun, heroAct, currentFloor, moveTo,
  neighbors, parseHexKey, hexKey, type Hero, type RunState,
} from '../src/index.ts';

const hero = (cls: string, name = 'Test') => createHero(pregeneratedBuild(cls, name));
const mageArmor = { source: 'mage-armor', rounds: 600, effects: [{ type: 'modifier', stat: 'ac', value: 4, bonusType: 'armor' }] };

test('armor and shield bonuses from spells do not stack with the armor worn', () => {
  const armor = (value: number) => ({ type: 'modifier', stat: 'ac', value, bonusType: 'armor' });
  assert.equal(acShift([armor(4)], { armor: 0, shield: 0 }), 4, 'mage armor on robes');
  assert.equal(acShift([armor(4)], { armor: 4, shield: 0 }), 0, 'mage armor over a chain shirt');
  assert.equal(acShift([armor(4)], { armor: 2, shield: 0 }), 2, 'mage armor over leather: only the excess');
  assert.equal(acShift([armor(4), { type: 'modifier', stat: 'ac', value: 2, bonusType: 'deflection' }], { armor: 6, shield: 0 }), 2, 'deflection always counts');
  assert.equal(acShift([armor(4)], { armor: 0, shield: 0 }, [], ['armor']), 0, 'touch attacks ignore armor bonuses');
});

test('the stats of the panels include the spells that last', () => {
  const w = hero('wizard');
  const base = heroStats(w);
  const armored = heroStats({ ...w, effects: [mageArmor] });
  assert.equal(armored.ac, base.ac + 4);
  assert.equal(armored.flatFootedAc, base.flatFootedAc + 4);
  assert.equal(armored.touchAc, base.touchAc, 'mage armor does not help against touch attacks');
  assert.equal(armored.effects.length, 1);
  assert.match(armored.effects[0]!.text, /AC \+4/);
  assert.equal(armored.effects[0]!.left, '1 h');
  const f = hero('fighter');
  assert.equal(heroStats({ ...f, effects: [mageArmor] }).ac, heroStats(f).ac, 'the fighter already wears better armor');
  const strong = heroStats({ ...f, effects: [{ source: 'bulls-strength', rounds: 10, effects: [{ type: 'modifier', stat: 'str', value: 4, bonusType: 'enhancement' }] }] });
  assert.equal(strong.attackBonus, heroStats(f).attackBonus + 2);
  const blessed = heroStats({ ...f, effects: [{ source: 'bless', rounds: 10, effects: [{ type: 'modifier', stat: 'attack', value: 1, bonusType: 'morale' }] }] });
  assert.equal(blessed.attackBonus, heroStats(f).attackBonus + 1);
});

test('a spell cast between fights lasts on the map, goes into the fight and comes out of it', () => {
  let s: RunState = startRun(3, hero('wizard', 'Ilse'));
  const options = spellsBetweenFights(s.hero, s.companion);
  assert.ok(options.some((o) => o.spell === 'mage-armor'), options.map((o) => o.label).join(', '));
  assert.ok(!options.some((o) => o.spell === 'magic-missile'), 'only beneficial spells between fights');
  const ac = heroStats(s.hero).ac;
  s = castSpellBetweenFights(s, 'hero', { spell: 'mage-armor' });
  assert.equal(heroStats(s.hero).ac, ac + 4);
  assert.equal(s.hero.spellsUsed['1'], 1);
  assert.equal(s.hero.effects![0]!.rounds, 600, '1 hour at caster level 1');
  // moving on the map runs it down
  const floor = currentFloor(s);
  const next = neighbors(parseHexKey(s.position)).map(hexKey).find((k) => floor.cells[k])!;
  const moved = moveTo(s, next);
  assert.equal(moved.hero.effects![0]!.rounds, 600 - dungeonRules.floor.roundsPerMove);
  // in a fight the armor class counts it, and it is still there when the fight ends
  let f = beginFight(9, s.hero, [{ creature: 'goblin', count: 1 }]);
  assert.equal(fighterStats(f).ac, ac + 4);
  for (let i = 0; i < 200 && f.combat.status === 'active'; i++) f = heroAct(f, { type: 'end-turn' });
  if (f.hero.hp > 0) {
    assert.equal(f.hero.effects?.[0]?.source, 'mage-armor');
    assert.ok(f.hero.effects![0]!.rounds! < 600 && f.hero.effects![0]!.rounds! > 500);
  }
  // the rest on the stairs ends it
  const rested = descend({ ...s, position: floor.stairs });
  assert.deepEqual(rested.hero.effects, []);
});

test('the cleric blesses the party between fights; a cure heals the companion', () => {
  const pal = createCompanion(pregeneratedBuild('fighter', 'Pal'));
  let s: RunState = startRun(4, hero('cleric', 'Ada'), pal);
  s = castSpellBetweenFights(s, 'hero', { spell: 'bless' });
  assert.equal(heroStats(s.companion!).attackBonus, heroStats(pal).attackBonus + 1);
  assert.equal(heroStats(s.hero).effects[0]!.source, 'bless');
  s = { ...s, companion: { ...s.companion!, hp: 2 } };
  const cure = spellsBetweenFights(s.hero, s.companion).find((o) => o.spell === 'cure-light-wounds' && o.target === 'companion');
  assert.ok(cure);
  s = castSpellBetweenFights(s, 'hero', cure);
  assert.ok(s.companion!.hp > 2);
  assert.throws(() => castSpellBetweenFights(s, 'hero', { spell: 'cause-fear' }));
});

test('dying: disabled at 0, dying below 0, dead at deathAt (house rule)', () => {
  const h = hero('fighter');
  assert.equal(dungeonRules.combat.deathAt, -10);
  assert.equal(heroCondition({ ...h, hp: 0 }), 'disabled');
  assert.equal(heroCondition({ ...h, hp: -4 }), 'dying');
  assert.equal(heroCondition({ ...h, hp: -10 }), 'dead');
  // many fights of a weak hero with a companion: it can fall below 0 and live; it dies only at -10 or when nobody is
  // left standing (alone, falling below 0 ends the fight: the foes finish the fallen)
  const pal = createCompanion(pregeneratedBuild('fighter', 'Pal'));
  let downAndAlive = 0;
  for (let seed = 1; seed <= 60; seed++) {
    const weak: Hero = { ...h, hp: 3 };
    const s = autoResolveFight(startPractice(seed, weak, [{ creature: 'goblin', count: 2 }], pal));
    const log = s.last!.outcome.log.map((l) => l.text);
    if (log.some((t) => /falls unconscious/.test(t)) && s.status !== 'dead') downAndAlive++;
    if (s.status === 'dead') assert.ok(log.some((t) => /dies$|is dead|Nobody is left standing/.test(t)), log.join('\n'));
    assert.ok(s.hero.hp >= dungeonRules.combat.deathAt);
  }
  assert.ok(downAndAlive > 0, "a hero below 0 hp can survive the fight");
});

test('a downed hero is not out of the fight: the companion can heal it and win', () => {
  const pal = createCompanion(pregeneratedBuild('cleric', 'Pal'), 'healer');
  let revived = 0;
  for (let seed = 1; seed <= 40; seed++) {
    let f = beginFight(seed, hero('fighter'), [{ creature: 'goblin', count: 1 }], pal);
    // the hero is bleeding at -3
    f = { ...f, hero: { ...f.hero, hp: -3 }, combat: { ...f.combat, fighters: f.combat.fighters.map((x) => (x.id === 'hero' ? { ...x, hp: -3, conditions: [{ id: 'dying', rounds: null }] } : x)) } };
    for (let i = 0; i < 200 && f.combat.status === 'active'; i++) f = heroAct(f, { type: 'end-turn' });
    if (f.combat.log.some((l) => /^Pal casts Cure/.test(l.text)) && f.combat.status !== 'defeat') revived++;
  }
  assert.ok(revived > 0, 'the healer brings the hero back at least once');
});
