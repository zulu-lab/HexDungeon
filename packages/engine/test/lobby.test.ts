import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  beginFight, buyItem, castSpellBetweenFights, createCompanion, createHero, currentFloor, enterLobby, heroActions, heroStats, item,
  itemInfo, leaveLobby, lobbyStock, moveTo, pregeneratedBuild, recruitCompanion, restInLobby, sellableItems, sellItem, spellsBetweenFights,
  startRun, xpForLevel, gainXp, type RunState,
} from '../src/index.ts';

const hero = (cls: string, level = 1) => {
  const h = createHero(pregeneratedBuild(cls, 'Test'));
  return level > 1 ? gainXp(h, xpForLevel(level)).hero : h;
};
const rich = <H extends { coinsCp: number }>(h: H): H => ({ ...h, coinsCp: 10_000_00 });
const lobby = (h = hero('fighter'), companion: ReturnType<typeof createCompanion> | null = null): RunState => enterLobby(startRun(7, h, companion));

test('item prices follow the item creation rules', () => {
  // a potion of cure light wounds costs what equipment.json says: 50 gp
  assert.equal(itemInfo('potion:cure-light-wounds').priceCp, item('potion-of-cure-light-wounds').costCp);
  assert.equal(itemInfo('scroll:magic-missile').priceCp, 2500); // 25 gp x 1 x CL 1
  assert.equal(itemInfo('scroll:resistance').priceCp, 1250); // a cantrip counts as half a level
  assert.equal(itemInfo('scroll:bulls-strength').casterLevel, 3); // a 2nd-level spell at caster level 3: 150 gp
  assert.equal(itemInfo('scroll:bulls-strength').priceCp, 15000);
  // +1 longsword: 2,000 gp of enhancement, 300 gp of masterwork, 15 gp of sword; sold for half
  const sword = itemInfo('plus-1-weapon:longsword');
  assert.equal(sword.priceCp, 200000 + 30000 + 1500);
  assert.equal(sword.sellCp, sword.priceCp / 2);
  assert.equal(itemInfo('arms-and-armor-material-small').sellCp, 10000); // a material sells at its full value
  assert.throws(() => itemInfo('potion:fireball'));
  assert.throws(() => itemInfo('plus-1-weapon'));
});

test('the lobby: reached from the map but not during a fight, a new dungeon at the depth of the hero level', () => {
  const s0 = startRun(7, hero('fighter', 3));
  const fighting: RunState = { ...s0, status: 'fighting', combat: beginFight(1, s0.hero, [{ creature: 'goblin', count: 1 }]).combat };
  assert.throws(() => enterLobby(fighting), /fight/);
  const l = enterLobby(s0);
  assert.equal(l.status, 'lobby');
  assert.throws(() => moveTo(l, l.position));
  const d = leaveLobby(l);
  assert.equal(d.status, 'exploring');
  assert.equal(d.dungeon, 1);
  assert.equal(d.depth, 3);
  assert.equal(d.position, currentFloor(d).entrance);
  // the dungeon left behind is gone: same depth, another map
  assert.notDeepEqual(Object.keys(currentFloor({ ...d, depth: 1 }).cells), Object.keys(currentFloor({ ...s0, depth: 1 }).cells));
});

test('the merchants follow the hero level', () => {
  const low = lobby(hero('cleric'));
  const potions = lobbyStock(low, 'potions');
  assert.ok(potions.some((i) => i.id === 'potion:cure-light-wounds'));
  assert.ok(potions.every((i) => i.spellLevel! <= 1), 'level 1: potions up to the 1st spell level');
  assert.ok(!potions.some((i) => i.id === 'potion:bless'), 'bless works on an area: no potion');
  assert.ok(!potions.some((i) => i.spell!.range?.type === 'personal'));
  assert.ok(!potions.some((i) => i.id === 'potion:magic-missile' || i.id === 'potion:bane'), 'a potion helps its drinker');
  // bane curses the foes: never cast on the party between fights
  assert.ok(!spellsBetweenFights(low.hero, null).some((o) => o.spell === 'bane'));
  assert.deepEqual(lobbyStock(low, 'magic-items'), []);
  // scrolls only of spells a class of the party can read
  assert.ok(lobbyStock(low, 'scrolls').every((i) => i.spell!.levels.cleric !== undefined));
  assert.deepEqual(lobbyStock(lobby(hero('fighter')), 'scrolls'), []);
  const high = lobby(hero('fighter', 3));
  assert.ok(lobbyStock(high, 'potions').some((i) => i.spellLevel === 2));
  const magic = lobbyStock(high, 'magic-items').map((i) => i.id);
  assert.ok(magic.includes('ring-of-protection-1') && magic.includes('plus-1-weapon:longsword') && !magic.includes('cloak-of-resistance-2'));
});

test('buying and selling: own coins, half price back, the gear in use stays', () => {
  const s = lobby(rich(hero('fighter', 3)));
  assert.throws(() => buyItem(lobby(hero('fighter', 3)), 'ring-of-protection-1'), /coins/);
  assert.throws(() => buyItem(s, 'cloak-of-resistance-2'), /Not on sale/);
  const b = buyItem(s, 'ring-of-protection-1');
  assert.equal(b.hero.coinsCp, s.hero.coinsCp - 200000);
  assert.ok(b.hero.items.includes('ring-of-protection-1'));
  const back = sellItem(b, 'ring-of-protection-1');
  assert.equal(back.hero.coinsCp, s.hero.coinsCp - 100000);
  assert.ok(!sellableItems(s.hero).some((i) => i.id === 'longsword'), 'the sword in hand is not for sale');
  assert.throws(() => sellItem(s, 'longsword'));
});

test('magic items worn change the numbers, on the map and on the combat screen', () => {
  const h = hero('fighter', 3);
  const base = heroStats(h);
  const ringed = { ...h, items: [...h.items, 'ring-of-protection-1', 'cloak-of-resistance-1', 'belt-of-giant-strength-2'] };
  const st = heroStats(ringed);
  assert.equal(st.ac, base.ac + 1);
  assert.equal(st.touchAc, base.touchAc + 1); // deflection counts against touch attacks
  assert.equal(st.will, base.will + 1);
  assert.equal(st.attackBonus, base.attackBonus + 1); // +2 Str
  // a +1 weapon counts only for the weapon it was made for; +1 armor not against touch attacks
  assert.equal(heroStats({ ...h, items: [...h.items, 'plus-1-weapon:longsword'] }).attackBonus, base.attackBonus + 1);
  assert.equal(heroStats({ ...h, items: [...h.items, 'plus-1-weapon:greataxe'] }).attackBonus, base.attackBonus);
  const armored = heroStats({ ...h, items: [...h.items, `plus-1-armor:${h.armor}`] });
  assert.deepEqual([armored.ac, armored.touchAc], [base.ac + 1, base.touchAc]);
  // one item per slot: two cloaks give the better one
  assert.equal(heroStats({ ...ringed, items: [...ringed.items, 'cloak-of-resistance-2'] }).will, base.will + 2);
  const f = beginFight(3, ringed, [{ creature: 'goblin', count: 1 }]);
  assert.ok(f.combat.fighters[0]!.buffs.some((b) => b.source === 'magic-items'));
  assert.ok(!(f.hero.effects ?? []).some((b) => b.source === 'magic-items'), 'the items are not stored as spells');
});

test('potions and scrolls: drunk or read between fights and in a fight', () => {
  const w = { ...hero('wizard'), hp: 3, items: [...hero('wizard').items, 'scroll:mage-armor', 'potion:cure-light-wounds', 'potion:shield-of-faith'] };
  const s = startRun(5, w);
  const opts = spellsBetweenFights(s.hero, null);
  assert.ok(opts.some((o) => o.item === 'scroll:mage-armor'));
  const read = castSpellBetweenFights(s, 'hero', { spell: 'mage-armor', item: 'scroll:mage-armor' });
  assert.ok(!read.hero.items.includes('scroll:mage-armor'), 'the scroll is used up');
  assert.deepEqual(read.hero.spellsUsed, {}, 'no slot used');
  assert.equal(heroStats(read.hero).ac, heroStats(s.hero).ac + 4);
  const drunk = castSpellBetweenFights(s, 'hero', { spell: 'shield-of-faith', item: 'potion:shield-of-faith' });
  assert.equal(heroStats(drunk.hero).ac, heroStats(s.hero).ac + 2); // deflection +2 at caster level 1
  // a fighter cannot read a wizard scroll, but drinks potions
  const f = { ...hero('fighter'), hp: 2, items: [...hero('fighter').items, 'scroll:mage-armor', 'potion:cure-light-wounds'] };
  const fo = spellsBetweenFights(f, null);
  assert.ok(!fo.some((o) => o.item === 'scroll:mage-armor') && fo.some((o) => o.item === 'potion:cure-light-wounds'));
  const fight = beginFight(9, f, [{ creature: 'goblin', count: 1 }]);
  assert.ok(heroActions(fight).some((o) => o.action.type === 'potion' && o.action.item === 'potion:cure-light-wounds'));
  const fw = beginFight(9, w, [{ creature: 'goblin', count: 1 }]);
  assert.ok(heroActions(fw).some((o) => o.action.type === 'cast' && o.action.item === 'scroll:mage-armor'));
});

test('rest and a new companion at the hero level', () => {
  const h = { ...hero('cleric', 3), hp: 4, spellsUsed: { 1: 2 } };
  const r = restInLobby(lobby(h));
  assert.equal(r.hero.hp, r.hero.maxHp);
  assert.deepEqual(r.hero.spellsUsed, {});
  const k = recruitCompanion(r, pregeneratedBuild('fighter', 'Brom'));
  assert.equal(k.companion!.level, 3);
  assert.equal(k.companion!.tactic, 'defender');
  assert.throws(() => recruitCompanion(k, pregeneratedBuild('rogue', 'Ash')), /already/);
  assert.throws(() => restInLobby(startRun(1, h)), /lobby/);
});
