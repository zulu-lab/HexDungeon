/**
 * A run through the dungeon: the hero, moves from cell to cell, events and their outcome, the descent.
 * Every function is pure: it takes a state and returns a new one, so the state is the save file and the server can
 * replay a move with the same seed and check it. An encounter opens the combat screen (combat.ts): the run waits in
 * the "fighting" status until the fight ends, one action of the hero at a time (fightAction).
 */
import { createRng, roll, type Roll } from './dice.ts';
import { applyLevelChoices, gainXp, heroCondition, heroSheet, heroStats, skillBonus, type Companion, type Hero, type LevelChoices } from './hero.ts';
import { featureValue, normalizeBuild } from './character.ts';
import { autoHeroAction, beginFight, castBetweenFights, heroAct, type Combat, type Fight, type FoeGroup, type HeroAction } from './combat.ts';
import { tickEffects } from './effects.ts';
import { defaultPlan, preparationProblems, prepareSpells, restSpells, type SpellPlan } from './spellcasting.ts';
import type { LogEntry } from './log.ts';
import { dungeonRules, item, monster, skills, spells, type DungeonSave, type Effect, type SkillCheck } from './data.ts';
import { itemInfo, spellbookId } from './items.ts';
import { cellEvent, generateFloor, seedFrom, type CellEvent, type Floor, type PartyContext } from './dungeon.ts';
import { evaluateFormula } from './formula.ts';
import { areAdjacent, neighbors, parseHexKey, hexKey } from './hex.ts';

// ---------------------------------------------------------------- outcomes

const signed = (n: number) => (n === 0 ? '' : n > 0 ? `+${n}` : `${n}`);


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
  /** Traps: whether the party spotted it, and whether it was disarmed. */
  noticed?: boolean;
  disarmed?: boolean;
  /** Treasure: whether a locked chest was there, and whether it was opened. */
  chest?: 'opened' | 'locked';
  /** Chance encounters: the stranger's attitude after the party tried to win it over. */
  attitude?: string;
  /** The skill checks rolled, in order: who tried, which skill, and how it went. */
  checks: CheckResult[];
}

export interface CheckResult {
  /** The skill or ability id (null: nobody in the party could try). */
  skill: string | null;
  who: string | null;
  total: number | null;
  dc: number;
  success: boolean;
}

const ABILITY_NAMES: Record<string, string> = { str: 'Strength', dex: 'Dexterity', con: 'Constitution', int: 'Intelligence', wis: 'Wisdom', cha: 'Charisma' };
/** A skill or ability as the player reads it. */
export const checkName = (id: string): string => ABILITY_NAMES[id] ?? skills.find((x) => x.id === id)?.name.en ?? id;

/**
 * A skill check outside a fight (dungeon.json skillChecks): the member allowed to try with the best total, on the
 * best of the listed skills, rolls d20 against the dc. Nobody can try a skill that needs a rank nobody has.
 */
function skillCheck(check: SkillCheck, party: Hero[], depth: number, rng: () => number, out: Outcome, trap = false): CheckResult & { margin: number } {
  const dc = evaluateFormula(check.dc, { depth }).value;
  let best: { who: Hero; skill: string; bonus: number } | null = null;
  for (const who of check.by === 'hero' ? party.slice(0, 1) : party) {
    for (const skill of check.skills) {
      const base = skillBonus(who, skill);
      // trapfinding (rogue): half the level, at least 1, on Perception to find traps and on Disable Device
      const finder = base !== null && heroSheet(who).features.includes('trapfinding') && (skill === 'disable-device' || (trap && skill === 'perception'))
        ? Math.max(1, Math.floor(who.level / 2)) : 0;
      const bonus = base === null ? null : base + finder;
      if (bonus !== null && (!best || bonus > best.bonus)) best = { who, skill, bonus };
    }
  }
  if (!best) {
    out.log.push({ text: `Nobody can try ${check.skills.map(checkName).join(' or ')}: it needs training` });
    const res = { skill: null, who: null, total: null, dc, success: false };
    out.checks.push(res);
    return { ...res, margin: -Infinity };
  }
  const r = d20(rng);
  const total = r.total + best.bonus;
  const success = total >= dc;
  out.log.push({ text: `${best.who.name}: ${checkName(best.skill)} ${r.total}${signed(best.bonus)} = ${total} vs DC ${dc}: ${success ? 'success' : 'failure'}`, rolls: [r] });
  const res = { skill: best.skill, who: best.who.name, total, dc, success };
  out.checks.push(res);
  return { ...res, margin: total - dc };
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

/** Evasion: the feature, in light or no armor. */
const evades = (h: Hero) => heroSheet(h).features.includes('evasion') && (!h.armor || item(h.armor).type === 'light');

/** Effects of a trap or mishap on the hero. */
function applyEffects(effects: Effect[], save: (Pick<DungeonSave, 'outcome'> & { type?: string }) | undefined, saved: boolean, depth: number,
  rng: () => number, log: LogEntry[], out: Outcome, hero: Hero) {
  for (const e of effects) {
    if (e.type === 'damage') {
      if (saved && save?.outcome === 'negates') continue;
      // evasion (rogue, light or no armor): a Reflex save for half takes no damage
      if (saved && save?.outcome === 'half' && save.type === 'reflex' && evades(hero)) { log.push({ text: `${hero.name} evades the damage` }); continue; }
      const d = rollDamage(e, depth, rng);
      const total = saved && save?.outcome === 'half' ? Math.max(1, Math.floor(d.total / 2)) : d.total;
      out.hpLost += total;
      log.push({ text: `${total} ${e.damageType} damage${saved ? ' (half)' : ''}`, rolls: d.rolls });
    } else if (e.type === 'heal') {
      const r = roll(String(e.dice), rng);
      out.hpLost -= r.total;
      log.push({ text: `${r.total} hit points healed`, rolls: [r] });
    } else if (e.type === 'rule' && e.id === 'lose-coins') {
      if (saved && save?.outcome === 'negates') continue;
      const r = evaluateFormula(e.value as string, { depth }, rng);
      const full = Math.min(hero.coinsCp + out.coinsCp, r.value * 100);
      const lost = saved && save?.outcome === 'half' ? Math.floor(full / 2) : full;
      out.coinsCp -= lost;
      log.push({ text: `${lost / 100} gp lost${saved ? ' (half)' : ''}`, rolls: r.rolls });
    }
  }
}

/** Rolls a chance on 1d100 for each item; the ones that come up are found. */
function findItems(list: { id: string; chance: number }[], rng: () => number, out: Outcome) {
  for (const it of list) {
    const r = roll('1d100', rng);
    if (r.total <= it.chance) { out.items.push(it.id); out.log.push({ text: `${item(it.id).name.en} (${r.total} ≤ ${it.chance})`, rolls: [r] }); }
  }
}

/** Sometimes a wizard's spellbook in an opened chest, with some spells of the class list up to a level set by the floor. */
function findSpellbook(depth: number, rng: () => number, out: Outcome) {
  const b = dungeonRules.treasure.lockedChest.spellbook;
  const r = roll('1d100', rng);
  if (r.total > b.chance) return;
  const top = evaluateFormula(b.maxSpellLevel, { depth }).value;
  const pool = spells.filter((x) => x.detail === 'full' && (x.levels[b.class] ?? 0) >= 1 && x.levels[b.class]! <= top).map((x) => x.id);
  const n = Math.min(pool.length, evaluateFormula(b.spells, { depth }, rng).value);
  const ids: string[] = [];
  while (ids.length < n) {
    const pick = pool[Math.floor(rng() * pool.length)]!;
    if (!ids.includes(pick)) ids.push(pick);
  }
  if (!ids.length) return;
  const id = spellbookId(ids);
  out.items.push(id);
  out.log.push({ text: `${itemInfo(id).name} (${r.total} ≤ ${b.chance})`, rolls: [r] });
}

const ATTITUDES = ['unfriendly', 'indifferent', 'friendly'];

/**
 * Rolls the outcome of an event other than a fight. Pure: the generator decides every die. Hit points, coins and
 * items go to the hero; the companion, if there is one, can make the party's skill checks (dungeon.json skillChecks).
 */
export function resolveEvent(event: CellEvent, hero: Hero, depth: number, rng: () => number, companion: Hero | null = null): Outcome {
  const out: Outcome = { event, result: '', notable: [], log: [], hpLost: 0, xpGained: 0, coinsCp: 0, items: [], checks: [] };
  const party = companion ? [hero, companion] : [hero];
  const s = heroStats(hero);
  switch (event.type) {
    case 'encounter':
      throw new Error('Encounters are fought on the combat screen (beginFight)');
    case 'treasure': {
      const t = dungeonRules.treasure;
      const coins = evaluateFormula(t.coinsCp, { depth }, rng);
      out.coinsCp = coins.value;
      out.log.push({ text: `${coins.value / 100} gp`, rolls: coins.rolls });
      findItems(t.items, rng, out);
      const chest = roll('1d100', rng);
      if (chest.total <= t.lockedChest.chance) {
        out.log.push({ text: t.lockedChest.text, rolls: [chest] });
        const open = skillCheck(t.lockedChest.check, party, depth, rng, out);
        out.chest = open.success ? 'opened' : 'locked';
        if (open.success) {
          const more = evaluateFormula(t.lockedChest.coinsCp, { depth }, rng);
          out.coinsCp += more.value;
          out.log.push({ text: `In the chest: ${more.value / 100} gp`, rolls: more.rolls });
          findItems(t.lockedChest.items, rng, out);
          findSpellbook(depth, rng, out);
        } else out.log.push({ text: 'The chest stays shut' });
      }
      out.result = 'found';
      break;
    }
    case 'trap': {
      const trap = dungeonRules.traps.find((t) => t.id === event.trap)!;
      const spot = skillCheck(trap.spot, party, depth, rng, out, true);
      out.noticed = spot.success;
      if (spot.success) {
        const d = skillCheck(trap.disarm.check, party, depth, rng, out, true);
        out.disarmed = d.success;
        if (d.success) {
          out.xpGained = evaluateFormula(trap.disarm.xp, { depth }).value;
          out.log.push({ text: `The ${trap.name.en} is disarmed: ${out.xpGained} XP` });
          out.result = 'disarmed';
          break;
        }
        if (d.margin > -trap.disarm.springsOnFailureBy) {
          out.log.push({ text: d.skill ? `The ${trap.name.en} holds: the party goes around it` : `The party goes around the ${trap.name.en}` });
          out.result = 'avoided';
          break;
        }
        out.log.push({ text: `The ${trap.name.en} goes off!` });
        out.notable.push('a disarm attempt set the trap off');
      }
      // trap sense (rogue): a bonus on Reflex saves against traps
      const sense = trap.save.type === 'reflex' ? featureValue(heroSheet(hero).cls, 'trap-sense', hero.level) : 0;
      const saved = saveRoll(trap.save, s[trap.save.type] + sense, depth, rng, out.log);
      applyEffects(trap.effects, trap.save, saved, depth, rng, out.log, out, hero);
      out.result = out.hpLost ? 'hit' : 'avoided';
      break;
    }
    case 'chance-encounter': {
      const c = dungeonRules.chanceEncounters;
      out.result = 'met';
      const name = c.creatures.find((x) => x.id === event.creature)!.name.en;
      let attitude = event.attitude;
      out.log.push({ text: `The ${name} is ${attitude}` });
      if (attitude === 'indifferent' || attitude === 'unfriendly') {
        if (skillCheck(c.improve[attitude], party, depth, rng, out).success) {
          attitude = ATTITUDES[ATTITUDES.indexOf(attitude) + 1]!;
          out.log.push({ text: `The ${name} is now ${attitude}` });
        }
      }
      out.attitude = attitude;
      if (attitude === 'friendly') {
        out.log.push({ text: c.friendly.text });
        applyEffects(c.friendly.effects, undefined, false, depth, rng, out.log, out, hero);
        if (hero.hp - out.hpLost < hero.maxHp && skillCheck(c.friendly.bonus.check, party, depth, rng, out).success) {
          out.log.push({ text: c.friendly.bonus.text });
          applyEffects(c.friendly.bonus.effects, undefined, false, depth, rng, out.log, out, hero);
        }
      } else if (attitude === 'unfriendly') {
        out.log.push({ text: c.unfriendly.text });
        applyEffects(c.unfriendly.effects, undefined, false, depth, rng, out.log, out, hero);
      }
      break;
    }
    case 'mishap': {
      const m = dungeonRules.mishaps.find((x) => x.id === event.mishap)!;
      out.log.push({ text: m.text });
      let saved = false;
      if (m.check) saved = skillCheck(m.check, party, depth, rng, out).success;
      else if (m.save) saved = saveRoll(m.save, s[m.save.type], depth, rng, out.log);
      const how = m.check ? { outcome: m.check.outcome ?? 'negates' } : m.save;
      applyEffects(m.effects, how, saved, depth, rng, out.log, out, hero);
      out.result = saved && how?.outcome === 'negates' ? 'avoided' : 'suffered';
      break;
    }
  }
  return out;
}

// ---------------------------------------------------------------- run state (the save file)

export interface RunState {
  /** 6: the lobby and a new dungeon at each descent; 5: fights won on the floor; 4: the AI companion; 3: fights on the combat screen; 2 had simplified fights; 1 had no character sheet. */
  version: 6;
  seed: number;
  /** Dungeons entered so far, from 0: leaving for the lobby ends one, the next descent opens a new one (lobby.ts). */
  dungeon: number;
  depth: number;
  /** Actions taken: each one rolls its dice from its own stream, so a replay gives the same rolls. */
  turn: number;
  position: string;
  visited: string[];
  /** Cells of the fights won on this floor: a lair turns epic only after a series of them in its zone. */
  floorWins: string[];
  hero: Hero;
  /** The AI companion, if the run has one. */
  companion: Companion | null;
  /** lobby: between dungeons (lobby.ts), where the party rests, shops and finds a new companion. */
  status: 'exploring' | 'fighting' | 'lobby' | 'dead' | 'won';
  /** The fight in progress, while the status is "fighting". */
  combat: Combat | null;
  /** Where the hero came from: escaping a fight takes it back there, and the cell keeps its foes. */
  cameFrom: string | null;
  /** Whether the last move went back to a visited cell. */
  revisit: boolean;
  /** The last event and the one before, for the screen and the narrator. */
  last: { cell: string; outcome: Outcome } | null;
  previous: { cell: string; outcome: Outcome } | null;
}

const floors = new Map<string, Floor>();
/** The seed of the dungeon in play: the run's own for the first one, a new one for each later descent from the lobby. */
export const dungeonSeed = (s: Pick<RunState, 'seed' | 'dungeon'>): number => (s.dungeon ? seedFrom(s.seed, 'dungeon', s.dungeon) : s.seed);

/** The floor of a state, regenerated from the seed (and cached): the save file does not store it. */
export function currentFloor(s: Pick<RunState, 'seed' | 'depth' | 'dungeon'>): Floor {
  const seed = dungeonSeed(s);
  const k = `${seed}/${s.depth}`;
  if (!floors.has(k)) floors.set(k, generateFloor(seed, s.depth));
  return floors.get(k)!;
}

export function startRun(seed: number, hero: Hero, companion: Companion | null = null): RunState {
  const floor = generateFloor(seed, 1);
  return {
    version: 6, seed, dungeon: 0, depth: 1, turn: 0, position: floor.entrance, visited: [floor.entrance], floorWins: [], hero, companion, status: 'exploring', combat: null,
    cameFrom: null, revisit: false, last: null, previous: null,
  };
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

const emptyOutcome = (event: CellEvent): Outcome => ({ event, result: '', notable: [], log: [], hpLost: 0, xpGained: 0, coinsCp: 0, items: [], checks: [] });

/** Time passes on the map: the spells that last run down, and end at 0 (the panels show the time left). */
function passTime(s: RunState, rounds: number): RunState {
  const tick = <H extends Hero>(h: H): H => (h.effects?.length ? { ...h, effects: tickEffects(h.effects, rounds) } : h);
  return { ...s, hero: tick(s.hero), companion: s.companion && tick(s.companion) };
}

/** Moves to a neighbouring cell. A new cell triggers its event; a visited one triggers nothing. A fight opens the combat screen. */
export function moveTo(s: RunState, key: string): RunState {
  if (!canMoveTo(s, key)) throw new Error(`Cannot move from ${s.position} to ${key}`);
  const turn = s.turn + 1;
  s = passTime(s, dungeonRules.floor.roundsPerMove);
  if (s.visited.includes(key)) return { ...s, turn, position: key, revisit: true };
  const floor = currentFloor(s);
  const event = cellEvent(floor, key, dungeonSeed(s), partyContext(s));
  const moved = { ...s, turn, position: key, visited: [...s.visited, key], revisit: false, cameFrom: s.position };
  if (event?.type === 'encounter') {
    const fight = beginFight(seedFrom(dungeonSeed(s), 'fight', s.depth, key), s.hero, [{ creature: event.creature, count: event.count }], s.companion);
    const outcome = { ...emptyOutcome(event), result: 'fighting', log: fight.combat.log };
    return endIfOver({ ...moved, status: 'fighting', combat: fight.combat, hero: fight.hero, companion: fight.companion, last: { cell: key, outcome }, previous: s.last });
  }
  let hero = s.hero;
  let companion = s.companion;
  let last: RunState['last'] = null;
  if (event) {
    const outcome = resolveEvent(event, hero, s.depth, createRng(seedFrom(s.seed, 'turn', turn)), s.companion);
    hero = {
      ...hero,
      hp: Math.min(hero.maxHp, Math.max(0, hero.hp - outcome.hpLost)),
      coinsCp: hero.coinsCp + outcome.coinsCp,
      items: [...hero.items, ...outcome.items],
    };
    // XP outside a fight (a trap disarmed) is split like the XP of a fight
    const share = Math.floor(outcome.xpGained / partySize(s));
    outcome.xpGained = share;
    if (share) {
      const g = gainXp(hero, share);
      hero = g.hero;
      if (g.levelUp) outcome.log.push({ text: `${hero.name} reaches level ${hero.level}! Hit points restored; new choices on the level-up screen` });
      if (companion) {
        const k = gainXp(companion, share);
        companion = k.hero;
        if (k.levelUp) outcome.log.push({ text: `${companion.name} reaches level ${companion.level}! Hit points restored; new choices on the level-up screen` });
      }
    }
    last = { cell: key, outcome };
  }
  return {
    ...moved, hero, companion,
    status: hero.hp <= 0 ? 'dead' : 'exploring',
    last: last ?? s.last, previous: last ? s.last : s.previous,
  };
}

export const fightOf = (s: RunState): Fight => {
  if (s.status !== 'fighting' || !s.combat) throw new Error('No fight in progress');
  return { combat: s.combat, hero: s.hero, companion: s.companion };
};

/** One action of the hero on the combat screen; the foes answer until it is the hero's turn again. */
export function fightAction(s: RunState, action: HeroAction): RunState {
  const f = heroAct(fightOf(s), action);
  const last = s.last && { ...s.last, outcome: { ...s.last.outcome, log: f.combat.log } };
  return endIfOver({ ...s, turn: s.turn + 1, combat: f.combat, hero: f.hero, companion: f.companion, last });
}

/** Plays the rest of a fight with the autopilot (simulations, tests). */
export function autoResolveFight(s: RunState): RunState {
  let r = s;
  for (let i = 0; i < 2000 && r.status === 'fighting'; i++) r = fightAction(r, autoHeroAction(fightOf(r)));
  return r;
}

/** After a fight: XP and a new level, death, or the escape back to the cell the hero came from. */
function endIfOver(s: RunState): RunState {
  const c = s.combat;
  if (!c || c.status === 'active') return s;
  const outcome: Outcome = {
    ...s.last!.outcome, log: c.log, notable: [...new Set(c.notable)],
    result: c.status, xpGained: c.status === 'victory' ? c.xp : 0, hpLost: 0,
  };
  // the XP is split among the heroes of the party
  const share = Math.floor(outcome.xpGained / partySize(s));
  outcome.xpGained = share;
  let hero = s.hero;
  let companion = s.companion;
  if (share) {
    const g = gainXp(hero, share);
    hero = g.hero;
    if (g.levelUp) outcome.log = [...outcome.log, { text: `${hero.name} reaches level ${hero.level}! Hit points restored; new choices on the level-up screen` }];
    if (companion) {
      const k = gainXp(companion, share);
      companion = k.hero;
      if (k.levelUp) outcome.log = [...outcome.log, { text: `${companion.name} reaches level ${companion.level}! Hit points restored; new choices on the level-up screen` }];
    }
  }
  if (outcome.result === 'victory' && hero.hp / hero.maxHp < 0.25) outcome.notable.push('hero ended barely standing');
  // whoever was down but alive gets back up after the fight (house rule, data/dungeon.json companion.recoverHp)
  const recover = <H extends Hero>(h: H, notable: string): H => {
    if (h.hp > 0 || c.status === 'defeat') return h;
    outcome.notable.push(notable);
    const up = { ...h, hp: Math.min(h.maxHp, dungeonRules.companion.recoverHp) };
    outcome.log = [...outcome.log, { text: `${h.name} gets back up with ${up.hp} hp` }];
    return up;
  };
  if (companion && companion.hp <= dungeonRules.combat.deathAt) {
    outcome.notable.push('companion died');
    outcome.log = [...outcome.log, { text: `${companion.name} is dead: the party goes on without them` }];
    companion = null;
  }
  if (companion) companion = recover(companion, 'companion was knocked down');
  if (hero.hp > dungeonRules.combat.deathAt) hero = recover(hero, 'hero was knocked down');
  const floorWins = c.status === 'victory' ? [...(s.floorWins ?? []), s.last!.cell] : s.floorWins ?? [];
  const base = { ...s, hero, companion, floorWins, combat: null, last: { cell: s.last!.cell, outcome } };
  if (c.status === 'defeat') return { ...base, status: 'dead' };
  if (c.status === 'escaped') {
    // the foes keep the cell: coming back means the same fight
    const cell = s.last!.cell;
    return { ...base, status: 'exploring', position: s.cameFrom ?? s.position, visited: cell === s.cameFrom ? s.visited : s.visited.filter((k) => k !== cell) };
  }
  return { ...base, status: 'exploring' };
}

/** A practice fight outside the dungeon (the arena of the prototype): the same combat screen, any creatures. */
export function startPractice(seed: number, hero: Hero, groups: FoeGroup[], companion: Companion | null = null): RunState {
  const s = startRun(seed, hero, companion);
  const fight = beginFight(seedFrom(seed, 'practice'), hero, groups, companion);
  const event: CellEvent = { type: 'encounter', creature: groups[0]!.creature, count: groups[0]!.count };
  const outcome = { ...emptyOutcome(event), result: 'fighting', log: fight.combat.log };
  return endIfOver({ ...s, status: 'fighting', combat: fight.combat, hero: fight.hero, companion: fight.companion, cameFrom: s.position, last: { cell: s.position, outcome } });
}

/** The level-up screen: feats, ability increases and skill ranks of the levels gained, for the hero or the companion. */
export function chooseLevelUp(s: RunState, choices: LevelChoices, who: Who = 'hero'): RunState {
  if (s.status !== 'exploring' && s.status !== 'lobby') throw new Error('Level-up choices are made between fights');
  if (who === 'companion') {
    if (!s.companion) throw new Error('No companion');
    return { ...s, turn: s.turn + 1, companion: applyLevelChoices(s.companion, choices) };
  }
  return { ...s, turn: s.turn + 1, hero: applyLevelChoices(s.hero, choices) };
}

/** A prepared caster of the party chooses its spells, once after each rest (spellcasting.ts), between fights. */
export function prepareRunSpells(s: RunState, plan: SpellPlan, who: Who = 'hero'): RunState {
  if (s.status !== 'exploring' && s.status !== 'lobby') throw new Error('Spells are prepared between fights');
  if (who === 'companion') {
    if (!s.companion) throw new Error('No companion');
    return { ...s, turn: s.turn + 1, companion: prepareSpells(s.companion, plan) };
  }
  return { ...s, turn: s.turn + 1, hero: prepareSpells(s.hero, plan) };
}

/** Drinks a potion of cure light wounds from the drinker's own pack, if it has one. */
export function usePotion(s: RunState, who: Who = 'hero'): RunState {
  const id = 'potion-of-cure-light-wounds';
  const h = who === 'companion' ? s.companion : s.hero;
  const i = h?.items.indexOf(id) ?? -1;
  if (!h || i < 0 || s.status !== 'exploring') throw new Error('No potion to drink');
  const turn = s.turn + 1;
  const heal = item(id).effects!.find((e) => e.type === 'heal')!;
  const r = roll(String(heal.dice), createRng(seedFrom(s.seed, 'turn', turn)));
  const items = [...h.items];
  items.splice(i, 1);
  const hp = Math.min(h.maxHp, h.hp + r.total);
  const outcomeLog: LogEntry = { text: `${who === 'companion' ? `${h.name}: potion` : 'Potion'}: +${hp - h.hp} hp`, rolls: [r] };
  const next = { ...s, turn, last: s.last && { ...s.last, outcome: { ...s.last.outcome, log: [...s.last.outcome.log, outcomeLog] } } };
  return who === 'companion' ? { ...next, companion: { ...s.companion!, hp, items } } : { ...next, hero: { ...s.hero, hp, items } };
}

/** Casts a spell between fights (mage armor before opening the next door, a cure after a fight); it lasts on the map. */
export function castSpellBetweenFights(s: RunState, who: Who, choice: { spell: string; target?: string; item?: string }): RunState {
  if (s.status !== 'exploring') throw new Error('Spells outside a fight are cast while exploring');
  if (who === 'companion' && !s.companion) throw new Error('No companion');
  const turn = s.turn + 1;
  const r = castBetweenFights(s.hero, s.companion, who, choice, seedFrom(s.seed, 'turn', turn));
  const last = s.last && { ...s.last, outcome: { ...s.last.outcome, log: [...s.last.outcome.log, ...r.log] } };
  return { ...s, turn, hero: r.hero, companion: r.companion as Companion | null, last };
}

export const isOnStairs = (s: RunState): boolean => currentFloor(s).stairs === s.position;

/** Goes down the stairs; past the last floor the run is won. */
export function descend(s: RunState): RunState {
  if (!isOnStairs(s) || s.status !== 'exploring') throw new Error('Not on the stairs');
  if (s.depth >= dungeonRules.floor.lastFloor) return { ...s, turn: s.turn + 1, status: 'won' };
  // a rest on the stairs: hit points and the day's spells come back
  const rest = <H extends Hero>(h: H): H => ({
    ...restSpells(h), hp: Math.min(h.maxHp, h.hp + evaluateFormula(dungeonRules.floor.restOnDescent, { level: h.level }).value),
    effects: [], tempHp: 0,
  });
  const next = { ...s, hero: rest(s.hero), companion: s.companion && rest(s.companion), depth: s.depth + 1, turn: s.turn + 1, floorWins: [] };
  const floor = currentFloor(next);
  return { ...next, position: floor.entrance, visited: [floor.entrance], revisit: false, last: null, previous: s.last };
}

// ---------------------------------------------------------------- narrator facts

/** Names of an event as the narrator may write them (it names only what is listed). */
function eventFacts(e: CellEvent, outcome: Outcome): Record<string, unknown> {
  // the checks the party rolled: who tried which skill, and whether it worked (the narrator tells it, never rolls it)
  const checks = (outcome.checks ?? []).filter((c) => c.skill).map((c) => ({ skill: checkName(c.skill!).toLowerCase(), by: c.who, success: c.success }));
  return { ...baseFacts(e, outcome), ...(checks.length ? { skill_checks: checks } : {}) };
}
function baseFacts(e: CellEvent, outcome: Outcome): Record<string, unknown> {
  switch (e.type) {
    case 'encounter':
      return { type: 'encounter', enemies: Array.from({ length: e.count }, () => monster(e.creature).name.en.toLowerCase()), ...(outcome.result === 'fighting' ? { in_progress: true } : {}) };
    case 'treasure':
      return {
        type: 'treasure', items: [...(outcome.coinsCp > 0 ? [`${outcome.coinsCp / 100} gold pieces`] : []), ...outcome.items.map((i) => itemInfo(i).name.toLowerCase())],
        ...(outcome.chest ? { locked_chest: outcome.chest } : {}),
      };
    case 'trap':
      return {
        type: 'trap', name: dungeonRules.traps.find((t) => t.id === e.trap)!.name.en, noticed: outcome.noticed === true,
        ...(outcome.noticed ? { disarmed: outcome.disarmed === true, set_off: outcome.result === 'hit' } : {}),
      };
    case 'chance-encounter':
      // prompt v1 spells the type chance_encounter; attitude is the one after the party tried to win the stranger over
      return {
        type: 'chance_encounter', creature: dungeonRules.chanceEncounters.creatures.find((c) => c.id === e.creature)!.name.en,
        attitude: outcome.attitude ?? e.attitude, ...(outcome.attitude && outcome.attitude !== e.attitude ? { was: e.attitude } : {}),
      };
    case 'mishap': {
      const m = dungeonRules.mishaps.find((x) => x.id === e.mishap)!;
      return { type: 'mishap', name: m.name.en, description: m.text, avoided: outcome.result === 'avoided' };
    }
  }
}

/**
 * A saved run read back: the builds get the fields added since (migrateBuild), and a preparation that no longer fits
 * (a cantrip of a school now opposed) is redone by the game. Throws on a state that is not a run of version 6.
 */
export function migrateRun(raw: RunState): RunState {
  if (!raw || raw.version !== 6 || !raw.hero) throw new Error('Not a run of version 6');
  const fix = <H extends Hero>(h: H): H => {
    const m = { ...h, build: normalizeBuild(h.build) };
    return m.prepared && preparationProblems(m, m.prepared).length ? { ...m, prepared: defaultPlan(m, m.prepared) } : m;
  };
  return { ...raw, hero: fix(raw.hero), companion: raw.companion && fix(raw.companion) };
}

/** Who acts outside a fight: the hero or the companion. */
export type Who = 'hero' | 'companion';

/** Heroes in the party: the XP of a fight is split among them. */
export const partySize = (s: Pick<RunState, 'companion'>): number => (s.companion ? 2 : 1);

/** What the fights of a cell are built for: the levels of the heroes and the fights won on this floor. */
export const partyContext = (s: Pick<RunState, 'hero' | 'companion' | 'floorWins'>): PartyContext =>
  ({ levels: s.companion ? [s.hero.level, s.companion.level] : [s.hero.level], wins: s.floorWins ?? [] });

/**
 * The companion for the narrator, with the engine's choice of when it speaks (docs/narratore.md): after a fight it
 * was in, or when it is badly hurt; otherwise it stays quiet, so it does not comment on every cell.
 */
function companionFacts(s: RunState, here: RunState['last']): Record<string, unknown> {
  const k = s.companion!;
  const condition = heroCondition(k);
  const afterFight = here?.outcome.event.type === 'encounter' && here.outcome.result !== 'fighting';
  return {
    name: k.name, class: k.classId, personality: k.personality, condition,
    speak: s.status === 'exploring' && (afterFight || condition === 'badly hurt' || condition === 'barely standing'),
  };
}

/** The FACTS object for the narrator (narrator/system-prompt-v2.txt) about the cell just entered. */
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
    ...(s.companion ? { companion: companionFacts(s, here) } : {}),
    player_input: null,
  };
}
