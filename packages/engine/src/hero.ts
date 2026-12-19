/**
 * The hero in the dungeon: the build from the character sheet plus what changes on the way (level, XP, hit points,
 * coins, items, spells cast today). Every number of the sheet is derived from the build at the hero's level
 * (character.ts), so the map, the combat screen and the sheet read the same rules.
 */
import {
  ABILITIES, abilityModifier, buildProblems, deriveCharacter, pendingChoices, playProblems, type AbilityScores, type CharacterBuild, type CharacterSheet,
} from './character.ts';
import { dungeonRules, MVP_MAX_LEVEL, rules, type AbilityId, type CompanionTactic } from './data.ts';
import { acShift, describeModifier, describeRounds, stackModifiers, type ActiveEffect } from './effects.ts';
import { gearEffects, wornMagicItems } from './items.ts';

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
  /**
   * Spells cast since the last rest, by spell level ("1": 2), and for prepared casters by prepared spell too
   * ("1:bless": 1). Cantrips are not counted.
   */
  spellsUsed: Record<string, number>;
  /** Prepared casters: the spells prepared after the last rest, by level (spellcasting.ts); none yet: the game's choice. */
  prepared?: Record<string, string[]>;
  /** Prepared casters: whether the preparation can still be chosen (after a rest, before the first spell cast). */
  prepareOpen?: boolean;
  /** Wizards: spells copied into the spellbook in the lobby (lobby.ts), on top of the free ones of the build. */
  learned?: string[];
  /** Wizards: spells whose copy failed, with the Spellcraft ranks then: they can be tried again with a new rank. */
  copyFailed?: Record<string, number>;
  /** Clerics: channel energy used since the last rest. */
  channelUsed?: number;
  /** Domain and school powers used since the last rest, by key ("domain:fire/fire-bolt": 2). */
  powersUsed?: Record<string, number>;
  /** An item made in the lobby since the last rest (one a day: crafting.json itemsPerDay). */
  craftedToday?: boolean;
  /** Spells that still last (mage armor for hours, bless for minutes): they go into the next fight and run down on the map. */
  effects?: ActiveEffect[];
  /** Temporary hit points that still last (false life), lost first. */
  tempHp?: number;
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
export const xpForLevel = (level: number) => rules.experience.tracks[rules.experience.track]![level - 1] ?? 0;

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
  touchAc: number;
  flatFootedAc: number;
  bab: number;
  attackBonus: number;
  /** Weapon damage with the ability bonus, at least 1 on a hit. */
  damage: string;
  perception: number;
  fortitude: number;
  reflex: number;
  will: number;
  /** The spells that change these numbers, for the panels: "Mage Armor: AC +4 (armor), 3 h 50 min". */
  effects: { source: string; text: string; left: string }[];
}

/** The modifiers of every lasting effect, in one list. */
/** The modifiers on a hero: spells that last plus the magic items worn. */
const effectList = (h: Hero) => [...(h.effects ?? []).flatMap((b) => b.effects), ...gearEffects(h)];

/** The magic items worn as a lasting effect, for the combat screen (they never run out). */
export function gearBuff(h: Hero): ActiveEffect[] {
  const effects = gearEffects(h);
  return effects.length ? [{ source: 'magic-items', effects, rounds: null }] : [];
}

/** Change to an ability modifier from effects (bull's strength +4 Str: +2 to hit and damage). */
export function abilityShift(h: Hero, sheet: CharacterSheet, a: AbilityId): number {
  const delta = stackModifiers(effectList(h), a);
  return delta ? abilityModifier(Math.max(1, sheet.abilities[a] + delta)) - abilityModifier(sheet.abilities[a]) : 0;
}

/**
 * A skill total now (or an ability modifier, for an ability id): the sheet plus the spells that last and the items
 * worn (an ability raised by a spell raises its skills). null for a skill that needs training and has no rank.
 */
export function skillBonus(h: Hero, id: string): number | null {
  const c = heroSheet(h);
  const list = effectList(h);
  if ((ABILITIES as string[]).includes(id)) return c.modifiers[id as AbilityId] + abilityShift(h, c, id as AbilityId);
  const line = c.skills[id];
  if (!line || line.total === null) return null;
  return line.total + abilityShift(h, c, line.ability as AbilityId) + stackModifiers(list, id);
}

/** Armor and shield worn, for the bonuses of spells that do not stack with them. */
/** Bonus types a touch attack ignores: armor, shield and natural armor, and the enhancement of magic armor. */
export const TOUCH_EXCLUDED = ['armor', 'shield', 'natural', 'natural-armor', 'enhancement'];

export const wornAc = (sheet: CharacterSheet) => ({ armor: sheet.armor?.acBonus ?? 0, shield: sheet.shield?.acBonus ?? 0 });

/**
 * The numbers of the hero now: the sheet plus the spells that last (data/spells.json effects). The map uses them for
 * traps and mishaps, the panels show them; the combat screen adds them the same way (combat.ts).
 */
export function heroStats(h: Hero): HeroStats {
  const c = heroSheet(h);
  const list = effectList(h);
  const attack = c.attacks.find((a) => a.weapon === h.weapon && a.mode !== 'thrown') ?? c.attacks[0]!;
  const ranged = attack.mode !== 'melee';
  const dex = abilityShift(h, c, 'dex');
  const str = abilityShift(h, c, 'str');
  const worn = wornAc(c);
  const ac = c.ac + dex + acShift(list, worn);
  const touch = c.touchAc + dex + acShift(list, worn, [], TOUCH_EXCLUDED);
  const flat = c.flatFootedAc + acShift(list, worn, [], ['dodge']);
  const damageBonus = (ranged && attack.mode !== 'thrown' ? 0 : str) + stackModifiers(list, 'weapon-damage') + stackModifiers(list, ranged ? 'ranged-damage' : 'melee-damage');
  const saves = stackModifiers(list, 'saves');
  return {
    ac,
    touchAc: touch,
    flatFootedAc: flat,
    bab: c.bab[0]!,
    attackBonus: attack.attack + (ranged ? dex : str) + stackModifiers(list, 'attack') + stackModifiers(list, ranged ? 'ranged-attack' : 'melee-attack'),
    damage: damageBonus ? addBonus(attack.damage, damageBonus) : attack.damage,
    perception: skillBonus(h, 'perception') ?? c.modifiers.wis,
    fortitude: c.saves.fortitude + saves,
    reflex: c.saves.reflex + saves + dex,
    will: c.saves.will + saves,
    effects: [
      ...(h.effects ?? []).map((b) => ({ source: b.source, text: b.effects.map(describeModifier).join(', '), left: describeRounds(b.rounds) })),
      ...wornMagicItems(h).map((i) => ({ source: i.name, text: i.magic!.effects.map(describeModifier).join(', '), left: 'worn' })),
    ],
  };
}

/** "1d8+3" plus 2 is "1d8+5". */
function addBonus(damage: string, bonus: number): string {
  const m = /^(.*?)([+-]\d+)?$/.exec(damage)!;
  const total = Number(m[2] ?? 0) + bonus;
  return `${m[1]}${total > 0 ? `+${total}` : total < 0 ? total : ''}`;
}

/** Words for the narrator and the screen: the narrator never sees hit points. */
export function heroCondition(h: Hero): string {
  const r = h.hp / h.maxHp;
  if (h.hp <= dungeonRules.combat.deathAt) return 'dead';
  if (h.hp < 0) return 'dying';
  if (h.hp === 0) return 'disabled';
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
  /** Cantrips added to the ones already chosen. */
  cantrips?: string[];
  /** Wizards: spells written in the spellbook. */
  spellbook?: string[];
  /** Spontaneous casters: spells learned, by spell level. */
  spellsKnown?: Record<string, string[]>;
}

/**
 * Applies the choices of the level-up screen. The build must still follow the rules at the hero's level; the hit
 * points follow the new sheet (a Constitution increase or Toughness adds to both the current and the maximum).
 */
export function applyLevelChoices<H extends Hero>(h: H, choices: LevelChoices): H {
  // a choice made is final: open slots and levels can be filled, filled ones are never changed
  for (const id of Object.keys(choices.feats ?? {})) if (h.build.feats[id]) throw new Error(`The feat of slot ${id} is already chosen`);
  for (const l of Object.keys(choices.increases ?? {})) if (h.build.increases[l]) throw new Error(`The ability increase of level ${l} is already chosen`);
  for (const id of choices.cantrips ?? []) if ((h.build.cantrips ?? []).includes(id)) throw new Error(`The cantrip ${id} is already chosen`);
  for (const id of choices.spellbook ?? []) if ([...(h.build.spellbook ?? []), ...(h.learned ?? [])].includes(id)) throw new Error(`${id} is already in the spellbook`);
  for (const [l, ids] of Object.entries(choices.spellsKnown ?? {})) {
    for (const id of ids) if ((h.build.spellsKnown?.[l] ?? []).includes(id)) throw new Error(`${id} is already known`);
  }
  const build: CharacterBuild = {
    ...h.build,
    feats: { ...h.build.feats, ...(choices.feats ?? {}) },
    increases: { ...h.build.increases, ...(choices.increases ?? {}) },
    ranks: { ...h.build.ranks },
    cantrips: [...(h.build.cantrips ?? []), ...(choices.cantrips ?? [])],
    spellbook: [...(h.build.spellbook ?? []), ...(choices.spellbook ?? [])],
    spellsKnown: { ...(h.build.spellsKnown ?? {}) },
  };
  for (const [l, ids] of Object.entries(choices.spellsKnown ?? {})) build.spellsKnown[l] = [...(build.spellsKnown[l] ?? []), ...ids];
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
