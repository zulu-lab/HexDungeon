/**
 * Spellcasting between rests. Prepared casters (cleric, wizard) choose once after each rest the spells they prepare,
 * from their repertoire: the whole class list for a cleric, the spellbook for a wizard, plus the extra slot of a domain
 * or a school. Spontaneous casters (sorcerer, bard) cast the spells they know, chosen at each new level, with the slots
 * of the day. Every slot comes back with the rest. Cantrips are never used up.
 */
import { cantripCount, cantripOptions, energyOf } from './character.ts';
import { domains, spells as allSpells, type Spell } from './data.ts';
import { heroSheet, spellSlots, type Hero } from './hero.ts';

/** Prepared spells by spell level ("1": ["bless", "bless", "cure-light-wounds"]): a spell can be prepared more than once. */
export type SpellPlan = Record<string, string[]>;

export interface PreparedSlots {
  /** Spells of the day of this level (with the bonus of a high ability); for level 0, the cantrips prepared. */
  base: number;
  /** The extra slot of a domain or a school (1 or 0), for one of the eligible spells only. */
  extra: number;
  eligible: string[];
}

const byId = (id: string): Spell | undefined => allSpells.find((x) => x.id === id);
const spellsOf = (h: Hero) => heroSheet(h).cls.spells;
const levelKey = (l: number) => String(l);

/** 'prepared', 'spontaneous' or null for a class without spells. */
export const casterMode = (h: Hero): 'prepared' | 'spontaneous' | null => spellsOf(h)?.mode ?? null;

/** A cleric's domain spells, by id, with their spell level. */
function domainSpells(h: Hero): Record<string, number> {
  if (!spellsOf(h)?.domainSlot) return {};
  const out: Record<string, number> = {};
  for (const d of domains.filter((x) => h.build.domains.includes(x.id))) {
    for (const [l, x] of Object.entries(d.spells)) if (byId(x.id)?.detail === 'full') out[x.id] ??= Number(l);
  }
  return out;
}

/** The spell level a hero casts a spell at: its class level, or the domain level of a cleric's domain spell. */
export function spellLevelFor(h: Hero, s: Spell): number | undefined {
  return s.levels[h.classId] ?? domainSpells(h)[s.id];
}

/** The spells a hero can prepare (prepared casters) or cast (spontaneous casters) at one spell level. */
export function repertoire(h: Hero, level: number): string[] {
  const sp = spellsOf(h);
  if (!sp) return [];
  if (sp.mode === 'spontaneous') return level === 0 ? [...(h.build.cantrips ?? [])] : [...(h.build.spellsKnown?.[levelKey(level)] ?? [])];
  if (level === 0) return cantripOptions(h.classId, h.build.opposition ?? []);
  if (sp.book) return [...new Set([...(h.build.spellbook ?? []), ...(h.learned ?? [])])].filter((id) => byId(id)?.levels[h.classId] === level);
  const own = allSpells.filter((x) => x.detail === 'full' && x.levels[h.classId] === level).map((x) => x.id);
  const domain = Object.entries(domainSpells(h)).filter(([, l]) => l === level).map(([id]) => id);
  return [...new Set([...own, ...domain])];
}

/** A specialist wizard's spell of an opposition school: it takes two slots of its level to prepare. */
export const opposed = (h: Hero, id: string): boolean => (h.build.opposition ?? []).includes(byId(id)?.school ?? '');

/** Slots a prepared spell takes: two for a spell of an opposition school, else one. */
export const slotCost = (h: Hero, id: string): number => (opposed(h, id) ? 2 : 1);

/** The slots a prepared caster fills after a rest, by spell level: level 0 for cantrips, then the levels it casts. */
export function preparedSlots(h: Hero): Record<string, PreparedSlots> {
  const sp = spellsOf(h);
  if (sp?.mode !== 'prepared') return {};
  const out: Record<string, PreparedSlots> = {};
  const extra = sp.domainSlot ?? sp.schoolSlot ?? 0;
  for (const [l, n] of Object.entries(spellSlots(h))) {
    const level = Number(l);
    if (level === 0) { out[l] = { base: cantripCount(heroSheet(h).cls, h.level), extra: 0, eligible: [] }; continue; }
    let eligible: string[] = [];
    if (sp.domainSlot) eligible = Object.entries(domainSpells(h)).filter(([, x]) => x === level).map(([id]) => id);
    else if (sp.schoolSlot && h.build.school && h.build.school !== 'universalist') {
      eligible = repertoire(h, level).filter((id) => byId(id)?.school === h.build.school);
    }
    out[l] = { base: n, extra: extra && eligible.length ? extra : 0, eligible };
  }
  return out;
}

/** A spell that does something the game plays (not only a rule note), to fill a preparation left to the game. */
const useful = (id: string) => (byId(id)?.effects ?? []).some((e) => e.type !== 'rule');

/**
 * A preparation that keeps what still fits from `previous` and fills the empty slots, spells with an effect first;
 * the extra slot takes an eligible spell. The game prepares this way for the companion and for a player who does not choose.
 */
export function defaultPlan(h: Hero, previous: SpellPlan = h.prepared ?? {}): SpellPlan {
  const out: SpellPlan = {};
  for (const [l, slot] of Object.entries(preparedSlots(h))) {
    const level = Number(l);
    const reps = repertoire(h, level);
    // opposition spells last: they take two slots
    const order = [...reps.filter((id) => useful(id) && !opposed(h, id)), ...reps.filter((id) => !useful(id) && !opposed(h, id))];
    if (level === 0) {
      const start = [...(previous[l] ?? []), ...(h.build.cantrips ?? [])].filter((id, i, a) => reps.includes(id) && a.indexOf(id) === i);
      out[l] = [...start, ...order.filter((id) => !start.includes(id))].slice(0, slot.base);
      continue;
    }
    const list: string[] = [];
    const kept = (previous[l] ?? []).filter((id) => reps.includes(id));
    const special = slot.extra ? kept.find((id) => slot.eligible.includes(id)) ?? order.find((id) => slot.eligible.includes(id)) : undefined;
    if (special) kept.splice(kept.indexOf(special), kept.includes(special) ? 1 : 0);
    let used = 0;
    for (const id of kept) if (used + slotCost(h, id) <= slot.base) { list.push(id); used += slotCost(h, id); }
    for (let i = 0; used < slot.base && order.length; i++) { list.push(order[i % order.length]!); used++; }
    if (special) list.push(special);
    out[l] = list;
  }
  return out;
}

/** The preparation in force: the one chosen, or the game's for a hero who has not chosen yet. */
export const planOf = (h: Hero): SpellPlan => (casterMode(h) === 'prepared' ? h.prepared ?? defaultPlan(h) : {});

/** What is wrong with a preparation: unknown levels, spells out of the repertoire, more spells than slots. */
export function preparationProblems(h: Hero, plan: SpellPlan): string[] {
  const out: string[] = [];
  const slots = preparedSlots(h);
  for (const [l, ids] of Object.entries(plan)) {
    const slot = slots[l];
    if (!slot) { out.push(`No spells of level ${l} to prepare`); continue; }
    const reps = repertoire(h, Number(l));
    for (const id of ids) if (!reps.includes(id)) out.push(`${byId(id)?.name.en ?? id} cannot be prepared at level ${l}`);
    if (l === '0') {
      if (new Set(ids).size < ids.length) out.push('A cantrip is prepared twice');
      if (ids.length > slot.base) out.push(`Cantrips: ${ids.length} prepared, ${slot.base} slots`);
      continue;
    }
    const usesExtra = slot.extra > 0 && ids.some((id) => slot.eligible.includes(id));
    // a spell of an opposition school takes two slots
    const taken = ids.reduce((n, id) => n + slotCost(h, id), 0);
    if (taken > slot.base + (usesExtra ? slot.extra : 0)) {
      out.push(`Level ${l}: ${ids.length} spells prepared${taken > ids.length ? ` (${taken} slots: an opposition spell takes two)` : ''}, ${slot.base + slot.extra} slots${slot.extra ? ' (one only for a domain or school spell)' : ''}`);
    }
  }
  return out;
}

const remaining = (h: Hero, level: number, id: string) =>
  (planOf(h)[levelKey(level)] ?? []).filter((x) => x === id).length - (h.spellsUsed[`${level}:${id}`] ?? 0);

/** Spells of a level the hero can still cast before the next rest (cantrips: unlimited while it has some). */
export function spellsLeft(h: Hero, level: number): number {
  const mode = casterMode(h);
  if (!mode) return 0;
  if (level === 0) return (mode === 'prepared' ? planOf(h)['0'] ?? [] : h.build.cantrips ?? []).length ? Infinity : 0;
  const used = h.spellsUsed[levelKey(level)] ?? 0;
  if (mode === 'prepared') return Math.max(0, (planOf(h)[levelKey(level)] ?? []).length - used);
  return Math.max(0, (spellSlots(h)[level] ?? 0) - used);
}

/** Clerics: the spell a prepared spell of this level can be lost for (cure spells; inflict spells for an evil cleric). */
export function conversionSpell(h: Hero, level: number): string | null {
  const conv = spellsOf(h)?.spontaneous;
  if (!conv || level < 1) return null;
  const energy = energyOf(h.build) === 'negative' ? conv.negative : energyOf(h.build) === 'positive' ? conv.positive : undefined;
  const id = energy?.[levelKey(level)];
  return id && byId(id)?.detail === 'full' ? id : null;
}

/** The prepared spell given up to cast a converted one: not the domain spell, the last one prepared first. */
function convertible(h: Hero, level: number): string | null {
  const slot = preparedSlots(h)[levelKey(level)];
  const ids = [...new Set(planOf(h)[levelKey(level)] ?? [])].reverse().filter((id) => remaining(h, level, id) > 0);
  return ids.find((id) => !slot?.eligible.includes(id)) ?? null;
}

/** Whether a hero can cast a spell now, at the level it casts it. */
export function canCast(h: Hero, s: Spell, level: number): boolean {
  const mode = casterMode(h);
  if (!mode) return false;
  if (level === 0) return (mode === 'prepared' ? planOf(h)['0'] ?? [] : h.build.cantrips ?? []).includes(s.id);
  if (spellsLeft(h, level) <= 0) return false;
  if (mode === 'spontaneous') return repertoire(h, level).includes(s.id);
  return remaining(h, level, s.id) > 0 || (conversionSpell(h, level) === s.id && convertible(h, level) !== null);
}

/** Uses up the slot of a spell cast (a cantrip uses nothing): a converted cure takes another prepared spell of its level. */
export function spendSpell<H extends Hero>(h: H, s: Spell, level: number): H {
  if (level === 0) return h;
  const used = { ...h.spellsUsed, [levelKey(level)]: (h.spellsUsed[levelKey(level)] ?? 0) + 1 };
  if (casterMode(h) === 'prepared') {
    const id = remaining(h, level, s.id) > 0 ? s.id : convertible(h, level);
    if (id) used[`${level}:${id}`] = (used[`${level}:${id}`] ?? 0) + 1;
    // casting before preparing keeps the preparation of the game until the next rest
    return { ...h, prepared: planOf(h), spellsUsed: used, prepareOpen: false };
  }
  return { ...h, spellsUsed: used };
}

/** Whether the hero can still choose its preparation: once after each rest, before it casts a spell. */
export const canPrepare = (h: Hero): boolean => casterMode(h) === 'prepared' && (h.prepareOpen ?? true);

/** The preparation chosen after a rest: it holds until the next rest. */
export function prepareSpells<H extends Hero>(h: H, plan: SpellPlan): H {
  if (!canPrepare(h)) throw new Error(casterMode(h) === 'prepared' ? 'Spells are prepared once after each rest' : `The ${h.classId} does not prepare spells`);
  const problems = preparationProblems(h, plan);
  if (problems.length) throw new Error(problems.join('; '));
  const clean = Object.fromEntries(Object.entries(plan).map(([l, ids]) => [l, [...ids]]));
  return { ...h, prepared: clean, prepareOpen: false };
}

/**
 * A rest: every slot comes back, and the uses per day (channel energy, the item made in the lobby); a prepared caster
 * keeps its preparation (new slots filled) and may choose again.
 */
export function restSpells<H extends Hero>(h: H): H {
  const rested = { ...h, spellsUsed: {}, channelUsed: 0, powersUsed: {}, craftedToday: false };
  if (casterMode(h) !== 'prepared') return rested;
  return { ...rested, prepared: defaultPlan(rested, planOf(h)), prepareOpen: true };
}
