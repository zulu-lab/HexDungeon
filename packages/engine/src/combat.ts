/**
 * The combat screen (phase 3, docs/roadmap.md): everyone on one line without a grid, turns by initiative, standard,
 * move and full-round actions, attacks of opportunity, critical hits, spells read from their effect primitives,
 * conditions read from data/conditions.json, and monsters that follow their tactical profile.
 *
 * Every function is pure: a fight is a state, and each action rolls its dice from its own stream
 * (seedFrom(seed, "step", step)), so a replay gives the same rolls. The engine decides; the narrator only tells
 * the outcome afterwards. What the first version leaves out is listed in docs/motore-e-dati.md.
 */
import { abilityModifier, energyOf, type CharacterSheet } from './character.ts';
import { createRng, roll, type Roll } from './dice.ts';
import {
  condition as conditionById, dungeonRules, feats as allFeats, item, monster as monsterById, rules, spells as allSpells, type AbilityId, type Effect,
  type Monster, type MonsterAttack, type Spell,
} from './data.ts';
import { seedFrom } from './dungeon.ts';
import { evaluateFormula } from './formula.ts';
import { acShift, lastingEffects, stackModifiers, type ActiveEffect } from './effects.ts';
import { gearBuff, heroSheet, heroStats, TOUCH_EXCLUDED, wornAc, type Companion, type Hero, type HeroStats } from './hero.ts';
import { canCast, spellLevelFor, spellsLeft, spendSpell } from './spellcasting.ts';
import { itemInfo, isItem, type ItemInfo } from './items.ts';
import { passivePowerEffects, powerAsSpell, powersOf, powerSupport, powerUses, type HeldPower } from './powers.ts';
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

/** A spell or action that changes a fighter's numbers for some rounds (effects.ts). */
export type ActiveBuff = ActiveEffect;

export interface Fighter {
  id: string;
  side: 'hero' | 'foe';
  name: string;
  /** Monster id, for foes. */
  monster?: string;
  /** Position on the line, in hexes. The hero starts at 0 (the companion next to it or 1 hex behind), foes on the positive side. */
  pos: number;
  hp: number;
  maxHp: number;
  tempHp: number;
  initiative: number;
  /** The last state the log told of ("down", "disabled", "dead"), so each change is told once. */
  shown?: string;
  /** Flat-footed until it acts for the first time. */
  acted: boolean;
  /** No attack of opportunity left this round (one a round; more with Combat Reflexes, aooCount counts them). */
  aooUsed: boolean;
  aooCount?: number;
  conditions: ActiveCondition[];
  buffs: ActiveBuff[];
  out: null | 'dead' | 'fled';
  /** Uncanny dodge (rogue 4th): never flat-footed. */
  uncanny?: boolean;
  /** Monsters: rounds before the breath weapon is back (0 or less: ready). */
  recharge?: number;
  /** Poisons at work: a save at the start of each turn while they last. */
  afflictions?: Affliction[];
  /** Auras already faced in this fight ("foe-2:stench"): one save per monster and aura. */
  auras?: string[];
}

/** A poison at work: a save each turn, the effects again on a failure, cured after `cure` saves in a row. */
export interface Affliction {
  name: string;
  save: { type: SaveType; dc: number };
  effects: Effect[];
  /** Turns left. */
  left: number;
  cure: number;
  streak: number;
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

/** A fight goes with the heroes, whose spells and potions it uses up: the player's hero and the AI companion. */
export interface Fight {
  combat: Combat;
  hero: Hero;
  companion: Companion | null;
}

/** The heroes of a fight by fighter id: "hero" (the player) and "companion". */
type Party = Record<string, Hero>;
const partyOf = (fight: Fight): Party => (fight.companion ? { hero: fight.hero, companion: fight.companion } : { hero: fight.hero });
/** Back from the party to the fight, with the hit points of the line. */
function fightFrom(c: Combat, party: Party): Fight {
  // hit points, and the spells and temporary hit points that will last after the fight
  const line = (id: string) => {
    const f = fighter(c, id);
    return { hp: Math.max(cfg().deathAt, f.hp), effects: lastingEffects(f.buffs), tempHp: f.tempHp };
  };
  const companion = party.companion ? { ...(party.companion as Companion), ...line('companion') } : null;
  return { combat: c, hero: { ...party.hero!, ...line('hero') }, companion };
}

/** The numbers of a hero of the fight now, with the spells on it (the combat screen's panel). */
export function fighterStats(fight: Fight, id = 'hero'): HeroStats {
  const f = fighter(fight.combat, id);
  return heroStats({ ...partyOf(fight)[id]!, effects: f.buffs });
}

export type HeroAction =
  /** feat: an attack of a feat (cleave, great-cleave: more foes after a hit; rapid-shot: two shots, a full-round action) */
  | { type: 'attack'; target: string; weapon: string; mode: 'melee' | 'ranged' | 'thrown'; feat?: string }
  /** A combat option of a feat (Power Attack, Combat Expertise, Deadly Aim, Arcane Strike): free, until the next turn. */
  | { type: 'option'; feat: string }
  /** Clerics: channel energy, healing the party or harming foes (the undead for positive energy, the living for negative). */
  | { type: 'channel'; aim: 'heal' | 'harm' }
  | { type: 'charge'; target: string }
  | { type: 'advance' }
  | { type: 'retreat' }
  | { type: 'step'; dir: 1 | -1 }
  | { type: 'withdraw' }
  | { type: 'total-defense' }
  /** item: a potion of a spell (potion:bless); none for the potion of cure light wounds of the kit */
  | { type: 'potion'; item?: string }
  /** item: a scroll read instead of a prepared spell (scroll:magic-missile) */
  | { type: 'cast'; spell: string; target?: string; item?: string }
  /** A domain or school power (key: "domain:fire/fire-bolt"), cast as a spell is; free ones last until the next turn. */
  | { type: 'power'; key: string; target?: string }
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

// ---------------------------------------------------------------- feats and class features in a fight

/** The feat effects of a hero (with the choice made for them): rules and situational modifiers that a fight applies. */
const featRules = (h: Hero, id: string) => heroSheet(h).featEffects.filter((x) => x.effect.type === 'rule' && x.effect.id === id);
const featVars = (h: Hero): Record<string, number> => {
  const sheet = heroSheet(h);
  const sp = sheet.cls.spells;
  return {
    level: h.level, bab: sheet.bab[0]!, casterLevel: sp ? evaluateFormula(sp.casterLevel, { level: h.level }).value : 0,
    ...Object.fromEntries(Object.entries(sheet.modifiers).map(([a, v]) => [`${a}Mod`, v])),
  };
};
/** Sum of a hero's feat modifiers to a stat in a situation ("within-6-hexes"), or always on when `when` is null. */
function featBonus(h: Hero, stat: string, when: string | null, choice?: string): number {
  return heroSheet(h).featEffects
    .filter(({ effect: e, choice: c }) => e.type === 'modifier' && e.stat === stat && (when ? e.when === when : !e.when) && (choice === undefined || c === choice))
    .reduce((sum, { effect }) => sum + evaluateFormula(effect.value as string | number, featVars(h)).value, 0);
}

/** The combat options of a hero's feats (Power Attack…): the feat and its rule. */
export const combatOptions = (h: Hero) => featRules(h, 'combat-option').map((x) => ({ feat: x.feat, rule: x.effect }));

/** Clerics: channel energy now (positive or negative), the dice, uses left and the save DC; null without the feature. */
export function channelOf(h: Hero): { energy: 'positive' | 'negative'; dice: string; uses: number; left: number; dc: number } | null {
  const sheet = heroSheet(h);
  const f = sheet.cls.features.find((x) => x.id === 'channel-energy');
  const energy = energyOf(h.build);
  if (!f || !energy || !sheet.features.includes('channel-energy')) return null;
  const vars = featVars(h);
  const dice = Object.entries((f.values ?? {}) as Record<string, string>).filter(([l]) => Number(l) <= h.level).pop()?.[1] ?? '1d6';
  const uses = evaluateFormula(String(f.uses ?? '3 + chaMod'), vars).value
    + featRules(h, 'channel-uses').reduce((n, x) => n + evaluateFormula(x.effect.value as string | number, vars).value, 0);
  const dc = evaluateFormula(String(f.saveDc ?? '10 + floor(level / 2) + chaMod'), vars).value + featBonus(h, 'channel-dc', null);
  return { energy, dice, uses: Math.max(0, uses), left: Math.max(0, uses - (h.channelUsed ?? 0)), dc };
}

/** The rules of a hero's passive powers (Intense Spells, Healer's Blessing, Sun's Blessing). */
const powerRules = (h: Hero, id: string): Effect[] => passivePowerEffects(h.build, h.level)
  .filter((x) => x.effect.type === 'rule' && x.effect.id === id).map((x) => x.effect);
const powerRuleValue = (h: Hero, id: string): number => powerRules(h, id)
  .reduce((n, e) => n + evaluateFormula((e.value ?? 0) as string | number, featVars(h)).value, 0);

/** The domain and school powers a hero can use in a fight, with their uses per day and the ones left (null: no limit). */
export function combatPowersOf(h: Hero): { held: HeldPower; uses: number | null; left: number | null }[] {
  const vars = featVars(h);
  return powersOf(h.build, h.level).filter((x) => powerSupport(x.power).how === 'combat').map((held) => {
    const uses = powerUses(held.power, vars);
    return { held, uses, left: uses === null ? null : Math.max(0, uses - (h.powersUsed?.[held.key] ?? 0)) };
  });
}

/** A monster's channel resistance (defenses "channel-resistance:2"): a bonus on saves against channeled energy. */
function channelResistance(f: Fighter): number {
  const d = (mon(f)?.defenses ?? []).find((x) => x.startsWith('channel-resistance:'));
  return d ? Number(d.split(':')[1]) || 0 : 0;
}

/** Attacks of opportunity a fighter can make in a round: 1, plus Dex modifier with Combat Reflexes. */
function aooPerRound(f: Fighter, party: Party): number {
  const h = f.side === 'hero' ? party[f.id] : undefined;
  if (!h) return 1;
  return 1 + Math.max(0, featRules(h, 'extra-attacks-of-opportunity').reduce((n, x) => n + evaluateFormula(x.effect.value as string | number, featVars(h)).value, 0));
}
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
/** Still in the fight, also when down and dying. */
const inFight = (f: Fighter) => f.out === null;
/** On its feet: a hero below 0 hit points is down (dying or stable) and no longer fights, threatens or blocks. */
const alive = (f: Fighter) => f.out === null && !(f.side === 'hero' && f.hp < 0);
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
/** Denied its Dex bonus: flat-footed before it acts (not with uncanny dodge), or a condition that takes it away. */
const losesDex = (f: Fighter) => (!f.acted && !f.uncanny) || [...conditionRules(f)].some((r) => r === 'loses-dex-to-ac' || r === 'helpless');

/**
 * A hero's racial modifier to a stat against one kind of foe ("vs-orc-or-goblinoid-subtype": hatred,
 * "vs-giant-subtype": defensive training), read from the foe's subtypes.
 */
function raceVs(f: Fighter, party: Party, stat: string, foe: Fighter): number {
  const m = mon(foe);
  if (f.side !== 'hero' || !m) return 0;
  const subtypes = (m as { subtypes?: string[] }).subtypes ?? [];
  let n = 0;
  for (const t of heroSheet(party[f.id]!).race.traits ?? []) {
    for (const e of (t.effects ?? []) as Effect[]) {
      const w = /^vs-(.+)-subtype$/.exec(String(e.when ?? ''));
      if (e.type === 'modifier' && e.stat === stat && w && w[1]!.split('-or-').some((x) => subtypes.includes(x))) n += Number(e.value) || 0;
    }
  }
  return n;
}

/** A hero's racial immunities (elves: sleep). */
function heroImmunities(f: Fighter, party?: Party): string[] {
  if (f.side !== 'hero' || !party?.[f.id]) return [];
  return (heroSheet(party[f.id]!).race.traits ?? []).flatMap((t) => ((t.effects ?? []) as Effect[]).filter((e) => e.type === 'immunity').map((e) => String(e.stat)));
}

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
  return stackModifiers(effectsOn(f), stat, situations, exclude);
}

/** The modifiers on a fighter: its conditions' and its spells'. */
const effectsOn = (f: Fighter): Effect[] => [...f.conditions.flatMap((c) => conditionById(c.id).effects), ...f.buffs.flatMap((b) => b.effects)];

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
function armorClass(f: Fighter, party: Party, kind: 'melee' | 'ranged', touch: boolean, situation?: string): number {
  const noDex = losesDex(f);
  let ac: number;
  let worn = { armor: 0, shield: 0 };
  if (f.side === 'hero') {
    const s = heroSheet(party[f.id]!);
    worn = wornAc(s);
    ac = noDex ? (touch ? s.touchAc - (s.ac - s.flatFootedAc) : s.flatFootedAc) : touch ? s.touchAc : s.ac;
    if (!noDex) ac += abilityShift(f, 'dex', s);
    // feats that count in one situation (Mobility: +4 dodge against attacks of opportunity for moving)
    if (situation && !noDex) ac += featBonus(party[f.id]!, 'ac', situation);
  } else {
    const a = mon(f)!.ac!;
    ac = noDex ? (touch ? a.touch - (a.normal - a.flatFooted) : a.flatFooted) : touch ? a.touch : a.normal;
    if (!noDex) ac += abilityShift(f, 'dex', null);
  }
  if ([...conditionRules(f)].includes('helpless')) ac -= 5;
  const exclude = [...(touch ? TOUCH_EXCLUDED : []), ...(noDex ? ['dodge'] : [])];
  // an armor or shield bonus from a spell counts only over the armor and shield worn (effects.ts)
  return ac + acShift(effectsOn(f), worn, [kind === 'melee' ? 'vs-melee' : 'vs-ranged'], exclude);
}

/**
 * A save bonus. `tags` name the kind of effect ("poison", "fear"): racial bonuses written for it ("vs-fear",
 * "vs-poison-spells-and-spell-like-abilities") and a fighter's bravery (Will against fear) count then.
 */
function saveBonus(f: Fighter, party: Party, type: SaveType, tags: string[] = []): number {
  const sheet = f.side === 'hero' ? heroSheet(party[f.id]!) : null;
  const base = sheet ? sheet.saves[type] : mon(f)!.saves![type];
  const shift = abilityShift(f, type === 'reflex' ? 'dex' : type === 'fortitude' ? 'con' : 'wis', sheet);
  return base + shift + modifier(f, 'saves') + (sheet && tags.length ? situationalSave(sheet, type, tags) : 0);
}

function situationalSave(sheet: CharacterSheet, type: SaveType, tags: string[]): number {
  let n = 0;
  for (const t of sheet.race.traits ?? []) {
    for (const e of (t.effects ?? []) as Effect[]) {
      if (e.type !== 'modifier' || (e.stat !== 'saves' && e.stat !== type) || typeof e.when !== 'string' || !e.when.startsWith('vs-')) continue;
      const words = e.when.slice(3).split('-');
      if (tags.some((x) => words.includes(x))) n += Number(e.value) || 0;
    }
  }
  if (type === 'will' && tags.includes('fear') && sheet.features.includes('bravery')) {
    const values = (sheet.cls.features.find((x) => x.id === 'bravery')?.values ?? {}) as Record<string, number>;
    n += Number(Object.entries(values).filter(([l]) => Number(l) <= sheet.level).pop()?.[1] ?? 0);
  }
  return n;
}

function speedOf(f: Fighter, party: Party): number {
  const base = f.side === 'hero' ? heroSheet(party[f.id]!).speed : Math.max(...Object.values(mon(f)!.speed ?? { land: 6 }), 1);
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

/** What the log tells of a fighter's health: foes fall at 0; heroes are disabled at 0, down below 0, dead at deathAt. */
const healthState = (f: Fighter) => (f.out === 'dead' ? 'dead' : f.side !== 'hero' ? '' : f.hp < 0 ? 'down' : f.hp === 0 ? 'disabled' : '');

function log(c: Combat, text: string, rolls?: Roll[]) {
  c.log.push(rolls && rolls.length ? { text, rolls } : { text });
  announce(c);
}

/** Tells the changes of health since the last line: a hero down, disabled or dead, a foe fallen. */
function announce(c: Combat) {
  for (const f of c.fighters) {
    const now = healthState(f);
    if (now === (f.shown ?? '')) continue;
    f.shown = now;
    if (now === 'dead') c.log.push({ text: f.side === 'hero' ? `${f.name} dies` : `${f.name} falls` });
    else if (now === 'down') c.log.push({ text: `${f.name} falls unconscious (${f.hp} hp)${has(f, 'stable') ? ', stable' : ', dying'}` });
    else if (now === 'disabled') c.log.push({ text: `${f.name} is disabled at 0 hp: one action a turn, and a standard action costs 1 hp` });
  }
}

/**
 * The conditions that follow a hero's hit points (Core Rulebook, with death at deathAt, -10, as a house rule): at 0
 * disabled; below 0 unconscious and dying, or stable once a check or some healing stops the bleeding; dead at deathAt.
 * `healed`: the change came from healing, which stabilizes a hero that stays below 0.
 */
function syncHealth(f: Fighter, healed = false) {
  if (f.side !== 'hero' || f.out !== null) return;
  const keep = (ids: string[]) => { f.conditions = f.conditions.filter((x) => !['dying', 'stable', 'disabled'].includes(x.id) || ids.includes(x.id)); };
  if (f.hp <= cfg().deathAt) {
    f.out = 'dead';
    f.conditions = [];
  } else if (f.hp < 0) {
    const stable = healed || (has(f, 'stable') && !has(f, 'dying'));
    keep([]);
    f.conditions.push({ id: stable ? 'stable' : 'dying', rounds: null });
  } else if (f.hp === 0) {
    keep(['disabled']);
    if (!has(f, 'disabled')) f.conditions.push({ id: 'disabled', rounds: null });
  } else {
    keep([]);
  }
}

/** Healing on a fighter, with the conditions of its new hit points. */
function heal(f: Fighter, amount: number): number {
  const before = f.hp;
  f.hp = Math.min(f.maxHp, f.hp + amount);
  syncHealth(f, true);
  return f.hp - before;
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
  // vulnerability: half again as much damage of that type (an ice mephit to fire)
  if ((mon(target)?.weaknesses ?? []).includes(`vulnerability-to-${type}`)) dealt = Math.floor(dealt * 1.5);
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
  if (target.side === 'hero') {
    // a stable hero hit again starts dying again
    if (dealt > 0 && has(target, 'stable')) target.conditions = target.conditions.filter((x) => x.id !== 'stable');
    syncHealth(target);
  } else if (target.hp <= 0 && inFight(target)) {
    // ferocity: it fights on, staggered, until its hit points fall below minus its Constitution score
    const con = Number(mon(target)?.abilityScores?.con ?? 0);
    if ((mon(target)?.defenses ?? []).includes('ferocity') && target.hp > -con) {
      if (!has(target, 'staggered')) { target.conditions.push({ id: 'staggered', rounds: null }); log(c, `${target.name} fights on in its ferocity`); }
    } else target.out = 'dead';
  }
  return dealt;
}

/** Rounds of a duration ("1d4+1 rounds", "1d6+4 minutes"), dice rolled; null for one without an end in a fight. */
function rollRounds(d: { unit: string; value?: string | number } | undefined, rng: () => number): number | null {
  if (!d) return null;
  const v = d.value === undefined ? 1 : evaluateFormula(d.value, {}, rng).value;
  return d.unit === 'rounds' ? v : d.unit === 'minutes' ? v * 10 : d.unit === 'hours' || d.unit === 'days' ? null : v;
}

/** Ability damage until the end of the fight: Str and Dex count through their modifiers, Con takes hit points away. */
function abilityDamage(c: Combat, party: Party, target: Fighter, stat: string, v: number, source: string) {
  const sheet = target.side === 'hero' ? heroSheet(party[target.id]!) : null;
  const before = abilityShift(target, stat as AbilityId, sheet);
  target.buffs.push({ source, rounds: null, effects: [{ type: 'modifier', stat, value: -v, bonusType: 'penalty' }] });
  log(c, `${target.name} takes ${v} ${stat.toUpperCase()} damage`);
  if (stat === 'con') {
    const lost = (before - abilityShift(target, 'con', sheet)) * (sheet ? sheet.level : hitDice(mon(target)!));
    if (lost > 0) {
      target.maxHp = Math.max(1, target.maxHp - lost);
      target.hp -= lost;
      log(c, `${target.name} loses ${lost} hit points with its Constitution`);
      if (target.side === 'hero') syncHealth(target); else if (target.hp <= 0) target.out = 'dead';
    }
  }
}

/** Effects a monster's poison, aura or breath puts on a fighter (the failed save is already rolled). */
function applyHarm(c: Combat, party: Party, target: Fighter, effects: Effect[], source: string, rng: () => number) {
  for (const e of effects) {
    if (!alive(target) || e.secondary) continue;
    if (e.type === 'condition') {
      const id = String(e.id);
      const imm = new Set([...immunities(target), ...heroImmunities(target, party)]);
      if (CONDITION_IMMUNITY[id] && imm.has(CONDITION_IMMUNITY[id]!)) { log(c, `${target.name} is immune to being ${id}`); continue; }
      const rounds = rollRounds(e.duration as { unit: string; value?: string | number } | undefined, rng);
      target.conditions = target.conditions.filter((x) => x.id !== id);
      target.conditions.push({ id, rounds });
      log(c, `${target.name} is ${id}${rounds ? ` for ${rounds} rounds` : ''}`);
    } else if (e.type === 'ability-damage') {
      abilityDamage(c, party, target, String(e.stat), evaluateFormula(e.value as string | number, {}, rng).value, source);
    } else if (e.type === 'modifier') {
      target.buffs = target.buffs.filter((b) => b.source !== source);
      target.buffs.push({ source, rounds: null, effects: [e] });
      log(c, `${target.name}: ${String(e.stat)} ${signed(Number(e.value))}`);
    }
  }
}

/** A save against a monster's effect, told in the log. */
function saveAgainst(c: Combat, party: Party, f: Fighter, save: { type: SaveType; dc: number }, what: string, rng: () => number, tags: string[] = []): boolean {
  const r = d20(rng);
  const bonus = saveBonus(f, party, save.type, tags);
  const ok = r.total + bonus >= save.dc;
  log(c, `${f.name}: ${save.type} save against ${what} ${r.total}${signed(bonus)} = ${r.total + bonus} vs DC ${save.dc}${ok ? ', success' : ', failure'}`, [r]);
  return ok;
}

/** What a monster's hit carries besides damage: ability damage, poison, paralysis (special "poison", "paralysis"). */
function onMonsterHit(c: Combat, party: Party, att: Fighter, target: Fighter, a: AttackSpec, rng: () => number) {
  const m = mon(att)!;
  for (const x of a.abilityDamage ?? []) {
    if (!alive(target)) return;
    abilityDamage(c, party, target, x.stat, evaluateFormula(x.value, {}, rng).value, `${att.id}:${a.name}`);
  }
  const special = (a.special ?? '').toLowerCase();
  const imm = immunities(target);
  const poison = m.poisons?.[0];
  if (special.includes('poison') && poison && alive(target)) {
    if (imm.has('poison')) log(c, `${target.name} is immune to poison`);
    else {
      const per = poison.frequency?.per === 'round' ? rollRounds(poison.frequency.for, rng) ?? 1 : 1;
      const save = { type: poison.save.type, dc: poison.save.dc };
      const ok = saveAgainst(c, party, target, save, `${m.name.en}'s poison`, rng, ['poison']);
      if (!ok) applyHarm(c, party, target, poison.effects ?? [], `poison:${m.id}`, rng);
      const cure = poison.cure ?? 1;
      if (per > 1 && !(ok && cure <= 1)) {
        target.afflictions = (target.afflictions ?? []).filter((x) => x.name !== m.name.en);
        target.afflictions.push({ name: m.name.en, save, effects: poison.effects ?? [], left: per - 1, cure, streak: ok ? 1 : 0 });
      }
    }
  }
  const para = m.paralysis;
  if (special.includes('paralysis') && para && alive(target)) {
    const race = target.side === 'hero' ? party[target.id]!.build.race : '';
    if (imm.has('paralysis') || (para.immune ?? []).some((x) => x.replace(/ves$/, 'f').replace(/s$/, '') === race)) log(c, `${target.name} is immune to the paralysis`);
    else if (!saveAgainst(c, party, target, para.save, 'paralysis', rng, ['paralysis'])) {
      applyHarm(c, party, target, [{ type: 'condition', id: 'paralyzed', duration: para.duration }], `paralysis:${m.id}`, rng);
    }
  }
}

/** The start of a fighter's turn: poisons at work, the auras of the foes around it. */
function afflictionsAndAuras(c: Combat, f: Fighter, party: Party, rng: () => number) {
  for (const x of [...(f.afflictions ?? [])]) {
    if (!alive(f)) return;
    const ok = saveAgainst(c, party, f, x.save, `${x.name}'s poison`, rng, ['poison']);
    x.streak = ok ? x.streak + 1 : 0;
    if (!ok) applyHarm(c, party, f, x.effects, `poison:${x.name}`, rng);
    x.left--;
    if (x.streak >= x.cure || x.left <= 0) { f.afflictions = f.afflictions!.filter((y) => y !== x); log(c, `The poison in ${f.name} runs its course`); }
  }
  if (f.side !== 'hero') return;
  for (const foe of foesOf(c, f)) {
    for (const a of mon(foe)?.auras ?? []) {
      const key = `${foe.id}:${a.id}`;
      if (!a.effects?.length || !alive(f) || dist(foe, f) > a.radius || (f.auras ?? []).includes(key)) continue;
      f.auras = [...(f.auras ?? []), key];
      const tags = a.descriptors ?? [];
      if (tags.includes('mind-affecting') && immunities(f).has('mind-affecting')) continue;
      if (a.save && saveAgainst(c, party, f, a.save, `${foe.name}'s ${a.id.replace(/-/g, ' ')}`, rng, tags)) continue;
      applyHarm(c, party, f, a.effects, `aura:${key}`, rng);
    }
  }
}

/** A monster's own turn start: its breath weapon recharges, fast healing and regeneration close its wounds. */
function monsterTurnStart(c: Combat, f: Fighter) {
  if (f.recharge !== undefined) f.recharge--;
  const heal = (mon(f)?.defenses ?? []).map((d) => /^(fast-healing|regeneration):(\d+)$/.exec(d)).find(Boolean);
  if (heal && f.hp < f.maxHp && f.hp > 0) {
    const n = Math.min(Number(heal[2]), f.maxHp - f.hp);
    f.hp += n;
    log(c, `${f.name} heals ${n} (${heal[1]!.replace('-', ' ')})`);
  }
  // ferocity: below 0 hit points it bleeds 1 each turn it fights on
  if (f.hp <= 0 && inFight(f)) {
    f.hp -= 1;
    const con = Number(mon(f)?.abilityScores?.con ?? 0);
    if (f.hp <= -con) { f.out = 'dead'; log(c, `${f.name} finally falls`); }
  }
}

/**
 * A breath weapon, when it is ready and a foe is in reach: a cone reaches the two foes nearest in front of it (the
 * MVP's area rule), a line everyone in front of it up to its length. One damage roll, a save for each target.
 */
function breathe(c: Combat, party: Party, f: Fighter, target: Fighter, rng: () => number): boolean {
  const m = mon(f)!;
  const bw = m.breathWeapon;
  if (!bw || (f.recharge ?? 0) > 0) return false;
  const form = bw.forms.find((x) => x.damage !== null) ?? bw.forms[0]!;
  const dir = towards(f, target);
  let hit = foesOf(c, f).filter((x) => (x.pos - f.pos) * dir >= 0 && dist(f, x) <= form.length).sort((a, b) => dist(f, a) - dist(f, b));
  if (form.shape === 'cone') hit = hit.slice(0, 2);
  if (!hit.length) return false;
  const r = form.damage ? rollExpr(form.damage, rng) : { total: 0, rolls: [] };
  log(c, `${f.name} breathes ${form.damageType ?? ''} in a ${form.shape}${form.damage ? ` (${r.total})` : ''}`, r.rolls);
  for (const t of hit) {
    if (!alive(t)) continue;
    const ok = saveAgainst(c, party, t, form.save, 'the breath', rng);
    if (form.damage && !(ok && form.save.onSave === 'negates')) {
      const dealt = hurt(c, t, ok ? Math.floor(r.total / 2) : r.total, form.damageType ?? 'untyped');
      log(c, `${t.name} takes ${dealt}${ok ? ' (half)' : ''}`);
    }
    if (!ok && form.onFail?.length) applyHarm(c, party, t, form.onFail, `breath:${f.id}`, rng);
  }
  f.recharge = rollRounds(bw.recharge, rng) ?? 99;
  return true;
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
  /** Bonus on the roll that confirms a critical hit (Critical Focus). */
  confirm?: number;
  /** The situation of the target's armor class ("provoked-by-moving" for an attack of opportunity on a moving foe). */
  situation?: string;
  /** Monsters: what a hit carries (data "special": poison, paralysis) and the ability damage of a touch (shadow). */
  special?: string;
  abilityDamage?: { stat: AbilityId; value: string | number }[];
}

function attack(c: Combat, party: Party, att: Fighter, target: Fighter, a: AttackSpec, rng: () => number): boolean {
  // racial: defensive training (a dodge bonus, lost with the Dex bonus) and hatred
  const ac = armorClass(target, party, a.kind, a.touch, a.situation) + (losesDex(target) ? 0 : raceVs(target, party, 'ac', att));
  let bonus = a.bonus + modifier(att, 'attack') + modifier(att, a.kind === 'melee' ? 'melee-attack' : 'ranged-attack') + raceVs(att, party, 'attack', target);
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
    if (confirm.dice[0] !== 1 && (confirm.dice[0] === 20 || confirm.total + bonus + (a.confirm ?? 0) >= ac)) { mult = a.critical.x; c.notable.push(`${att.name} landed a critical hit`); }
  }
  if (a.damage === null) {
    log(c, `${att.name}: ${a.name} hits ${target.name} (${vs})`, rolls);
    if (mon(att) && alive(target) && (a.special || a.abilityDamage)) onMonsterHit(c, party, att, target, a, rng);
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
  if (mon(att) && alive(target) && (a.special || a.abilityDamage)) onMonsterHit(c, party, att, target, a, rng);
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
  // Point-Blank Shot: +1 on ranged attack and damage within 6 hexes
  const close = ranged && distance <= 6 ? featBonus(hero, 'ranged-attack-and-damage', 'within-6-hexes') : 0;
  return {
    name: w.name.en.toLowerCase(),
    bonus: line.attack - 2 * increments + (ranged ? dexShift : strShift) + close,
    damage: line.damage + (ranged && mode !== 'thrown' ? '' : strShift ? signed(strShift) : ''),
    damageTypes: w.damageType ?? ['bludgeoning'],
    critical: line.critical,
    kind: ranged ? 'ranged' : 'melee',
    touch: false,
    weapon: true,
    damageBonus: modifier(f, 'weapon-damage') + modifier(f, ranged ? 'ranged-damage' : 'melee-damage') + close,
    confirm: featBonus(hero, 'critical-confirmation', null),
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
    ...(a.special ? { special: a.special } : {}),
    ...(a.abilityDamage ? { abilityDamage: a.abilityDamage } : {}),
  };
}

/** Swarms deal their damage to anyone in their space, without an attack roll. */
function swarmDamage(c: Combat, f: Fighter, target: Fighter, a: MonsterAttack, rng: () => number) {
  if (a.damage === null) return;
  const d = rollExpr(a.damage, rng);
  const dealt = hurt(c, target, Math.max(1, d.total), a.damageType ?? 'untyped');
  log(c, `${f.name}: the swarm deals ${dealt} to ${target.name}`, d.rolls);
}

/** The melee weapon line a hero strikes with: its own weapon, else the first melee one. */
function meleeLine(h: Hero) {
  const sheet = heroSheet(h);
  return sheet.attacks.find((x) => x.weapon === h.weapon && x.mode === 'melee') ?? sheet.attacks.find((x) => x.mode === 'melee');
}

/** Attacks of opportunity against a creature that moves away, casts or shoots next to its foes. */
function provoke(c: Combat, party: Party, mover: Fighter, why: string, rng: () => number, moving = false) {
  const situation = moving ? { situation: 'provoked-by-moving' } : {};
  for (const f of foesOf(c, mover)) {
    if (!alive(mover) || f.aooUsed || !threatens(f, mover)) continue;
    f.aooCount = (f.aooCount ?? 0) + 1;
    f.aooUsed = f.aooCount >= aooPerRound(f, party);
    log(c, `${mover.name} ${why}: attack of opportunity from ${f.name}`);
    if (f.side === 'hero') {
      const member = party[f.id]!;
      const melee = meleeLine(member);
      if (melee) attack(c, party, f, mover, { ...heroAttackSpec(member, f, melee.weapon, 'melee', dist(f, mover)), ...situation }, rng);
    } else {
      const a = meleeAttacks(mon(f)!)[0]!;
      if (a.type === 'swarm') swarmDamage(c, f, mover, a, rng);
      else attack(c, party, f, mover, { ...monsterAttackSpec(mon(f)!, f, a), ...situation }, rng);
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
export function startCombat(seed: number, hero: Hero, groups: FoeGroup[], companion: Companion | null = null): Combat {
  const c: Combat = {
    version: 1, seed, step: 0, round: 1, order: [], current: 0, fighters: [],
    turn: { standard: true, move: true, moved: false, stepped: false }, log: [], status: 'active', xp: 0, notable: [],
  };
  const rng = rngFor(c);
  c.step++;
  const party: Party = companion ? { hero, companion } : { hero };
  const member = (id: string, h: Hero, pos: number): Fighter => ({
    id, side: 'hero', name: h.name, pos, hp: h.hp, maxHp: h.maxHp, tempHp: h.tempHp ?? 0,
    initiative: 0, acted: false, aooUsed: false, conditions: [], buffs: [...structuredClone(h.effects ?? []), ...gearBuff(h)], out: h.hp > cfg().deathAt ? null : 'dead',
    ...(heroSheet(h).features.includes('uncanny-dodge') ? { uncanny: true } : {}),
  });
  c.fighters.push(member('hero', hero, 0));
  // the defender stands next to the hero; the healer and the archer 1 hex behind
  if (companion) c.fighters.push(member('companion', companion, companion.tactic === 'defender' ? 0 : -1));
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
        hp: m.hp!.average, maxHp: m.hp!.average, tempHp: 0, initiative: 0, acted: false, aooUsed: false, buffs: [], out: null,
        conditions: (m.permanentConditions ?? []).map((id) => ({ id, rounds: null })),
      });
    }
  }
  const bonusOf = (f: Fighter) => (f.side === 'hero' ? heroSheet(party[f.id]!).initiative : mon(f)!.initiative ?? 0);
  for (const f of c.fighters) {
    if (!alive(f)) continue;
    const r = d20(rng);
    f.initiative = r.total + bonusOf(f);
    log(c, `Initiative: ${f.name} ${r.total}${signed(bonusOf(f))} = ${f.initiative}`, [r]);
  }
  // ties: higher bonus first, then the hero, then the companion
  const tie = (f: Fighter) => bonusOf(f) + (f.id === 'hero' ? 0.5 : f.id === 'companion' ? 0.25 : 0);
  c.order = [...c.fighters].sort((a, b) => b.initiative - a.initiative || tie(b) - tie(a)).map((f) => f.id);
  return c;
}

/** Starts the fight and plays the turns that come before the hero's (foes, and the companion). */
export function beginFight(seed: number, hero: Hero, groups: FoeGroup[], companion: Companion | null = null): Fight {
  const fight = { combat: startCombat(seed, hero, groups, companion), hero, companion };
  return advance(fight, true);
}

// ---------------------------------------------------------------- turns

const fighter = (c: Combat, id: string) => c.fighters.find((f) => f.id === id)!;
const heroOf = (c: Combat) => fighter(c, 'hero');

/** Start of a creature's turn: conditions and spells run down, new saves, total defense and charge end. */
function beginTurn(c: Combat, f: Fighter, party: Party, rng: () => number) {
  f.acted = true;
  f.aooUsed = false;
  f.aooCount = 0;
  // what lasts until the next turn: total defense, a charge, the options and penalties of feats (source "feat:power-attack")
  f.buffs = f.buffs.filter((b) => b.source !== 'total-defense' && b.source !== 'charge' && !b.source.startsWith('feat:'));
  for (const b of f.buffs) if (b.rounds !== null) b.rounds--;
  f.buffs = f.buffs.filter((b) => b.rounds === null || b.rounds > 0);
  // poisons and auras first: what they put on the fighter now counts from this turn
  if (f.side === 'foe') monsterTurnStart(c, f);
  afflictionsAndAuras(c, f, party, rng);
  // a condition of N rounds weighs on N turns of its bearer: one put on it by a foe ("dazed for 1 round") still
  // counts in the turn that comes next, and ends at the start of the one after
  for (const x of f.conditions) {
    if (x.save && x.rounds !== 0) {
      const r = d20(rng);
      const bonus = saveBonus(f, party, x.save.type);
      const ok = r.total + bonus >= x.save.dc;
      log(c, `${f.name} tries to shake off ${x.id}: ${x.save.type} ${r.total}${signed(bonus)} = ${r.total + bonus} vs DC ${x.save.dc}${ok ? ', free' : ''}`, [r]);
      if (ok) x.rounds = 0;
    }
  }
  const ended = f.conditions.filter((x) => x.rounds === 0);
  f.conditions = f.conditions.filter((x) => x.rounds !== 0);
  for (const x of ended) log(c, `${f.name} is no longer ${x.id}`);
  for (const x of f.conditions) if (x.rounds !== null) x.rounds--;
}

/**
 * The fight is lost when the hero dies or no hero is left on its feet (the foes finish the fallen), won when no foe
 * is left. A hero down while the companion fights on can still be healed, or stabilize alone.
 */
function checkEnd(c: Combat) {
  if (c.status !== 'active') return;
  const hero = heroOf(c);
  if (hero.out === 'dead' || !c.fighters.some((f) => f.side === 'hero' && alive(f))) {
    c.status = 'defeat';
    log(c, hero.out === 'dead' ? `${hero.name} is dead` : 'Nobody is left standing: the foes finish the fallen');
    return;
  }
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

/** A dying hero's turn: a Constitution check, DC 10 with its negative hit points as a penalty, or it loses 1 hp. */
function dyingCheck(c: Combat, f: Fighter, party: Party, rng: () => number) {
  if (!has(f, 'dying')) { log(c, `${f.name} lies unconscious (${f.hp} hp, stable)`); return; }
  const dc = Number(conditionById('dying').effects.find((e) => e.id === 'stabilization-check')?.dc ?? 10);
  const r = d20(rng);
  const con = heroSheet(party[f.id]!).modifiers.con;
  const total = r.total + con + f.hp;
  const ok = r.dice[0] === 20 || total >= dc;
  if (ok) {
    f.conditions = f.conditions.filter((x) => x.id !== 'dying');
    f.conditions.push({ id: 'stable', rounds: null });
    log(c, `${f.name} fights for life: Constitution ${r.total}${signed(con)}${signed(f.hp)} = ${total} vs DC ${dc}, stable`, [r]);
  } else {
    f.hp -= 1;
    log(c, `${f.name} fights for life: Constitution ${r.total}${signed(con)}${signed(f.hp + 1)} = ${total} vs DC ${dc}, loses 1 hp (${f.hp})`, [r]);
    syncHealth(f);
    announce(c);
  }
}

/** The action budget of a new turn. */
function freshTurn(f: Fighter): HeroTurn {
  const staggered = [...conditionRules(f)].includes('single-action');
  return { standard: true, move: !staggered, moved: false, stepped: false };
}

/** Plays the turns of the foes and the companion until the hero can act or the fight ends. `first`: the fight just began. */
function advance(fight: Fight, first = false): Fight {
  const c = structuredClone(fight.combat);
  const party = structuredClone(partyOf(fight));
  if (first) log(c, 'Round 1');
  else nextTurn(c);
  for (let guard = 0; guard < 500 && c.status === 'active'; guard++) {
    const f = fighter(c, c.order[c.current]!);
    if (!inFight(f)) { nextTurn(c); continue; }
    const rng = rngFor(c);
    c.step++;
    beginTurn(c, f, party, rng);
    if (f.side === 'hero' && f.hp < 0) {
      dyingCheck(c, f, party, rng);
      checkEnd(c);
      if (c.status !== 'active') break;
    } else if (!canAct(f)) {
      log(c, `${f.name} cannot act (${f.conditions.map((x) => x.id).join(', ')})`);
    } else if (f.id === 'hero') {
      c.turn = freshTurn(f);
      return fightFrom(c, party);
    } else if (f.side === 'hero') {
      companionTurn(c, party, f.id);
    } else {
      monsterTurn(c, f, party, rng);
    }
    checkEnd(c);
    if (c.status !== 'active') break;
    nextTurn(c);
  }
  return fightFrom(c, party);
}

// ---------------------------------------------------------------- monsters

/**
 * Whom a monster goes for, by its profile: the predator the foe with the fewest hit points, the coward the most
 * wounded one, the pack the one its allies already fight; the others the nearest. Only foes it can reach this turn
 * count (on the line nobody gets past the front), and a tie is settled by a die.
 */
function targetFor(c: Combat, f: Fighter, tactic: string, party: Party, rng: () => number): Fighter | undefined {
  const foes = foesOf(c, f);
  if (!foes.length) return undefined;
  const nearestDist = Math.min(...foes.map((x) => dist(f, x)));
  const reach = Math.max(reachOf(f), nearestDist) + speedOf(f, party);
  const reachable = foes.filter((x) => dist(f, x) <= reach && !blocked(c, f, x));
  const pool = reachable.length ? reachable : foes;
  const score = (x: Fighter): number => {
    if (tactic === 'predator') return x.hp;
    if (tactic === 'coward') return x.hp / x.maxHp;
    if (tactic === 'pack') return -c.fighters.filter((a) => a.side === f.side && a !== f && alive(a) && dist(a, x) <= 1).length * 100 + dist(f, x);
    return dist(f, x);
  };
  const best = Math.min(...pool.map(score));
  const tied = pool.filter((x) => score(x) === best);
  return tied.length === 1 ? tied[0] : tied[Math.min(tied.length - 1, Math.floor(rng() * tied.length))];
}

/** Whether a foe of the mover stands between it and the target (the line has no way around). */
const blocked = (c: Combat, f: Fighter, x: Fighter) =>
  foesOf(c, f).some((e) => e !== x && (e.pos - f.pos) * (x.pos - f.pos) > 0 && Math.abs(e.pos - f.pos) < Math.abs(x.pos - f.pos));

/** A monster's turn from its tactical profile (data/tactics.json), turned into rules. */
function monsterTurn(c: Combat, f: Fighter, party: Party, rng: () => number) {
  const m = mon(f)!;
  const tactic = m.tactic ?? 'aggressive';
  const target = targetFor(c, f, tactic, party, rng);
  if (!target) return;
  const ratio = f.hp / f.maxHp;
  const alone = c.fighters.filter((x) => x.side === f.side && alive(x)).length === 1;
  const flees = has(f, 'frightened')
    || ((tactic === 'coward' || tactic === 'cowardly-archer') && ratio < 0.25)
    || (tactic === 'predator' && ratio < 0.25)
    || (tactic === 'pack' && alone && ratio < 0.5);
  const away = (towards(f, target) * -1) as 1 | -1;
  const speed = speedOf(f, party);
  if (flees) {
    // withdraw: the first hex out of a threatened square does not provoke
    const moved = moveOnLine(c, f, away, speed * 2);
    log(c, `${f.name} flees (${moved} hexes)`);
    if (alive(f) && foesOf(c, f).every((x) => dist(f, x) >= cfg().escapeDistance)) { f.out = 'fled'; log(c, `${f.name} escapes`); }
    return;
  }
  if (breathe(c, party, f, target, rng)) return;
  const melee = meleeAttacks(m);
  const ranged = rangedAttacks(m);
  const reach = reachOf(f);
  const archer = (tactic === 'archer' || tactic === 'cowardly-archer') && ranged.length > 0;
  const close = nearest(c, f)!;
  if (archer) {
    if (dist(f, close) <= reachOf(close) && threatens(close, f)) {
      const moved = moveOnLine(c, f, away, speed * 2);
      log(c, `${f.name} withdraws ${moved} hexes`);
      return;
    }
    if (dist(f, close) < 4) {
      const moved = moveOnLine(c, f, away, Math.min(speed, 4 - dist(f, close)));
      if (moved) log(c, `${f.name} backs off ${moved} hexes`);
      return shootAt(c, party, f, target, ranged.slice(0, 1), rng);
    }
    return shootAt(c, party, f, target, ranged, rng);
  }
  if (!melee.length) {
    if (ranged.length) return shootAt(c, party, f, target, ranged, rng);
    log(c, `${f.name} has no way to attack`);
    return;
  }
  if (dist(f, target) <= reach) return fullAttack(c, party, f, target, melee, rng);
  // charge in a straight line when the target is between 2 hexes and twice its speed away, with nobody in the way
  const gap = dist(f, target) - reach;
  if (tactic !== 'mindless' && gap >= 1 && dist(f, target) >= 2 && gap <= speed * 2 && !has(f, 'fatigued') && melee[0]!.type !== 'swarm' && !blocked(c, f, target)) {
    moveOnLine(c, f, towards(f, target), gap);
    f.buffs.push({ source: 'charge', rounds: null, effects: [{ type: 'modifier', stat: 'ac', value: -2, bonusType: 'penalty' }] });
    log(c, `${f.name} charges ${target.name}`);
    const spec = monsterAttackSpec(m, f, melee[0]!);
    attack(c, party, f, target, { ...spec, bonus: spec.bonus + 2 }, rng);
    return;
  }
  if (ranged.length && gap > speed) return shootAt(c, party, f, target, ranged.slice(0, 1), rng);
  const moved = moveOnLine(c, f, towards(f, target), Math.min(speed, gap));
  log(c, `${f.name} moves ${moved} hexes`);
  // after moving, a single attack on whoever is in reach: the target, else the foe in its way
  const inReach = dist(f, target) <= reach ? target : foesOf(c, f).find((x) => dist(f, x) <= reach);
  if (inReach) {
    const a = melee[0]!;
    if (a.type === 'swarm') swarmDamage(c, f, inReach, a, rng);
    else attack(c, party, f, inReach, monsterAttackSpec(m, f, a), rng);
  }
}

function fullAttack(c: Combat, party: Party, f: Fighter, target: Fighter, attacks: MonsterAttack[], rng: () => number) {
  for (const a of attacks) {
    for (let n = 0; n < (a.count ?? 1); n++) {
      if (!alive(target) || !alive(f)) return;
      if (a.type === 'swarm') swarmDamage(c, f, target, a, rng);
      else attack(c, party, f, target, monsterAttackSpec(mon(f)!, f, a), rng);
    }
  }
}

function shootAt(c: Combat, party: Party, f: Fighter, target: Fighter, attacks: MonsterAttack[], rng: () => number) {
  if (foesOf(c, f).some((x) => threatens(x, f))) provoke(c, party, f, 'shoots in melee', rng);
  for (const a of attacks) {
    for (let n = 0; n < (a.count ?? 1); n++) {
      if (!alive(target) || !alive(f)) return;
      const inc = a.rangeIncrement ?? a.maxRange ?? 10;
      const increments = a.rangeIncrement ? Math.max(0, Math.ceil(dist(f, target) / inc) - 1) : 0;
      const spec = monsterAttackSpec(mon(f)!, f, a);
      attack(c, party, f, target, { ...spec, bonus: spec.bonus - 2 * increments + intoMelee(c, f, target, mon(f)!.feats ?? []) }, rng);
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

/** Situations of a spell effect that castSpell plays: the outcome of the target's save. */
const SAVE_WHEN = new Set(['successful-save', 'failed-save']);

/** Which parts of a spell the combat screen applies, read from its effect primitives. */
export function spellSupport(s: Spell): SpellSupport {
  const ignored: string[] = [];
  const missing: string[] = [];
  let works = 0;
  const t = s.targets?.type ?? 'creature';
  if (!['self', 'creature', 'creatures', 'area', 'effect', 'area-or-object', 'creature-or-object'].includes(t)) missing.push(`targets ${t}`);
  if (s.targets?.who === 'allies' && s.effects?.some((e) => e.type === 'damage')) missing.push('allies');
  for (const e of s.effects ?? []) {
    if (e.type !== 'modifier' && e.type !== 'rule' && e.when && !SAVE_WHEN.has(String(e.when))) { missing.push(`${e.type} ${String(e.when)}`); continue; }
    if (e.uses !== undefined || e.byUse) { missing.push('charges held over rounds'); continue; }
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
/** A spell for allies: no damage, conditions or penalties, and not aimed at enemies only (bane is a curse, not a blessing). */
const beneficial = (s: Spell) => s.targets?.who !== 'enemies' && !(s.effects ?? []).some((e) => e.type === 'damage' || e.type === 'condition'
  || e.type === 'ability-damage' || (e.type === 'modifier' && (e.bonusType === 'penalty' || Number(e.value) < 0
  || (typeof e.value === 'string' && e.value.trim().startsWith('-')))));
const healing = (s: Spell) => (s.effects ?? []).some((e) => e.type === 'heal');

function spellRange(s: Spell, level: number): number {
  const r = s.range ?? { type: 'touch' };
  if (r.type === 'personal') return 0;
  if (r.type === 'touch') return 1;
  return r.hexes === undefined ? 1 : evaluateFormula(r.hexes, { level }).value;
}

function passesFilter(filter: string | undefined, f: Fighter, level = 0): boolean {
  if (filter === 'below-0-hp') return f.hp < 0;
  const m = mon(f);
  if (!filter || !m) return true;
  const living = m.type !== 'undead' && m.type !== 'construct';
  const hd = hitDice(m);
  if (filter === 'living' && !living) return false;
  if (filter.startsWith('humanoid') && m.type !== 'humanoid') return false;
  const upTo = /up-to-(\d+)-hd/.exec(filter);
  if (upTo && hd > Number(upTo[1])) return false;
  const orFewer = /(\d+) HD or fewer/i.exec(filter);
  if (orFewer && hd > Number(orFewer[1])) return false;
  const below = /below-(\d+)-hd/.exec(filter);
  if (below && hd >= Number(below[1])) return false;
  // powers: no more Hit Dice than the user's level (dazing touch), or fewer
  if (filter.endsWith('hd-up-to-level') && hd > level) return false;
  if (filter.endsWith('hd-below-level') && hd >= level) return false;
  if (filter.startsWith('living') && !living) return false;
  return true;
}

/** Spells a hero of the party ("hero" or "companion") can cast now, with slots left. */
export function castableSpells(fight: Fight, id = 'hero'): { spell: Spell; level: number; support: SpellSupport; item?: ItemInfo }[] {
  const hero = partyOf(fight)[id];
  if (!hero) return [];
  const sheet = heroSheet(hero);
  if (!sheet.cls.spells) return [];
  const prepared = allSpells
    .filter((s) => s.detail === 'full' && spellLevelFor(hero, s) !== undefined)
    .map((s) => ({ spell: s, level: spellLevelFor(hero, s)!, support: spellSupport(s) }))
    // prepared, known or converted (spellcasting.ts); cantrips at will
    .filter((x) => x.support.castable && canCast(hero, x.spell, x.level))
    .sort((a, b) => a.level - b.level || a.spell.name.en.localeCompare(b.spell.name.en));
  return [...prepared, ...scrollsOf(hero)];
}

/** The scrolls a hero can read: of spells on its class's list (Use Magic Device comes after the MVP). */
export function scrollsOf(hero: Hero): { spell: Spell; level: number; support: SpellSupport; item: ItemInfo }[] {
  if (!heroSheet(hero).cls.spells) return [];
  return [...new Set(hero.items)].filter((i) => i.startsWith('scroll:') && isItem(i)).map(itemInfo)
    .filter((i) => i.spell!.levels[hero.classId] !== undefined && spellSupport(i.spell!).castable)
    .map((i) => ({ spell: i.spell!, level: i.spell!.levels[hero.classId]!, support: spellSupport(i.spell!), item: i }));
}

/** The potions of spells a hero carries, one entry per kind (the kit's cure light wounds has its own action). */
export const potionsOf = (hero: Hero): ItemInfo[] =>
  [...new Set(hero.items)].filter((i) => i.startsWith('potion:') && isItem(i)).map(itemInfo);

/** What a spell item does when used: its caster level, and the save DC of the lowest ability that casts the spell. */
const itemCast = (i: ItemInfo) => ({ casterLevel: i.casterLevel!, dc: 10 + i.spellLevel! + Math.floor(i.spellLevel! / 2) });

/** Targets a harmful spell can reach from its caster. */
function spellTargets(c: Combat, h: Fighter, s: Spell, level: number): Fighter[] {
  const range = spellRange(s, level);
  const negative = (s.effects ?? []).some((e) => e.type === 'damage' && e.damageType === 'negative-energy');
  return foesOf(c, h).filter((f) => dist(h, f) <= Math.max(range, 1) && passesFilter(s.targets?.filter, f, level)
    && !(negative && mon(f)?.type === 'undead'));
}

function durationRounds(d: Spell['duration'] | undefined, level: number, vars: Record<string, number> = {}, rng?: () => number): number | null {
  if (!d) return null;
  // a duration with dice (1d4 rounds) is rolled; without a roller it counts its average, rounded down
  const value = d.value === undefined ? 1 : Math.floor(evaluateFormula(d.value, { ...vars, level }, rng).value);
  switch (d.unit) {
    case 'rounds': return value;
    case 'minutes': return value * 10;
    case 'hours': return value * 600;
    case 'instantaneous': return null;
    default: return 1;
  }
}

/** Allies (the caster included) a beneficial spell can reach: itself only if personal, the ones next to it if touch. */
function allyTargets(c: Combat, h: Fighter, s: Spell, level: number): Fighter[] {
  if (s.range?.type === 'personal') return [h];
  const range = Math.max(spellRange(s, level), 1);
  const filter = s.targets?.filter;
  return c.fighters.filter((f) => f.side === h.side && inFight(f) && dist(h, f) <= range && (filter !== 'below-0-hp' || f.hp < 0));
}

/**
 * Casts a spell. `item`: the spell comes from a scroll or a potion, with the item's caster level and save DC; a potion
 * is drunk (the drinker is the target, and drinking provokes instead of casting defensively).
 */
function castSpell(c: Combat, party: Party, casterId: string, s: Spell, spellLevel: number, targetId: string | undefined, rng: () => number,
  item?: { casterLevel: number; dc: number; potion?: boolean; name: string }, power?: { supernatural: boolean }) {
  const hero = party[casterId]!;
  const h = fighter(c, casterId);
  const sheet = heroSheet(hero);
  const sp = sheet.cls.spells;
  const casterLevel = item ? item.casterLevel : evaluateFormula(sp!.casterLevel, { level: hero.level }).value;
  const castMod = item || !sp ? Math.floor(spellLevel / 2) : sheet.modifiers[sp.ability];
  // Spell Focus: +1 to the DC of the spells of the chosen school
  const dc = item ? item.dc : 10 + spellLevel + castMod + featBonus(hero, 'chosen-school-dc', null, s.school);
  const vars = { level: casterLevel, bab: sheet.bab[0]!, wisMod: sheet.modifiers.wis, intMod: sheet.modifiers.int, chaMod: sheet.modifiers.cha };
  log(c, item?.potion ? `${h.name} drinks a ${item.name.toLowerCase()}` : item ? `${h.name} reads a ${item.name.toLowerCase()}` : `${h.name} ${power ? 'uses' : 'casts'} ${s.name.en}`);
  // casting next to a foe: cast defensively (concentration DC 15 + 2 x spell level) instead of provoking; a
  // supernatural power never provokes
  if (!item?.potion && !power?.supernatural && foesOf(c, h).some((f) => threatens(f, h))) {
    const r = d20(rng);
    const bonus = casterLevel + castMod;
    const need = 15 + 2 * spellLevel;
    const ok = r.total + bonus >= need;
    log(c, `Casting defensively: concentration ${r.total}${signed(bonus)} = ${r.total + bonus} vs DC ${need}${ok ? '' : ': the spell is lost'}`, [r]);
    if (!ok) return;
  }
  const time = durationRounds(s.duration, casterLevel, vars);

  const ally = targetId ? fighter(c, targetId) : h;
  if (beneficial(s) && ally.side === h.side) {
    // on allies: the chosen one (the caster by default), or all of them for a spell on allies (bless)
    const who = s.targets?.who === 'allies' ? allyTargets(c, h, s, casterLevel) : [ally];
    const buff: Effect[] = [];
    for (const e of s.effects ?? []) if (e.type === 'modifier' && !e.when && MODIFIER_STATS.has(String(e.stat))) buff.push({ ...e, value: evaluateFormula(e.value as string, vars).value });
    for (const t of who) {
      for (const e of s.effects ?? []) {
        if (e.type === 'heal') {
          const r = rollExpr(`${String(e.dice)}${e.bonus === undefined ? '' : `+${evaluateFormula(e.bonus as string, vars).value}`}`, rng);
          const empowered = !item && s.id.startsWith('cure-') && powerRules(hero, 'empowered-cure').length > 0;
          const healed = heal(t, empowered ? Math.floor(r.total * 1.5) : r.total);
          log(c, `${t.name} heals ${healed}${empowered ? ' (empowered)' : ''}`, r.rolls);
        } else if (e.type === 'temp-hp') {
          const base = e.dice ? rollExpr(String(e.dice), rng) : { total: evaluateFormula(e.value as string, vars).value, rolls: [] };
          const bonus = e.bonus === undefined ? 0 : evaluateFormula(e.bonus as string, vars).value;
          t.tempHp = Math.max(t.tempHp, base.total + bonus);
          log(c, `${t.name} gains ${base.total + bonus} temporary hit points`, base.rolls);
        }
      }
      if (buff.length) {
        t.buffs = t.buffs.filter((b) => b.source !== s.id);
        // on another fighter a spell of N rounds lasts through N of its turns: its next turn start must not end it
        const rounds = s.effects?.some((e) => e.stat === 'next-attack') ? 2 : time === null || t === h ? time : time + 1;
        t.buffs.push({ source: s.id, effects: buff, rounds });
        log(c, `${s.name.en} on ${t.name}: ${buff.map((e) => `${String(e.stat)} ${signed(Number(e.value))}`).join(', ')}${time ? ` for ${time} rounds` : ''}`);
      }
    }
    return;
  }

  // harmful: the chosen target first, then others the spell reaches
  const all = spellTargets(c, h, s, casterLevel);
  const primary = all.find((f) => f.id === targetId) ?? all[0];
  if (!primary) { log(c, 'No target in reach: the spell fizzles'); return; }
  const t = s.targets ?? { type: 'creature' };
  let count = 1;
  if (t.type === 'area' || t.type === 'area-or-object') {
    const form = String((t as { originalForm?: string }).originalForm ?? '');
    count = t.count === 'all' ? 99 : t.count === undefined ? (/cone/.test(form) ? 2 : 3) : evaluateFormula(t.count, vars).value;
  }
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
      const bonus = saveBonus(target, party, save.type);
      saved = r.total + bonus >= dc;
      log(c, `${target.name}: ${save.type} save ${r.total}${signed(bonus)} = ${r.total + bonus} vs DC ${dc}${saved ? ', success' : ', failure'}`, [r]);
    };
    let hitOnce = false;
    let missed = false;
    let intense = !item && s.school === 'evocation' ? powerRuleValue(hero, 'intense-spells') : 0;
    for (const e of s.effects ?? []) {
      if (!alive(target)) break;
      if (e.type === 'heal') {
        // positive energy harms undead: a melee touch, Will half
        const bonus = sheet.bab[0]! + sheet.modifiers.str;
        if (!attack(c, party, h, target, { name: s.name.en, bonus, damage: null, damageTypes: [], critical: { from: 20, x: 2 }, kind: 'melee', touch: true, weapon: false }, rng)) break;
        const r = rollExpr(`${String(e.dice)}${e.bonus === undefined ? '' : `+${evaluateFormula(e.bonus as string, vars).value}`}`, rng);
        const r2 = d20(rng);
        const sb = saveBonus(target, party, 'will');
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
            const ok = attack(c, party, h, target, { name: s.name.en, bonus, damage: null, damageTypes: [], critical: { from: 20, x: 2 }, kind, touch: true, weapon: false }, rng);
            if (!ok) { if (!hitOnce) missed = true; continue; }
          }
          hitOnce = true;
          missed = false;
          const n = e.diceCount === undefined ? null : Math.max(1, evaluateFormula(e.diceCount as string, vars).value);
          const sides = /^\d*d(\d+)(.*)$/.exec(String(e.dice));
          const expr = sides && n !== null ? `${n}d${sides[1]}${sides[2]}` : String(e.dice);
          const bonus = (e.bonus === undefined ? 0 : evaluateFormula(e.bonus as string, vars).value) + intense;
          intense = 0;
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
        if (missed && !e.attack) continue;
        if (e.attack && !hitOnce) {
          const kind = String(e.attack).startsWith('melee') ? 'melee' : 'ranged';
          const bonus = sheet.bab[0]! + (kind === 'melee' ? sheet.modifiers.str : sheet.modifiers.dex);
          if (!attack(c, party, h, target, { name: s.name.en, bonus, damage: null, damageTypes: [], critical: { from: 20, x: 2 }, kind, touch: true, weapon: false }, rng)) continue;
          hitOnce = true;
        }
        if (CONDITION_IMMUNITY[id] && imm.has(CONDITION_IMMUNITY[id]!)) { log(c, `${target.name} is immune to being ${id}`); continue; }
        rollSave();
        const onFail = e.onlyOnFailedSave || e.when === 'failed-save';
        const onSuccess = e.onlyOnSuccessfulSave || e.when === 'successful-save';
        if (onFail && saved) continue;
        if (onSuccess && !saved) continue;
        if (!onFail && !onSuccess && saved && save) continue;
        const rounds = durationRounds((e.duration as Spell['duration']) ?? s.duration, casterLevel, vars, rng);
        const again = (s.effects ?? []).some((x) => x.type === 'rule' && x.id === 'new-save-each-round') || e.newSaveEachRound;
        target.conditions = target.conditions.filter((x) => x.id !== id);
        target.conditions.push({ id, rounds, ...(again && save ? { save: { type: save.type, dc } } : {}) });
        log(c, `${target.name} is ${id}${rounds ? ` for ${rounds} rounds` : ''}`);
      } else if (e.type === 'modifier' && !e.when && MODIFIER_STATS.has(String(e.stat))) {
        if (missed && !e.attack) continue;
        if (e.attack && !hitOnce) {
          const kind = String(e.attack).startsWith('melee') ? 'melee' : 'ranged';
          const bonus = sheet.bab[0]! + (kind === 'melee' ? sheet.modifiers.str : sheet.modifiers.dex);
          if (!attack(c, party, h, target, { name: s.name.en, bonus, damage: null, damageTypes: [], critical: { from: 20, x: 2 }, kind, touch: true, weapon: false }, rng)) continue;
          hitOnce = true;
        }
        rollSave();
        const r = evaluateFormula(e.value as string, vars, rng);
        let value = r.value;
        if (saved && save?.outcome === 'half') value = Math.trunc(value / 2);
        if (saved && save?.outcome === 'negates') continue;
        target.buffs.push({ source: s.id, rounds: time === null ? null : time + 1, effects: [{ ...e, value }] });
        log(c, `${target.name}: ${String(e.stat)} ${signed(value)}${time ? ` for ${time} rounds` : ''}`, r.rolls);
      } else if (e.type === 'ability-damage') {
        if (e.saveNegates) {
          const r = d20(rng);
          const bonus = saveBonus(target, party, e.saveNegates as SaveType);
          if (r.total + bonus >= dc) { log(c, `${target.name}: ${String(e.saveNegates)} save ${r.total + bonus} vs DC ${dc}, no ${String(e.stat)} damage`, [r]); continue; }
        }
        const v = evaluateFormula(e.value as string, vars, rng).value;
        target.buffs.push({ source: s.id, rounds: null, effects: [{ type: 'modifier', stat: e.stat, value: -v, bonusType: 'penalty' }] });
        log(c, `${target.name} takes ${v} ${String(e.stat).toUpperCase()} damage`);
      }
    }
  }
}

// ---------------------------------------------------------------- the heroes' actions

/** Shooting at a foe that stands next to an ally of the shooter: -4, unless it has Precise Shot. */
function intoMelee(c: Combat, att: Fighter, target: Fighter, feats: string[]): number {
  if (feats.includes('precise-shot')) return 0;
  return c.fighters.some((x) => x.side === att.side && x !== att && alive(x) && dist(x, target) <= 1) ? -4 : 0;
}

/**
 * Every action a hero of the party ("hero" or "companion") can take now, each with its targets. The screen shows
 * only these, and the companion picks only among them.
 */
export function memberActions(fight: Fight, id: string): ActionOption[] {
  const c = fight.combat;
  if (c.status !== 'active' || c.order[c.current] !== id) return [];
  const party = partyOf(fight);
  const hero = party[id];
  if (!hero) return [];
  const h = fighter(c, id);
  const sheet = heroSheet(hero);
  const t = c.turn;
  const out: ActionOption[] = [];
  const foes = foesOf(c, h);
  const threatened = foes.some((f) => threatens(f, h));
  const speed = speedOf(h, party);
  const fullRound = t.standard && t.move && !t.moved && !t.stepped;
  if (t.standard) {
    for (const f of foes) {
      for (const a of sheet.attacks) {
        const d = dist(h, f);
        if (a.mode === 'melee' ? d > 1 : !a.rangeIncrement || d > a.rangeIncrement * (a.mode === 'thrown' ? 5 : 10) || d < 1) continue;
        if (blocked(c, h, f) && a.mode === 'melee') continue;
        const spec = heroAttackSpec(hero, h, a.weapon, a.mode, d);
        const bonus = spec.bonus + (a.mode === 'melee' ? 0 : intoMelee(c, h, f, sheet.featIds))
          + modifier(h, 'attack') + modifier(h, a.mode === 'melee' ? 'melee-attack' : 'ranged-attack');
        const verb = a.mode === 'thrown' ? 'Throw' : a.mode === 'ranged' ? 'Shoot' : 'Attack';
        const note = a.mode !== 'melee' && threatened ? { note: 'provokes attacks of opportunity' } : {};
        out.push({ action: { type: 'attack', target: f.id, weapon: a.weapon, mode: a.mode }, label: `${verb} ${f.name} with the ${spec.name} (${signed(bonus)})`, cost: 'standard', ...note });
        // attacks of feats: Cleave (another foe next to you after a hit), Rapid Shot (two shots in a full round)
        for (const r of featRules(hero, 'cleave')) {
          if (a.mode !== 'melee' || foes.filter((x) => dist(h, x) <= 1).length < 2) continue;
          out.push({ action: { type: 'attack', target: f.id, weapon: a.weapon, mode: a.mode, feat: r.feat }, label: `${featName(r.feat)}: attack ${f.name} (${signed(bonus)}), then another foe next to you if it hits`, cost: 'standard', note: `${signed(Number(r.effect.ac ?? 0))} AC until your next turn` });
        }
        for (const r of featRules(hero, 'extra-attack')) {
          if (!fullRound || !((r.effect.modes as string[]) ?? []).includes(a.mode)) continue;
          const pen = Number(r.effect.attack ?? 0);
          out.push({ action: { type: 'attack', target: f.id, weapon: a.weapon, mode: a.mode, feat: r.feat }, label: `${featName(r.feat)}: ${1 + Number(r.effect.attacks ?? 1)} attacks on ${f.name} (${signed(bonus + pen)} each)`, cost: 'full-round', ...note });
        }
      }
    }
    // clerics: channel energy (a supernatural ability: it does not provoke)
    const ch = channelOf(hero);
    if (ch && ch.left > 0) {
      const tag = `${ch.dice}, ${ch.left} left`;
      const living = (x: Fighter) => mon(x)?.type !== 'undead';
      if (ch.energy === 'positive') {
        if (c.fighters.some((x) => x.side === h.side && x.out === null && x.hp < x.maxHp)) out.push({ action: { type: 'channel', aim: 'heal' }, label: `Channel positive energy: heal the party (${tag})`, cost: 'standard' });
        if (foes.some((x) => !living(x))) out.push({ action: { type: 'channel', aim: 'harm' }, label: `Channel positive energy: harm the undead (${tag}, Will DC ${ch.dc} for half)`, cost: 'standard' });
      } else if (foes.some(living)) {
        out.push({ action: { type: 'channel', aim: 'harm' }, label: `Channel negative energy: harm the living foes (${tag}, Will DC ${ch.dc} for half)`, cost: 'standard' });
      }
    }
    // domain and school powers: cast as spells are, with uses per day
    for (const p of combatPowersOf(hero)) {
      if (p.left === 0) continue;
      const pw = p.held.power;
      const s = powerAsSpell(p.held);
      const tag = p.left === null ? 'at will' : `${p.left} left`;
      const note = pw.ability === 'sp' && threatened ? { note: 'cast defensively' } : {};
      const act = (target?: string): HeroAction => ({ type: 'power', key: p.held.key, ...(target ? { target } : {}) });
      if (pw.activation === 'free') {
        if (!h.buffs.some((b) => b.source === s.id)) out.push({ action: act(), label: `${pw.name.en} until your next turn (${tag})`, cost: 'free' });
      } else if (beneficial(s)) {
        if (s.targets?.who === 'allies') out.push({ action: act(), label: `${pw.name.en} on the party (${tag})`, cost: 'standard', ...note });
        else {
          for (const a of allyTargets(c, h, s, hero.level)) {
            if (healing(s) && a.hp >= a.maxHp) continue;
            out.push({ action: act(a === h ? undefined : a.id), label: `${pw.name.en} on ${a === h ? 'yourself' : a.name} (${tag})`, cost: 'standard', ...note });
          }
        }
      } else {
        for (const f of spellTargets(c, h, s, hero.level)) out.push({ action: act(f.id), label: `${pw.name.en} at ${f.name} (${tag})`, cost: 'standard', ...note });
      }
    }
    const provokes = threatened ? { note: 'provokes attacks of opportunity' } : {};
    if (hero.items.includes(POTION) && h.hp < h.maxHp) {
      out.push({ action: { type: 'potion' }, label: 'Drink a potion of cure light wounds', cost: 'standard', ...provokes });
    }
    // potions of spells: a cure only when hurt, the others whenever (they last on the drinker)
    for (const p of potionsOf(hero)) {
      if (healing(p.spell!) && h.hp >= h.maxHp) continue;
      out.push({ action: { type: 'potion', item: p.id }, label: `Drink a ${p.name.toLowerCase()}`, cost: 'standard', ...provokes });
    }
    out.push({ action: { type: 'total-defense' }, label: 'Total defense (+4 AC until your next turn)', cost: 'standard' });
    const casterLevel = sheet.cls.spells ? evaluateFormula(sheet.cls.spells.casterLevel, { level: hero.level }).value : 0;
    for (const x of castableSpells(fight, id)) {
      const full = x.spell.castingTime === 'full-round';
      if (full && !fullRound) continue;
      const cost = full ? 'full-round' : 'standard';
      const note = [threatened ? 'cast defensively' : '', x.support.ignored.length ? `not applied yet: ${x.support.ignored.join(', ')}` : ''].filter(Boolean).join('; ') || undefined;
      const lvl = x.item ? `scroll, caster level ${x.item.casterLevel}` : x.level === 0 ? 'cantrip' : `level ${x.level}, ${spellsLeft(hero, x.level)} left`;
      const extra = note ? { note } : {};
      const verb = x.item ? 'Read' : 'Cast';
      const cl = x.item ? x.item.casterLevel! : casterLevel;
      const act = (target?: string): HeroAction => ({ type: 'cast', spell: x.spell.id, ...(target ? { target } : {}), ...(x.item ? { item: x.item.id } : {}) });
      if (beneficial(x.spell)) {
        if (x.spell.targets?.who === 'allies') {
          out.push({ action: act(), label: `${verb} ${x.spell.name.en} on the party (${lvl})`, cost, ...extra });
        } else {
          for (const a of allyTargets(c, h, x.spell, cl)) {
            out.push(a === h
              ? { action: act(), label: `${verb} ${x.spell.name.en}${c.fighters.some((f) => f.side === h.side && f !== h) ? ' on yourself' : ''} (${lvl})`, cost, ...extra }
              : { action: act(a.id), label: `${verb} ${x.spell.name.en} on ${a.name} (${lvl})`, cost, ...extra });
          }
        }
        if (healing(x.spell)) {
          // cure spells harm undead: a melee touch against an undead foe
          for (const f of spellTargets(c, h, x.spell, cl).filter((f) => mon(f)?.type === 'undead')) {
            out.push({ action: act(f.id), label: `${verb} ${x.spell.name.en} on ${f.name} (${lvl})`, cost, ...extra });
          }
        }
      } else {
        for (const f of spellTargets(c, h, x.spell, cl)) {
          out.push({ action: act(f.id), label: `${verb} ${x.spell.name.en} at ${f.name} (${lvl})`, cost, ...extra });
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
    if (gap >= 1 && dist(h, near) >= 2 && gap <= speed * 2 && !has(h, 'fatigued') && !blocked(c, h, near)) {
      out.push({ action: { type: 'charge', target: near.id }, label: `Charge ${near.name} (+2 attack, -2 AC)`, cost: 'full-round' });
    }
  }
  // combat options of feats, chosen before attacking: they last until the next turn
  if (t.standard) {
    for (const o of combatOptions(hero)) {
      if (h.buffs.some((b) => b.source === `feat:${o.feat}`)) continue;
      const v = optionValues(hero, o.rule);
      const dmg = item(hero.weapon).handling === 'two-handed' && (o.rule.modes as string[]).includes('melee') ? v.twoHanded : v.damage;
      const parts = [v.attack ? `${signed(v.attack)} attack` : '', dmg ? `${signed(dmg)} damage` : '', v.ac ? `${signed(v.ac)} AC` : ''].filter(Boolean);
      out.push({ action: { type: 'option', feat: o.feat }, label: `${featName(o.feat)} until your next turn (${parts.join(', ')}; ${(o.rule.modes as string[]).join(' and ')})`, cost: 'free' });
    }
  }
  out.push({ action: { type: 'end-turn' }, label: 'End turn', cost: 'free' });
  return out;
}

const featName = (id: string) => allFeats.find((x) => x.id === id)?.name.en ?? id;

/** The numbers of a combat option for a hero now (they grow with the base attack bonus or the caster level). */
function optionValues(h: Hero, rule: Effect): { attack: number; damage: number; twoHanded: number; ac: number } {
  const vars = featVars(h);
  const val = (x: unknown) => (x === undefined ? 0 : evaluateFormula(x as string | number, vars).value);
  const damage = val(rule.damage);
  return { attack: val(rule.attack), damage, twoHanded: rule.twoHandedDamage === undefined ? damage : val(rule.twoHandedDamage), ac: val(rule.ac) };
}

/** A combat option as a buff on the fighter until its next turn: attack penalty, damage and AC for the attacks it names. */
function optionBuff(h: Hero, feat: string, rule: Effect): ActiveEffect {
  const v = optionValues(h, rule);
  const modes = (rule.modes as string[]) ?? [];
  const melee = modes.includes('melee');
  const ranged = modes.includes('ranged') || modes.includes('thrown');
  const twoHanded = melee && item(h.weapon).handling === 'two-handed';
  const effects: Effect[] = [];
  const add = (stat: string, value: number, bonusType = 'untyped') => { if (value) effects.push({ type: 'modifier', stat, value, bonusType }); };
  if (melee && ranged) add('attack', v.attack);
  else add(melee ? 'melee-attack' : 'ranged-attack', v.attack);
  if (melee) add('melee-damage', twoHanded ? v.twoHanded : v.damage);
  if (ranged) add('ranged-damage', v.damage);
  add('ac', v.ac, 'dodge');
  return { source: `feat:${feat}`, rounds: null, effects };
}

/** Channel energy: heals every hero of the line, or harms the foes it hurts (Will save for half). */
function channel(c: Combat, party: Party, id: string, aim: 'heal' | 'harm', rng: () => number) {
  const hero = party[id]!;
  const h = fighter(c, id);
  const ch = channelOf(hero)!;
  party[id] = { ...hero, channelUsed: (hero.channelUsed ?? 0) + 1 };
  const r = rollExpr(ch.dice, rng);
  if (aim === 'heal') {
    log(c, `${h.name} channels positive energy`, r.rolls);
    for (const t of c.fighters.filter((x) => x.side === h.side && x.out === null)) {
      const healed = heal(t, r.total);
      if (healed) log(c, `${t.name} heals ${healed}`);
    }
    return;
  }
  // Sun's Blessing: more damage to undead, and their channel resistance does not count
  const sun = ch.energy === 'positive' ? powerRuleValue(hero, 'channel-undead-bonus') : 0;
  log(c, `${h.name} channels ${ch.energy} energy${sun ? ` (+${sun} against undead)` : ''}`, r.rolls);
  const hit = foesOf(c, h).filter((x) => (mon(x)?.type === 'undead') === (ch.energy === 'positive'));
  for (const t of hit) {
    const sv = d20(rng);
    const bonus = saveBonus(t, party, 'will') + (sun ? 0 : channelResistance(t));
    const ok = sv.total + bonus >= ch.dc;
    const dealt = hurt(c, t, (ok ? Math.floor(r.total / 2) : r.total) + (ok ? Math.floor(sun / 2) : sun), ch.energy);
    log(c, `${t.name}: Will ${sv.total}${signed(bonus)} = ${sv.total + bonus} vs DC ${ch.dc}${ok ? ', half' : ''}: ${dealt} damage`, [sv]);
  }
}

/** Every action the player's hero can take now. */
export const heroActions = (fight: Fight): ActionOption[] => memberActions(fight, 'hero');

const sameAction = (a: HeroAction, b: HeroAction) => JSON.stringify(a) === JSON.stringify(b);

/** Plays a legal action of a hero of the party on the combat state (mutated), with its own dice. */
function act(c: Combat, party: Party, id: string, action: HeroAction, rng: () => number) {
  let hero = party[id]!;
  const h = fighter(c, id);
  const t = c.turn;
  const useStandard = () => { t.standard = false; };
  const useMove = () => { if (t.move) t.move = false; else t.standard = false; };
  const speed = speedOf(h, party);
  const near = nearest(c, h);
  const disabled = has(h, 'disabled');
  const hadStandard = t.standard;
  switch (action.type) {
    case 'attack': {
      const target = fighter(c, action.target);
      if (action.mode !== 'melee') provoke(c, party, h, 'shoots next to a foe', rng);
      const rule = action.feat ? heroSheet(hero).featEffects.find((x) => x.feat === action.feat && x.effect.type === 'rule')?.effect : undefined;
      const strike = (t: Fighter, extra = 0) => {
        const spec = heroAttackSpec(hero, h, action.weapon, action.mode, dist(h, t));
        const penalty = action.mode === 'melee' ? 0 : intoMelee(c, h, t, heroSheet(hero).featIds);
        if (penalty) log(c, `${h.name} shoots into melee (${penalty})`);
        return alive(h) && attack(c, party, h, t, { ...spec, bonus: spec.bonus + penalty + extra }, rng);
      };
      if (rule?.id === 'extra-attack') {
        // Rapid Shot: every attack at the penalty; once the target falls, the next shot goes to another foe in range
        log(c, `${h.name} uses ${featName(action.feat!)}`);
        let aim = target;
        for (let i = 0; i <= Number(rule.attacks ?? 1) && alive(h); i++) {
          if (!alive(aim)) { const next = foesOf(c, h).sort((a, b) => dist(h, a) - dist(h, b))[0]; if (!next) break; aim = next; }
          strike(aim, Number(rule.attack ?? 0));
        }
        t.standard = false; t.move = false;
        break;
      }
      let hit = strike(target);
      if (rule?.id === 'cleave') {
        // Cleave: after a hit, one more attack on another foe next to the attacker; Great Cleave goes on while it hits
        h.buffs.push({ source: `feat:${action.feat}`, rounds: null, effects: [{ type: 'modifier', stat: 'ac', value: Number(rule.ac ?? -2), bonusType: 'penalty' }] });
        const struck = new Set([target.id]);
        while (hit && alive(h)) {
          const next = foesOf(c, h).find((x) => dist(h, x) <= 1 && !struck.has(x.id));
          if (!next) break;
          struck.add(next.id);
          log(c, `${featName(action.feat!)}: ${h.name} swings on at ${next.name}`);
          hit = strike(next);
          if (!rule.chain) break;
        }
      }
      useStandard();
      break;
    }
    case 'option': {
      const o = combatOptions(hero).find((x) => x.feat === action.feat)!;
      const buff = optionBuff(hero, o.feat, o.rule);
      h.buffs.push(buff);
      log(c, `${h.name} uses ${featName(o.feat)}: ${buff.effects.map((e) => `${String(e.stat)} ${signed(Number(e.value))}`).join(', ')} until the next turn`);
      break;
    }
    case 'channel':
      channel(c, party, id, action.aim, rng);
      hero = party[id]!;
      useStandard();
      break;
    case 'charge': {
      const target = fighter(c, action.target);
      moveOnLine(c, h, towards(h, target), dist(h, target) - 1);
      log(c, `${h.name} charges ${target.name}`);
      h.buffs.push({ source: 'charge', rounds: null, effects: [{ type: 'modifier', stat: 'ac', value: -2, bonusType: 'penalty' }] });
      const melee = meleeLine(hero)!;
      const spec = heroAttackSpec(hero, h, melee.weapon, 'melee', 1);
      attack(c, party, h, target, { ...spec, bonus: spec.bonus + 2 }, rng);
      t.standard = false; t.move = false; t.moved = true;
      break;
    }
    case 'advance': {
      const before = h.pos;
      if (foesOf(c, h).some((f) => threatens(f, h))) provoke(c, party, h, 'moves', rng, true);
      if (alive(h)) moveOnLine(c, h, towards(h, near!), speed);
      log(c, `${h.name} advances ${Math.abs(h.pos - before)} hexes`);
      useMove(); t.moved = true;
      break;
    }
    case 'retreat': {
      const before = h.pos;
      if (foesOf(c, h).some((f) => threatens(f, h))) provoke(c, party, h, 'moves away', rng, true);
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
        if (foesOf(c, h).some((f) => threatens(f, h))) provoke(c, party, h, 'keeps withdrawing', rng, true);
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
      provoke(c, party, h, 'drinks a potion', rng);
      const i = hero.items.indexOf(action.item ?? POTION);
      hero = { ...hero, items: hero.items.filter((_, j) => j !== i) };
      party[id] = hero;
      if (alive(h) && action.item) {
        const p = itemInfo(action.item);
        castSpell(c, party, id, p.spell!, p.spellLevel!, undefined, rng, { ...itemCast(p), potion: true, name: p.name });
      } else if (alive(h)) {
        const r = roll('1d8+1', rng);
        log(c, `${h.name} drinks a potion: +${heal(h, r.total)} hp`, [r]);
      }
      useStandard();
      break;
    }
    case 'cast': {
      const s = allSpells.find((x) => x.id === action.spell)!;
      const scroll = action.item ? itemInfo(action.item) : null;
      const level = scroll ? s.levels[hero.classId]! : spellLevelFor(hero, s)!;
      if (scroll) {
        const i = hero.items.indexOf(scroll.id);
        hero = { ...hero, items: hero.items.filter((_, j) => j !== i) };
      } else hero = spendSpell(hero, s, level);
      party[id] = hero;
      castSpell(c, party, id, s, scroll ? scroll.spellLevel! : level, action.target, rng, scroll ? { ...itemCast(scroll), name: scroll.name } : undefined);
      if (s.castingTime === 'full-round') { t.standard = false; t.move = false; } else useStandard();
      break;
    }
    case 'power': {
      const p = combatPowersOf(hero).find((x) => x.held.key === action.key)!;
      hero = { ...hero, powersUsed: { ...(hero.powersUsed ?? {}), [p.held.key]: (hero.powersUsed?.[p.held.key] ?? 0) + 1 } };
      party[id] = hero;
      castSpell(c, party, id, powerAsSpell(p.held), Math.floor(hero.level / 2), action.target, rng, undefined, { supernatural: p.held.power.ability !== 'sp' });
      if (p.held.power.activation !== 'free') useStandard();
      break;
    }
    case 'end-turn':
      t.standard = false; t.move = false;
      break;
  }
  // disabled at 0 hp: a standard action is a strain that costs 1 hp
  if (disabled && hadStandard && !t.standard && action.type !== 'end-turn' && h.hp === 0 && inFight(h)) {
    h.hp -= 1;
    log(c, `${h.name} strains: 1 hp lost`);
    syncHealth(h);
    announce(c);
  }
  party[id] = hero;
}

// ---------------------------------------------------------------- spells between fights

/** The party alone on the line, side by side: what a spell cast between fights works on. */
function partyLine(seed: number, party: Party): Combat {
  const c: Combat = {
    version: 1, seed, step: 0, round: 1, order: Object.keys(party), current: 0, fighters: [],
    turn: { standard: true, move: true, moved: false, stepped: false }, log: [], status: 'active', xp: 0, notable: [],
  };
  for (const [id, h] of Object.entries(party)) {
    c.fighters.push({
      id, side: 'hero', name: h.name, pos: 0, hp: h.hp, maxHp: h.maxHp, tempHp: h.tempHp ?? 0, initiative: 0, acted: true,
      aooUsed: false, conditions: [], buffs: [...structuredClone(h.effects ?? []), ...gearBuff(h)], out: null, shown: healthState({ side: 'hero', hp: h.hp, out: null } as Fighter),
    });
  }
  return c;
}

/** Spells worth casting between fights: the beneficial ones that heal or last (mage armor, bless, cure light wounds). */
export const lastsOrHeals = (s: Spell) => beneficial(s) && (s.effects ?? []).some((e) => e.type === 'heal' || e.type === 'temp-hp'
  || (e.type === 'modifier' && !e.when && e.stat !== 'next-attack' && MODIFIER_STATS.has(String(e.stat))));

export interface OutsideSpell { spell: string; target?: string; item?: string; label: string }

/**
 * What a hero of the party can cast or drink between fights, with the targets (the same choices as on the combat
 * screen): its spells, the scrolls it can read and its potions of spells that heal or last.
 */
export function spellsBetweenFights(hero: Hero, companion: Companion | null, id = 'hero'): OutsideSpell[] {
  const party: Party = companion ? { hero, companion } : { hero };
  const caster = party[id];
  if (!caster || caster.hp <= 0) return [];
  const fight: Fight = { combat: partyLine(0, party), hero, companion };
  const c = fight.combat;
  const h = fighter(c, id);
  const casterLevel = evaluateFormula(heroSheet(caster).cls.spells?.casterLevel ?? 0, { level: caster.level }).value;
  const out: OutsideSpell[] = [];
  for (const x of castableSpells(fight, id).filter((x) => lastsOrHeals(x.spell))) {
    const lvl = x.item ? 'scroll' : x.level === 0 ? 'cantrip' : `level ${x.level}, ${spellsLeft(caster, x.level)} left`;
    const item = x.item ? { item: x.item.id } : {};
    const name = `${x.item ? 'Read ' : ''}${x.spell.name.en}`;
    if (x.spell.targets?.who === 'allies') { out.push({ spell: x.spell.id, ...item, label: `${name} on the party (${lvl})` }); continue; }
    for (const a of allyTargets(c, h, x.spell, x.item ? x.item.casterLevel! : casterLevel)) {
      out.push(a === h ? { spell: x.spell.id, ...item, label: `${name} on ${companion ? 'yourself' : caster.name} (${lvl})` }
        : { spell: x.spell.id, target: a.id, ...item, label: `${name} on ${a.name} (${lvl})` });
    }
  }
  for (const p of potionsOf(caster).filter((p) => lastsOrHeals(p.spell!))) {
    out.push({ spell: p.spell!.id, item: p.id, label: `Drink a ${p.name.toLowerCase()} (${caster.items.filter((i) => i === p.id).length} left)` });
  }
  // a cleric of positive energy heals the whole party with channel energy
  const ch = channelOf(caster);
  if (ch?.energy === 'positive' && ch.left > 0 && Object.values(party).some((x) => x.hp < x.maxHp)) {
    out.push({ spell: CHANNEL, label: `Channel positive energy: heal the party (${ch.dice}, ${ch.left} left)` });
  }
  return out;
}

/** The choice of spellsBetweenFights that stands for channel energy (no spell has this id). */
export const CHANNEL = 'channel-energy';

/** Casts a spell between fights (a slot, a scroll or a potion is used up): the effects go on the heroes and last as long as the spell. */
export function castBetweenFights(hero: Hero, companion: Companion | null, id: string, choice: { spell: string; target?: string; item?: string }, seed: number):
  { hero: Hero; companion: Companion | null; log: LogEntry[] } {
  if (!spellsBetweenFights(hero, companion, id).some((o) => o.spell === choice.spell && o.target === choice.target && o.item === choice.item)) {
    throw new Error(`Cannot cast ${choice.spell} now`);
  }
  const party: Party = companion ? { hero, companion } : { hero };
  const caster = party[id]!;
  if (choice.spell === CHANNEL) {
    const c = partyLine(seed, party);
    channel(c, party, id, 'heal', createRng(seed));
    const f = fightFrom(c, party);
    return { hero: f.hero, companion: f.companion, log: c.log };
  }
  const s = allSpells.find((x) => x.id === choice.spell)!;
  const it = choice.item ? itemInfo(choice.item) : null;
  const level = it ? s.levels[caster.classId] ?? 0 : spellLevelFor(caster, s) ?? 0;
  if (it) {
    const i = caster.items.indexOf(it.id);
    party[id] = { ...caster, items: caster.items.filter((_, j) => j !== i) };
  } else party[id] = spendSpell(caster, s, level);
  const c = partyLine(seed, party);
  castSpell(c, party, id, s, it ? it.spellLevel! : level, choice.target, createRng(seed),
    it ? { ...itemCast(it), potion: it.kind === 'potion', name: it.name } : undefined);
  const f = fightFrom(c, party);
  return { hero: f.hero, companion: f.companion, log: c.log };
}

/** Plays one of the hero's actions, then the foes and the companion until it is the hero's turn again or the fight ends. */
export function heroAct(fight: Fight, action: HeroAction): Fight {
  if (!heroActions(fight).some((o) => sameAction(o.action, action))) throw new Error(`Not a legal action now: ${JSON.stringify(action)}`);
  const c = structuredClone(fight.combat);
  const party = structuredClone(partyOf(fight));
  const h = heroOf(c);
  const rng = rngFor(c);
  c.step++;
  act(c, party, 'hero', action, rng);
  checkEnd(c);
  const leaving = action.type === 'retreat' || action.type === 'withdraw' || action.type === 'step';
  if (c.status === 'active' && leaving && foesOf(c, h).every((f) => dist(h, f) >= cfg().escapeDistance)) {
    c.status = 'escaped';
    log(c, `${h.name} gets away${fight.companion ? `, and ${fight.companion.name} with them` : ''}`);
  }
  // nothing left but a 5-foot step: the turn ends by itself
  if (c.status !== 'active' || c.turn.standard || c.turn.move) return fightFrom(c, party);
  return advance(fightFrom(c, party));
}

// ---------------------------------------------------------------- the companion

const spellOf = (o: ActionOption) => allSpells.find((x) => x.id === (o.action as { spell: string }).spell)!;
/** A potion that heals: the kit's cure light wounds or a potion of a cure spell. */
const healsDrinker = (o: ActionOption) => o.action.type === 'potion' && (!o.action.item || healing(itemInfo(o.action.item).spell!));
const isCast = (o: ActionOption) => o.action.type === 'cast';
const targetOf = (o: ActionOption) => (o.action as { target?: string }).target;

/**
 * The companion's choice, from its profile (data/tactics.json) and only among its legal actions:
 * - everyone drinks a potion below 35% hp;
 * - the healer heals the ally with the lowest hp below 50%, keeps within 1 hex of the hero and saves its slots;
 * - the archer steps away from melee and shoots, else casts;
 * - the defender (and the others when nothing above applies) strikes the foe that threatens the hero.
 */
export function companionAction(fight: Fight, id = 'companion'): HeroAction {
  const options = memberActions(fight, id);
  const c = fight.combat;
  const me = fighter(c, id);
  const hero = heroOf(c);
  const companion = partyOf(fight)[id] as Companion;
  const tactic = companion.tactic;
  const pick = (p: (o: ActionOption) => boolean) => options.find(p)?.action;
  const levelOf = (o: ActionOption) => spellLevelFor(companion, spellOf(o)) ?? 0;
  if (me.hp / me.maxHp < 0.35) {
    const potion = pick(healsDrinker);
    if (potion) return potion;
  }
  const foes = foesOf(c, me);
  // the foe to strike: one next to the hero, else the nearest
  const focus = foes.filter((f) => dist(f, hero) <= 1).sort((a, b) => a.hp - b.hp)[0] ?? nearest(c, me);
  const onFocus = (o: ActionOption) => targetOf(o) === focus?.id;
  const harmful = options.filter((o) => isCast(o) && targetOf(o) && fighter(c, targetOf(o)!).side !== me.side && !healing(spellOf(o)))
    .sort((a, b) => levelOf(b) - levelOf(a) || Number(onFocus(b)) - Number(onFocus(a)));
  const slotSpell = harmful.find((o) => levelOf(o) > 0);
  const cantrip = harmful.find((o) => levelOf(o) === 0);
  const melee = options.filter((o) => o.action.type === 'attack' && (o.action as { mode: string }).mode === 'melee');
  const ranged = options.filter((o) => o.action.type === 'attack' && (o.action as { mode: string }).mode !== 'melee')
    .sort((a, b) => Number((b.action as { mode: string }).mode === 'ranged') - Number((a.action as { mode: string }).mode === 'ranged'));
  const pickOn = (list: ActionOption[]) => (list.find(onFocus) ?? list[0])?.action;
  // domain and school powers: the harmful ones like a cantrip that runs out, the healing ones for the fallen
  const powerOf = (o: ActionOption) => o.action.type === 'power' ? combatPowersOf(companion).find((p) => p.held.key === (o.action as { key: string }).key) : undefined;
  const powerShots = options.filter((o) => powerOf(o) && targetOf(o) && fighter(c, targetOf(o)!).side !== me.side);
  const powerShot = powerShots.find(onFocus) ?? powerShots[0];

  if (tactic === 'healer') {
    // the fallen first: a hero below 0 hit points has the lowest share
    const hurt = c.fighters.filter((f) => f.side === me.side && inFight(f) && f.hp / f.maxHp < 0.5).sort((a, b) => a.hp / a.maxHp - b.hp / b.maxHp);
    // channel energy heals everyone at once: worth it when the whole party is hurt
    const channelHeal = pick((o) => o.action.type === 'channel' && o.action.aim === 'heal');
    if (channelHeal && hurt.length >= 2) return channelHeal;
    for (const a of hurt) {
      const rebuke = a.hp < 0 && options.find((o) => (powerOf(o)?.held.power.effects ?? []).some((e) => e.type === 'heal') && (targetOf(o) ?? id) === a.id);
      if (rebuke) return rebuke.action;
      const heal = options.filter((o) => isCast(o) && healing(spellOf(o)) && (targetOf(o) ?? id) === a.id).sort((x, y) => levelOf(y) - levelOf(x))[0];
      if (heal) return heal.action;
    }
    const near = nearest(c, me);
    if (dist(me, hero) > 1 && near) {
      // back next to the hero: a 5-foot step when 2 hexes away, else a move towards it
      const dir = towards(me, hero);
      const step = pick((o) => o.action.type === 'step' && (o.action as { dir: number }).dir === dir);
      if (dist(me, hero) === 2 && step) return step;
      const move = pick((o) => o.action.type === (towards(me, near) === dir ? 'advance' : 'retreat'));
      if (move) return move;
    }
    // nobody to heal: a blessing on the party, then attacks from where it stands (behind the hero the foes cannot reach it)
    const party = options.find((o) => isCast(o) && !targetOf(o) && spellOf(o).targets?.who === 'allies' && !hero.buffs.some((x) => x.source === spellOf(o).id));
    if (party) return party.action;
    return pickOn(melee) ?? pickOn(ranged) ?? cantrip?.action ?? { type: 'end-turn' };
  }
  if (tactic === 'archer' && (ranged.length || harmful.length || options.some((o) => o.action.type === 'step'))) {
    if (foes.some((f) => threatens(f, me))) {
      const back = pick((o) => o.action.type === 'step' && !(o.label.includes('forward')));
      if (back) return back;
    }
    return slotSpell?.action ?? powerShot?.action ?? pickOn(ranged) ?? cantrip?.action ?? pickOn(melee) ?? pick((o) => o.action.type === 'advance') ?? { type: 'end-turn' };
  }
  return slotSpell?.action ?? pickOn(melee) ?? pick((o) => o.action.type === 'charge') ?? pick((o) => o.action.type === 'advance')
    ?? powerShot?.action ?? pickOn(ranged) ?? cantrip?.action ?? { type: 'end-turn' };
}

/** The companion's turn: actions from companionAction until its turn is spent. */
function companionTurn(c: Combat, party: Party, id: string) {
  const f = fighter(c, id);
  c.turn = freshTurn(f);
  for (let i = 0; i < 4 && c.status === 'active' && alive(f) && (c.turn.standard || c.turn.move); i++) {
    const fight = fightFrom(c, party);
    const action = companionAction(fight, id);
    if (action.type === 'end-turn') break;
    // the companion never invents an action (CLAUDE.md, principle 2)
    if (!memberActions(fight, id).some((o) => sameAction(o.action, action))) throw new Error(`Companion picked an illegal action: ${JSON.stringify(action)}`);
    const rng = rngFor(c);
    c.step++;
    act(c, party, id, action, rng);
    checkEnd(c);
  }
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
    const potion = pick(healsDrinker);
    if (potion) return potion;
  }
  const levelOf = (o: ActionOption) => spellLevelFor(fight.hero, spellOf(o)) ?? 0;
  const harmful = options.filter((o) => isCast(o) && targetOf(o) && fighter(fight.combat, targetOf(o)!).side !== 'hero')
    .sort((a, b) => levelOf(b) - levelOf(a));
  const melee = pick((o) => o.action.type === 'attack' && (o.action as { mode: string }).mode === 'melee');
  // spells with a slot first; cantrips when there is nobody to hit in melee, or for a wizard
  if (harmful[0] && levelOf(harmful[0]) > 0) return harmful[0].action;
  // then a power of the domain or school (fire bolt, force missile), and cantrips when nobody is in reach or for a wizard
  const power = options.find((o) => o.action.type === 'power' && targetOf(o) && fighter(fight.combat, targetOf(o)!).side !== 'hero');
  if (power && (!melee || fight.hero.classId === 'wizard')) return power.action;
  if (harmful[0] && (!melee || fight.hero.classId === 'wizard')) return harmful[0].action;
  return melee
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
