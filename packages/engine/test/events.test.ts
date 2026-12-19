import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  beginFight, castableSpells, chooseLevelUp, prepareSpells, gainXp, levelUpChoices, createCompanion, createHero, createRng, heroSheet, narratorFacts, pregeneratedBuild, resolveEvent, skillBonus, startRun, type CellEvent, type Outcome,
} from '../src/index.ts';

const hero = (cls: string, name = 'Test') => createHero(pregeneratedBuild(cls, name));
const pal = (cls: string) => createCompanion(pregeneratedBuild(cls, 'Pal'));
/** The same event rolled with many seeds. */
const many = (event: CellEvent, h = hero('fighter'), companion: ReturnType<typeof pal> | null = null, depth = 1, n = 300): Outcome[] =>
  Array.from({ length: n }, (_, i) => resolveEvent(event, h, depth, createRng(1000 + i), companion));

test('skill totals: ranks count, trained-only skills need one, abilities give their modifier', () => {
  const rogue = hero('rogue');
  const fighter = hero('fighter');
  assert.ok(skillBonus(rogue, 'disable-device')! >= 7); // 1 rank + 3 class skill + Dex
  assert.equal(skillBonus(fighter, 'disable-device'), null); // needs training
  assert.equal(skillBonus(fighter, 'str'), heroSheet(fighter).modifiers.str);
  // a spell that raises an ability raises its skills: bull's strength +4 Str gives Climb +2
  const strong = { ...fighter, effects: [{ source: 'bulls-strength', effects: [{ type: 'modifier' as const, stat: 'str', value: 4, bonusType: 'enhancement' }], rounds: 10 }] };
  assert.equal(skillBonus(strong, 'climb'), skillBonus(fighter, 'climb')! + 2);
});

test('traps: the party spots them, a trained hand disarms them for XP, a bad failure sets them off', () => {
  const trap: CellEvent = { type: 'trap', trap: 'pit-trap' };
  // a fighter alone cannot try Disable Device: a trap spotted is only gone around
  const alone = many(trap);
  assert.ok(alone.every((o) => !o.disarmed && o.xpGained === 0));
  assert.ok(alone.some((o) => o.noticed && o.result === 'avoided' && o.log.some((l) => l.text.includes('Nobody can try Disable Device'))));
  // with a rogue companion the party disarms some traps, the rogue rolls the checks
  const party = many(trap, hero('fighter'), pal('rogue'));
  const disarmed = party.filter((o) => o.disarmed);
  assert.ok(disarmed.length > 0);
  assert.ok(disarmed.every((o) => o.result === 'disarmed' && o.xpGained === 100 && o.hpLost === 0));
  assert.ok(disarmed.every((o) => o.checks.some((c) => c.skill === 'disable-device' && c.who === 'Pal' && c.success)));
  // failing by 5 or more sets the trap off: the hero then rolls the save
  assert.ok(party.some((o) => o.noticed && !o.disarmed && o.log.some((l) => l.text.includes('goes off'))));
  // ranks matter: the rogue's party spots more traps than the fighter alone
  const spotted = (list: Outcome[]) => list.filter((o) => o.noticed).length;
  assert.ok(spotted(many(trap, hero('rogue'))) > spotted(alone));
  // the same seed rolls the same outcome
  assert.deepEqual(resolveEvent(trap, hero('fighter'), 2, createRng(5), pal('rogue')), resolveEvent(trap, hero('fighter'), 2, createRng(5), pal('rogue')));
});

test('a locked chest opens with Disable Device or Strength, and adds its loot', () => {
  const found = many({ type: 'treasure' }, hero('fighter'));
  const chests = found.filter((o) => o.chest);
  assert.ok(chests.length > 50 && chests.length < 160); // 35% of 300
  const opened = chests.filter((o) => o.chest === 'opened');
  assert.ok(opened.length > 0 && opened.length < chests.length);
  // the fighter has no rank in Disable Device: Strength does the job
  assert.ok(opened.every((o) => o.checks[0]!.skill === 'str'));
  const avg = (list: Outcome[]) => list.reduce((n, o) => n + o.coinsCp, 0) / list.length;
  assert.ok(avg(opened) > avg(found.filter((o) => !o.chest)));
  // a rogue picks the lock instead
  assert.ok(many({ type: 'treasure' }, hero('rogue')).filter((o) => o.chest).every((o) => o.checks[0]!.skill === 'disable-device'));
});

test('strangers: a check wins them over one step; one still unfriendly takes some coins', () => {
  const rich = { ...hero('fighter'), coinsCp: 100000 };
  const cold = many({ type: 'chance-encounter', creature: 'hermit', attitude: 'unfriendly' }, rich);
  assert.ok(cold.every((o) => o.checks[0]!.dc === 20 && ['diplomacy', 'intimidate'].includes(o.checks[0]!.skill!)));
  assert.ok(cold.some((o) => o.attitude === 'indifferent' && o.coinsCp === 0));
  assert.ok(cold.filter((o) => o.attitude === 'unfriendly').every((o) => o.coinsCp < 0));
  const mild = many({ type: 'chance-encounter', creature: 'hermit', attitude: 'indifferent' }, { ...rich, hp: 1 });
  const won = mild.filter((o) => o.attitude === 'friendly');
  assert.ok(won.length > 0 && won.every((o) => o.hpLost < 0)); // the friendly stranger shares bandages
  // a cleric with ranks in Heal ties them better now and then
  const healed = many({ type: 'chance-encounter', creature: 'hermit', attitude: 'friendly' }, { ...hero('cleric'), hp: 1 });
  assert.ok(healed.some((o) => o.checks.some((c) => c.skill === 'heal' && c.success)));
  // the narrator hears who won the stranger over and the attitude after the check
  const s = startRun(3, rich);
  const o = won[0]!;
  const facts = narratorFacts({ ...s, last: { cell: s.position, outcome: o }, revisit: false }) as { event: Record<string, unknown> };
  assert.equal(facts.event.attitude, 'friendly');
  assert.equal(facts.event.was, 'indifferent');
  assert.ok(Array.isArray(facts.event.skill_checks));
});

test("mishaps: the hero's own skill avoids them, and the companion cannot do it for the hero", () => {
  const ledge: CellEvent = { type: 'mishap', mishap: 'crumbling-ledge' };
  const list = many(ledge, hero('wizard'), pal('rogue'));
  assert.ok(list.every((o) => o.checks.length === 1 && o.checks[0]!.who === 'Test' && o.checks[0]!.skill === 'climb'));
  assert.ok(list.filter((o) => o.result === 'avoided').every((o) => o.hpLost === 0));
  assert.ok(list.some((o) => o.result === 'suffered' && o.hpLost > 0));
  // a fighter with ranks in Climb falls less often than a wizard
  const falls = (h: ReturnType<typeof hero>) => many(ledge, h).filter((o) => o.result === 'suffered').length;
  assert.ok(falls(hero('fighter')) < falls(hero('wizard')));
  // the torn pouch: a quick hand halves the loss
  const pouch = many({ type: 'mishap', mishap: 'torn-pouch' }, { ...hero('rogue'), coinsCp: 100000 });
  assert.ok(pouch.some((o) => o.result === 'suffered' && o.log.some((l) => l.text.includes('(half)'))));
});

test('cantrips in a fight: only the ones prepared, at will', () => {
  const w = hero('wizard');
  // not prepared yet: the game prepares the build's cantrips
  const f = beginFight(3, w, [{ creature: 'goblin', count: 1 }]);
  assert.deepEqual(castableSpells(f).filter((x) => x.level === 0).map((x) => x.spell.id).sort(), ['acid-splash', 'daze', 'ray-of-frost']);
  const flare = beginFight(3, prepareSpells(w, { 0: ['flare'] }), [{ creature: 'goblin', count: 1 }]);
  assert.deepEqual(castableSpells(flare).filter((x) => x.level === 0).map((x) => x.spell.id), ['flare']);
});

test('a new level writes two spells in the spellbook, and the ones written stay', () => {
  let s = startRun(4, hero('wizard'));
  s = { ...s, hero: gainXp(s.hero, 2000).hero };
  assert.equal(levelUpChoices(s.hero).spellbook, 2);
  assert.throws(() => chooseLevelUp(s, { spellbook: ['sleep'] }), /already in the spellbook/);
  assert.throws(() => chooseLevelUp(s, { spellbook: ['grease', 'identify', 'true-strike'] }), /10 spells, 9/);
  const next = chooseLevelUp(s, { spellbook: ['grease', 'true-strike'] });
  assert.equal(next.hero.build.spellbook.length, 9);
  assert.equal(levelUpChoices(next.hero).spellbook, 0);
});
