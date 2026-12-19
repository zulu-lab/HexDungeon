/**
 * Cleric domain powers and wizard school powers (data/domains.json, data/arcane-schools.json). A power with effects is
 * written as a spell is (range, targets, duration, effects) plus ability, activation and uses: the combat screen casts
 * it the way it casts a spell, and a passive one puts its modifiers on the sheet and its rules into the engine. A power
 * without effects is text only: the sheet shows it in grey.
 */
import { arcaneSchools, domains, type Effect, type Name, type Spell } from './data.ts';
import { evaluateFormula } from './formula.ts';

export interface Power {
  id: string;
  name: Name;
  level: number;
  text: string;
  /** sp: spell-like (cast defensively next to a foe); su: supernatural; ex: extraordinary. */
  ability?: 'sp' | 'su' | 'ex';
  activation?: 'standard' | 'free' | 'passive';
  /** Times per day, a formula (level, wisMod, intMod...). */
  uses?: string | number;
  range?: Spell['range'];
  targets?: Spell['targets'];
  duration?: Spell['duration'];
  savingThrow?: Spell['savingThrow'];
  school?: string;
  effects?: Effect[];
}

/** A power a hero holds, and where it comes from. */
export interface HeldPower {
  power: Power;
  /** "domain:healing" or "school:evocation". */
  source: string;
  /** The key of its daily uses ("domain:healing/rebuke-death"). */
  key: string;
  /** The ability its DC and attacks lean on: Wis for clerics, Int for wizards. */
  ability: 'wis' | 'int';
}

interface BuildLike { classId: string; domains?: string[]; school?: string | null }

/** Every power of the build's domains and school, the ones of a higher level included (see powersOf for the ones held). */
export function allPowersOf(b: BuildLike): HeldPower[] {
  const out: HeldPower[] = [];
  if (b.classId === 'cleric') {
    for (const d of domains.filter((x) => (b.domains ?? []).includes(x.id))) {
      for (const p of (d.powers ?? []) as Power[]) out.push({ power: p, source: `domain:${d.id}`, key: `domain:${d.id}/${p.id}`, ability: 'wis' });
    }
  }
  if (b.classId === 'wizard' && b.school) {
    const s = arcaneSchools.find((x) => x.id === b.school) as { id: string; powers?: Power[] } | undefined;
    for (const p of s?.powers ?? []) out.push({ power: p, source: `school:${s!.id}`, key: `school:${s!.id}/${p.id}`, ability: 'int' });
  }
  return out;
}

/** The powers a hero of this level holds. */
export const powersOf = (b: BuildLike, level: number): HeldPower[] => allPowersOf(b).filter((x) => x.power.level <= level);

/** Rules and primitives of powers that the engine plays (combat.ts, character.ts). */
export const POWER_RULES = new Set(['empowered-cure', 'intense-spells', 'channel-undead-bonus']);
const PASSIVE_STATS = new Set(['initiative', 'speed', 'saves', 'fortitude', 'reflex', 'will', 'bluff', 'diplomacy', 'intimidate']);
const ACTIVE_STATS = new Set(['attack', 'melee-attack', 'saves', 'weapon-damage', 'ac']);
const CONDITIONS = new Set(['dazed', 'sickened', 'staggered', 'shaken', 'blinded']);

/** Whether a power does something in the dungeon today, and how. */
export function powerSupport(p: Power): { works: boolean; how: 'passive' | 'combat' | null } {
  const effects = p.effects ?? [];
  if (!effects.length || !p.activation) return { works: false, how: null };
  const ok = (e: Effect) => {
    if (e.type === 'rule') return POWER_RULES.has(String(e.id));
    if (p.activation === 'passive') return e.type === 'modifier' && PASSIVE_STATS.has(String(e.stat)) && !e.when;
    if (e.type === 'modifier') return ACTIVE_STATS.has(String(e.stat)) && !e.when;
    if (e.type === 'condition') return CONDITIONS.has(String(e.id));
    return e.type === 'damage' || e.type === 'heal';
  };
  if (!effects.every(ok)) return { works: false, how: null };
  return { works: true, how: p.activation === 'passive' ? 'passive' : 'combat' };
}

/** The passive effects of the powers a build holds: modifiers for the sheet, rules for the engine. */
export function passivePowerEffects(b: BuildLike, level: number): { power: string; effect: Effect }[] {
  return powersOf(b, level).filter((x) => x.power.activation === 'passive' && powerSupport(x.power).works)
    .flatMap((x) => (x.power.effects ?? []).map((effect) => ({ power: x.power.id, effect })));
}

/** Uses per day of a power (null: no limit). */
export function powerUses(p: Power, vars: Record<string, number>): number | null {
  if (p.uses === undefined) return null;
  return Math.max(0, evaluateFormula(p.uses, vars).value);
}

/** A power as the spell the combat screen casts: its spell level makes the DC 10 + half the class level + modifier. */
export function powerAsSpell(h: HeldPower): Spell {
  const p = h.power;
  return {
    id: h.key, name: p.name, school: p.school ?? 'universal', levels: {}, detail: 'full', source: 'pf1-core',
    castingTime: 'standard', range: p.range ?? { type: 'touch' }, targets: p.targets, duration: p.duration,
    savingThrow: p.savingThrow ?? null, effects: p.effects ?? [], spellResistance: false,
  } as Spell;
}
