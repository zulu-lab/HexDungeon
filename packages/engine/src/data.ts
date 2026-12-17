/**
 * Typed access to the game data in data/. The types cover only the fields the engine uses:
 * extend them when a rule needs more.
 */
import rulesJson from '../../../data/character/rules.json' with { type: 'json' };
import classesJson from '../../../data/character/classes.json' with { type: 'json' };
import racesJson from '../../../data/character/races.json' with { type: 'json' };
import spellsJson from '../../../data/character/spells.json' with { type: 'json' };

export type AbilityId = 'str' | 'dex' | 'con' | 'int' | 'wis' | 'cha';
/** English name plus the Italian one (null until translated). */
export type Name = { en: string; it: string | null };

export interface Rules {
  abilityScores: {
    generation: { points: number; minScore: number; maxScore: number; costs: Record<string, number> };
    increases: { levels: number[]; value: number };
  };
  feats: { levels: number[] };
}

export interface ClassTableRow {
  level: number;
  bab: number[];
  fortitude: number;
  reflex: number;
  will: number;
  special: string[];
}

export interface CharacterClass {
  id: string;
  name: Name;
  hitDie: number;
  skillRanks: number;
  classSkills: string[];
  table: ClassTableRow[];
  source: string;
}

export interface RaceTrait {
  id: string;
  name: Name;
  effects?: { type: string; spells?: string[]; [field: string]: unknown }[];
}

export interface Race {
  id: string;
  name: Name;
  abilityScores: Partial<Record<AbilityId, number>>;
  size: string;
  speed: number;
  traits: RaceTrait[];
  source: string;
}

/** An effect expressed with a primitive (docs/motore-e-dati.md). Fields depend on the type. */
export interface Effect {
  type: string;
  [field: string]: unknown;
}

export interface Spell {
  id: string;
  name: Name;
  school: string;
  levels: Record<string, number>;
  entry: 'index' | 'complete';
  source: string;
  /** Complete entries only: */
  castingTime?: string;
  components?: string[];
  range?: { type: string; base?: number; perLevel?: number };
  duration?: { unit: string; value?: number; perLevel?: boolean };
  savingThrow?: { type: 'fortitude' | 'reflex' | 'will'; outcome: string; harmless?: boolean } | null;
  spellResistance?: boolean;
  effects?: Effect[];
  text?: string;
}

export const rules = rulesJson as unknown as Rules;
export const classes = classesJson as unknown as CharacterClass[];
export const races = racesJson as unknown as Race[];
export const spells = (spellsJson as unknown as { spells: Spell[] }).spells;

/** The 4 MVP classes (docs/piano.md). */
export const MVP_CLASSES = ['fighter', 'rogue', 'cleric', 'wizard'] as const;
export const MVP_MAX_LEVEL = 4;

function find<T extends { id: string }>(list: T[], id: string, what: string): T {
  const item = list.find((x) => x.id === id);
  if (!item) throw new Error(`Unknown ${what}: ${id}`);
  return item;
}

export const characterClass = (id: string): CharacterClass => find(classes, id, 'class');
export const race = (id: string): Race => find(races, id, 'race');
export const spell = (id: string): Spell => find(spells, id, 'spell');

/** Spells with a complete entry that a class can cast at the given spell level. */
export function playableSpells(classId: string, level: number): Spell[] {
  return spells.filter((s) => s.entry === 'complete' && s.levels[classId] === level);
}
