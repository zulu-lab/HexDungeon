import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  MVP_CLASSES, abilityModifier, buildProblems, characterClass, deriveCharacter, featSlots, hitPoints, isValidPointBuy, pendingChoices,
  decodeBuild, encodeBuild, normalizeBuild, playProblems, pointBuyCost, pregeneratedBuild, race, cantripCount, classes,
} from '../src/index.ts';

test('the MVP classes exist in the data, with the 1-20 table', () => {
  for (const id of MVP_CLASSES) assert.equal(characterClass(id).table.length, 20, id);
  assert.equal(race('dwarf').abilityScores.con, 2);
});

test('20-point buy', () => {
  const base = { str: 10, dex: 10, con: 10, int: 10, wis: 10, cha: 10 };
  assert.equal(pointBuyCost(base), 0);
  assert.equal(pointBuyCost({ ...base, str: 16, dex: 14, con: 14, cha: 7 }), 10 + 5 + 5 - 4);
  assert.ok(isValidPointBuy({ ...base, str: 18, dex: 12, cha: 9 })); // 17 + 2 - 1 = 18
  assert.ok(!isValidPointBuy({ ...base, str: 18, dex: 14 }));        // 22
  assert.ok(!isValidPointBuy({ ...base, str: 19 }));
  assert.ok(!isValidPointBuy({ ...base, int: 6 }));
});

test('ability modifiers', () => {
  assert.deepEqual([7, 8, 9, 10, 11, 12, 18].map(abilityModifier), [-2, -1, -1, 0, 0, 1, 4]);
});

test('hit points: maximum at 1st, then half the die + 1', () => {
  assert.equal(hitPoints('fighter', 1, 14), 12);          // 10 + 2
  assert.equal(hitPoints('fighter', 4, 14), 12 + 3 * 8);  // (5 + 1 + 2) per level
  assert.equal(hitPoints('wizard', 2, 10), 6 + 4);
  assert.equal(hitPoints('wizard', 2, 3), 2 + 1);         // Con 3 (-4): 6-4 at 1st, then at least 1
});

const pregen = (cls: string) => pregeneratedBuild(cls, 'Test');

test('pregenerated heroes are valid builds for every MVP class', () => {
  for (const id of MVP_CLASSES) {
    const b = pregen(id);
    assert.deepEqual(playProblems(b), [], id);
    assert.deepEqual(pendingChoices(b), { feats: [], increases: [], ranks: 0, cantrips: 0, spellbook: 0, spellsKnown: {} }, id);
  }
});

test('cantrips: a fixed number from the level-0 column, chosen once, then at will', () => {
  const byId = (id: string) => classes.find((c) => c.id === id)!;
  // prepared casters: the level-0 count of the spells per day is the number prepared (3 at level 1, 4 at level 2)
  assert.equal(cantripCount(byId('wizard'), 1), 3);
  assert.equal(cantripCount(byId('wizard'), 2), 4);
  assert.equal(cantripCount(byId('cleric'), 1), 3);
  // spontaneous casters: the level-0 count of the spells known (the sorcerer knows 4 at level 1)
  assert.equal(cantripCount(byId('sorcerer'), 1), 4);
  assert.equal(cantripCount(byId('bard'), 1), 4);
  assert.equal(cantripCount(byId('fighter'), 1), 0);
  assert.equal(deriveCharacter(pregen('wizard')).cantripSlots, 3);
  // too many, twice, or not a cantrip of the class: rule errors
  const w = pregen('wizard');
  assert.match(buildProblems({ ...w, cantrips: ['acid-splash', 'daze', 'flare', 'light'] }).join(), /4 chosen, 3 at this level/);
  assert.match(buildProblems({ ...w, cantrips: ['daze', 'daze'] }).join(), /twice/);
  assert.match(buildProblems({ ...w, cantrips: ['guidance'] }).join(), /not a cantrip of the wizard/);
  // a prepared caster prepares its cantrips after each rest: nothing to choose once and for all
  assert.equal(pendingChoices({ ...w, cantrips: [] }).cantrips, 0);
  // a spontaneous caster knows them: an open choice, not an error, like its spells known
  const sorcerer = { ...w, classId: 'sorcerer', raceChoice: 'cha' as const, cantrips: [], spellbook: [], school: null, opposition: [], ranks: {} };
  assert.deepEqual(buildProblems(sorcerer), []);
  assert.equal(pendingChoices(sorcerer).cantrips, 4);
  assert.deepEqual(pendingChoices(sorcerer).spellsKnown, { 1: 2 });
  assert.match(buildProblems({ ...sorcerer, spellsKnown: { 1: ['magic-missile', 'sleep', 'shield'] } }).join(), /3, 2 at this level/);
  assert.match(buildProblems({ ...sorcerer, spellsKnown: { 1: ['cure-light-wounds'] } }).join(), /not a level-1 sorcerer spell/);
  // the wizard's spellbook: 3 + Int modifier 1st-level spells at level 1
  assert.equal(pendingChoices({ ...w, spellbook: [] }).spellbook, 7);
  assert.match(buildProblems({ ...w, spellbook: ['acid-arrow'] }).join(), /level 1 to 1/);
  assert.match(buildProblems({ ...w, classId: 'cleric', school: null, domains: ['good', 'healing'], cantrips: [], spellbook: ['bless'] }).join(), /no spellbook/);
  assert.deepEqual(normalizeBuild({ ...w, cantrips: undefined }).cantrips, []);
});

test('the sheet of the pregenerated fighter, worked out by hand', () => {
  const c = deriveCharacter(pregen('fighter'));
  assert.equal(c.abilities.str, 18);                     // 16 + human 2
  assert.equal(c.hitPoints, 10 + 2 + 1 + 3);             // die, Con, favored class, Toughness
  assert.equal(c.ac, 10 + 5 + 2 + 1 + 1);                // scale mail, heavy shield, Dex (max 3), Dodge
  assert.equal(c.speed, 4);                              // 6 hexes, medium armor
  assert.deepEqual(c.saves, { fortitude: 4, reflex: 1, will: 1 });
  const sword = c.attacks.find((a) => a.weapon === 'longsword')!;
  assert.equal(sword.attack, 1 + 4 + 1);                 // BAB, Str, Weapon Focus
  assert.equal(sword.damage, '1d8+4');
  assert.equal(c.skills.perception!.total, 1 + 1);       // 1 rank, Wis; not a fighter class skill
  assert.equal(c.skills.climb!.total, 1 + 4 + 3 - 6);    // rank, Str, class skill, armor check penalty
});

test('race, size and feats change the sheet', () => {
  const rogue = deriveCharacter(pregen('rogue'));
  const sword = rogue.attacks.find((a) => a.weapon === 'short-sword')!;
  assert.equal(sword.attack, 0 + 4);                     // Weapon Finesse: Dex 18 instead of Str 12
  const halfling = deriveCharacter({ ...pregen('rogue'), race: 'halfling', raceChoice: null });
  assert.equal(halfling.attacks.find((a) => a.weapon === 'short-sword')!.damage, '1d4'); // small dice, Str 10
  assert.equal(halfling.ac, rogue.ac + 1 - 1);           // Dex 18 either way; small size +1, no racial bonus feat (Dodge)
  assert.equal(halfling.saves.will, rogue.saves.will + 1); // halfling luck
  assert.equal(halfling.speed, 4);
});

test('feat slots keep their feats when the level changes', () => {
  const b = pregen('fighter');
  const slots = (level: number) => featSlots({ ...b, level }).map((s) => s.id);
  assert.deepEqual(slots(1), ['general-1', 'race', 'class-1']);
  assert.deepEqual(slots(4), ['general-1', 'race', 'class-1', 'class-2', 'general-3', 'class-4']);
  const at4 = { ...b, level: 4 };
  assert.deepEqual(pendingChoices(at4).feats.length, 3);
  assert.deepEqual(pendingChoices(at4).increases, [4]);
  assert.equal(deriveCharacter(at4).attacks[0]!.attack, 4 + 4 + 1);
});

test('build problems: point buy, prerequisites, ranks, alignment, MVP limits', () => {
  const b = pregen('fighter');
  assert.match(buildProblems({ ...b, scores: { ...b.scores, str: 18 } }).join(), /Point buy/);
  assert.match(buildProblems({ ...b, feats: { ...b.feats, race: 'cleave' } }).join(), /Cleave: missing/);
  assert.match(buildProblems({ ...b, feats: { ...b.feats, 'class-1': 'toughness' } }).join(), /not a combat feat/);
  assert.match(buildProblems({ ...b, ranks: { perception: 2 } }).join(), /at most 1/);
  assert.match(buildProblems({ ...b, ranks: { perception: 1, climb: 1, intimidate: 1, swim: 1 } }).join(), /4 of 3/);
  assert.match(buildProblems({ ...b, alignment: 'cn', classId: 'paladin' }).join(), /Alignment cn is not allowed/);
  assert.match(playProblems({ ...b, classId: 'barbarian', feats: {} }).join(), /after the MVP/);
  assert.match(playProblems({ ...b, level: 5 }).join(), /up to level 4/);
});

test('hero codes carry a build from the sheet to the dungeon', () => {
  const b = { ...pregen('wizard'), name: 'Ælfrida' };
  assert.deepEqual(decodeBuild(encodeBuild(b)), b);
  assert.throws(() => decodeBuild('hello'), /Not a hero code/);
  assert.throws(() => decodeBuild('NH1.%%%'), /damaged/);
  assert.throws(() => normalizeBuild({ race: 'human' }), /Not a hero build/);
});
