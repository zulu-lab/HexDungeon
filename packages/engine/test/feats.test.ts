import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  beginFight, buildProblems, castSpellBetweenFights, channelOf, conversionSpell, craftableItems, craftItem, createHero, deriveCharacter,
  energyOf, enterLobby, feat, featOptions, featSupport, featureWorks, heroActions, heroAct, itemInfo, learnableSpells, learnSpell,
  pregeneratedBuild, preparationProblems, prepareRunSpells, restInLobby, skillWorks, spellbookId, spellsBetweenFights, startRun,
  cantripOptions, migrateBuild, migrateRun, normalizeBuild, createCompanion, type CharacterBuild, type Fight, type RunState,
} from '../src/index.ts';

const pregen = (cls: string): CharacterBuild => pregeneratedBuild(cls, 'Test');

test('feat support: the effects in the data say which feats work, and how', () => {
  assert.deepEqual(featSupport(feat('toughness')), { works: true, how: 'passive' });
  assert.deepEqual(featSupport(feat('alertness')), { works: true, how: 'passive' });
  assert.deepEqual(featSupport(feat('power-attack')), { works: true, how: 'combat' });
  assert.deepEqual(featSupport(feat('rapid-shot')), { works: true, how: 'combat' });
  assert.deepEqual(featSupport(feat('scribe-scroll')), { works: true, how: 'crafting' });
  assert.deepEqual(featSupport(feat('brew-potion')), { works: true, how: 'crafting' });
  // caster level 5 and up, or rules the line without a grid does not play yet
  for (const id of ['craft-wand', 'improved-trip', 'two-weapon-fighting', 'combat-casting', 'spell-penetration']) assert.equal(featSupport(feat(id)).works, false, id);
  assert.ok(featureWorks('channel-energy') && featureWorks('evasion') && !featureWorks('aura') && !featureWorks('arcane-bond'));
  assert.ok(skillWorks('perception') && skillWorks('disable-device') && skillWorks('spellcraft') && !skillWorks('profession'));
});

test('passive feats from their effects: skill feats, armor training, weapon specialization for the chosen weapon', () => {
  const f = pregen('fighter');
  const base = deriveCharacter(f);
  const alert = deriveCharacter({ ...f, feats: { ...f.feats, 'general-1': 'alertness' } });
  assert.equal(alert.skills.perception!.total, base.skills.perception!.total! + 2);
  assert.equal(alert.hitPoints, base.hitPoints - 3); // no more Toughness
  // armor training at 3rd: one less armor check penalty and the normal speed in medium armor
  const l2 = deriveCharacter({ ...f, level: 2 });
  const l3 = deriveCharacter({ ...f, level: 3 });
  if (l2.armor?.type === 'medium') assert.equal(l3.speed, 6);
  assert.equal(l3.armorCheckPenalty, Math.min(0, l2.armorCheckPenalty + 1));
  // weapon specialization: only for the weapon of weapon focus, +2 damage with it
  const l4 = deriveCharacter({ ...f, level: 4, increases: { 4: 'str' } });
  const opts = featOptions(l4, l4.featSlots.find((s) => s.id === 'class-4')!).filter((o) => o.id.startsWith('weapon-specialization:'));
  assert.deepEqual(opts.find((o) => o.id === 'weapon-specialization:longsword')!.unmet, []);
  assert.ok(opts.filter((o) => o.id !== 'weapon-specialization:longsword').every((o) => o.unmet.length > 0));
  const spec = deriveCharacter({ ...f, level: 4, increases: { 4: 'str' }, feats: { ...f.feats, 'class-2': 'power-attack', 'class-4': 'weapon-specialization:longsword' } });
  const line = (c: typeof spec) => c.attacks.find((a) => a.weapon === 'longsword')!.damage;
  assert.equal(Number(line(spec).split('+')[1]), Number(line(l4).split('+')[1]) + 2);
});

/** A fight with the hero's turn first and the foes placed where the test wants them. */
function fightWith(build: CharacterBuild, foes: number, positions: number[]): Fight {
  let fight = beginFight(3, createHero(build), [{ creature: 'goblin', count: foes }]);
  for (let seed = 4; fight.combat.order[fight.combat.current] !== 'hero' || fight.combat.status !== 'active'; seed++) {
    fight = beginFight(seed, createHero(build), [{ creature: 'goblin', count: foes }]);
  }
  const c = structuredClone(fight.combat);
  c.fighters.filter((x) => x.side === 'foe').forEach((x, i) => { x.pos = positions[i]!; x.acted = true; });
  return { ...fight, combat: c };
}

test('combat feats: Power Attack is a free option until the next turn; Cleave strikes a second foe after a hit', () => {
  const f = pregen('fighter');
  const b = { ...f, feats: { 'general-1': 'power-attack', race: 'cleave', 'class-1': 'weapon-focus:longsword' } };
  let fight = fightWith(b, 2, [1, 1]);
  const before = heroActions(fight).find((o) => o.action.type === 'attack' && !o.action.feat)!;
  const pa = heroActions(fight).find((o) => o.action.type === 'option' && o.action.feat === 'power-attack')!;
  assert.match(pa.label, /-1 attack, \+2 damage/);
  assert.equal(pa.cost, 'free');
  fight = heroAct(fight, pa.action);
  const hero = fight.combat.fighters.find((x) => x.id === 'hero')!;
  assert.ok(hero.buffs.some((x) => x.source === 'feat:power-attack'));
  // once a turn: the option is gone, and the attack shows the penalty
  assert.ok(!heroActions(fight).some((o) => o.action.type === 'option' && o.action.feat === 'power-attack'));
  const after = heroActions(fight).find((o) => o.action.type === 'attack' && !o.action.feat)!;
  const bonus = (label: string) => Number(/\(([+-]\d+)\)/.exec(label)![1]);
  assert.equal(bonus(after.label), bonus(before.label) - 1);
  const cleave = heroActions(fight).find((o) => o.action.type === 'attack' && o.action.feat === 'cleave');
  assert.ok(cleave, 'two foes next to the hero: Cleave is offered');
  // with one foe in reach, no Cleave
  assert.ok(!heroActions(fightWith(b, 2, [1, 4])).some((o) => o.action.type === 'attack' && o.action.feat === 'cleave'));
});

test('clerics: channel energy follows the energy; a neutral cleric chooses it once, for spontaneous spells too', () => {
  const c = pregen('cleric'); // neutral good
  assert.equal(energyOf(c), 'positive');
  const neutral = { ...c, alignment: 'n' };
  assert.match(buildProblems(neutral).join(), /Choose the energy/);
  assert.deepEqual(buildProblems({ ...neutral, energy: 'negative' }), []);
  const dark = createHero({ ...neutral, energy: 'negative' });
  assert.equal(conversionSpell(dark, 1), 'inflict-light-wounds');
  assert.equal(conversionSpell(createHero(c), 1), 'cure-light-wounds');
  // a good cleric's choice does not count: the alignment decides
  assert.equal(energyOf({ ...c, energy: 'negative' }), 'positive');

  const h = createHero(c);
  const ch = channelOf(h)!;
  assert.equal(ch.dice, '1d6');
  assert.equal(ch.uses, 3 + deriveCharacter(c).modifiers.cha);
  // between fights it heals the whole party, and a use is gone until the rest
  let s = startRun(4, { ...h, hp: h.hp - 5 });
  const opt = spellsBetweenFights(s.hero, null).find((o) => o.spell === 'channel-energy')!;
  assert.match(opt.label, /heal the party/);
  s = castSpellBetweenFights(s, 'hero', { spell: opt.spell });
  assert.ok(s.hero.hp > h.hp - 5);
  assert.equal(channelOf(s.hero)!.left, ch.uses - 1);
  const rested = restInLobby(enterLobby(s));
  assert.equal(channelOf(rested.hero)!.left, ch.uses);
});

test('specialist wizards: two opposition schools; their spells take two slots and their cantrips leave the book', () => {
  const w = pregen('wizard');
  assert.match(buildProblems({ ...w, opposition: [] }).join(), /two opposition schools/);
  assert.match(buildProblems({ ...w, opposition: ['evocation', 'necromancy'] }).join(), /two opposition schools/);
  assert.match(buildProblems({ ...w, school: 'universalist', opposition: ['divination', 'necromancy'] }).join(), /Only a specialist/);
  const ench = { ...w, opposition: ['enchantment', 'necromancy'], cantrips: ['acid-splash', 'ray-of-frost', 'flare'] };
  assert.ok(!cantripOptions('wizard', ench.opposition).includes('daze'));
  const h = createHero(ench);
  // 2 level-1 slots (+1 for Int) and the evocation slot: sleep (enchantment) takes two
  assert.deepEqual(preparationProblems(h, { 1: ['sleep', 'mage-armor', 'magic-missile'] }).filter((p) => p.includes('two')).length, 1);
  assert.deepEqual(preparationProblems(h, { 1: ['sleep', 'magic-missile'] }), []);
});

test('item creation: a wizard scribes a scroll of a prepared spell in the lobby, one item a day', () => {
  const h = { ...createHero(pregen('wizard')), coinsCp: 10000 };
  let s = enterLobby(prepareRunSpells(startRun(5, h), { 1: ['magic-missile', 'magic-missile', 'mage-armor'] }));
  const opts = craftableItems(s);
  const mm = opts.find((o) => o.item === 'scroll:magic-missile')!;
  assert.equal(mm.costCp, itemInfo('scroll:magic-missile').priceCp / 2);
  assert.equal(mm.dc, 5 + itemInfo('scroll:magic-missile').casterLevel!);
  assert.ok(opts.find((o) => o.item === 'scroll:sleep')!.blocked, 'sleep is not prepared');
  const r = craftItem(s, 'scroll:magic-missile');
  assert.ok(r.log[0]!.rolls!.length === 1);
  s = r.state;
  assert.equal(s.hero.coinsCp, 10000 - mm.costCp);
  assert.equal(s.hero.items.includes('scroll:magic-missile'), r.success);
  assert.equal(s.hero.spellsUsed['1:magic-missile'], 1);
  assert.throws(() => craftItem(s, 'scroll:mage-armor'), /one item a day/);
  assert.deepEqual(craftableItems(enterLobby(startRun(5, createHero(pregen('fighter'))))), []);
});

test('a spellbook found in a chest: its spells can be copied in the lobby, and the book stays', () => {
  const id = spellbookId(['grease', 'expeditious-retreat']);
  const info = itemInfo(id);
  assert.equal(info.kind, 'spellbook');
  assert.equal(info.priceCp, 2000);
  const h = { ...createHero(pregen('wizard')), coinsCp: 10000, items: [id] };
  const s = enterLobby(startRun(7, h));
  const fromBook = learnableSpells(s).filter((o) => o.from === 'book').map((o) => o.spell).sort();
  assert.deepEqual(fromBook, ['expeditious-retreat', 'grease']);
  for (let turn = 0; turn < 40; turn++) {
    const r = learnSpell({ ...s, turn }, { spell: 'grease', from: 'book' });
    if (!r.success) continue;
    assert.ok(r.state.hero.items.includes(id));
    assert.equal(r.state.hero.coinsCp, 10000 - 1000);
    return;
  }
  assert.fail('no success in 40 tries');
});

test('old saves: builds without energy or opposition keep playing as they did', () => {
  // a neutral cleric saved before the choice: positive energy, the old house rule
  const { energy: _e, opposition: _o, ...oldCleric } = { ...pregen('cleric'), alignment: 'n' };
  const cleric = normalizeBuild(oldCleric);
  assert.equal(cleric.energy, 'positive');
  assert.deepEqual(buildProblems(cleric), []);
  // a build that has the field, even empty, still has to choose
  assert.equal(normalizeBuild({ ...oldCleric, energy: null }).energy, null);
  // a specialist wizard saved before opposition schools: the two with the fewest of its spells, never its own school
  const { energy: _w, opposition: _p, ...oldWizard } = pregen('wizard');
  const wizard = normalizeBuild(oldWizard);
  assert.equal(wizard.opposition.length, 2);
  assert.ok(!wizard.opposition.includes('evocation'));
  assert.deepEqual(buildProblems(wizard), []);
  assert.deepEqual((migrateBuild({ ...oldWizard, school: 'universalist' }) as Partial<CharacterBuild>).opposition, []);
  // a saved run: the builds are filled and the preparation still fits
  const run = startRun(3, createHero(wizard), createCompanion(cleric));
  const old = JSON.parse(JSON.stringify(run)) as RunState;
  delete (old.hero.build as Partial<CharacterBuild>).opposition;
  delete (old.companion!.build as Partial<CharacterBuild>).energy;
  const back = migrateRun(old);
  assert.deepEqual(back.hero.build.opposition, wizard.opposition);
  assert.equal(back.companion!.build.energy, 'positive');
  assert.throws(() => migrateRun({ ...old, version: 5 } as unknown as RunState));
});

test("the wizard's own spellbook of the kit stays gear; a found one lists its spells", () => {
  assert.equal(itemInfo('spellbook').kind, 'gear');
  assert.ok(createHero(pregen('wizard')).items.every((i) => itemInfo(i)));
  assert.equal(itemInfo(spellbookId(['grease'])).kind, 'spellbook');
});

test('racial feats: only the races they name (a half-orc counts as an orc), and racial traits', () => {
  const unmetFor = (race: string, id: string) => {
    const b = { ...pregen('fighter'), race };
    const c = deriveCharacter(b);
    const opt = featOptions(c, c.featSlots.find((s) => s.id === 'general-1')!).find((o) => o.id === id)!;
    return opt.unmet;
  };
  assert.deepEqual(unmetFor('dwarf', 'stone-faced'), []);
  assert.deepEqual(unmetFor('human', 'stone-faced'), ['dwarf']);
  assert.deepEqual(unmetFor('half-orc', 'resilient-brute'), []);
  assert.deepEqual(unmetFor('human', 'improved-stonecunning').filter((x) => x.startsWith('racial trait')), ['racial trait stonecunning']);
});
