/**
 * Every item a hero can carry, from its id: the gear of data/equipment.json, potions and scrolls of the MVP spells
 * (potion:cure-light-wounds, scroll:magic-missile), the magic items of the lobby's dealer (cloak-of-resistance-1, or
 * plus-1-weapon:longsword for a weapon or armor item) and the crafting materials of data/materials.json. Prices follow
 * the item creation rules of data/crafting.json, so the merchants and a future crafting screen agree.
 */
import {
  crafting, dungeonRules, equipment, materials, MVP_CLASSES, spells, type Effect, type MagicItem, type Material, type Spell,
} from './data.ts';
import { evaluateFormula } from './formula.ts';

export type ItemKind = 'gear' | 'potion' | 'scroll' | 'magic-item' | 'material' | 'spellbook';

export interface ItemInfo {
  id: string;
  kind: ItemKind;
  name: string;
  /** What a merchant asks, in copper pieces. */
  priceCp: number;
  /** What a merchant pays: half the price, a crafting material its full value. */
  sellCp: number;
  /** Potions and scrolls: the spell, its level and the item's caster level. */
  spell?: Spell;
  spellLevel?: number;
  casterLevel?: number;
  /** Magic items: the record, and the weapon or armor it was made for. */
  magic?: MagicItem;
  base?: string;
  /** A spellbook found in the dungeon (spellbook:grease+sleep): the spells written in it. */
  bookSpells?: string[];
}

/** The lowest level of a spell among the MVP classes (a potion of cure light wounds is a 1st-level potion). */
export function spellItemLevel(s: Spell): number {
  const levels = MVP_CLASSES.map((c) => s.levels[c]).filter((l): l is number => l !== undefined);
  return Math.min(...levels);
}

const halfPrice = (price: number) => Math.floor(evaluateFormula(crafting.magic.sellPrice, { basePrice: price }).value);

function spellItem(kind: 'potion' | 'scroll', id: string, spellId: string): ItemInfo {
  const s = spells.find((x) => x.id === spellId && x.detail === 'full');
  if (!s || !MVP_CLASSES.some((c) => s.levels[c] !== undefined)) throw new Error(`Unknown item: ${id}`);
  const type = crafting.magic.itemTypes.find((t) => t.id === kind)!;
  const spellLevel = spellItemLevel(s);
  // a potion holds a spell of the levels of crafting.json, not of personal range, cast on a creature (not an area)
  const levels = (type as { spellLevels?: number[] }).spellLevels;
  if (kind === 'potion' && ((levels && (spellLevel < levels[0]! || spellLevel > levels[1]!))
    || s.range?.type === (type as { excludedRange?: string }).excludedRange || s.targets?.type === 'area')) throw new Error(`Unknown item: ${id}`);
  const casterLevel = evaluateFormula(dungeonRules.lobby.spellItems.casterLevel, { spellLevel }).value;
  // a 0-level spell counts as half a level for prices (crafting.json zeroLevelSpellValue)
  const priceLevel = spellLevel === 0 ? crafting.magic.zeroLevelSpellValue : spellLevel;
  const priceCp = Math.floor(evaluateFormula(type.basePrice!, { spellLevel: priceLevel, casterLevel }).value);
  const word = kind === 'potion' ? 'Potion' : 'Scroll';
  return { id, kind, name: `${word} of ${s.name.en}`, priceCp, sellCp: halfPrice(priceCp), spell: s, spellLevel, casterLevel };
}

function magicItem(id: string, magicId: string, base: string | undefined): ItemInfo {
  const m = dungeonRules.lobby.magicItems.find((x) => x.id === magicId);
  if (!m || Boolean(m.appliesTo) !== Boolean(base)) throw new Error(`Unknown item: ${id}`);
  let priceCp = m.costCp;
  let name = m.name.en;
  if (base) {
    const b = equipment.find((x) => x.id === base);
    const kind = m.appliesTo === 'weapon' ? 'weapon' : 'armor';
    if (!b || b.category !== kind) throw new Error(`Unknown item: ${id}`);
    // a magic weapon or armor is a masterwork one: its price adds the masterwork cost and the base item's
    const mw = crafting.mundane.masterwork.componentPrice[kind === 'weapon' ? 'weapon' : 'armor-or-shield'];
    priceCp += mw + b.costCp;
    name = `+${m.bonus} ${b.name.en.toLowerCase()}`;
  }
  return { id, kind: 'magic-item', name, priceCp, sellCp: halfPrice(priceCp), magic: m, ...(base ? { base } : {}) };
}

/** A spellbook found in the dungeon: worth the writing cost of its spells (lobby.spellLearning), sold for half. */
function spellbookItem(id: string, list: string): ItemInfo {
  const cls = dungeonRules.treasure.lockedChest.spellbook.class;
  const ids = list.split('+').filter(Boolean);
  const found = ids.map((x) => spells.find((s) => s.id === x && s.detail === 'full' && s.levels[cls] !== undefined));
  if (!ids.length || found.some((s) => !s)) throw new Error(`Unknown item: ${id}`);
  const priceCp = found.reduce((n, s) => n + evaluateFormula(dungeonRules.lobby.spellLearning.writingCostCp, { spellLevel: s!.levels[cls]! }).value, 0);
  return { id, kind: 'spellbook', name: `Spellbook (${found.map((s) => s!.name.en).join(', ')})`, priceCp, sellCp: Math.floor(priceCp / 2), bookSpells: ids };
}

/** A spellbook item id for a list of spells. */
export const spellbookId = (ids: string[]): string => `spellbook:${ids.join('+')}`;

/** What an item id is, with its prices. Throws for an id that names nothing. */
export function itemInfo(id: string): ItemInfo {
  const [head, choice] = id.split(':') as [string, string | undefined];
  if (head === 'potion' || head === 'scroll') return spellItem(head, id, choice ?? '');
  // spellbook alone is the wizard's own book of the kit (gear); spellbook:a+b a book found in a chest
  if (head === 'spellbook' && choice !== undefined) return spellbookItem(id, choice);
  if (dungeonRules.lobby.magicItems.some((m) => m.id === head)) return magicItem(id, head, choice);
  const mat: Material | undefined = materials.find((x) => x.id === id);
  if (mat) return { id, kind: 'material', name: mat.name.en, priceCp: mat.saleValueCp, sellCp: mat.saleValueCp };
  const g = equipment.find((x) => x.id === id);
  if (!g) throw new Error(`Unknown item: ${id}`);
  return { id, kind: 'gear', name: g.name.en, priceCp: g.costCp, sellCp: Math.floor(g.costCp / 2) };
}

/** Whether an item id names something (an old save may hold one that no longer exists). */
export const isItem = (id: string): boolean => {
  try { itemInfo(id); return true; } catch { return false; }
};

/** The magic items that count: in each slot the most valuable ones (two rings, one of the rest), weapons and armor only while held. */
export function wornMagicItems(h: { items: string[]; weapon: string; armor: string | null }): ItemInfo[] {
  const bySlot = new Map<string, ItemInfo[]>();
  for (const id of new Set(h.items)) {
    if (!isItem(id)) continue;
    const i = itemInfo(id);
    if (i.kind !== 'magic-item') continue;
    if (i.magic!.appliesTo === 'weapon' && i.base !== h.weapon) continue;
    if (i.magic!.appliesTo === 'armor' && i.base !== h.armor) continue;
    bySlot.set(i.magic!.slot, [...(bySlot.get(i.magic!.slot) ?? []), i]);
  }
  return [...bySlot].flatMap(([slot, list]) => list.sort((a, b) => b.priceCp - a.priceCp).slice(0, dungeonRules.lobby.slots[slot] ?? 1));
}

/** The modifiers of the magic items a hero wears (they stack like spells: effects.ts). */
export const gearEffects = (h: { items: string[]; weapon: string; armor: string | null }): Effect[] =>
  wornMagicItems(h).flatMap((i) => i.magic!.effects);
