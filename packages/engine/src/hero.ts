/**
 * The hero in the dungeon: the build from the character sheet plus what changes on the way (level, XP, hit points,
 * coins, items, spells cast today). Every number of the sheet is derived from the build at the hero's level
 * (character.ts), so the map, the combat screen and the sheet read the same rules.
 */
import {
  buildProblems, deriveCharacter, pendingChoices, playProblems, type AbilityScores, type CharacterBuild, type CharacterSheet,
} from './character.ts';
import { dungeonRules, MVP_MAX_LEVEL, rules, type AbilityId, type CompanionTactic } from './data.ts';

export interface Hero {
  name: string;
  classId: string;
  level: number;
  xp: number;
  build: CharacterBuild;
  weapon: string;
  armor: string | null;
  shield: string | null;
  hp: number;
  maxHp: number;
  coinsCp: number;
  /** Item ids, one entry per item (potions are used up). */
  items: string[];
  /** Spells cast since the last rest, by spell level ("1": 2). Cantrips are not counted. */
  spellsUsed: Record<string, number>;
}

/**
 * The AI companion: a hero like the player's, plus the tactical profile it follows in a fight and the personality the
 * narrator gives its lines. It plays only the legal actions of the combat screen (combat.ts).
 */
export interface Companion extends Hero {
  tactic: CompanionTactic;
  personality: string;
}

/** A companion from a build; the profile and personality default to the class's (data/dungeon.json). */
export function createCompanion(build: CharacterBuild, tactic?: CompanionTactic, personality?: string): Companion {
  const cfg = dungeonRules.companion;
  const t = tactic ?? cfg.defaultTactic[build.classId] ?? 'defender';
  if (!cfg.tactics.includes(t)) throw new Error(`Unknown companion profile ${t}`);
  return { ...createHero(build), tactic: t, personality: personality ?? cfg.personalities[0]! };
}

/** XP a hero has on reaching a level of the medium track. */
const xpForLevel = (level: number) => rules.experience.tracks[rules.experience.track]![level - 1] ?? 0;

/** A hero from a build: kit, coins left after the kit and full hit points. Throws if the build cannot play. */
export function createHero(build: CharacterBuild): Hero {
  const problems = playProblems(build);
  if (problems.length) throw new Error(`This hero cannot enter the dungeon: ${problems.join('; ')}`);
  const c = deriveCharacter(build);
  const items = (c.kit?.items ?? []).flatMap((i) => Array<string>(i.quantity).fill(i.id));
  return {
    name: build.name.trim() || 'Hero', classId: build.classId, level: c.level, xp: xpForLevel(c.level), build: structuredClone(build),
    weapon: c.weapon!, armor: c.armor?.id ?? null, shield: c.shield?.id ?? null,
    hp: c.hitPoints, maxHp: c.hitPoints, coinsCp: c.kit?.leftoverCp ?? 0, items, spellsUsed: {},
  };
}

/** The character sheet at the hero's current level. */
export const heroSheet = (h: Hero): CharacterSheet => deriveCharacter({ ...h.build, level: h.level, weapon: h.weapon });

export interface HeroStats {
  ac: number;
  bab: number;
  attackBonus: number;
  /** Weapon damage with the ability bonus, at least 1 on a hit. */
  damage: string;
  perception: number;
  fortitude: number;
  reflex: number;
  will: number;
}

/** The numbers the map uses (traps, mishaps), read from the character sheet. */
export function heroStats(h: Hero): HeroStats {
  const c = heroSheet(h);
  const attack = c.attacks.find((a) => a.weapon === h.weapon && a.mode !== 'thrown') ?? c.attacks[0]!;
  return {
    ac: c.ac,
    bab: c.bab[0]!,
    attackBonus: attack.attack,
    damage: attack.damage,
    perception: c.skills.perception!.total ?? c.modifiers.wis,
    ...c.saves,
  };
}

/** Words for the narrator and the screen: the narrator never sees hit points. */
export function heroCondition(h: Hero): string {
  const r = h.hp / h.maxHp;
  if (h.hp <= 0) return 'fallen';
  if (r >= 1) return 'healthy';
  if (r >= 0.75) return 'scratched';
  if (r >= 0.5) return 'hurt';
  if (r >= 0.25) return 'badly hurt';
  return 'barely standing';
}

/** Adds XP; a new level (up to the MVP cap) gives its hit points and fills them. Its choices stay open (levelUpChoices). */
export function gainXp<H extends Hero>(h: H, xp: number): { hero: H; levelUp: boolean } {
  const track = rules.experience.tracks[rules.experience.track]!;
  const total = h.xp + xp;
  let level = h.level;
  while (level < MVP_MAX_LEVEL && total >= track[level]!) level++;
  if (level === h.level) return { hero: { ...h, xp: total }, levelUp: false };
  const maxHp = heroSheet({ ...h, level }).hitPoints;
  return { hero: { ...h, xp: total, level, maxHp, hp: maxHp }, levelUp: true };
}

// ---------------------------------------------------------------- level-up screen

/** Choices still open at the hero's level: empty feat slots, ability increases, unspent skill ranks. */
export const levelUpChoices = (h: Hero) => pendingChoices({ ...h.build, level: h.level });

export interface LevelChoices {
  feats?: Record<string, string>;
  increases?: Record<string, AbilityId>;
  ranks?: Record<string, number>;
}

/**
 * Applies the choices of the level-up screen. The build must still follow the rules at the hero's level; the hit
 * points follow the new sheet (a Constitution increase or Toughness adds to both the current and the maximum).
 */
export function applyLevelChoices<H extends Hero>(h: H, choices: LevelChoices): H {
  const build: CharacterBuild = {
    ...h.build,
    feats: { ...h.build.feats, ...(choices.feats ?? {}) },
    increases: { ...h.build.increases, ...(choices.increases ?? {}) },
    ranks: { ...h.build.ranks },
  };
  for (const [id, n] of Object.entries(choices.ranks ?? {})) build.ranks[id] = (build.ranks[id] ?? 0) + n;
  // only choices for slots and levels the hero has reached
  const slots = new Set(deriveCharacter({ ...build, level: h.level }).featSlots.map((s) => s.id));
  for (const id of Object.keys(choices.feats ?? {})) if (!slots.has(id)) throw new Error(`No feat slot ${id} at level ${h.level}`);
  for (const l of Object.keys(choices.increases ?? {})) {
    if (!rules.abilityScores.increases.levels.includes(Number(l)) || Number(l) > h.level) throw new Error(`No ability increase at level ${l}`);
  }
  for (const n of Object.values(choices.ranks ?? {})) if (!Number.isInteger(n) || n < 0) throw new Error('Skill ranks are whole numbers');
  const problems = buildProblems({ ...build, level: h.level });
  if (problems.length) throw new Error(problems.join('; '));
  const next = { ...h, build };
  const maxHp = heroSheet(next).hitPoints;
  return { ...next, maxHp, hp: Math.max(1, h.hp + maxHp - h.maxHp) };
}

// ---------------------------------------------------------------- spells per day

const abilityMod = (scores: AbilityScores, a: AbilityId) => Math.floor((scores[a] - 10) / 2);

/** Spells per day by spell level, with the bonus spells of a high ability. Cantrips (level 0) are at will. */
export function spellSlots(h: Hero): Record<number, number> {
  const c = heroSheet(h);
  const sp = c.cls.spells;
  if (!sp) return {};
  const row = sp.perDay[c.level - 1] ?? [];
  const mod = abilityMod(c.abilities, sp.ability);
  const out: Record<number, number> = {};
  row.forEach((n, i) => {
    const level = sp.minLevel + i;
    const bonus = level >= 1 && mod >= level ? Math.floor((mod - level) / 4) + 1 : 0;
    out[level] = level === 0 ? Infinity : n + bonus;
  });
  return out;
}

/** Spells of a level the hero can still cast before the next rest. */
export const spellsLeft = (h: Hero, level: number): number => (spellSlots(h)[level] ?? 0) - (level === 0 ? 0 : h.spellsUsed[String(level)] ?? 0);
