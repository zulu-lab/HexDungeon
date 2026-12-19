/**
 * The lobby between dungeons (docs/motore-e-dati.md, «Lobby»; data/dungeon.json lobby). The hero goes back there from
 * any cell except during a fight, and the dungeon left behind is gone: the next descent opens a new one at the depth
 * of the hero's level. In the lobby the party rests, a new companion joins at the hero's level when there is none,
 * and three merchants (potions, scrolls, magic items) sell goods that follow the hero's level and buy at half price.
 * Pure functions on the run state, like run.ts.
 */
import type { CharacterBuild } from './character.ts';
import { lastsOrHeals, spellSupport } from './combat.ts';
import { dungeonRules, spells, type CompanionTactic } from './data.ts';
import { evaluateFormula } from './formula.ts';
import { createCompanion, gainXp, xpForLevel, type Companion, type Hero } from './hero.ts';
import { itemInfo, isItem, spellItemLevel, type ItemInfo } from './items.ts';
import { restSpells } from './spellcasting.ts';
import { currentFloor, partySize, type RunState, type Who } from './run.ts';

const cfg = () => dungeonRules.lobby;

/** Back to the lobby from the map: the dungeon is left behind and the spells still lasting end. */
export function enterLobby(s: RunState): RunState {
  if (s.status !== 'exploring') throw new Error(s.status === 'fighting' ? 'Not during a fight' : 'The lobby is reached from the dungeon');
  const leave = <H extends Hero>(h: H): H => ({ ...h, effects: [], tempHp: 0 });
  return {
    ...s, turn: s.turn + 1, status: 'lobby', hero: leave(s.hero), companion: s.companion && leave(s.companion),
    visited: [], floorWins: [], cameFrom: null, revisit: false, last: null, previous: null,
  };
}

const inLobby = (s: RunState) => {
  if (s.status !== 'lobby') throw new Error('Only in the lobby');
};

/** What a rest costs the hero (data/dungeon.json lobby.rest.costCp). */
export const restCost = (s: RunState): number => evaluateFormula(cfg().rest.costCp, { level: s.hero.level, partySize: partySize(s) }).value;

/** A rest: all hit points and the day's spells come back for the whole party. */
export function restInLobby(s: RunState): RunState {
  inLobby(s);
  const cost = restCost(s);
  if (s.hero.coinsCp < cost) throw new Error('Not enough coins for a rest');
  const rest = <H extends Hero>(h: H): H => ({ ...restSpells(h), hp: h.maxHp, effects: [], tempHp: 0 });
  return { ...s, turn: s.turn + 1, hero: { ...rest(s.hero), coinsCp: s.hero.coinsCp - cost }, companion: s.companion && rest(s.companion) };
}

/** The highest spell level of the potions and scrolls on sale, from the hero's level. */
export const maxSpellItemLevel = (s: RunState): number => evaluateFormula(cfg().spellItems.maxSpellLevel, { level: s.hero.level }).value;

/** A spell a potion can hold: one that helps its drinker (heals or lasts) and is cast on others, not on the caster only. */
const potionSpell = (id: string) => {
  const sp = spells.find((x) => x.id === id)!;
  return sp.range?.type !== 'personal' && sp.targets?.who !== 'allies' && lastsOrHeals(sp);
};

const party = (s: RunState): Hero[] => (s.companion ? [s.hero, s.companion] : [s.hero]);

/** What a merchant sells now: goods that follow the hero's level, sorted by price. */
export function lobbyStock(s: RunState, merchant: string): ItemInfo[] {
  const m = cfg().merchants.find((x) => x.id === merchant);
  if (!m) throw new Error(`Unknown merchant: ${merchant}`);
  const max = maxSpellItemLevel(s);
  const usable = spells.filter((x) => x.detail === 'full' && spellSupport(x).castable && spellItemLevelOk(x, max));
  let ids: string[];
  if (m.sells === 'potion') ids = usable.filter((x) => potionSpell(x.id)).map((x) => `potion:${x.id}`);
  else if (m.sells === 'scroll') ids = usable.filter((x) => party(s).some((h) => x.levels[h.classId] !== undefined && isCaster(h))).map((x) => `scroll:${x.id}`);
  else {
    ids = [];
    for (const mi of cfg().magicItems.filter((x) => x.minLevel <= s.hero.level)) {
      if (!mi.appliesTo) { ids.push(mi.id); continue; }
      // a weapon or armor item for each weapon or armor the party holds
      for (const h of party(s)) {
        const base = mi.appliesTo === 'weapon' ? h.weapon : h.armor;
        if (base) ids.push(`${mi.id}:${base}`);
      }
    }
  }
  return [...new Set(ids)].map(itemInfo).sort((a, b) => a.priceCp - b.priceCp || a.name.localeCompare(b.name));
}

const spellItemLevelOk = (x: (typeof spells)[number], max: number) => {
  try { return spellItemLevel(x) <= max; } catch { return false; }
};
const isCaster = (h: Hero) => ['cleric', 'wizard'].includes(h.classId);

const holder = (s: RunState, who: Who): Hero => {
  const h = who === 'companion' ? s.companion : s.hero;
  if (!h) throw new Error('No companion');
  return h;
};
const withHolder = (s: RunState, who: Who, h: Hero): RunState => (who === 'companion' ? { ...s, companion: h as Companion } : { ...s, hero: h });

/** Buys an item from a merchant: whoever gets it pays with their own coins. */
export function buyItem(s: RunState, id: string, who: Who = 'hero'): RunState {
  inLobby(s);
  const onSale = cfg().merchants.some((m) => lobbyStock(s, m.id).some((i) => i.id === id));
  if (!onSale) throw new Error(`Not on sale: ${id}`);
  const h = holder(s, who);
  const i = itemInfo(id);
  if (h.coinsCp < i.priceCp) throw new Error(`Not enough coins for ${i.name}`);
  return withHolder({ ...s, turn: s.turn + 1 }, who, { ...h, coinsCp: h.coinsCp - i.priceCp, items: [...h.items, id] });
}

/** What a hero can sell: everything carried but the weapon, armor and shield in use (a spare copy can go). */
export function sellableItems(h: Hero): ItemInfo[] {
  const inUse = [h.weapon, h.armor, h.shield].filter((x): x is string => !!x);
  return [...new Set(h.items)].filter(isItem).filter((id) => !inUse.includes(id) || h.items.filter((x) => x === id).length > 1)
    .map(itemInfo).filter((i) => i.sellCp > 0);
}

/** Sells one item to the merchants: half its price, a crafting material its full value. */
export function sellItem(s: RunState, id: string, who: Who = 'hero'): RunState {
  inLobby(s);
  const h = holder(s, who);
  const i = sellableItems(h).find((x) => x.id === id);
  if (!i) throw new Error(`Cannot sell ${id}`);
  const k = h.items.lastIndexOf(id);
  return withHolder({ ...s, turn: s.turn + 1 }, who, { ...h, coinsCp: h.coinsCp + i.sellCp, items: h.items.filter((_, j) => j !== k) });
}

/** A new companion joins when the party has none, at the hero's level (its level-up choices stay open). */
export function recruitCompanion(s: RunState, build: CharacterBuild, tactic?: CompanionTactic, personality?: string): RunState {
  inLobby(s);
  if (s.companion) throw new Error('The party already has a companion');
  const k = createCompanion({ ...build, level: 1 }, tactic, personality);
  const raised = gainXp(k, xpForLevel(s.hero.level)).hero;
  return { ...s, turn: s.turn + 1, companion: raised };
}

/** The depth the next dungeon opens at: the floor of the hero's level (data/dungeon.json lobby.newDungeonDepth). */
export const newDungeonDepth = (s: RunState): number =>
  Math.min(dungeonRules.floor.lastFloor, Math.max(1, evaluateFormula(cfg().newDungeonDepth, { level: s.hero.level }).value));

/** Down into a new dungeon: a new seed, at the depth of the hero's level. */
export function leaveLobby(s: RunState): RunState {
  inLobby(s);
  const next = { ...s, turn: s.turn + 1, dungeon: s.dungeon + 1, depth: newDungeonDepth(s), status: 'exploring' as const };
  const floor = currentFloor(next);
  return { ...next, position: floor.entrance, visited: [floor.entrance] };
}
