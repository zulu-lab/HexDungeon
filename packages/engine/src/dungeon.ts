/**
 * The hex dungeon: floors generated from a seed and the event of each cell (docs/motore-e-dati.md, «Mappa del dungeon»).
 * The same seed gives the same floor and the same events in the browser and on the server.
 * Tables (event weights, traps, mishaps, encounter budget) are data in data/dungeon.json.
 */
import { createRng } from './dice.ts';
import { dungeonRules, monsters, type EncounterDifficulty, type Monster } from './data.ts';
import { evaluateFormula } from './formula.ts';
import { hexDistance, hexKey, neighbors, parseHexKey } from './hex.ts';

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
  /** The zone it belongs to (the nearest lair), and how close it is to the lair: 0 at the edge of the zone, 1 next to it. */
  zone: number;
  closeness: number;
}

/**
 * A zone of a floor, like the camp or village of one people: its lair, where its fights are hardest, and the
 * creature types it prefers, in order (the first with creatures for the budget of a fight is used).
 */
export interface Zone {
  id: number;
  lair: string;
  cells: number;
  themes: string[];
}

export interface Floor {
  seed: number;
  depth: number;
  cells: Record<string, Cell>;
  entrance: string;
  stairs: string;
  zones: Zone[];
}

export type EventType = 'encounter' | 'treasure' | 'trap' | 'chance-encounter' | 'mishap';

export type CellEvent =
  // difficulty and CR: fights of the dungeon (a practice fight has none)
  | { type: 'encounter'; creature: string; count: number; difficulty?: EncounterDifficulty; cr?: string; wandering?: boolean }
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
      zone: 0,
      closeness: 0,
    };
  });
  const zones = placeZones(seed, cells, stairs);
  return { seed, depth, cells, entrance: '0,0', stairs, zones };
}

/** Creatures that can appear in the dungeon: full records, not excluded (familiars). */
export const dungeonMonsters = (): Monster[] =>
  monsters.filter((m) => m.detail === 'full' && !dungeonRules.encounter.excludedCreatures.includes(m.id));

/**
 * The zones of a floor (data/dungeon.json encounter.zones), from their own stream of dice so the shape of the floor
 * does not change: lairs spread apart and away from the entrance, each cell in the zone of the nearest lair (steps
 * through the floor), and a theme order for each zone, weighted by how many creatures each type has.
 */
function placeZones(seed: number, cells: Record<string, Cell>, stairs: string): Zone[] {
  const rng = createRng(seedFrom(seed, 'zones'));
  const keys = Object.keys(cells);
  const candidates = keys.filter((k) => k !== '0,0' && k !== stairs);
  const count = Math.max(1, Math.min(candidates.length, evaluateFormula(dungeonRules.encounter.zones.count, {}, rng).value));
  const lairs: string[] = [];
  const hex = (k: string) => parseHexKey(k);
  while (lairs.length < count) {
    // far from the entrance and from the other lairs: weight grows with the cube of the nearest of those distances
    const weights = candidates.filter((k) => !lairs.includes(k)).map((k) => {
      const near = Math.min(hexDistance(hex(k), hex('0,0')), ...lairs.map((l) => hexDistance(hex(k), hex(l))));
      return [k, near ** 3] as const;
    });
    lairs.push(weightedPick(weights, rng));
  }
  // every cell to the nearest lair, walking through the floor (breadth first from all lairs at once)
  const owner = new Map<string, [number, number]>(lairs.map((l, i) => [l, [i, 0]]));
  const queue = [...lairs];
  while (queue.length) {
    const k = queue.shift()!;
    const [z, d] = owner.get(k)!;
    for (const n of neighbors(parseHexKey(k))) {
      const nk = hexKey(n);
      if (cells[nk] && !owner.has(nk)) { owner.set(nk, [z, d + 1]); queue.push(nk); }
    }
  }
  const far = lairs.map((_, i) => Math.max(0, ...[...owner.values()].filter(([z]) => z === i).map(([, d]) => d)));
  for (const k of keys) {
    const [z, d] = owner.get(k)!;
    cells[k]!.zone = z;
    cells[k]!.closeness = far[z] ? Math.round((1 - d / far[z]!) * 100) / 100 : 1;
  }
  const types = new Map<string, number>();
  for (const m of dungeonMonsters()) types.set(m.type ?? 'animal', (types.get(m.type ?? 'animal') ?? 0) + 1);
  return lairs.map((lair, id) => {
    const left = [...types.entries()];
    const themes: string[] = [];
    while (left.length) {
      const t = weightedPick(left, rng);
      themes.push(t);
      left.splice(left.findIndex(([x]) => x === t), 1);
    }
    return { id, lair, cells: [...owner.values()].filter(([z]) => z === id).length, themes };
  });
}

// ---------------------------------------------------------------- encounters

/** The heroes the engine builds a fight for: their levels, and the cells of the fights won on this floor. */
export interface PartyContext {
  levels: number[];
  wins?: string[];
}

/** Average party level (Core Rulebook): the average level, minus 1 for a small party, plus 1 for a large one. */
export function partyLevel(levels: number[]): number {
  const a = dungeonRules.encounter.apl;
  const avg = Math.round(levels.reduce((s, l) => s + l, 0) / Math.max(1, levels.length));
  return avg + (levels.length <= a.smallParty ? a.adjustSmall : levels.length >= a.largeParty ? a.adjustLarge : 0);
}

/** The CR and XP budget of a fight: APL plus the offset of the difficulty; below CR 1 it steps down the list. */
export function encounterBudget(apl: number, difficulty: EncounterDifficulty): { cr: string; xp: number } {
  const e = dungeonRules.encounter;
  const value = apl + e.difficulties.find((d) => d.id === difficulty)!.crOffset;
  const one = e.crXp.findIndex((x) => x.cr === '1');
  const i = value >= 1 ? e.crXp.findIndex((x) => x.cr === String(value)) : one + value - 1;
  const row = e.crXp[i < 0 ? (value >= 1 ? e.crXp.length - 1 : 0) : i]!;
  return { cr: row.cr, xp: row.xp };
}

const ORDER: EncounterDifficulty[] = ['easy', 'average', 'challenging', 'hard', 'epic'];

/**
 * How hard the fight of a cell is (data/dungeon.json encounter.zones): the lair of a zone is hard, and epic only
 * after a series of fights won in that zone; elsewhere the ring of the cell decides, unless a wandering creature
 * makes it hard. A hero alone is often given an easier fight.
 */
function difficultyOf(floor: Floor, cell: Cell, party: PartyContext, rng: () => number): { difficulty: EncounterDifficulty; wandering: boolean } {
  const z = dungeonRules.encounter.zones;
  let difficulty: EncounterDifficulty;
  let wandering = false;
  if (floor.zones[cell.zone]?.lair === cell.key) {
    const won = (party.wins ?? []).filter((k) => floor.cells[k]?.zone === cell.zone).length;
    difficulty = won >= z.climaxAfter ? z.climax : z.lair;
  } else if (rng() * 100 < z.wanderingChance) {
    difficulty = z.wandering;
    wandering = true;
  } else {
    const ring = [...z.rings].reverse().find((r) => cell.closeness >= r.closeness) ?? z.rings[0]!;
    difficulty = weightedPick(Object.entries(ring.weights) as [EncounterDifficulty, number][], rng);
  }
  if (party.levels.length === 1 && difficulty !== z.climax && rng() * 100 < z.soloEasierChance) {
    difficulty = ORDER[Math.max(0, ORDER.indexOf(difficulty) - 1)]!;
  }
  return { difficulty, wandering };
}

/**
 * Creatures for a budget: one kind, from the first theme that has some filling at least minFill of the budget with
 * at most maxCreatures of them; the more of the budget a creature fills, the likelier it is.
 */
function creaturesFor(budget: number, themes: string[], rng: () => number): { creature: string; count: number } {
  const e = dungeonRules.encounter;
  const pool = dungeonMonsters();
  const options = (list: Monster[]) => list.filter((m) => m.xp > 0 && m.xp <= budget).map((m) => {
    const count = Math.min(e.maxCreatures, Math.floor(budget / m.xp));
    return { m, count, fill: (count * m.xp) / budget };
  }).filter((o) => o.fill >= e.minFill);
  for (const theme of [...themes, null]) {
    const found = options(theme === null ? pool : pool.filter((m) => (m.type ?? 'animal') === theme));
    if (found.length) {
      const o = weightedPick(found.map((x) => [x, x.fill] as const), rng);
      return { creature: o.m.id, count: o.count };
    }
  }
  const cheapest = [...pool].sort((a, b) => a.xp - b.xp)[0]!;
  return { creature: cheapest.id, count: 1 };
}

/**
 * The event of a cell: fixed by the run seed, the depth and the cell, so reloading or the server get the same one.
 * The entrance has none: the hero arrives there. Dice of the outcome are rolled later (run.ts).
 */
export function cellEvent(floor: Floor, key: string, runSeed: number, party: PartyContext = { levels: [1] }): CellEvent | null {
  const cell = floor.cells[key];
  if (!cell) throw new Error(`No cell ${key} on floor ${floor.depth}`);
  if (cell.kind === 'entrance') return null;
  const rng = createRng(seedFrom(runSeed, 'event', floor.depth, key));
  const type = weightedPick(Object.entries(dungeonRules.events.weights), rng) as EventType;
  switch (type) {
    case 'encounter': {
      const { difficulty, wandering } = difficultyOf(floor, cell, party, rng);
      const budget = encounterBudget(partyLevel(party.levels), difficulty);
      // a wandering creature can be of any type; the others follow the themes of the zone
      const themes = wandering ? [pick([...new Set(dungeonMonsters().map((m) => m.type ?? 'animal'))].sort(), rng)] : floor.zones[cell.zone]!.themes;
      const { creature, count } = creaturesFor(budget.xp, themes, rng);
      return { type, creature, count, difficulty, cr: budget.cr, ...(wandering ? { wandering: true } : {}) };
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
