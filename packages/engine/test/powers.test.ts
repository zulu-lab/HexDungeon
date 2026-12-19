import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  arcaneSchools, beginFight, combatPowersOf, createCompanion, createHero, defaultOpposition, deriveCharacter, domains, heroAct, heroActions,
  powersOf, powerSupport, pregeneratedBuild, restSpells, type CharacterBuild, type Hero, type Power,
} from '../src/index.ts';

const domainPower = (domain: string, id: string): Power => (domains.find((d) => d.id === domain)!.powers as Power[]).find((p) => p.id === id)!;
const schoolPower = (school: string, id: string): Power =>
  ((arcaneSchools.find((s) => s.id === school) as unknown as { powers: Power[] }).powers).find((p) => p.id === id)!;
const cleric = (doms: string[]): CharacterBuild => ({ ...pregeneratedBuild('cleric', 'Ada'), domains: doms });
const wizard = (school: string): CharacterBuild => {
  const b = pregeneratedBuild('wizard', 'Mira');
  return { ...b, school, opposition: school === 'universalist' ? [] : defaultOpposition(school, [...b.spellbook, ...b.cantrips]) };
};
/** A hero beyond the MVP's level 4, for the powers of higher levels (the engine computes any level). */
const atLevel = (h: Hero, level: number): Hero => ({ ...h, level, build: { ...h.build, level } });

test('power support: powers with effects work in a fight or always; the others stay text only', () => {
  assert.deepEqual(powerSupport(domainPower('fire', 'fire-bolt')), { works: true, how: 'combat' });
  assert.deepEqual(powerSupport(domainPower('healing', 'rebuke-death')), { works: true, how: 'combat' });
  assert.deepEqual(powerSupport(domainPower('healing', 'healers-blessing')), { works: true, how: 'passive' });
  assert.deepEqual(powerSupport(schoolPower('divination', 'forewarned')), { works: true, how: 'passive' });
  assert.deepEqual(powerSupport(schoolPower('evocation', 'force-missile')), { works: true, how: 'combat' });
  for (const [d, id] of [['animal', 'speak-with-animals'], ['knowledge', 'lore-keeper'], ['luck', 'bit-of-luck']]) {
    assert.equal(powerSupport(domainPower(d!, id!)).works, false, id);
  }
  // a power of a higher level is held from that level on: Healer's Blessing comes at the 6th
  assert.deepEqual(powersOf(cleric(['healing', 'good']), 1).map((x) => x.power.id).sort(), ['rebuke-death', 'touch-of-good']);
  assert.ok(powersOf(cleric(['healing', 'good']), 6).some((x) => x.power.id === 'healers-blessing'));
});

test('passive powers on the sheet: Forewarned, Resistant Touch, Agile Feet', () => {
  const evoker = deriveCharacter(wizard('evocation'));
  assert.equal(deriveCharacter(wizard('divination')).initiative, evoker.initiative + 1);
  const plain = deriveCharacter(cleric(['good', 'healing']));
  const warded = deriveCharacter(cleric(['protection', 'healing']));
  assert.equal(warded.saves.will, plain.saves.will + 1);
  assert.equal(warded.saves.fortitude, plain.saves.fortitude + 1);
  assert.equal(deriveCharacter(cleric(['travel', 'healing'])).speed, plain.speed + 2);
});

test('a power is an action of the combat screen: it spends a use per day, and a rest gives them back', () => {
  const h = createHero(cleric(['fire', 'good']));
  const bolt = combatPowersOf(h).find((p) => p.held.power.id === 'fire-bolt')!;
  assert.equal(bolt.uses, 3 + deriveCharacter(h.build).modifiers.wis);
  let f = beginFight(3, h, [{ creature: 'goblin', count: 1 }]);
  const shot = heroActions(f).find((o) => o.action.type === 'power' && o.label.startsWith('Fire Bolt'));
  assert.ok(shot, 'fire bolt is offered against a foe in range');
  f = heroAct(f, shot!.action);
  assert.ok(f.combat.log.some((x) => x.text === 'Ada uses Fire Bolt'));
  assert.equal(f.hero.powersUsed?.['domain:fire/fire-bolt'], 1);
  assert.equal(combatPowersOf(f.hero).find((p) => p.held.power.id === 'fire-bolt')!.left, bolt.uses! - 1);
  assert.deepEqual(restSpells(f.hero).powersUsed, {});
});

test('Rebuke Death heals an ally below 0 hit points, and only one', () => {
  const h = createHero(cleric(['healing', 'good']));
  const companion = { ...createCompanion(pregeneratedBuild('fighter', 'Bo')), hp: -3 };
  const f = beginFight(5, h, [{ creature: 'goblin', count: 1 }], companion);
  const rebuke = heroActions(f).filter((o) => o.action.type === 'power' && o.label.startsWith('Rebuke Death'));
  assert.deepEqual(rebuke.map((o) => o.label.replace(/ \(.*/, '')), ['Rebuke Death on Bo']);
  const after = heroAct(f, rebuke[0]!.action);
  assert.ok(after.combat.fighters.find((x) => x.id === 'companion')!.hp > -3);
});

test("Healer's Blessing (6th level): cure spells heal half again as much", () => {
  const h = atLevel(createHero(cleric(['healing', 'good'])), 6);
  const hurt = { ...h, hp: 5 };
  const f = beginFight(2, hurt, [{ creature: 'goblin', count: 1 }]);
  const cure = heroActions(f).find((o) => o.action.type === 'cast' && (o.action as { spell: string }).spell.startsWith('cure-') && !(o.action as { target?: string }).target);
  assert.ok(cure, 'a cure spell on yourself is offered');
  const after = heroAct(f, cure!.action);
  assert.ok(after.combat.log.some((x) => / heals \d+ \(empowered\)$/.test(x.text)));
});

test('Intense Spells: an evoker adds half its level (min 1) to the damage of evocation spells, once per target', () => {
  const plain = createHero(wizard('universalist'));
  const evoker = createHero(wizard('evocation'));
  const damage = (h: Hero) => {
    let f = beginFight(9, h, [{ creature: 'ogre', count: 1 }]);
    const mm = heroActions(f).find((o) => o.label.startsWith('Cast Magic Missile'));
    if (!mm) return null;
    f = heroAct(f, mm.action);
    return Number(/deals (\d+) force/.exec(f.combat.log.map((x) => x.text).join('\n'))![1]);
  };
  const a = damage(plain);
  const b = damage(evoker);
  assert.ok(a !== null && b !== null, 'magic missile is offered');
  assert.equal(b, a! + 1);
});

test('a condition of 1 round counts in the next turn of the one who bears it', () => {
  let f = beginFight(4, createHero(pregeneratedBuild('fighter', 'Bram')), [{ creature: 'goblin', count: 1 }]);
  const goblin = f.combat.fighters.find((x) => x.side === 'foe')!;
  goblin.conditions.push({ id: 'dazed', rounds: 1 });
  f = heroAct(f, { type: 'end-turn' });
  assert.ok(f.combat.log.some((x) => x.text === 'Goblin cannot act (dazed)'));
  f = heroAct(f, { type: 'end-turn' });
  assert.ok(f.combat.log.some((x) => x.text === 'Goblin is no longer dazed'));
});

test('every power written for the engine (with an activation) is played by it (none stays grey)', () => {
  const all = [...domains.flatMap((d) => d.powers as Power[]), ...arcaneSchools.flatMap((s) => (s as unknown as { powers?: Power[] }).powers ?? [])];
  const withEffects = all.filter((p) => p.effects?.length && p.activation);
  assert.ok(withEffects.length >= 29);
  for (const p of withEffects) assert.ok(powerSupport(p).works, p.id);
});
