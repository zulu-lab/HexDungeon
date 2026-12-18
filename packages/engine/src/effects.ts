/**
 * Effects that last: the modifiers of a spell (mage armor, bless, bull's strength) with their values worked out and
 * the rounds left. The hero keeps them between fights (Hero.effects); in a fight they are the fighter's buffs. The
 * stacking rules live here, so the combat screen, the map and the panels add bonuses the same way.
 */
import type { Effect } from './data.ts';

export interface ActiveEffect {
  /** Spell id, or "total-defense" and "charge" for the actions that last until the next turn. */
  source: string;
  /** Modifier effects with their values already worked out. */
  effects: Effect[];
  /** Rounds left; null: until the end of the fight (actions, penalties of a fight). */
  rounds: number | null;
}

/** Sources that end with the fight, whatever their rounds. */
const FIGHT_ONLY = new Set(['total-defense', 'charge']);

/** What a hero keeps when a fight ends: spells with rounds left. */
export const lastingEffects = (list: ActiveEffect[]): ActiveEffect[] =>
  list.filter((b) => !FIGHT_ONLY.has(b.source) && b.rounds !== null && b.rounds > 0).map((b) => structuredClone(b));

/** Runs the effects down by some rounds (time spent exploring); the ones at 0 end. */
export const tickEffects = (list: ActiveEffect[], rounds: number): ActiveEffect[] =>
  list.map((b) => (b.rounds === null ? b : { ...b, rounds: b.rounds - rounds })).filter((b) => b.rounds === null || b.rounds > 0);

/**
 * Sum of the modifiers to a stat. Bonuses of the same type do not stack (the highest counts); dodge, untyped bonuses
 * and penalties add up. Modifiers with a "when" count only in that situation; `exclude` leaves out bonus types.
 */
export function stackModifiers(effects: Effect[], stat: string, situations: string[] = [], exclude: string[] = []): number {
  const best: Record<string, number> = {};
  let sum = 0;
  for (const e of effects) {
    if (e.type !== 'modifier' || e.stat !== stat || (e.when && !situations.includes(String(e.when)))) continue;
    const t = String(e.bonusType ?? 'untyped');
    if (exclude.includes(t)) continue;
    const v = Number(e.value);
    if (t === 'dodge' || t === 'untyped' || t === 'penalty' || v < 0) sum += v;
    else best[t] = Math.max(best[t] ?? 0, v);
  }
  return sum + Object.values(best).reduce((s, v) => s + v, 0);
}

/**
 * Change to the armor class from effects, for a creature that wears armor and a shield worth `worn`. An armor or
 * shield bonus does not stack with the armor or shield worn: mage armor (+4) adds nothing over a chain shirt (+4)
 * and adds 4 to a wizard in robes.
 */
export function acShift(effects: Effect[], worn: { armor: number; shield: number }, situations: string[] = [], exclude: string[] = []): number {
  const other = stackModifiers(effects, 'ac', situations, [...exclude, 'armor', 'shield']);
  const best = (type: string) => Math.max(0, ...effects
    .filter((e) => e.type === 'modifier' && e.stat === 'ac' && e.bonusType === type && (!e.when || situations.includes(String(e.when))))
    .map((e) => Number(e.value)));
  const over = (type: 'armor' | 'shield') => (exclude.includes(type) ? 0 : Math.max(0, best(type) - worn[type]));
  return other + over('armor') + over('shield');
}

/** Text of an effect for the panels: "AC +4 (armor)". */
export function describeModifier(e: Effect): string {
  const v = Number(e.value);
  const stat = String(e.stat) === 'ac' ? 'AC' : String(e.stat);
  return `${stat} ${v >= 0 ? '+' : ''}${v}${e.bonusType && e.bonusType !== 'untyped' ? ` (${String(e.bonusType)})` : ''}`;
}

/** Rounds as the player reads them: "8 rounds", "3 min", "2 h 10 min". */
export function describeRounds(rounds: number | null): string {
  if (rounds === null) return 'this fight';
  if (rounds < 10) return `${rounds} round${rounds === 1 ? '' : 's'}`;
  const min = Math.floor(rounds / 10);
  return min >= 60 ? `${Math.floor(min / 60)} h${min % 60 ? ` ${min % 60} min` : ''}` : `${min} min`;
}
