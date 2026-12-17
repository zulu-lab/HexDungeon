/** Character creation rules (docs/motore-e-dati.md, «Decisioni prese»). */
import { characterClass, rules, type AbilityId } from './data.ts';

export type AbilityScores = Record<AbilityId, number>;

export const abilityModifier = (score: number): number => Math.floor((score - 10) / 2);

/** Point-buy cost of a set of scores (before racial modifiers). Throws if a score is out of range. */
export function pointBuyCost(scores: AbilityScores): number {
  const g = rules.abilityScores.generation;
  let total = 0;
  for (const [id, value] of Object.entries(scores)) {
    const cost = g.costs[String(value)];
    if (cost === undefined || value < g.minScore || value > g.maxScore) {
      throw new Error(`Score outside the point buy: ${id} = ${value}`);
    }
    total += cost;
  }
  return total;
}

export function isValidPointBuy(scores: AbilityScores): boolean {
  try {
    return pointBuyCost(scores) <= rules.abilityScores.generation.points;
  } catch {
    return false;
  }
}

/** Hit points at a level: maximum hit die at 1st, then hitDie/2 + 1 per level, plus Con; at least 1 per level. */
export function hitPoints(classId: string, level: number, constitution: number): number {
  const hd = characterClass(classId).hitDie;
  const conMod = abilityModifier(constitution);
  let hp = Math.max(1, hd + conMod);
  for (let l = 2; l <= level; l++) hp += Math.max(1, hd / 2 + 1 + conMod);
  return hp;
}
