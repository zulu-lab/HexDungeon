/**
 * A run through the dungeon: the hero, moves from cell to cell, events and their outcome, the descent.
 * Every function is pure: it takes a state and returns a new one, so the state is the save file and the server can
 * replay a move with the same seed and check it. Fights are simplified for phase 2 (docs/roadmap.md): the hero and the
 * creatures trade attacks until one side falls; the full combat screen comes in phase 3.
 */
import { createRng, roll, type Roll } from './dice.ts';
import { deriveCharacter, playProblems, type CharacterBuild, type CharacterSheet } from './character.ts';
import { dungeonRules, item, monster, MVP_MAX_LEVEL, rules, type DungeonSave, type Effect, type MonsterAttack } from './data.ts';
import { cellEvent, generateFloor, seedFrom, type CellEvent, type Floor } from './dungeon.ts';
import { evaluateFormula } from './formula.ts';
import { areAdjacent, neighbors, parseHexKey, hexKey } from './hex.ts';

// ---------------------------------------------------------------- hero

/**
 * The hero in the dungeon: the build from the character sheet plus what changes on the way (level, XP, hit points,
 * coins, items). Every number of the sheet is derived from the build at the hero's level (character.ts).
 */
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
    hp: c.hitPoints, maxHp: c.hitPoints, coinsCp: c.kit?.leftoverCp ?? 0, items,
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

const signed = (n: number) => (n === 0 ? '' : n > 0 ? `+${n}` : `${n}`);

/** The numbers the dungeon uses, read from the character sheet. */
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

/** Adds XP; a new level (up to the MVP cap) gives its hit points and fills them. */
export function gainXp(h: Hero, xp: number): { hero: Hero; levelUp: boolean } {
  const track = rules.experience.tracks[rules.experience.track]!;
  const total = h.xp + xp;
  let level = h.level;
  while (level < MVP_MAX_LEVEL && total >= track[level]!) level++;
  if (level === h.level) return { hero: { ...h, xp: total }, levelUp: false };
  const maxHp = heroSheet({ ...h, level }).hitPoints;
  return { hero: { ...h, xp: total, level, maxHp, hp: maxHp }, levelUp: true };
}

// ---------------------------------------------------------------- outcomes

/** One line of the log; the dice are always shown to the player. */
export interface LogEntry {
  text: string;
  rolls?: Roll[];
}

export interface Outcome {
  event: CellEvent;
  /** What the narrator may use: "victory", "defeat", "avoided", "hit", "found", "met", "suffered". */
  result: string;
  notable: string[];
  log: LogEntry[];
  hpLost: number;
  xpGained: number;
  coinsCp: number;
  items: string[];
  /** Traps: whether the hero spotted it. */
  noticed?: boolean;
}

const d20 = (rng: () => number) => roll('1d20', rng);

/** Rolls a damage effect: dice, diceCount and bonus may be formulas on depth. */
function rollDamage(e: Effect, depth: number, rng: () => number): { total: number; rolls: Roll[] } {
  const count = e.diceCount === undefined ? 1 : evaluateFormula(e.diceCount as string, { depth }).value;
  const [, sides] = /^\d*d(\d+)$/.exec(String(e.dice)) ?? [];
  const expr = sides ? `${Math.max(1, count)}d${sides}` : String(e.dice);
  const r = roll(expr, rng);
  const bonus = e.bonus === undefined ? 0 : evaluateFormula(e.bonus as string, { depth }).value;
  return { total: Math.max(1, r.total + bonus), rolls: [r] };
}

function saveRoll(save: DungeonSave, bonus: number, depth: number, rng: () => number, log: LogEntry[]): boolean {
  const dc = evaluateFormula(save.dc, { depth }).value;
  const r = d20(rng);
  const ok = r.total + bonus >= dc;
  log.push({ text: `${save.type} save ${r.total}${signed(bonus)} = ${r.total + bonus} vs DC ${dc}: ${ok ? 'success' : 'failure'}`, rolls: [r] });
  return ok;
}

/** Effects of a trap or mishap on the hero. */
function applyEffects(effects: Effect[], save: DungeonSave | undefined, saved: boolean, depth: number,
  rng: () => number, log: LogEntry[], out: Outcome, hero: Hero) {
  for (const e of effects) {
    if (e.type === 'damage') {
      if (saved && save?.outcome === 'negates') continue;
      const d = rollDamage(e, depth, rng);
      const total = saved && save?.outcome === 'half' ? Math.max(1, Math.floor(d.total / 2)) : d.total;
      out.hpLost += total;
      log.push({ text: `${total} ${e.damageType} damage${saved ? ' (half)' : ''}`, rolls: d.rolls });
    } else if (e.type === 'heal') {
      const r = roll(String(e.dice), rng);
      out.hpLost -= r.total;
      log.push({ text: `${r.total} hit points healed`, rolls: [r] });
    } else if (e.type === 'rule' && e.id === 'lose-coins') {
      const r = evaluateFormula(e.value as string, { depth }, rng);
      const lost = Math.min(hero.coinsCp, r.value * 100);
      out.coinsCp -= lost;
      log.push({ text: `${lost / 100} gp lost`, rolls: r.rolls });
    }
  }
}

interface Fighter { name: string; hp: number; ac: number; attacks: MonsterAttack[] }

/**
 * Attacks a monster makes each round in a simplified fight: nested lists are alternatives (the first is used), and
 * melee and ranged attacks are alternatives too, so a creature with melee attacks uses those, otherwise its ranged ones.
 */
function attackRoutine(attacks: MonsterAttack[] | undefined): MonsterAttack[] {
  const all = (attacks ?? []).map((a) => (Array.isArray(a) ? (a as unknown as MonsterAttack[])[0]! : a)).filter(Boolean);
  const ranged = (a: MonsterAttack) => a.type === 'ranged' || a.type === 'ranged-touch';
  const melee = all.filter((a) => !ranged(a));
  return melee.length ? melee : all;
}

function monsterDamage(a: MonsterAttack, rng: () => number): { total: number; rolls: Roll[] } {
  if (a.damage === null || a.damage === undefined) return { total: 0, rolls: [] };
  const rolls: Roll[] = [];
  let total = 0;
  if (typeof a.damage === 'number') total = a.damage;
  else { const r = roll(a.damage, rng); rolls.push(r); total = Math.max(1, r.total); }
  for (const x of a.extraDamage ?? []) { const r = roll(x.dice, rng); rolls.push(r); total += r.total; }
  return { total, rolls };
}

/** Simplified fight: the hero attacks first each round, then every creature makes its attacks. */
function fight(hero: Hero, creature: string, count: number, rng: () => number, out: Outcome) {
  const m = monster(creature);
  const s = heroStats(hero);
  const foes: Fighter[] = Array.from({ length: count }, (_, i) => ({
    name: count > 1 ? `${m.name.en} ${i + 1}` : m.name.en, hp: m.hp!.average, ac: m.ac!.normal, attacks: attackRoutine(m.attacks),
  }));
  let hp = hero.hp;
  let crits = 0;
  for (let round = 1; round <= 50 && hp > 0 && foes.some((f) => f.hp > 0); round++) {
    out.log.push({ text: `Round ${round}` });
    const target = foes.find((f) => f.hp > 0)!;
    const r = d20(rng);
    const hit = r.dice[0] === 20 || (r.dice[0] !== 1 && r.total + s.attackBonus >= target.ac);
    if (hit) {
      const d = roll(s.damage, rng);
      const dmg = Math.max(1, d.total);
      target.hp -= dmg;
      if (r.dice[0] === 20) crits++;
      out.log.push({ text: `${hero.name} hits ${target.name} (${r.total}${signed(s.attackBonus)} = ${r.total + s.attackBonus} vs AC ${target.ac}) for ${dmg}${target.hp <= 0 ? ': it falls' : ''}`, rolls: [r, d] });
    } else {
      out.log.push({ text: `${hero.name} misses ${target.name} (${r.total}${signed(s.attackBonus)} = ${r.total + s.attackBonus} vs AC ${target.ac})`, rolls: [r] });
    }
    for (const f of foes) {
      if (f.hp <= 0 || hp <= 0) continue;
      for (const a of f.attacks) {
        for (let n = 0; n < (a.count ?? 1) && hp > 0; n++) {
          if (a.bonus === null) { // swarms hit automatically
            const d = monsterDamage(a, rng);
            hp -= d.total;
            out.log.push({ text: `${f.name}'s ${a.name} deals ${d.total}`, rolls: d.rolls });
            continue;
          }
          const ar = d20(rng);
          const ahit = ar.dice[0] === 20 || (ar.dice[0] !== 1 && ar.total + a.bonus >= s.ac);
          if (!ahit) { out.log.push({ text: `${f.name}'s ${a.name} misses (${ar.total}${signed(a.bonus)} = ${ar.total + a.bonus} vs AC ${s.ac})`, rolls: [ar] }); continue; }
          const d = monsterDamage(a, rng);
          hp -= d.total;
          out.log.push({ text: `${f.name}'s ${a.name} hits (${ar.total}${signed(a.bonus)} = ${ar.total + a.bonus} vs AC ${s.ac}) for ${d.total}`, rolls: [ar, ...d.rolls] });
        }
      }
    }
  }
  out.hpLost += hero.hp - hp;
  if (hp > 0) {
    out.result = 'victory';
    out.xpGained = m.xp * count;
    out.log.push({ text: `Victory: ${out.xpGained} XP` });
  } else {
    out.result = 'defeat';
  }
  if (crits) out.notable.push('hero landed a critical hit');
  const left = hp / hero.maxHp;
  if (hp > 0 && left < 0.25) out.notable.push('hero ended barely standing');
}

/** Rolls the outcome of an event for the hero. Pure: the generator decides every die. */
export function resolveEvent(event: CellEvent, hero: Hero, depth: number, rng: () => number): Outcome {
  const out: Outcome = { event, result: '', notable: [], log: [], hpLost: 0, xpGained: 0, coinsCp: 0, items: [] };
  const s = heroStats(hero);
  switch (event.type) {
    case 'encounter':
      fight(hero, event.creature, event.count, rng, out);
      break;
    case 'treasure': {
      const t = dungeonRules.treasure;
      const coins = evaluateFormula(t.coinsCp, { depth }, rng);
      out.coinsCp = coins.value;
      out.log.push({ text: `${coins.value / 100} gp`, rolls: coins.rolls });
      for (const it of t.items) {
        const r = roll('1d100', rng);
        if (r.total <= it.chance) { out.items.push(it.id); out.log.push({ text: `${item(it.id).name.en} (${r.total} ≤ ${it.chance})`, rolls: [r] }); }
      }
      out.result = 'found';
      break;
    }
    case 'trap': {
      const trap = dungeonRules.traps.find((t) => t.id === event.trap)!;
      const dc = evaluateFormula(trap.perceptionDc, { depth }).value;
      const p = d20(rng);
      const noticed = p.total + s.perception >= dc;
      out.log.push({ text: `Perception ${p.total}${signed(s.perception)} = ${p.total + s.perception} vs DC ${dc}: ${noticed ? 'noticed' : 'not noticed'}`, rolls: [p] });
      out.noticed = noticed;
      if (noticed) { out.result = 'avoided'; break; }
      const saved = saveRoll(trap.save, s[trap.save.type], depth, rng, out.log);
      applyEffects(trap.effects, trap.save, saved, depth, rng, out.log, out, hero);
      out.result = out.hpLost ? 'hit' : 'avoided';
      break;
    }
    case 'chance-encounter': {
      const c = dungeonRules.chanceEncounters;
      out.result = 'met';
      out.log.push({ text: `The ${c.creatures.find((x) => x.id === event.creature)!.name.en} is ${event.attitude}` });
      if (event.attitude === 'friendly') {
        out.log.push({ text: c.friendly.text });
        applyEffects(c.friendly.effects, undefined, false, depth, rng, out.log, out, hero);
      }
      break;
    }
    case 'mishap': {
      const m = dungeonRules.mishaps.find((x) => x.id === event.mishap)!;
      out.log.push({ text: m.text });
      const saved = m.save ? saveRoll(m.save, s[m.save.type], depth, rng, out.log) : false;
      applyEffects(m.effects, m.save, saved, depth, rng, out.log, out, hero);
      out.result = 'suffered';
      break;
    }
  }
  return out;
}

// ---------------------------------------------------------------- run state (the save file)

export interface RunState {
  /** 2: the hero carries the build of the character sheet. */
  version: 2;
  seed: number;
  depth: number;
  /** Actions taken: each one rolls its dice from its own stream, so a replay gives the same rolls. */
  turn: number;
  position: string;
  visited: string[];
  hero: Hero;
  status: 'exploring' | 'dead' | 'won';
  /** Whether the last move went back to a visited cell. */
  revisit: boolean;
  /** The last event and the one before, for the screen and the narrator. */
  last: { cell: string; outcome: Outcome } | null;
  previous: { cell: string; outcome: Outcome } | null;
}

const floors = new Map<string, Floor>();
/** The floor of a state, regenerated from the seed (and cached): the save file does not store it. */
export function currentFloor(s: Pick<RunState, 'seed' | 'depth'>): Floor {
  const k = `${s.seed}/${s.depth}`;
  if (!floors.has(k)) floors.set(k, generateFloor(s.seed, s.depth));
  return floors.get(k)!;
}

export function startRun(seed: number, hero: Hero): RunState {
  const floor = generateFloor(seed, 1);
  return { version: 2, seed, depth: 1, turn: 0, position: floor.entrance, visited: [floor.entrance], hero, status: 'exploring', revisit: false, last: null, previous: null };
}

/** Cells the hero can see: the visited ones and their neighbours. */
export function revealedCells(s: RunState): Set<string> {
  const floor = currentFloor(s);
  const seen = new Set<string>();
  for (const k of s.visited) {
    seen.add(k);
    for (const n of neighbors(parseHexKey(k))) if (floor.cells[hexKey(n)]) seen.add(hexKey(n));
  }
  return seen;
}

export function canMoveTo(s: RunState, key: string): boolean {
  return s.status === 'exploring' && !!currentFloor(s).cells[key] && areAdjacent(parseHexKey(s.position), parseHexKey(key));
}

/** Moves to a neighbouring cell. A new cell triggers its event; a visited one triggers nothing. */
export function moveTo(s: RunState, key: string): RunState {
  if (!canMoveTo(s, key)) throw new Error(`Cannot move from ${s.position} to ${key}`);
  const turn = s.turn + 1;
  if (s.visited.includes(key)) return { ...s, turn, position: key, revisit: true };
  const floor = currentFloor(s);
  const event = cellEvent(floor, key, s.seed);
  let hero = s.hero;
  let last: RunState['last'] = null;
  if (event) {
    const outcome = resolveEvent(event, hero, s.depth, createRng(seedFrom(s.seed, 'turn', turn)));
    hero = {
      ...hero,
      hp: Math.min(hero.maxHp, Math.max(0, hero.hp - outcome.hpLost)),
      coinsCp: hero.coinsCp + outcome.coinsCp,
      items: [...hero.items, ...outcome.items],
    };
    if (outcome.xpGained) {
      const g = gainXp(hero, outcome.xpGained);
      hero = g.hero;
      if (g.levelUp) outcome.log.push({ text: `Level ${hero.level}! Hit points restored` });
    }
    last = { cell: key, outcome };
  }
  return {
    ...s, turn, position: key, visited: [...s.visited, key], hero, revisit: false,
    status: hero.hp <= 0 ? 'dead' : 'exploring',
    last: last ?? s.last, previous: last ? s.last : s.previous,
  };
}

/** Drinks a potion of cure light wounds, if the hero has one. */
export function usePotion(s: RunState): RunState {
  const id = 'potion-of-cure-light-wounds';
  const i = s.hero.items.indexOf(id);
  if (i < 0 || s.status !== 'exploring') throw new Error('No potion to drink');
  const turn = s.turn + 1;
  const heal = item(id).effects!.find((e) => e.type === 'heal')!;
  const r = roll(String(heal.dice), createRng(seedFrom(s.seed, 'turn', turn)));
  const items = [...s.hero.items];
  items.splice(i, 1);
  const hp = Math.min(s.hero.maxHp, s.hero.hp + r.total);
  const outcomeLog: LogEntry = { text: `Potion: +${hp - s.hero.hp} hp`, rolls: [r] };
  return { ...s, turn, hero: { ...s.hero, hp, items }, last: s.last && { ...s.last, outcome: { ...s.last.outcome, log: [...s.last.outcome.log, outcomeLog] } } };
}

export const isOnStairs = (s: RunState): boolean => currentFloor(s).stairs === s.position;

/** Goes down the stairs; past the last floor the run is won. */
export function descend(s: RunState): RunState {
  if (!isOnStairs(s) || s.status !== 'exploring') throw new Error('Not on the stairs');
  if (s.depth >= dungeonRules.floor.lastFloor) return { ...s, turn: s.turn + 1, status: 'won' };
  const rest = evaluateFormula(dungeonRules.floor.restOnDescent, { level: s.hero.level }).value;
  const hero = { ...s.hero, hp: Math.min(s.hero.maxHp, s.hero.hp + rest) };
  const next = { ...s, hero, depth: s.depth + 1, turn: s.turn + 1 };
  const floor = currentFloor(next);
  return { ...next, position: floor.entrance, visited: [floor.entrance], revisit: false, last: null, previous: s.last };
}

// ---------------------------------------------------------------- narrator facts

/** Names of an event as the narrator may write them (it names only what is listed). */
function eventFacts(e: CellEvent, outcome: Outcome): Record<string, unknown> {
  switch (e.type) {
    case 'encounter':
      return { type: 'encounter', enemies: Array.from({ length: e.count }, () => monster(e.creature).name.en.toLowerCase()) };
    case 'treasure':
      return { type: 'treasure', items: [...(outcome.coinsCp > 0 ? [`${outcome.coinsCp / 100} gold pieces`] : []), ...outcome.items.map((i) => item(i).name.en.toLowerCase())] };
    case 'trap':
      return { type: 'trap', name: dungeonRules.traps.find((t) => t.id === e.trap)!.name.en, noticed: outcome.noticed === true };
    case 'chance-encounter':
      // prompt v1 spells the type chance_encounter
      return { type: 'chance_encounter', creature: dungeonRules.chanceEncounters.creatures.find((c) => c.id === e.creature)!.name.en, attitude: e.attitude };
    case 'mishap': {
      const m = dungeonRules.mishaps.find((x) => x.id === e.mishap)!;
      return { type: 'mishap', name: m.name.en, description: m.text };
    }
  }
}

/** The FACTS object for the narrator (narrator/system-prompt-v1.txt) about the cell just entered. */
export function narratorFacts(s: RunState): Record<string, unknown> {
  const floor = currentFloor(s);
  const cell = floor.cells[s.position]!;
  const exits = neighbors(parseHexKey(cell.key)).filter((n) => floor.cells[hexKey(n)]).length;
  const here = !s.revisit && s.last && s.last.cell === s.position ? s.last : null;
  const prev = here ? s.previous : s.last;
  return {
    floor: s.depth,
    cell: { id: cell.id, terrain: cell.terrain, light: cell.light, exits, revisit: s.revisit },
    ...(prev ? { previous_event: { ...eventFacts(prev.outcome.event, prev.outcome), outcome: prev.outcome.result, notable: prev.outcome.notable } } : {}),
    event: here ? eventFacts(here.outcome.event, here.outcome) : null,
    hero: { name: s.hero.name, class: s.hero.classId, condition: heroCondition(s.hero) },
    player_input: null,
  };
}
