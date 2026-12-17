/**
 * Seeded dice: with the same seed, browser and server get the same rolls.
 * Every roll also returns the individual dice, because rolls are always shown to the player.
 */

/** Deterministic pseudo-random generator (mulberry32). Returns numbers in [0, 1). */
export function createRng(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export interface DiceExpression {
  count: number;
  sides: number;
  modifier: number;
}

export interface Roll {
  expression: string;
  dice: number[];
  modifier: number;
  total: number;
}

const FORMAT = /^\s*(?:(\d*)d(\d+)\s*)?([+-]\s*\d+|\d+)?\s*$/i;

/** Parses expressions such as "1d4+1", "2d6", "d20", "3", "1d8-1". */
export function parseDice(expression: string): DiceExpression {
  const m = FORMAT.exec(expression);
  const [, count, sides, mod] = m ?? [];
  if (!m || (sides === undefined && mod === undefined) || sides === '0' || count === '0') {
    throw new Error(`Invalid dice expression: "${expression}"`);
  }
  return {
    count: sides === undefined ? 0 : count ? Number(count) : 1,
    sides: sides === undefined ? 0 : Number(sides),
    modifier: mod === undefined ? 0 : Number(mod.replace(/\s+/g, '')),
  };
}

/** Rolls an expression with the given generator. */
export function roll(expression: string, rng: () => number): Roll {
  const e = parseDice(expression);
  const dice = Array.from({ length: e.count }, () => 1 + Math.floor(rng() * e.sides));
  const total = dice.reduce((s, d) => s + d, 0) + e.modifier;
  return { expression, dice, modifier: e.modifier, total };
}

/** Average of an expression (e.g. average monster hp: "1d10+1" -> 6.5; the caller rounds down). */
export function average(expression: string): number {
  const e = parseDice(expression);
  return (e.count * (e.sides + 1)) / 2 + e.modifier;
}
