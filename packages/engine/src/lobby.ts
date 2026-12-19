/**
 * The lobby between dungeons (docs/motore-e-dati.md, «Lobby»; data/dungeon.json lobby). The hero goes back there from
 * any cell except during a fight, and the dungeon left behind is gone: the next descent opens a new one at the depth
 * of the hero's level. In the lobby the party rests, a new companion joins at the hero's level when there is none,
 * and three merchants (potions, scrolls, magic items) sell goods that follow the hero's level and buy at half price.
 * Pure functions on the run state, like run.ts.
 */
import type { CharacterBuild } from './character.ts';
import { lastsOrHeals, spellSupport } from './combat.ts';
import { crafting, dungeonRules, spells, type CompanionTactic } from './data.ts';
import { CRAFTED_TYPES } from './support.ts';
import { evaluateFormula } from './formula.ts';
import { createRng, roll } from './dice.ts';
import { seedFrom } from './dungeon.ts';
import { characterClass } from './data.ts';
import { maxSpellLevel } from './character.ts';
import type { LogEntry } from './log.ts';
import { createCompanion, gainXp, heroSheet, skillBonus, xpForLevel, type Companion, type Hero } from './hero.ts';
import { itemInfo, isItem, spellItemLevel, type ItemInfo } from './items.ts';
import { canCast, repertoire, restSpells, spendSpell } from './spellcasting.ts';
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

// ---------------------------------------------------------------- learning spells (wizards)

export interface LearnOption {
  spell: string;
  level: number;
  /** A scroll in the pack (used up on a success), a spellbook found in the dungeon (kept) or the teacher's spellbook (a fee on top). */
  from: 'scroll' | 'book' | 'teacher';
  /** Writing cost plus the teacher's fee, paid only on a success. */
  costCp: number;
  dc: number;
  /** Why it cannot be tried now (a failed copy waits for a new rank in Spellcraft; not enough coins). */
  blocked?: string;
}

const learning = () => cfg().spellLearning;
const memberOf = (s: RunState, who: Who): Hero => {
  const h = who === 'companion' ? s.companion : s.hero;
  if (!h) throw new Error('No companion');
  return h;
};

/** The spells a wizard of the party can copy into the spellbook now: from its scrolls, or from the teacher. */
export function learnableSpells(s: RunState, who: Who = 'hero'): LearnOption[] {
  const h = memberOf(s, who);
  if (!heroSheet(h).cls.spells?.book) return [];
  const top = maxSpellLevel(characterClass(h.classId), h.level);
  const known = new Set(Array.from({ length: Math.max(0, top) }, (_, i) => repertoire(h, i + 1)).flat());
  const ranks = h.build.ranks.spellcraft ?? 0;
  const option = (id: string, from: LearnOption['from']): LearnOption => {
    const level = spells.find((x) => x.id === id)!.levels[h.classId]!;
    const write = evaluateFormula(learning().writingCostCp, { spellLevel: level }).value;
    const fee = from === 'teacher' ? evaluateFormula(learning().teacher.feeCp, { spellLevel: level }).value : 0;
    const dc = evaluateFormula(learning().check.dc, { spellLevel: level }).value;
    const failed = h.copyFailed?.[id];
    const blocked = failed !== undefined && ranks <= failed ? 'a failed copy: try again with a new rank in Spellcraft'
      : h.coinsCp < write + fee ? 'not enough coins' : undefined;
    return { spell: id, level, from, costCp: write + fee, dc, ...(blocked ? { blocked } : {}) };
  };
  const fits = (id: string) => {
    const l = spells.find((x) => x.id === id && x.detail === 'full')?.levels[h.classId];
    return l !== undefined && l >= 1 && l <= top && !known.has(id);
  };
  const scrolls = [...new Set(h.items.filter((i) => i.startsWith('scroll:')).map((i) => i.slice('scroll:'.length)))].filter(fits).map((id) => option(id, 'scroll'));
  // spellbooks found in the dungeon, in anyone's pack: copying does not use them up
  const books = [...new Set([s.hero, s.companion].flatMap((m) => m?.items ?? []).filter((i) => i.startsWith('spellbook:') && isItem(i)).flatMap((i) => itemInfo(i).bookSpells ?? []))]
    .filter((id) => fits(id) && !scrolls.some((o) => o.spell === id)).map((id) => option(id, 'book'));
  const teacher = spells.filter((x) => fits(x.id)).map((x) => option(x.id, 'teacher'));
  return [...scrolls, ...books, ...teacher].sort((a, b) => a.level - b.level || a.costCp - b.costCp);
}

/**
 * A wizard copies a spell into the spellbook (lobby only): a Spellcraft check against 15 + the spell level; a success
 * writes it, pays the cost and uses up the scroll; a failure costs nothing and waits for a new rank in Spellcraft.
 */
export function learnSpell(s: RunState, choice: { spell: string; from: LearnOption['from'] }, who: Who = 'hero'): { state: RunState; log: LogEntry[]; success: boolean } {
  inLobby(s);
  const option = learnableSpells(s, who).find((o) => o.spell === choice.spell && o.from === choice.from);
  if (!option) throw new Error(`Cannot copy ${choice.spell} now`);
  if (option.blocked) throw new Error(`Cannot copy ${choice.spell}: ${option.blocked}`);
  const h = memberOf(s, who);
  const turn = s.turn + 1;
  const r = roll('1d20', createRng(seedFrom(s.seed, 'turn', turn)));
  const bonus = skillBonus(h, 'spellcraft') ?? heroSheet(h).modifiers.int;
  const total = r.total + bonus;
  const success = total >= option.dc;
  const name = spells.find((x) => x.id === choice.spell)!.name.en;
  const log: LogEntry[] = [{ text: `${h.name}: Spellcraft ${r.total}${bonus >= 0 ? '+' : ''}${bonus} = ${total} vs DC ${option.dc}: ${success ? `${name} is written in the spellbook (${option.costCp / 100} gp)` : `${name} cannot be copied (nothing paid; try again with a new rank in Spellcraft)`}`, rolls: [r] }];
  let next: Hero;
  if (success) {
    const items = [...h.items];
    if (choice.from === 'scroll') items.splice(items.indexOf(`scroll:${choice.spell}`), 1);
    next = { ...h, items, coinsCp: h.coinsCp - option.costCp, learned: [...(h.learned ?? []), choice.spell] };
  } else {
    next = { ...h, copyFailed: { ...(h.copyFailed ?? {}), [choice.spell]: h.build.ranks.spellcraft ?? 0 } };
  }
  const state = who === 'companion' ? { ...s, turn, companion: next as Companion } : { ...s, turn, hero: next };
  return { state, log, success };
}

// ---------------------------------------------------------------- making items (item creation feats)

export interface CraftOption {
  /** The item made: potion:cure-light-wounds, scroll:magic-missile. */
  item: string;
  name: string;
  /** The feat that makes it. */
  feat: string;
  spell: string;
  spellLevel: number;
  /** What the maker pays: half the price (crafting.json creationCost), paid at the start. */
  costCp: number;
  /** Spellcraft against 5 + the item's caster level. */
  dc: number;
  blocked?: string;
}

/** The item creation feats of a hero: the chosen ones and those a class feature gives (the wizard's Scribe Scroll). */
export function craftingFeats(h: Hero): string[] {
  const sheet = heroSheet(h);
  const own = [...sheet.featIds, ...sheet.features];
  return crafting.magic.itemTypes.filter((t) => own.includes(t.feat) && CRAFTED_TYPES.has(t.id)).map((t) => t.feat);
}

/**
 * What a hero can make in the lobby with its item creation feats: potions and scrolls of the spells it can cast now
 * (casting one uses it up, as the Core Rulebook asks), at the caster level of the merchants' items. One item a day.
 */
export function craftableItems(s: RunState, who: Who = 'hero'): CraftOption[] {
  const h = memberOf(s, who);
  const feats = craftingFeats(h);
  if (!feats.length) return [];
  const top = maxSpellLevel(characterClass(h.classId), h.level);
  const out: CraftOption[] = [];
  for (const type of crafting.magic.itemTypes.filter((t) => feats.includes(t.feat))) {
    const [lo, hi] = type.spellLevels ?? [0, 9];
    for (let level = 0; level <= top; level++) {
      for (const id of repertoire(h, level)) {
        const sp = spells.find((x) => x.id === id)!;
        if (sp.detail !== 'full' || level < lo || level > hi) continue;
        if (type.excludedRange && sp.range?.type === type.excludedRange) continue;
        // a potion only of a spell that helps the one who drinks it, like the merchant's (potionSpell)
        if (type.id === 'potion' && !potionSpell(id)) continue;
        const itemId = `${type.id}:${id}`;
        if (!isItem(itemId)) continue;
        const info = itemInfo(itemId);
        const costCp = Math.floor(evaluateFormula(crafting.magic.creationCost, { basePrice: info.priceCp }).value);
        const dc = evaluateFormula(crafting.magic.checkDc, { casterLevel: info.casterLevel ?? 1 }).value;
        const blocked = h.craftedToday ? 'one item a day: rest first'
          : !canCast(h, sp, level) ? (level === 0 ? 'not a cantrip you have' : 'no prepared spell of it left')
          : h.coinsCp < costCp ? 'not enough coins' : undefined;
        if (out.some((o) => o.item === itemId)) continue;
        out.push({ item: itemId, name: info.name, feat: type.feat, spell: id, spellLevel: level, costCp, dc, ...(blocked ? { blocked } : {}) });
      }
    }
  }
  return out.sort((a, b) => a.spellLevel - b.spellLevel || a.name.localeCompare(b.name));
}

/**
 * Makes an item in the lobby: the cost is paid and the spell cast; a Spellcraft check against 5 + caster level makes
 * it work (a failure wastes the materials, Core Rulebook). Returns the log with the die.
 */
export function craftItem(s: RunState, itemId: string, who: Who = 'hero'): { state: RunState; log: LogEntry[]; success: boolean } {
  inLobby(s);
  const option = craftableItems(s, who).find((o) => o.item === itemId);
  if (!option) throw new Error(`Cannot make ${itemId} now`);
  if (option.blocked) throw new Error(`Cannot make ${option.name}: ${option.blocked}`);
  const h = memberOf(s, who);
  const turn = s.turn + 1;
  const r = roll('1d20', createRng(seedFrom(s.seed, 'turn', turn)));
  const bonus = skillBonus(h, crafting.magic.skill) ?? heroSheet(h).modifiers.int;
  const total = r.total + bonus;
  const success = total >= option.dc;
  const sp = spells.find((x) => x.id === option.spell)!;
  let next: Hero = spendSpell({ ...h, coinsCp: h.coinsCp - option.costCp, craftedToday: true }, sp, option.spellLevel);
  if (success) next = { ...next, items: [...next.items, option.item] };
  const log: LogEntry[] = [{
    text: `${h.name} makes a ${option.name.toLowerCase()} (${option.costCp / 100} gp): Spellcraft ${r.total}${bonus >= 0 ? '+' : ''}${bonus} = ${total} vs DC ${option.dc}: ${success ? 'it works' : 'it does not work, the materials are lost'}`,
    rolls: [r],
  }];
  const state = who === 'companion' ? { ...s, turn, companion: next as Companion } : { ...s, turn, hero: next };
  return { state, log, success };
}
