/**
 * The combat screen (phase 3, docs/roadmap.md): everyone on one line without a grid, turns by initiative, standard,
 * move and full-round actions, attacks of opportunity, critical hits, spells read from their effect primitives,
 * conditions read from data/conditions.json, and monsters that follow their tactical profile.
 *
 * Every function is pure: a fight is a state, and each action rolls its dice from its own stream
 * (seedFrom(seed, "step", step)), so a replay gives the same rolls. The engine decides; the narrator only tells
 * the outcome afterwards. What the first version leaves out is listed in docs/motore-e-dati.md.
 */
import { abilityModifier, type CharacterSheet } from './character.ts';
import { createRng, roll, type Roll } from './dice.ts';
import {
  condition as conditionById, dungeonRules, item, monster as monsterById, rules, spells as allSpells, type AbilityId, type Effect,
  type Monster, type MonsterAttack, type Spell,
} from './data.ts';
import { seedFrom } from './dungeon.ts';
import { evaluateFormula } from './formula.ts';
import { heroSheet, spellsLeft, type Hero } from './hero.ts';
import type { LogEntry } from './log.ts';

// ---------------------------------------------------------------- state

type SaveType = 'fortitude' | 'reflex' | 'will';

export interface ActiveCondition {
  id: string;
  /** Rounds left, counted down at the start of the creature's turn; null: until the end of the fight. */
  rounds: number | null;
  /** A new save at the start of each turn ends it (hold person). */
  save?: { type: SaveType; dc: number };
}

export interface ActiveBuff {
  source: string;
  /** Modifier effects with their values already worked out. */
  effects: Effect[];
  rounds: number | null;
}

export interface Fighter {
  id: string;
  side: 'hero' | 'foe';
  name: string;
  /** Monster id, for foes. */
  monster?: string;
  /** Position on the line, in hexes. The hero starts at 0, foes on the positive side. */
  pos: number;
  hp: number;
  maxHp: number;
  tempHp: number;
  initiative: number;
  /** Flat-footed until it acts for the first time. */
  acted: boolean;
  aooUsed: boolean;
  conditions: ActiveCondition[];
  buffs: ActiveBuff[];
  out: null | 'dead' | 'fled';
}

/** What the hero still has this turn. */
export interface HeroTurn {
  standard: boolean;
  move: boolean;
  /** Moved this turn (no 5-foot step, no full-round action that needs a fresh turn). */
  moved: boolean;
  stepped: boolean;
}

export interface Combat {
  version: 1;
  seed: number;
  /** Actions and monster turns taken: each one rolls from its own stream. */
  step: number;
  round: number;
  /** Fighter ids by initiative. */
  order: string[];
  current: number;
  fighters: Fighter[];
  turn: HeroTurn;
  log: LogEntry[];
  status: 'active' | 'victory' | 'defeat' | 'escaped';
  xp: number;
  notable: string[];
}

/** A fight goes with the hero, whose spells and potions it uses up. */
export interface Fight {
  combat: Combat;
  hero: Hero;
}

export type HeroAction =
  | { type: 'attack'; target: string; weapon: string; mode: 'melee' | 'ranged' | 'thrown' }
  | { type: 'charge'; target: string }
  | { type: 'advance' }
  | { type: 'retreat' }
  | { type: 'step'; dir: 1 | -1 }
  | { type: 'withdraw' }
  | { type: 'total-defense' }
  | { type: 'potion' }
  | { type: 'cast'; spell: string; target?: string }
  | { type: 'end-turn' };

export interface ActionOption {
  action: HeroAction;
  label: string;
  cost: 'standard' | 'move' | 'full-round' | '5-foot step' | 'free';
  /** Why the option is risky or limited ("provokes attacks of opportunity"). */
  note?: string;
}

const POTION = 'potion-of-cure-light-wounds';
const signed = (n: number) => (n >= 0 ? `+${n}` : `${n}`);
const cfg = () => dungeonRules.combat;

// ---------------------------------------------------------------- rules in data that the engine handles

/** Conditions the combat screen applies with all their rules. */
export const COMBAT_CONDITIONS = new Set([
  'dazed', 'asleep', 'unconscious', 'stunned', 'paralyzed', 'shaken', 'frightened', 'dazzled', 'prone', 'fatigued',
  'blinded', 'sickened', 'staggered', 'flat-footed',
]);
const NO_ACTIONS = new Set(['no-actions', 'helpless', 'unconscious']);
const MODIFIER_STATS = new Set(['ac', 'attack', 'melee-attack', 'saves', 'weapon-damage', 'next-attack', 'str', 'dex', 'speed']);
/** Spell rules that are handled here or change nothing in a fight on the line. */
const HANDLED_RULES = new Set([
  'counters', 'reversed-on-undead', 'immune-for', 'waking', 'ignores-concealment', 'new-save-each-round', 'undead-flee',
  'reveals-invisible', 'immune-if-int-2-or-lower',
]);
/** Immunities that creature traits carry (Bestiary, universal monster rules). */
const TRAIT_IMMUNITIES: Record<string, string[]> = {
  'undead-traits': ['mind-affecting', 'sleep', 'paralysis', 'stun', 'poison', 'disease', 'death', 'fatigue'],
  'construct-traits': ['mind-affecting', 'sleep', 'paralysis', 'stun', 'poison', 'disease', 'death', 'fatigue'],
  'elemental-traits': ['critical-hits', 'precision', 'sleep', 'paralysis', 'stun', 'poison'],
  'ooze-traits': ['mind-affecting', 'critical-hits', 'precision', 'sleep', 'paralysis', 'stun', 'poison'],
  'plant-traits': ['mind-affecting', 'sleep', 'paralysis', 'stun', 'poison'],
};
const CONDITION_IMMUNITY: Record<string, string> = { asleep: 'sleep', paralyzed: 'paralysis', stunned: 'stun', fatigued: 'fatigue' };

// ---------------------------------------------------------------- helpers

const rngFor = (c: Combat) => createRng(seedFrom(c.seed, 'step', c.step));
const d20 = (rng: () => number) => roll('1d20', rng);
const alive = (f: Fighter) => f.out === null;
const foesOf = (c: Combat, f: Fighter) => c.fighters.filter((x) => x.side !== f.side && alive(x));
const dist = (a: Fighter, b: Fighter) => Math.abs(a.pos - b.pos);
const has = (f: Fighter, id: string) => f.conditions.some((x) => x.id === id);
const mon = (f: Fighter): Monster | null => (f.monster ? monsterById(f.monster) : null);
const hitDice = (m: Monster) => Number(/^(\d+)d/.exec(m.hp?.dice ?? '1d8')?.[1] ?? 1);

function conditionRules(f: Fighter): Set<string> {
  const out = new Set<string>();
  for (const c of f.conditions) for (const e of conditionById(c.id).effects) if (e.type === 'rule') out.add(String(e.id));
  return out;
}
const canAct = (f: Fighter) => alive(f) && ![...conditionRules(f)].some((r) => NO_ACTIONS.has(r));
const losesDex = (f: Fighter) => !f.acted || [...conditionRules(f)].some((r) => r === 'loses-dex-to-ac' || r === 'helpless');

function immunities(f: Fighter): Set<string> {
  const m = mon(f);
  const out = new Set<string>();
  for (const i of m?.immunities ?? []) {
    out.add(i.split(':')[0]!);
    for (const x of TRAIT_IMMUNITIES[i] ?? []) out.add(x);
  }
  return out;
}

/**
 * Sum of the modifiers to a stat from conditions and spells. Bonuses of the same type do not stack (the highest
 * counts); dodge, untyped bonuses and penalties add up. Modifiers with a "when" count only in that situation.
 */
function modifier(f: Fighter, stat: string, situations: string[] = [], exclude: string[] = []): number {
  const effects = [
    ...f.conditions.flatMap((c) => conditionById(c.id).effects),
    ...f.buffs.flatMap((b) => b.effects),
  ].filter((e) => e.type === 'modifier' && e.stat === stat && (!e.when || situations.includes(String(e.when)))
    && !exclude.includes(String(e.bonusType ?? 'untyped')));
  const best: Record<string, number> = {};
  let sum = 0;
  for (const e of effects) {
    const v = Number(e.value);
    const t = String(e.bonusType ?? 'untyped');
    if (t === 'dodge' || t === 'untyped' || t === 'penalty' || v < 0) sum += v;
    else best[t] = Math.max(best[t] ?? 0, v);
  }
  return sum + Object.values(best).reduce((s, v) => s + v, 0);
}

/** Change to an ability modifier from ability bonuses and penalties (bull's strength, ray of enfeeblement, fatigue). */
function abilityShift(f: Fighter, a: AbilityId, sheet: CharacterSheet | null): number {
  const base = sheet ? sheet.abilities[a] : mon(f)?.abilityScores?.[a];
  if (base === null || base === undefined) return 0;
  const delta = modifier(f, a);
  return abilityModifier(Math.max(1, base + delta)) - abilityModifier(base);
}

/**
 * Armor class against an attack. A creature denied its Dex bonus (flat-footed, stunned, blinded) loses Dex and
 * dodge bonuses; a helpless one counts Dex 0. Touch attacks ignore armor, shield and natural armor.
 */
function armorClass(f: Fighter, hero: Hero, kind: 'melee' | 'ranged', touch: boolean): number {
  const noDex = losesDex(f);
  let ac: number;
  if (f.side === 'hero') {
    const s = heroSheet(hero);
    ac = noDex ? (touch ? s.touchAc - (s.ac - s.flatFootedAc) : s.flatFootedAc) : touch ? s.touchAc : s.ac;
    if (!noDex) ac += abilityShift(f, 'dex', s);
  } else {
    const a = mon(f)!.ac!;
    ac = noDex ? (touch ? a.touch - (a.normal - a.flatFooted) : a.flatFooted) : touch ? a.touch : a.normal;
    if (!noDex) ac += abilityShift(f, 'dex', null);
  }
  if ([...conditionRules(f)].includes('helpless')) ac -= 5;
  const exclude = [...(touch ? ['armor', 'shield', 'natural'] : []), ...(noDex ? ['dodge'] : [])];
  return ac + modifier(f, 'ac', [kind === 'melee' ? 'vs-melee' : 'vs-ranged'], exclude);
}

function saveBonus(f: Fighter, hero: Hero, type: SaveType): number {
  const sheet = f.side === 'hero' ? heroSheet(hero) : null;
  const base = sheet ? sheet.saves[type] : mon(f)!.saves![type];
  const shift = type === 'reflex' ? abilityShift(f, 'dex', sheet) : 0;
  return base + shift + modifier(f, 'saves');
}

function speedOf(f: Fighter, hero: Hero): number {
  const base = f.side === 'hero' ? heroSheet(hero).speed : Math.max(...Object.values(mon(f)!.speed ?? { land: 6 }), 1);
  return Math.max(1, base + Math.floor(modifier(f, 'speed') / 5));
}

/** Melee reach in hexes: the longest reach of its attacks, else its size's reach. */
function reachOf(f: Fighter): number {
  const m = mon(f);
  if (!m) return 1;
  const own = Math.max(0, ...(m.attacks ?? []).map((a) => a.reach ?? 0));
  return own || rules.sizes[m.size ?? 'medium']?.reach.tall || 1;
}

const meleeAttacks = (m: Monster) => (m.attacks ?? []).filter((a) => a.type === 'melee' || a.type === 'melee-touch' || a.type === 'swarm');
const rangedAttacks = (m: Monster) => (m.attacks ?? []).filter((a) => a.type === 'ranged' || a.type === 'ranged-touch');

function threatens(f: Fighter, target: Fighter): boolean {
  if (!canAct(f) || !f.acted) return false;
  const m = mon(f);
  if (m && !meleeAttacks(m).length) return false;
  return dist(f, target) <= reachOf(f);
}

function log(c: Combat, text: string, rolls?: Roll[]) {
  c.log.push(rolls && rolls.length ? { text, rolls } : { text });
  // whoever dropped to 0 hit points in what this line tells falls right after it
  for (const f of c.fighters) {
    if (f.out === 'dead' && !c.log.some((l) => l.text === `${f.name} falls`)) c.log.push({ text: `${f.name} falls` });
  }
}

// ---------------------------------------------------------------- damage

interface DamageRoll { total: number; rolls: Roll[] }

function rollExpr(expr: string | number, rng: () => number, vars: Record<string, number> = {}): DamageRoll {
  const r = evaluateFormula(expr, vars, rng);
  return { total: r.value, rolls: r.rolls };
}

/** Damage reduction left after the weapon's damage types: "5/bludgeoning" stops 5 unless the weapon bludgeons. */
function damageReduction(f: Fighter, types: string[]): number {
  const dr = mon(f)?.damageReduction;
  if (!dr) return 0;
  const [amount, bypass] = dr.split('/');
  const keys = (bypass ?? '-').split(' or ').map((x) => x.trim());
  if (keys.some((k) => types.includes(k))) return 0;
  return Number(amount);
}

/** Deals damage after immunities, resistances, damage reduction and temporary hit points. Returns what was dealt. */
function hurt(c: Combat, target: Fighter, amount: number, type: string, opts: { weapon?: string[] } = {}): number {
  const imm = immunities(target);
  if (imm.has(type) || (opts.weapon && imm.has('weapon-damage'))) {
    log(c, `${target.name} is immune to ${opts.weapon ? 'weapon damage' : type}`);
    return 0;
  }
  let dealt = amount;
  const resist = mon(target)?.resistances?.[type] ?? 0;
  if (resist) dealt = Math.max(0, dealt - resist);
  if (opts.weapon) {
    const dr = damageReduction(target, opts.weapon);
    if (dr) { dealt = Math.max(0, dealt - dr); log(c, `${target.name}'s damage reduction stops ${Math.min(dr, amount)}`); }
  }
  const absorbed = Math.min(target.tempHp, dealt);
  target.tempHp -= absorbed;
  target.hp -= dealt - absorbed;
  if (dealt > 0 && has(target, 'asleep')) {
    target.conditions = target.conditions.filter((x) => x.id !== 'asleep');
    log(c, `${target.name} wakes up`);
  }
  if (target.hp <= 0 && alive(target)) target.out = 'dead';
  return dealt;
}

// ---------------------------------------------------------------- attacks

interface AttackSpec {
  name: string;
  bonus: number;
  /** Damage expression ("1d8+4"), a fixed amount or null. */
  damage: string | number | null;
  damageTypes: string[];
  critical: { from: number; x: number };
  kind: 'melee' | 'ranged';
  touch: boolean;
  weapon: boolean;
  extra?: { dice: string; damageType: string }[];
  /** Sneak attack dice, when the target is denied its Dex bonus. */
  sneak?: string;
  /** Flat bonus to weapon damage (divine favor). */
  damageBonus?: number;
}

function attack(c: Combat, hero: Hero, att: Fighter, target: Fighter, a: AttackSpec, rng: () => number): boolean {
  const ac = armorClass(target, hero, a.kind, a.touch);
  let bonus = a.bonus + modifier(att, 'attack') + (a.kind === 'melee' ? modifier(att, 'melee-attack') : 0);
  const next = att.buffs.find((b) => b.effects.some((e) => e.stat === 'next-attack'));
  if (next) {
    bonus += Number(next.effects.find((e) => e.stat === 'next-attack')!.value);
    att.buffs = att.buffs.filter((b) => b !== next);
  }
  if (a.kind === 'melee' && [...conditionRules(target)].includes('helpless')) bonus += 4;
  const r = d20(rng);
  const total = r.total + bonus;
  const nat = r.dice[0]!;
  const vs = `${r.total}${signed(bonus)} = ${total} vs AC ${ac}`;
  if (nat === 1 || (nat !== 20 && total < ac)) {
    log(c, `${att.name}: ${a.name} misses ${target.name} (${vs})`, [r]);
    return false;
  }
  // blinded attackers miss half the time (total concealment)
  if (has(att, 'blinded')) {
    const miss = roll('1d100', rng);
    if (miss.total <= 50) { log(c, `${att.name}: ${a.name} would hit, but cannot see ${target.name} (${miss.total} on d100, 50% miss chance)`, [r, miss]); return false; }
  }
  let mult = 1;
  const rolls: Roll[] = [r];
  if (nat >= a.critical.from && !immunities(target).has('critical-hits')) {
    const confirm = d20(rng);
    rolls.push(confirm);
    if (confirm.dice[0] !== 1 && (confirm.dice[0] === 20 || confirm.total + bonus >= ac)) { mult = a.critical.x; c.notable.push(`${att.name} landed a critical hit`); }
  }
  if (a.damage === null) {
    log(c, `${att.name}: ${a.name} hits ${target.name} (${vs})`, rolls);
    return true;
  }
  let dmg = 0;
  for (let i = 0; i < mult; i++) {
    const d = rollExpr(a.damage, rng);
    rolls.push(...d.rolls);
    dmg += d.total;
  }
  dmg += (a.damageBonus ?? 0) * mult;
  if (a.weapon) dmg = Math.max(1, dmg);
  if (a.sneak && losesDex(target) && !immunities(target).has('precision')) {
    const s = rollExpr(a.sneak, rng);
    rolls.push(...s.rolls);
    dmg += s.total;
    log(c, `Sneak attack: +${s.total}`);
  }
  const type = a.damageTypes[0] ?? 'untyped';
  const dealt = hurt(c, target, dmg, type, a.weapon ? { weapon: a.damageTypes } : {});
  log(c, `${att.name}: ${a.name} ${mult > 1 ? 'critically ' : ''}hits ${target.name} (${vs}) for ${dealt}`, rolls);
  for (const x of a.extra ?? []) {
    if (!alive(target)) break;
    const e = rollExpr(x.dice, rng);
    const more = hurt(c, target, e.total, x.damageType);
    log(c, `plus ${more} ${x.damageType}`, e.rolls);
  }
  return true;
}

/** The hero's attack with a weapon line of the sheet. */
function heroAttackSpec(hero: Hero, f: Fighter, weapon: string, mode: 'melee' | 'ranged' | 'thrown', distance: number): AttackSpec {
  const sheet = heroSheet(hero);
  const line = sheet.attacks.find((x) => x.weapon === weapon && x.mode === mode)!;
  const w = item(weapon);
  const ranged = mode !== 'melee';
  const increments = ranged && line.rangeIncrement ? Math.max(0, Math.ceil(distance / line.rangeIncrement) - 1) : 0;
  const strShift = abilityShift(f, 'str', sheet);
  const dexShift = abilityShift(f, 'dex', sheet);
  const sneak = sheet.cls.features.find((x) => x.id === 'sneak-attack');
  const sneakDice = sneak?.values ? Object.entries(sneak.values as Record<string, string>).filter(([l]) => Number(l) <= hero.level).pop()?.[1] : undefined;
  return {
    name: w.name.en.toLowerCase(),
    bonus: line.attack - 2 * increments + (ranged ? dexShift : strShift),
    damage: line.damage + (ranged && mode !== 'thrown' ? '' : strShift ? signed(strShift) : ''),
    damageTypes: w.damageType ?? ['bludgeoning'],
    critical: line.critical,
    kind: ranged ? 'ranged' : 'melee',
    touch: false,
    weapon: true,
    damageBonus: modifier(f, 'weapon-damage'),
    ...(sneakDice && (!ranged || distance <= 6) ? { sneak: sneakDice } : {}),
  };
}

function monsterAttackSpec(m: Monster, f: Fighter, a: MonsterAttack): AttackSpec {
  const ranged = a.type === 'ranged' || a.type === 'ranged-touch';
  return {
    name: a.name,
    bonus: (a.bonus ?? 0) + (ranged ? abilityShift(f, 'dex', null) : abilityShift(f, 'str', null)),
    damage: typeof a.damage === 'string' ? a.damage.replace(/\s+/g, '') : a.damage,
    damageTypes: a.damageType ? [a.damageType] : ['bludgeoning'],
    critical: a.critical ?? { from: 20, x: 2 },
    kind: ranged ? 'ranged' : 'melee',
    touch: a.type.endsWith('touch'),
    weapon: !a.type.endsWith('touch'),
    damageBonus: modifier(f, 'weapon-damage'),
    ...(a.extraDamage ? { extra: a.extraDamage } : {}),
  };
}

/** Swarms deal their damage to anyone in their space, without an attack roll. */
function swarmDamage(c: Combat, f: Fighter, target: Fighter, a: MonsterAttack, rng: () => number) {
  if (a.damage === null) return;
  const d = rollExpr(a.damage, rng);
  const dealt = hurt(c, target, Math.max(1, d.total), a.damageType ?? 'untyped');
  log(c, `${f.name}: the swarm deals ${dealt} to ${target.name}`, d.rolls);
}

/** Attacks of opportunity against a creature that moves away, casts or shoots next to its foes. */
function provoke(c: Combat, hero: Hero, mover: Fighter, why: string, rng: () => number) {
  for (const f of foesOf(c, mover)) {
    if (!alive(mover) || f.aooUsed || !threatens(f, mover)) continue;
    f.aooUsed = true;
    log(c, `${mover.name} ${why}: attack of opportunity from ${f.name}`);
    if (f.side === 'hero') {
      const sheet = heroSheet(hero);
      const melee = sheet.attacks.find((x) => x.weapon === hero.weapon && x.mode === 'melee') ?? sheet.attacks.find((x) => x.mode === 'melee');
      if (melee) attack(c, hero, f, mover, heroAttackSpec(hero, f, melee.weapon, 'melee', dist(f, mover)), rng);
    } else {
      const a = meleeAttacks(mon(f)!)[0]!;
      if (a.type === 'swarm') swarmDamage(c, f, mover, a, rng);
      else attack(c, hero, f, mover, monsterAttackSpec(mon(f)!, f, a), rng);
    }
  }
}

// ---------------------------------------------------------------- movement on the line

/** Moves up to `hexes` towards (dir +1 means towards higher positions); enemies block the way. Returns hexes moved. */
function moveOnLine(c: Combat, f: Fighter, dir: 1 | -1, hexes: number): number {
  let target = f.pos + dir * hexes;
  for (const e of foesOf(c, f)) {
    const ahead = (e.pos - f.pos) * dir > 0;
    if (ahead) target = dir > 0 ? Math.min(target, e.pos - 1) : Math.max(target, e.pos + 1);
  }
  const moved = Math.abs(target - f.pos);
  if ((target - f.pos) * dir < 0) return 0;
  f.pos = target;
  return moved;
}

const towards = (f: Fighter, g: Fighter): 1 | -1 => (g.pos >= f.pos ? 1 : -1);
const nearest = (c: Combat, f: Fighter) => foesOf(c, f).sort((a, b) => dist(f, a) - dist(f, b))[0];

// ---------------------------------------------------------------- start

export interface FoeGroup { creature: string; count: number }

/** Starts a fight: foes at a distance from the seed, initiative rolled for everyone. */
export function startCombat(seed: number, hero: Hero, groups: FoeGroup[]): Combat {
  const c: Combat = {
    version: 1, seed, step: 0, round: 1, order: [], current: 0, fighters: [],
    turn: { standard: true, move: true, moved: false, stepped: false }, log: [], status: 'active', xp: 0, notable: [],
  };
  const rng = rngFor(c);
  c.step++;
  const sheet = heroSheet(hero);
  const heroF: Fighter = {
    id: 'hero', side: 'hero', name: hero.name, pos: 0, hp: hero.hp, maxHp: hero.maxHp, tempHp: 0,
    initiative: 0, acted: false, aooUsed: false, conditions: [], buffs: [], out: null,
  };
  c.fighters.push(heroF);
  const shooters = groups.every((g) => ['archer', 'cowardly-archer'].includes(monsterById(g.creature).tactic ?? ''));
  const start = evaluateFormula(shooters ? cfg().rangedStartDistance : cfg().startDistance, {}, rng);
  log(c, `The foes are ${start.value} hexes away`, start.rolls);
  let n = 0;
  for (const g of groups) {
    const m = monsterById(g.creature);
    for (let i = 1; i <= g.count; i++) {
      n++;
      c.fighters.push({
        id: `foe-${n}`, side: 'foe', monster: m.id, name: g.count > 1 ? `${m.name.en} ${i}` : m.name.en, pos: start.value,
        hp: m.hp!.average, maxHp: m.hp!.average, tempHp: 0, initiative: 0, acted: false, aooUsed: false, conditions: [], buffs: [], out: null,
      });
    }
  }
  for (const f of c.fighters) {
    const bonus = f.side === 'hero' ? sheet.initiative : mon(f)!.initiative ?? 0;
    const r = d20(rng);
    f.initiative = r.total + bonus;
    log(c, `Initiative: ${f.name} ${r.total}${signed(bonus)} = ${f.initiative}`, [r]);
  }
  // ties: higher bonus first, then the hero
  const bonusOf = (f: Fighter) => (f.side === 'hero' ? sheet.initiative + 0.5 : mon(f)!.initiative ?? 0);
  c.order = [...c.fighters].sort((a, b) => b.initiative - a.initiative || bonusOf(b) - bonusOf(a)).map((f) => f.id);
  return c;
}

/** Starts the fight and plays the foes that act before the hero. */
export function beginFight(seed: number, hero: Hero, groups: FoeGroup[]): Fight {
  const fight = { combat: startCombat(seed, hero, groups), hero };
  return advance(fight, true);
}

// ---------------------------------------------------------------- turns

const fighter = (c: Combat, id: string) => c.fighters.find((f) => f.id === id)!;
const heroOf = (c: Combat) => fighter(c, 'hero');

/** Start of a creature's turn: conditions and spells run down, new saves, total defense and charge end. */
function beginTurn(c: Combat, f: Fighter, hero: Hero, rng: () => number) {
  f.acted = true;
  f.aooUsed = false;
  f.buffs = f.buffs.filter((b) => b.source !== 'total-defense' && b.source !== 'charge');
  for (const b of f.buffs) if (b.rounds !== null) b.rounds--;
  f.buffs = f.buffs.filter((b) => b.rounds === null || b.rounds > 0);
  for (const x of f.conditions) {
    if (x.save) {
      const r = d20(rng);
      const bonus = saveBonus(f, hero, x.save.type);
      const ok = r.total + bonus >= x.save.dc;
      log(c, `${f.name} tries to shake off ${x.id}: ${x.save.type} ${r.total}${signed(bonus)} = ${r.total + bonus} vs DC ${x.save.dc}${ok ? ', free' : ''}`, [r]);
      if (ok) x.rounds = 0;
    }
    if (x.rounds !== null && x.rounds > 0) x.rounds--;
  }
  const ended = f.conditions.filter((x) => x.rounds === 0);
  f.conditions = f.conditions.filter((x) => x.rounds !== 0);
  for (const x of ended) log(c, `${f.name} is no longer ${x.id}`);
}

function checkEnd(c: Combat) {
  const hero = heroOf(c);
  if (!alive(hero)) { c.status = 'defeat'; return; }
  if (!c.fighters.some((f) => f.side === 'foe' && alive(f))) {
    c.status = 'victory';
    c.xp = c.fighters.filter((f) => f.side === 'foe').reduce((s, f) => s + mon(f)!.xp, 0);
    log(c, `Victory: ${c.xp} XP`);
  }
}

function nextTurn(c: Combat) {
  c.current++;
  if (c.current >= c.order.length) {
    c.current = 0;
    c.round++;
    if (c.round > cfg().maxRounds) {
      for (const f of c.fighters) if (f.side === 'foe' && alive(f)) f.out = 'fled';
      log(c, 'The fight drags on: the foes withdraw');
      checkEnd(c);
      return;
    }
    log(c, `Round ${c.round}`);
  }
}

/** Plays monster turns until the hero can act or the fight ends. `first`: the fight just began. */
function advance(fight: Fight, first = false): Fight {
  const c = structuredClone(fight.combat);
  const hero = fight.hero;
  if (first) log(c, 'Round 1');
  else nextTurn(c);
  for (let guard = 0; guard < 500 && c.status === 'active'; guard++) {
    const f = fighter(c, c.order[c.current]!);
    if (!alive(f)) { nextTurn(c); continue; }
    const rng = rngFor(c);
    c.step++;
    beginTurn(c, f, hero, rng);
    if (f.side === 'hero') {
      if (!canAct(f)) {
        log(c, `${f.name} cannot act (${f.conditions.map((x) => x.id).join(', ')})`);
        nextTurn(c);
        continue;
      }
      const staggered = [...conditionRules(f)].includes('single-action');
      c.turn = { standard: true, move: !staggered, moved: false, stepped: false };
      return { combat: c, hero: { ...hero, hp: Math.max(0, f.hp) } };
    }
    if (!canAct(f)) log(c, `${f.name} cannot act (${f.conditions.map((x) => x.id).join(', ')})`);
    else monsterTurn(c, f, hero, rng);
    checkEnd(c);
    if (c.status !== 'active') break;
    nextTurn(c);
  }
  return { combat: c, hero: { ...hero, hp: Math.max(0, heroOf(c).hp) } };
}

// ---------------------------------------------------------------- monsters

/** A monster's turn from its tactical profile (data/tactics.json), turned into rules. */
function monsterTurn(c: Combat, f: Fighter, hero: Hero, rng: () => number) {
  const m = mon(f)!;
  const target = nearest(c, f);
  if (!target) return;
  const tactic = m.tactic ?? 'aggressive';
  const ratio = f.hp / f.maxHp;
  const alone = c.fighters.filter((x) => x.side === f.side && alive(x)).length === 1;
  const flees = has(f, 'frightened')
    || ((tactic === 'coward' || tactic === 'cowardly-archer') && ratio < 0.25)
    || (tactic === 'predator' && ratio < 0.25)
    || (tactic === 'pack' && alone && ratio < 0.5);
  const away = (towards(f, target) * -1) as 1 | -1;
  const speed = speedOf(f, hero);
  if (flees) {
    // withdraw: the first hex out of a threatened square does not provoke
    const moved = moveOnLine(c, f, away, speed * 2);
    log(c, `${f.name} flees (${moved} hexes)`);
    if (alive(f) && dist(f, target) >= cfg().escapeDistance) { f.out = 'fled'; log(c, `${f.name} escapes`); }
    return;
  }
  const melee = meleeAttacks(m);
  const ranged = rangedAttacks(m);
  const reach = reachOf(f);
  const archer = (tactic === 'archer' || tactic === 'cowardly-archer') && ranged.length > 0;
  if (archer) {
    if (dist(f, target) <= reach && threatens(target, f)) {
      const moved = moveOnLine(c, f, away, speed * 2);
      log(c, `${f.name} withdraws ${moved} hexes`);
      return;
    }
    if (dist(f, target) < 4) {
      const moved = moveOnLine(c, f, away, Math.min(speed, 4 - dist(f, target)));
      if (moved) log(c, `${f.name} backs off ${moved} hexes`);
      return shootAt(c, hero, f, target, ranged.slice(0, 1), rng);
    }
    return shootAt(c, hero, f, target, ranged, rng);
  }
  if (!melee.length) {
    if (ranged.length) return shootAt(c, hero, f, target, ranged, rng);
    log(c, `${f.name} has no way to attack`);
    return;
  }
  if (dist(f, target) <= reach) return fullAttack(c, hero, f, target, melee, rng);
  // charge in a straight line when the target is between 2 hexes and twice its speed away
  const gap = dist(f, target) - reach;
  if (tactic !== 'mindless' && gap >= 1 && dist(f, target) >= 2 && gap <= speed * 2 && !has(f, 'fatigued') && melee[0]!.type !== 'swarm') {
    moveOnLine(c, f, towards(f, target), gap);
    f.buffs.push({ source: 'charge', rounds: null, effects: [{ type: 'modifier', stat: 'ac', value: -2, bonusType: 'penalty' }] });
    log(c, `${f.name} charges`);
    const spec = monsterAttackSpec(m, f, melee[0]!);
    attack(c, hero, f, target, { ...spec, bonus: spec.bonus + 2 }, rng);
    return;
  }
  if (ranged.length && gap > speed) return shootAt(c, hero, f, target, ranged.slice(0, 1), rng);
  const moved = moveOnLine(c, f, towards(f, target), Math.min(speed, gap));
  log(c, `${f.name} moves ${moved} hexes`);
  if (dist(f, target) <= reach) {
    const a = melee[0]!;
    if (a.type === 'swarm') swarmDamage(c, f, target, a, rng);
    else attack(c, hero, f, target, monsterAttackSpec(m, f, a), rng);
  }
}

function fullAttack(c: Combat, hero: Hero, f: Fighter, target: Fighter, attacks: MonsterAttack[], rng: () => number) {
  for (const a of attacks) {
    for (let n = 0; n < (a.count ?? 1); n++) {
      if (!alive(target) || !alive(f)) return;
      if (a.type === 'swarm') swarmDamage(c, f, target, a, rng);
      else attack(c, hero, f, target, monsterAttackSpec(mon(f)!, f, a), rng);
    }
  }
}

function shootAt(c: Combat, hero: Hero, f: Fighter, target: Fighter, attacks: MonsterAttack[], rng: () => number) {
  if (threatens(target, f)) provoke(c, hero, f, 'shoots in melee', rng);
  for (const a of attacks) {
    for (let n = 0; n < (a.count ?? 1); n++) {
      if (!alive(target) || !alive(f)) return;
      const inc = a.rangeIncrement ?? a.maxRange ?? 10;
      const increments = a.rangeIncrement ? Math.max(0, Math.ceil(dist(f, target) / inc) - 1) : 0;
      const spec = monsterAttackSpec(mon(f)!, f, a);
      attack(c, hero, f, target, { ...spec, bonus: spec.bonus - 2 * increments }, rng);
    }
  }
}

// ---------------------------------------------------------------- spells

export interface SpellSupport {
  /** Whether the combat screen can cast it. */
  castable: boolean;
  /** Parts the combat screen leaves out (the spell still works without them). */
  ignored: string[];
  /** Parts it cannot apply yet: the spell is not castable. */
  missing: string[];
}

/** Which parts of a spell the combat screen applies, read from its effect primitives. */
export function spellSupport(s: Spell): SpellSupport {
  const ignored: string[] = [];
  const missing: string[] = [];
  let works = 0;
  const t = s.targets?.type ?? 'creature';
  if (!['self', 'creature', 'creatures', 'area', 'effect', 'area-or-object', 'creature-or-object'].includes(t)) missing.push(`targets ${t}`);
  if (s.targets?.who === 'allies' && s.effects?.some((e) => e.type === 'damage')) missing.push('allies');
  for (const e of s.effects ?? []) {
    if (e.type === 'damage') {
      if (e.repeats) missing.push('damage every round');
      else if (e.attack === 'melee') missing.push('weapon-like attack');
      else works++;
    } else if (e.type === 'heal' || e.type === 'temp-hp') works++;
    else if (e.type === 'modifier') {
      if (e.when) ignored.push(`${e.stat} ${String(e.when)}`);
      else if (!MODIFIER_STATS.has(String(e.stat))) ignored.push(String(e.stat));
      else works++;
    } else if (e.type === 'condition') {
      if (COMBAT_CONDITIONS.has(String(e.id))) works++;
      else missing.push(`condition ${String(e.id)}`);
    } else if (e.type === 'ability-damage') {
      if (e.stat === 'str' || e.stat === 'dex') works++;
      else missing.push(`${String(e.stat)} damage`);
    } else if (e.type === 'immunity') ignored.push(`immunity to ${String(e.stat ?? e.id)}`);
    else if (e.type === 'rule') {
      if (!HANDLED_RULES.has(String(e.id))) missing.push(String(e.id));
    } else missing.push(e.type);
  }
  return { castable: missing.length === 0 && works > 0, ignored, missing };
}

/** A spell is beneficial when it only heals, protects or strengthens: it goes on the hero. */
const beneficial = (s: Spell) => !(s.effects ?? []).some((e) => e.type === 'damage' || e.type === 'condition' || e.type === 'ability-damage'
  || (e.type === 'modifier' && typeof e.value === 'string' && e.value.trim().startsWith('-')));
const healing = (s: Spell) => (s.effects ?? []).some((e) => e.type === 'heal');

function spellRange(s: Spell, level: number): number {
  const r = s.range ?? { type: 'touch' };
  if (r.type === 'personal') return 0;
  if (r.type === 'touch') return 1;
  return r.hexes === undefined ? 1 : evaluateFormula(r.hexes, { level }).value;
}

function passesFilter(filter: string | undefined, f: Fighter): boolean {
  const m = mon(f);
  if (!filter || !m) return true;
  const living = m.type !== 'undead' && m.type !== 'construct';
  const hd = hitDice(m);
  if (filter === 'living' && !living) return false;
  if (filter.startsWith('humanoid') && m.type !== 'humanoid') return false;
  const upTo = /up-to-(\d+)-hd/.exec(filter);
  if (upTo && hd > Number(upTo[1])) return false;
  const below = /below-(\d+)-hd/.exec(filter);
  if (below && hd >= Number(below[1])) return false;
  if (filter.startsWith('living') && !living) return false;
  return true;
}

/** Spells the hero can cast now, with slots left, and whether each needs a target. */
export function castableSpells(fight: Fight): { spell: Spell; level: number; support: SpellSupport }[] {
  const { hero } = fight;
  const sheet = heroSheet(hero);
  if (!sheet.cls.spells) return [];
  return allSpells
    .filter((s) => s.detail === 'full' && s.levels[hero.classId] !== undefined)
    .map((s) => ({ spell: s, level: s.levels[hero.classId]!, support: spellSupport(s) }))
    .filter((x) => x.support.castable && spellsLeft(hero, x.level) > 0)
    .sort((a, b) => a.level - b.level || a.spell.name.en.localeCompare(b.spell.name.en));
}

/** Targets a harmful spell can reach from the hero. */
function spellTargets(c: Combat, s: Spell, level: number): Fighter[] {
  const h = heroOf(c);
  const range = spellRange(s, level);
  const negative = (s.effects ?? []).some((e) => e.type === 'damage' && e.damageType === 'negative-energy');
  return foesOf(c, h).filter((f) => dist(h, f) <= Math.max(range, 1) && passesFilter(s.targets?.filter, f)
    && !(negative && mon(f)?.type === 'undead'));
}

function durationRounds(d: Spell['duration'] | undefined, level: number): number | null {
  if (!d) return null;
  const value = d.value === undefined ? 1 : evaluateFormula(d.value, { level }).value;
  switch (d.unit) {
    case 'rounds': return value;
    case 'minutes': return value * 10;
    case 'hours': return value * 600;
    case 'instantaneous': return null;
    default: return 1;
  }
}

function castSpell(c: Combat, fight: Fight, s: Spell, spellLevel: number, targetId: string | undefined, rng: () => number) {
  const hero = fight.hero;
  const h = heroOf(c);
  const sheet = heroSheet(hero);
  const sp = sheet.cls.spells!;
  const casterLevel = evaluateFormula(sp.casterLevel, { level: hero.level }).value;
  const castMod = sheet.modifiers[sp.ability];
  const dc = 10 + spellLevel + castMod;
  const vars = { level: casterLevel, bab: sheet.bab[0]!, wisMod: sheet.modifiers.wis, intMod: sheet.modifiers.int, chaMod: sheet.modifiers.cha };
  log(c, `${h.name} casts ${s.name.en}`);
  // casting next to a foe: cast defensively (concentration DC 15 + 2 x spell level) instead of provoking
  if (foesOf(c, h).some((f) => threatens(f, h))) {
    const r = d20(rng);
    const bonus = casterLevel + castMod;
    const need = 15 + 2 * spellLevel;
    const ok = r.total + bonus >= need;
    log(c, `Casting defensively: concentration ${r.total}${signed(bonus)} = ${r.total + bonus} vs DC ${need}${ok ? '' : ': the spell is lost'}`, [r]);
    if (!ok) return;
  }
  const time = durationRounds(s.duration, casterLevel);

  if (beneficial(s) && !(healing(s) && targetId)) {
    // on the hero: heal, temporary hit points, modifiers
    const buff: Effect[] = [];
    for (const e of s.effects ?? []) {
      if (e.type === 'heal') {
        const r = rollExpr(`${String(e.dice)}${e.bonus === undefined ? '' : `+${evaluateFormula(e.bonus as string, vars).value}`}`, rng);
        const before = h.hp;
        h.hp = Math.min(h.maxHp, h.hp + r.total);
        log(c, `${h.name} heals ${h.hp - before}`, r.rolls);
      } else if (e.type === 'temp-hp') {
        const base = e.dice ? rollExpr(String(e.dice), rng) : { total: evaluateFormula(e.value as string, vars).value, rolls: [] };
        const bonus = e.bonus === undefined ? 0 : evaluateFormula(e.bonus as string, vars).value;
        h.tempHp = Math.max(h.tempHp, base.total + bonus);
        log(c, `${h.name} gains ${base.total + bonus} temporary hit points`, base.rolls);
      } else if (e.type === 'modifier' && !e.when && MODIFIER_STATS.has(String(e.stat))) {
        buff.push({ ...e, value: evaluateFormula(e.value as string, vars).value });
      }
    }
    if (buff.length) {
      h.buffs.push({ source: s.id, effects: buff, rounds: s.effects?.some((e) => e.stat === 'next-attack') ? 2 : time });
      log(c, `${s.name.en}: ${buff.map((e) => `${String(e.stat)} ${signed(Number(e.value))}`).join(', ')}${time ? ` for ${time} rounds` : ''}`);
    }
    return;
  }

  // harmful: the chosen target first, then others the spell reaches
  const all = spellTargets(c, s, casterLevel);
  const primary = all.find((f) => f.id === targetId) ?? all[0];
  if (!primary) { log(c, 'No target in reach: the spell fizzles'); return; }
  const t = s.targets ?? { type: 'creature' };
  let count = 1;
  if (t.type === 'area' || t.type === 'area-or-object') count = t.count === 'all' ? 99 : evaluateFormula(t.count ?? 1, vars).value;
  if (t.type === 'creatures') count = evaluateFormula(t.max ?? 1, vars).value;
  if (s.id === 'chill-touch') count = 1; // one touch per round on the line
  let targets = [primary, ...all.filter((f) => f !== primary).sort((a, b) => dist(primary, a) - dist(primary, b))].slice(0, count);
  if (t.totalHitDice) {
    let left = t.totalHitDice;
    targets = [...targets].sort((a, b) => hitDice(mon(a)!) - hitDice(mon(b)!)).filter((f) => {
      const hd = hitDice(mon(f)!);
      if (hd > left) return false;
      left -= hd;
      return true;
    });
  }
  for (const target of targets) {
    if (!alive(target)) continue;
    const imm = immunities(target);
    if ((s.descriptors ?? []).some((d) => imm.has(d))) { log(c, `${target.name} is immune to ${s.name.en}`); continue; }
    const sr = mon(target)?.spellResistance;
    if (s.spellResistance && sr) {
      const r = d20(rng);
      const ok = r.total + casterLevel >= sr;
      log(c, `Spell resistance: ${r.total}+${casterLevel} = ${r.total + casterLevel} vs ${sr}${ok ? '' : `: ${target.name} resists`}`, [r]);
      if (!ok) continue;
    }
    let saved: boolean | null = null;
    const save = s.savingThrow && !s.savingThrow.harmless ? s.savingThrow : null;
    const rollSave = () => {
      if (!save || saved !== null) return;
      const r = d20(rng);
      const bonus = saveBonus(target, hero, save.type);
      saved = r.total + bonus >= dc;
      log(c, `${target.name}: ${save.type} save ${r.total}${signed(bonus)} = ${r.total + bonus} vs DC ${dc}${saved ? ', success' : ', failure'}`, [r]);
    };
    let hitOnce = false;
    for (const e of s.effects ?? []) {
      if (!alive(target)) break;
      if (e.type === 'heal') {
        // positive energy harms undead: a melee touch, Will half
        const bonus = sheet.bab[0]! + sheet.modifiers.str;
        if (!attack(c, hero, h, target, { name: s.name.en, bonus, damage: null, damageTypes: [], critical: { from: 20, x: 2 }, kind: 'melee', touch: true, weapon: false }, rng)) break;
        const r = rollExpr(`${String(e.dice)}${e.bonus === undefined ? '' : `+${evaluateFormula(e.bonus as string, vars).value}`}`, rng);
        const r2 = d20(rng);
        const sb = saveBonus(target, hero, 'will');
        const half = r2.total + sb >= dc;
        const dealt = hurt(c, target, half ? Math.floor(r.total / 2) : r.total, 'positive-energy');
        log(c, `${target.name}: will save ${r2.total}${signed(sb)} = ${r2.total + sb} vs DC ${dc}; ${s.name.en} burns it for ${dealt}${half ? ' (half)' : ''}`, [...r.rolls, r2]);
      } else if (e.type === 'damage') {
        if (e.onlyVs && mon(target)?.type !== e.onlyVs) { log(c, `${s.name.en} only harms ${String(e.onlyVs)}`); continue; }
        const instances = e.count === undefined ? 1 : evaluateFormula(e.count as string, vars).value;
        for (let i = 0; i < instances && alive(target); i++) {
          if (e.attack && !e.alwaysHits) {
            const kind = String(e.attack).startsWith('melee') ? 'melee' : 'ranged';
            const bonus = sheet.bab[0]! + (kind === 'melee' ? sheet.modifiers.str : sheet.modifiers.dex);
            const ok = attack(c, hero, h, target, { name: s.name.en, bonus, damage: null, damageTypes: [], critical: { from: 20, x: 2 }, kind, touch: true, weapon: false }, rng);
            if (!ok) continue;
          }
          hitOnce = true;
          const n = e.diceCount === undefined ? 1 : Math.max(1, evaluateFormula(e.diceCount as string, vars).value);
          const sides = /^\d*d(\d+)(.*)$/.exec(String(e.dice));
          const expr = sides ? `${n}d${sides[1]}${sides[2]}` : String(e.dice);
          const bonus = e.bonus === undefined ? 0 : evaluateFormula(e.bonus as string, vars).value;
          const r = rollExpr(expr, rng);
          let amount = r.total + bonus;
          rollSave();
          if (saved && save?.outcome === 'half') amount = Math.floor(amount / 2);
          if (saved && save?.outcome === 'negates') { log(c, `${target.name} shrugs off the damage`); continue; }
          const dealt = hurt(c, target, Math.max(0, amount), String(e.damageType ?? 'untyped'));
          log(c, `${s.name.en} deals ${dealt} ${String(e.damageType ?? '')} damage to ${target.name}${saved && save?.outcome === 'half' ? ' (half)' : ''}`, r.rolls);
        }
      } else if (e.type === 'condition') {
        const id = String(e.id);
        if (e.attack && !hitOnce) {
          const kind = String(e.attack).startsWith('melee') ? 'melee' : 'ranged';
          const bonus = sheet.bab[0]! + (kind === 'melee' ? sheet.modifiers.str : sheet.modifiers.dex);
          if (!attack(c, hero, h, target, { name: s.name.en, bonus, damage: null, damageTypes: [], critical: { from: 20, x: 2 }, kind, touch: true, weapon: false }, rng)) continue;
          hitOnce = true;
        }
        if (CONDITION_IMMUNITY[id] && imm.has(CONDITION_IMMUNITY[id]!)) { log(c, `${target.name} is immune to being ${id}`); continue; }
        rollSave();
        if (e.onlyOnFailedSave && saved) continue;
        if (e.onlyOnSuccessfulSave && !saved) continue;
        if (!e.onlyOnFailedSave && !e.onlyOnSuccessfulSave && saved && save) continue;
        const rounds = durationRounds((e.duration as Spell['duration']) ?? s.duration, casterLevel);
        const again = (s.effects ?? []).some((x) => x.type === 'rule' && x.id === 'new-save-each-round') || e.newSaveEachRound;
        target.conditions = target.conditions.filter((x) => x.id !== id);
        target.conditions.push({ id, rounds, ...(again && save ? { save: { type: save.type, dc } } : {}) });
        log(c, `${target.name} is ${id}${rounds ? ` for ${rounds} rounds` : ''}`);
      } else if (e.type === 'modifier' && !e.when && MODIFIER_STATS.has(String(e.stat))) {
        if (e.attack && !hitOnce) {
          const kind = String(e.attack).startsWith('melee') ? 'melee' : 'ranged';
          const bonus = sheet.bab[0]! + (kind === 'melee' ? sheet.modifiers.str : sheet.modifiers.dex);
          if (!attack(c, hero, h, target, { name: s.name.en, bonus, damage: null, damageTypes: [], critical: { from: 20, x: 2 }, kind, touch: true, weapon: false }, rng)) continue;
          hitOnce = true;
        }
        rollSave();
        const r = evaluateFormula(e.value as string, vars, rng);
        let value = r.value;
        if (saved && save?.outcome === 'half') value = Math.trunc(value / 2);
        if (saved && save?.outcome === 'negates') continue;
        target.buffs.push({ source: s.id, rounds: time, effects: [{ ...e, value }] });
        log(c, `${target.name}: ${String(e.stat)} ${signed(value)}${time ? ` for ${time} rounds` : ''}`, r.rolls);
      } else if (e.type === 'ability-damage') {
        if (e.saveNegates) {
          const r = d20(rng);
          const bonus = saveBonus(target, hero, e.saveNegates as SaveType);
          if (r.total + bonus >= dc) { log(c, `${target.name}: ${String(e.saveNegates)} save ${r.total + bonus} vs DC ${dc}, no ${String(e.stat)} damage`, [r]); continue; }
        }
        const v = evaluateFormula(e.value as string, vars, rng).value;
        target.buffs.push({ source: s.id, rounds: null, effects: [{ type: 'modifier', stat: e.stat, value: -v, bonusType: 'penalty' }] });
        log(c, `${target.name} takes ${v} ${String(e.stat).toUpperCase()} damage`);
      }
    }
  }
}

// ---------------------------------------------------------------- the hero's actions

/** Every action the hero can take now, each with its targets. The screen shows only these. */
export function heroActions(fight: Fight): ActionOption[] {
  const c = fight.combat;
  if (c.status !== 'active' || c.order[c.current] !== 'hero') return [];
  const hero = fight.hero;
  const h = heroOf(c);
  const sheet = heroSheet(hero);
  const t = c.turn;
  const out: ActionOption[] = [];
  const foes = foesOf(c, h);
  const threatened = foes.some((f) => threatens(f, h));
  const speed = speedOf(h, hero);
  const fullRound = t.standard && t.move && !t.moved && !t.stepped;
  if (t.standard) {
    for (const f of foes) {
      for (const a of sheet.attacks) {
        const d = dist(h, f);
        if (a.mode === 'melee' ? d > 1 : !a.rangeIncrement || d > a.rangeIncrement * (a.mode === 'thrown' ? 5 : 10) || d < 1) continue;
        const spec = heroAttackSpec(hero, h, a.weapon, a.mode, d);
        out.push({
          action: { type: 'attack', target: f.id, weapon: a.weapon, mode: a.mode },
          label: `${a.mode === 'thrown' ? 'Throw' : a.mode === 'ranged' ? 'Shoot' : 'Attack'} ${f.name} with the ${spec.name} (${signed(spec.bonus)})`,
          cost: 'standard', ...(a.mode !== 'melee' && threatened ? { note: 'provokes attacks of opportunity' } : {}),
        });
      }
    }
    if (hero.items.includes(POTION) && h.hp < h.maxHp) {
      out.push({ action: { type: 'potion' }, label: 'Drink a potion of cure light wounds', cost: 'standard', ...(threatened ? { note: 'provokes attacks of opportunity' } : {}) });
    }
    out.push({ action: { type: 'total-defense' }, label: 'Total defense (+4 AC until your next turn)', cost: 'standard' });
    for (const x of castableSpells(fight)) {
      const full = x.spell.castingTime === 'full-round';
      if (full && !fullRound) continue;
      const cost = full ? 'full-round' : 'standard';
      const note = [threatened ? 'cast defensively' : '', x.support.ignored.length ? `not applied yet: ${x.support.ignored.join(', ')}` : ''].filter(Boolean).join('; ') || undefined;
      const lvl = x.level === 0 ? 'cantrip' : `level ${x.level}, ${spellsLeft(hero, x.level)} left`;
      const casterLevel = evaluateFormula(sheet.cls.spells!.casterLevel, { level: hero.level }).value;
      if (beneficial(x.spell)) {
        out.push({ action: { type: 'cast', spell: x.spell.id }, label: `Cast ${x.spell.name.en} (${lvl})`, cost, ...(note ? { note } : {}) });
        if (healing(x.spell)) {
          // cure spells harm undead: a melee touch against an undead foe
          for (const f of spellTargets(c, x.spell, casterLevel).filter((f) => mon(f)?.type === 'undead')) {
            out.push({ action: { type: 'cast', spell: x.spell.id, target: f.id }, label: `Cast ${x.spell.name.en} on ${f.name} (${lvl})`, cost, ...(note ? { note } : {}) });
          }
        }
      } else {
        for (const f of spellTargets(c, x.spell, casterLevel)) {
          out.push({ action: { type: 'cast', spell: x.spell.id, target: f.id }, label: `Cast ${x.spell.name.en} at ${f.name} (${lvl})`, cost, ...(note ? { note } : {}) });
        }
      }
    }
  }
  const near = nearest(c, h);
  if ((t.move || t.standard) && !t.stepped && near && dist(h, near) > 1 && !has(h, 'prone')) {
    out.push({ action: { type: 'advance' }, label: `Advance towards ${near.name} (up to ${speed} hexes)`, cost: 'move', ...(threatened ? { note: 'provokes attacks of opportunity' } : {}) });
  }
  if ((t.move || t.standard) && !t.stepped && near) {
    out.push({ action: { type: 'retreat' }, label: `Fall back (up to ${speed} hexes)`, cost: 'move', ...(threatened ? { note: 'provokes attacks of opportunity' } : {}) });
  }
  if (!t.moved && !t.stepped && near) {
    out.push({ action: { type: 'step', dir: (towards(h, near) * -1) as 1 | -1 }, label: 'Step back 1 hex (no attacks of opportunity)', cost: '5-foot step' });
    if (dist(h, near) > 1) out.push({ action: { type: 'step', dir: towards(h, near) }, label: 'Step forward 1 hex', cost: '5-foot step' });
  }
  if (fullRound && near) {
    out.push({ action: { type: 'withdraw' }, label: `Withdraw (up to ${speed * 2} hexes; the first does not provoke)`, cost: 'full-round' });
    const gap = dist(h, near) - 1;
    if (gap >= 1 && dist(h, near) >= 2 && gap <= speed * 2 && !has(h, 'fatigued')) {
      out.push({ action: { type: 'charge', target: near.id }, label: `Charge ${near.name} (+2 attack, -2 AC)`, cost: 'full-round' });
    }
  }
  out.push({ action: { type: 'end-turn' }, label: 'End turn', cost: 'free' });
  return out;
}

const sameAction = (a: HeroAction, b: HeroAction) => JSON.stringify(a) === JSON.stringify(b);

/** Plays one of the hero's actions, then the foes until it is the hero's turn again or the fight ends. */
export function heroAct(fight: Fight, action: HeroAction): Fight {
  if (!heroActions(fight).some((o) => sameAction(o.action, action))) throw new Error(`Not a legal action now: ${JSON.stringify(action)}`);
  const c = structuredClone(fight.combat);
  let hero = structuredClone(fight.hero);
  const h = heroOf(c);
  const rng = rngFor(c);
  c.step++;
  const t = c.turn;
  const useStandard = () => { t.standard = false; };
  const useMove = () => { if (t.move) t.move = false; else t.standard = false; };
  const speed = speedOf(h, hero);
  const near = nearest(c, h);
  switch (action.type) {
    case 'attack': {
      const target = fighter(c, action.target);
      if (action.mode !== 'melee') provoke(c, hero, h, 'shoots next to a foe', rng);
      if (alive(h)) attack(c, hero, h, target, heroAttackSpec(hero, h, action.weapon, action.mode, dist(h, target)), rng);
      useStandard();
      break;
    }
    case 'charge': {
      const target = fighter(c, action.target);
      moveOnLine(c, h, towards(h, target), dist(h, target) - 1);
      log(c, `${h.name} charges ${target.name}`);
      h.buffs.push({ source: 'charge', rounds: null, effects: [{ type: 'modifier', stat: 'ac', value: -2, bonusType: 'penalty' }] });
      const melee = heroSheet(hero).attacks.find((a) => a.weapon === hero.weapon && a.mode === 'melee') ?? heroSheet(hero).attacks.find((a) => a.mode === 'melee')!;
      const spec = heroAttackSpec(hero, h, melee.weapon, 'melee', 1);
      attack(c, hero, h, target, { ...spec, bonus: spec.bonus + 2 }, rng);
      t.standard = false; t.move = false; t.moved = true;
      break;
    }
    case 'advance': {
      const before = h.pos;
      if (foesOf(c, h).some((f) => threatens(f, h))) provoke(c, hero, h, 'moves', rng);
      if (alive(h)) moveOnLine(c, h, towards(h, near!), speed);
      log(c, `${h.name} advances ${Math.abs(h.pos - before)} hexes`);
      useMove(); t.moved = true;
      break;
    }
    case 'retreat': {
      const before = h.pos;
      if (foesOf(c, h).some((f) => threatens(f, h))) provoke(c, hero, h, 'moves away', rng);
      if (alive(h)) moveOnLine(c, h, (towards(h, near!) * -1) as 1 | -1, speed);
      log(c, `${h.name} falls back ${Math.abs(h.pos - before)} hexes`);
      useMove(); t.moved = true;
      break;
    }
    case 'step':
      moveOnLine(c, h, action.dir, 1);
      log(c, `${h.name} takes a 5-foot step`);
      t.stepped = true;
      break;
    case 'withdraw': {
      const before = h.pos;
      const dir = (towards(h, near!) * -1) as 1 | -1;
      moveOnLine(c, h, dir, 1);
      if (speed * 2 > 1) {
        // the first hex does not provoke; leaving a square still threatened does
        if (foesOf(c, h).some((f) => threatens(f, h))) provoke(c, hero, h, 'keeps withdrawing', rng);
        if (alive(h)) moveOnLine(c, h, dir, speed * 2 - 1);
      }
      log(c, `${h.name} withdraws ${Math.abs(h.pos - before)} hexes`);
      t.standard = false; t.move = false; t.moved = true;
      break;
    }
    case 'total-defense':
      h.buffs.push({ source: 'total-defense', rounds: null, effects: [{ type: 'modifier', stat: 'ac', value: 4, bonusType: 'dodge' }] });
      log(c, `${h.name} takes a defensive stance (+4 AC)`);
      useStandard();
      break;
    case 'potion': {
      provoke(c, hero, h, 'drinks a potion', rng);
      const i = hero.items.indexOf(POTION);
      hero = { ...hero, items: hero.items.filter((_, j) => j !== i) };
      if (alive(h)) {
        const r = roll('1d8+1', rng);
        const before = h.hp;
        h.hp = Math.min(h.maxHp, h.hp + r.total);
        log(c, `${h.name} drinks a potion: +${h.hp - before} hp`, [r]);
      }
      useStandard();
      break;
    }
    case 'cast': {
      const s = allSpells.find((x) => x.id === action.spell)!;
      const level = s.levels[hero.classId]!;
      if (level > 0) hero = { ...hero, spellsUsed: { ...hero.spellsUsed, [String(level)]: (hero.spellsUsed[String(level)] ?? 0) + 1 } };
      castSpell(c, { combat: c, hero }, s, level, action.target, rng);
      if (s.castingTime === 'full-round') { t.standard = false; t.move = false; } else useStandard();
      break;
    }
    case 'end-turn':
      t.standard = false; t.move = false;
      break;
  }
  hero = { ...hero, hp: Math.max(0, h.hp) };
  checkEnd(c);
  const leaving = action.type === 'retreat' || action.type === 'withdraw' || action.type === 'step';
  if (c.status === 'active' && leaving && foesOf(c, h).every((f) => dist(h, f) >= cfg().escapeDistance)) {
    c.status = 'escaped';
    log(c, `${h.name} gets away`);
  }
  const done = c.status !== 'active' || (!t.standard && !t.move);
  // nothing left but a 5-foot step: the turn ends by itself
  if (c.status === 'active' && !done) return { combat: c, hero };
  if (c.status !== 'active') return { combat: c, hero };
  const next = advance({ combat: c, hero });
  return { combat: next.combat, hero: { ...next.hero, hp: Math.max(0, heroOf(next.combat).hp) } };
}

// ---------------------------------------------------------------- autopilot (simulations and tests)

/**
 * A simple player, for simulated fights: drinks a potion when badly hurt, casts its strongest damaging spell, attacks in
 * melee, charges or advances. It only ever picks from heroActions, like the real player.
 */
export function autoHeroAction(fight: Fight): HeroAction {
  const options = heroActions(fight);
  const h = heroOf(fight.combat);
  const pick = (p: (o: ActionOption) => boolean) => options.find(p)?.action;
  if (h.hp / h.maxHp < 0.35) {
    const potion = pick((o) => o.action.type === 'potion');
    if (potion) return potion;
  }
  const levelOf = (o: ActionOption) => allSpells.find((x) => x.id === (o.action as { spell: string }).spell)!.levels[fight.hero.classId]!;
  const harmful = options.filter((o) => o.action.type === 'cast' && o.action.target).sort((a, b) => levelOf(b) - levelOf(a));
  const melee = pick((o) => o.action.type === 'attack' && (o.action as { mode: string }).mode === 'melee');
  // spells with a slot first; cantrips when there is nobody to hit in melee, or for a wizard
  if (harmful[0] && (levelOf(harmful[0]) > 0 || !melee || fight.hero.classId === 'wizard')) return harmful[0].action;
  return pick((o) => o.action.type === 'attack' && (o.action as { mode: string }).mode === 'melee')
    ?? pick((o) => o.action.type === 'charge')
    ?? pick((o) => o.action.type === 'advance')
    ?? pick((o) => o.action.type === 'attack')
    ?? { type: 'end-turn' };
}

/** Plays a whole fight with the autopilot. */
export function autoFight(fight: Fight): Fight {
  let f = fight;
  for (let i = 0; i < 2000 && f.combat.status === 'active'; i++) f = heroAct(f, autoHeroAction(f));
  return f;
}
