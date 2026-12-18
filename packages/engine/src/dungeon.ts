/**
 * The hex dungeon: floors generated from a seed and the event of each cell (docs/motore-e-dati.md, «Mappa del dungeon»).
 * The same seed gives the same floor and the same events in the browser and on the server.
 * Tables (event weights, traps, mishaps, encounter budget) are data in data/dungeon.json.
 */
import { createRng } from './dice.ts';
import { dungeonRules, monsters, type Monster } from './data.ts';
import { evaluateFormula } from './formula.ts';
import { hexKey, neighbors, parseHexKey } from './hex.ts';

/** A 32-bit seed from any parts (FNV-1a over "a/b/c"): one stream of dice per purpose. */
export function seedFrom(...parts: (string | number)[]): number {
  let h = 0x811c9dc5;
  for (const ch of parts.join('/')) {
    h ^= ch.codePointAt(0)!;
    h = Math.imul(h, 0x01000193) >>> 0;
  }
  return h >>> 0;
}

export type CellKind = 'entrance' | 'room' | 'stairs';

export interface Cell {
  /** Hex key "q,r". */
  key: string;
  /** Id shown to the narrator: "f2-c14". Cells are numbered by distance from the entrance. */
  id: string;
  q: number;
  r: number;
  kind: CellKind;
  terrain: string;
  light: string;
  /** Steps from the entrance. */
  distance: number;
}

export interface Floor {
  seed: number;
  depth: number;
  cells: Record<string, Cell>;
  entrance: string;
  stairs: string;
}

export type EventType = 'encounter' | 'treasure' | 'trap' | 'chance-encounter' | 'mishap';

export type CellEvent =
  | { type: 'encounter'; creature: string; count: number }
  | { type: 'treasure' }
  | { type: 'trap'; trap: string }
  | { type: 'chance-encounter'; creature: string; attitude: string }
  | { type: 'mishap'; mishap: string };

const pick = <T>(list: readonly T[], rng: () => number): T => list[Math.floor(rng() * list.length)]!;

/** Picks a key with probability proportional to its weight. */
export function weightedPick<T>(entries: readonly (readonly [T, number])[], rng: () => number): T {
  const total = entries.reduce((s, [, w]) => s + Math.max(0, w), 0);
  if (total <= 0) throw new Error('weightedPick: no positive weight');
  let x = rng() * total;
  for (const [v, w] of entries) {
    x -= Math.max(0, w);
    if (x < 0) return v;
  }
  return entries[entries.length - 1]![0];
}

export const floorSize = (depth: number): number => evaluateFormula(dungeonRules.floor.cells, { depth }).value;

/**
 * Grows a floor from the entrance one hex at a time. A free hex next to few cells is more likely to be added,
 * so the floor is made of winding passages that branch, not of a round blob. The stairs go in a cell far from the
 * entrance, found by exploring.
 */
export function generateFloor(runSeed: number, depth: number): Floor {
  const seed = seedFrom(runSeed, 'floor', depth);
  const rng = createRng(seed);
  const size = floorSize(depth);
  const order: string[] = ['0,0'];
  const taken = new Set(order);
  while (order.length < size) {
    const frontier = new Map<string, number>();
    for (const key of order) {
      for (const n of neighbors(parseHexKey(key))) {
        const k = hexKey(n);
        if (taken.has(k) || frontier.has(k)) continue;
        const touching = neighbors(n).filter((x) => taken.has(hexKey(x))).length;
        frontier.set(k, 1 / (touching * touching * touching));
      }
    }
    const next = weightedPick([...frontier.entries()], rng);
    order.push(next);
    taken.add(next);
  }

  // distances from the entrance (breadth first, neighbours in a fixed order)
  const distance = new Map<string, number>([['0,0', 0]]);
  const queue = ['0,0'];
  while (queue.length) {
    const k = queue.shift()!;
    for (const n of neighbors(parseHexKey(k))) {
      const nk = hexKey(n);
      if (taken.has(nk) && !distance.has(nk)) {
        distance.set(nk, distance.get(k)! + 1);
        queue.push(nk);
      }
    }
  }
  const byDistance = [...distance.keys()];
  const far = Math.max(...distance.values());
  const stairs = pick(byDistance.filter((k) => distance.get(k)! >= Math.ceil(far * 0.7)), rng);

  const lights = dungeonRules.cells.lights.map((l) => [l.id, evaluateFormula(l.weight, { depth }).value] as const);
  const cells: Record<string, Cell> = {};
  byDistance.forEach((key, i) => {
    const h = parseHexKey(key);
    cells[key] = {
      key,
      id: `f${depth}-c${String(i + 1).padStart(2, '0')}`,
      q: h.q,
      r: h.r,
      kind: key === '0,0' ? 'entrance' : key === stairs ? 'stairs' : 'room',
      terrain: pick(dungeonRules.cells.terrains, rng),
      light: weightedPick(lights, rng),
      distance: distance.get(key)!,
    };
  });
  return { seed, depth, cells, entrance: '0,0', stairs };
}

/** Full records that can appear on a floor: their `floors` include the depth and they are not excluded (familiars). */
export const monstersForDepth = (depth: number): Monster[] =>
  monsters.filter((m) => m.detail === 'full' && m.floors && m.floors[0] <= depth && depth <= m.floors[1]
    && !dungeonRules.encounter.excludedCreatures.includes(m.id));

/**
 * The event of a cell: fixed by the run seed, the depth and the cell, so reloading or the server get the same one.
 * The entrance has none: the hero arrives there. Dice of the outcome are rolled later (run.ts).
 */
export function cellEvent(floor: Floor, key: string, runSeed: number, partySize = 1): CellEvent | null {
  const cell = floor.cells[key];
  if (!cell) throw new Error(`No cell ${key} on floor ${floor.depth}`);
  if (cell.kind === 'entrance') return null;
  const rng = createRng(seedFrom(runSeed, 'event', floor.depth, key));
  const depth = floor.depth;
  const type = weightedPick(Object.entries(dungeonRules.events.weights), rng) as EventType;
  switch (type) {
    case 'encounter': {
      const budget = evaluateFormula(dungeonRules.encounter.xpBudget, { depth, partySize }).value;
      const fitting = monstersForDepth(depth).filter((m) => m.xp <= budget);
      const pool = fitting.length ? fitting : monstersForDepth(depth).sort((a, b) => a.xp - b.xp).slice(0, 1);
      const m = pick(pool, rng);
      const count = Math.max(1, Math.min(dungeonRules.encounter.maxCreatures, Math.floor(budget / m.xp)));
      return { type, creature: m.id, count };
    }
    case 'treasure':
      return { type };
    case 'trap':
      return { type, trap: pick(dungeonRules.traps, rng).id };
    case 'chance-encounter': {
      const c = dungeonRules.chanceEncounters;
      return { type, creature: pick(c.creatures, rng).id, attitude: weightedPick(Object.entries(c.attitudes), rng) };
    }
    case 'mishap':
      return { type, mishap: pick(dungeonRules.mishaps, rng).id };
  }
}
