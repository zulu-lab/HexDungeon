/**
 * Hex coordinates for the dungeon map: axial coordinates (q, r) on pointy-top hexes.
 * Every hex is a cell; a cell's key is "q,r".
 */

export interface Hex {
  q: number;
  r: number;
}

/** The six neighbours, clockwise from east. */
export const DIRECTIONS: readonly Hex[] = [
  { q: 1, r: 0 },
  { q: 1, r: -1 },
  { q: 0, r: -1 },
  { q: -1, r: 0 },
  { q: -1, r: 1 },
  { q: 0, r: 1 },
];

export const hexKey = (h: Hex): string => `${h.q},${h.r}`;

export function parseHexKey(key: string): Hex {
  const m = /^(-?\d+),(-?\d+)$/.exec(key);
  if (!m) throw new Error(`Invalid hex key "${key}"`);
  return { q: Number(m[1]), r: Number(m[2]) };
}

export const neighbors = (h: Hex): Hex[] => DIRECTIONS.map((d) => ({ q: h.q + d.q, r: h.r + d.r }));

/** Number of steps between two hexes. */
export function hexDistance(a: Hex, b: Hex): number {
  const dq = a.q - b.q;
  const dr = a.r - b.r;
  return (Math.abs(dq) + Math.abs(dr) + Math.abs(dq + dr)) / 2;
}

export const areAdjacent = (a: Hex, b: Hex): boolean => hexDistance(a, b) === 1;

/** Centre of a pointy-top hex of the given size (centre to corner), for drawing. */
export function hexToPixel(h: Hex, size: number): { x: number; y: number } {
  return { x: size * Math.sqrt(3) * (h.q + h.r / 2), y: size * 1.5 * h.r };
}
