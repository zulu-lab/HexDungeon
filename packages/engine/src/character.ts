/**
 * Character creation and the character sheet (docs/motore-e-dati.md, «Decisioni prese»).
 * A build holds the player's choices; deriveCharacter works out every number of the sheet from it and the data.
 * The temporary sheet (apps/sheet) and the dungeon run (run.ts) both read these numbers: one rule, one place.
 */
import {
  arcaneSchools, characterClass, classes, feat, feats as allFeats, item, kit as classKit, MVP_CLASSES, MVP_MAX_LEVEL, race as raceById, rules, skills, spells as allSpells,
  type AbilityId, type CharacterClass, type Effect, type Feat, type Item, type Kit, type Race,
} from './data.ts';
import { evaluateFormula } from './formula.ts';
import { passivePowerEffects } from './powers.ts';

export type AbilityScores = Record<AbilityId, number>;

export const ABILITIES: AbilityId[] = ['str', 'dex', 'con', 'int', 'wis', 'cha'];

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

// ---------------------------------------------------------------- build

/** The player's choices. Everything else on the sheet is derived from these and the data. */
export interface CharacterBuild {
  name: string;
  race: string;
  classId: string;
  level: number;
  alignment: string;
  /** Races with a free bonus (human, half-elf, half-orc): the ability that gets it. */
  raceChoice: AbilityId | null;
  /** Point-buy scores, before racial modifiers. */
  scores: AbilityScores;
  /** +1 to an ability at levels 4, 8…: level → ability. */
  increases: Record<string, AbilityId>;
  /** Favored class bonus each level. */
  favored: 'hp' | 'skill';
  /** Slot id (featSlots) → feat id; a choice is written feat:choice (weapon-focus:longsword). */
  feats: Record<string, string>;
  ranks: Record<string, number>;
  /** Clerics: two domain ids. Wizards: the arcane school. */
  domains: string[];
  school: string | null;
  /** The weapon the hero fights with in the dungeon; by default the kit's first melee weapon. */
  weapon: string | null;
  /**
   * Cantrips (orisons for divine casters): a fixed number, chosen once, then cast at will (cantripSlots). Prepared
   * casters prepare perDay's level-0 count, spontaneous ones know the level-0 count of their spells-known table.
   */
  cantrips: string[];
  /** Wizards: the spells of level 1 and up in the spellbook (all cantrips are in it too). Prepared from after each rest. */
  spellbook: string[];
  /** Spontaneous casters (sorcerer, bard): the spells known of level 1 and up, by spell level; chosen at each new level. */
  spellsKnown: Record<string, string[]>;
  /**
   * Clerics: the energy they channel and turn prepared spells into (cures or inflict spells). A good cleric channels
   * positive energy, an evil one negative; a neutral one chooses once (energyOf).
   */
  energy: 'positive' | 'negative' | null;
  /** Specialist wizards: the two opposition schools, whose spells take two slots to prepare. */
  opposition: string[];
}

export interface FeatSlot {
  /** Stable id, so a feat stays in its slot when the level changes: general-3, race, class-2. */
  id: string;
  kind: 'general' | 'race' | 'class';
  level: number;
  label: string;
  /** Class bonus feats that must be combat feats (fighter). */
  combatOnly: boolean;
}

const effectsOf = (r: Race) => r.traits.flatMap((t) => t.effects ?? []);
const hasRule = (r: Race, id: string) => effectsOf(r).some((e) => e.type === 'rule' && e.id === id);
const baseFeat = (id: string) => id.split(':')[0]!;
const signed = (n: number) => (n === 0 ? '' : n > 0 ? `+${n}` : `${n}`);

/** Feats taken for one weapon, skill or school: written feat:choice (weapon-focus:longsword, spell-focus:evocation). */
export const FEAT_CHOICES: Record<string, 'weapon' | 'skill' | 'school'> = {
  'weapon-focus': 'weapon', 'greater-weapon-focus': 'weapon', 'weapon-specialization': 'weapon', 'greater-weapon-specialization': 'weapon',
  'skill-focus': 'skill', 'spell-focus': 'school', 'greater-spell-focus': 'school',
};

/** A cleric's energy: positive for a good one, negative for an evil one, the choice for a neutral one (null: none yet or not a cleric). */
export function energyOf(b: Pick<CharacterBuild, 'classId' | 'alignment' | 'energy'>): 'positive' | 'negative' | null {
  if (!characterClass(b.classId).spells?.spontaneous) return null;
  if (['lg', 'ng', 'cg'].includes(b.alignment)) return 'positive';
  if (['le', 'ne', 'ce'].includes(b.alignment)) return 'negative';
  return b.energy ?? null;
}

/** Whether a build is a cleric that has to choose its energy (neither good nor evil). */
export const choosesEnergy = (b: Pick<CharacterBuild, 'classId' | 'alignment'>): boolean =>
  !!characterClass(b.classId).spells?.spontaneous && !['lg', 'ng', 'cg', 'le', 'ne', 'ce'].includes(b.alignment);

/** Whether a build is a specialist wizard, which chooses two opposition schools. */
export const hasOpposition = (b: Pick<CharacterBuild, 'classId' | 'school'>): boolean =>
  !!characterClass(b.classId).spells?.schoolSlot && !!b.school && arcaneSchools.some((x) => x.id === b.school && x.specialist);

/** The feat slots a build has at its level, ordered by level. */
export function featSlots(b: Pick<CharacterBuild, 'race' | 'classId' | 'level'>): FeatSlot[] {
  const cls = characterClass(b.classId);
  const r = raceById(b.race);
  const slots: FeatSlot[] = [];
  for (const l of rules.feats.levels) if (l <= b.level) slots.push({ id: `general-${l}`, kind: 'general', level: l, label: `Feat (level ${l})`, combatOnly: false });
  if (effectsOf(r).some((e) => e.type === 'rule' && e.id === 'bonus-feat' && e.feat === 'any')) {
    slots.push({ id: 'race', kind: 'race', level: 1, label: 'Racial bonus feat', combatOnly: false });
  }
  const bonus = cls.features.find((f) => f.id === 'bonus-feat');
  for (const l of bonus?.levels ?? []) {
    if (l <= b.level) slots.push({ id: `class-${l}`, kind: 'class', level: l, label: `${cls.name.en} bonus feat (level ${l})`, combatOnly: cls.id === 'fighter' });
  }
  return slots.sort((x, y) => x.level - y.level);
}

/** Alignments a class allows. */
export function allowedAlignments(classId: string): string[] {
  const a = characterClass(classId).alignment ?? {};
  const all = rules.alignments.map((x) => x.id);
  return a.allowed ?? all.filter((x) => !(a.forbidden ?? []).includes(x));
}

// ---------------------------------------------------------------- sheet

export interface AttackLine {
  weapon: string;
  mode: 'melee' | 'ranged' | 'thrown';
  attack: number;
  /** Dice plus the ability bonus ("1d8+3"). */
  damage: string;
  critical: { from: number; x: number };
  rangeIncrement?: number;
}

export interface SkillLine {
  /** null: trained only and no ranks. */
  total: number | null;
  ranks: number;
  classSkill: boolean;
  ability: AbilityId;
  /** Class skill bonus, armor check penalty, racial and feat bonuses. */
  other: number;
}

export interface CharacterSheet {
  build: CharacterBuild;
  race: Race;
  cls: CharacterClass;
  level: number;
  /** Final scores, with racial bonuses and increases. */
  abilities: AbilityScores;
  modifiers: AbilityScores;
  hitPoints: number;
  ac: number;
  touchAc: number;
  flatFootedAc: number;
  initiative: number;
  /** Hexes per move action. */
  speed: number;
  /** Base attack bonus of each attack at this level. */
  bab: number[];
  cmb: number;
  cmd: number;
  saves: { fortitude: number; reflex: number; will: number };
  armorCheckPenalty: number;
  kit: Kit | null;
  armor: Item | null;
  shield: Item | null;
  /** Base ids of the feats the character has, chosen and granted. */
  featIds: string[];
  featSlots: FeatSlot[];
  /** Feats the race grants (half-elf Skill Focus). */
  grantedFeats: string[];
  skillBudget: number;
  ranksSpent: number;
  maxRanks: number;
  skills: Record<string, SkillLine>;
  attacks: AttackLine[];
  /** The weapon used in the dungeon. */
  weapon: string | null;
  /** How many cantrips the character has at this level (0 for classes without them). */
  cantripSlots: number;
  /** The effects of the feats the character has, with the weapon, skill or school chosen for them (combat reads these). */
  featEffects: { feat: string; choice?: string; effect: Effect }[];
  /** Class features up to the level (feature ids). */
  features: string[];
}

/**
 * Cantrips at a level: the level-0 column of the spells per day for a prepared caster (spells prepared, each cast at
 * will), or of the spells-known table for a spontaneous one. Not spells per day.
 */
export function cantripCount(cls: CharacterClass, level: number): number {
  const sp = cls.spells;
  if (!sp) return 0;
  if (sp.minLevel === 0) return sp.perDay[level - 1]?.[0] ?? 0;
  if (sp.known && (sp.known.minLevel ?? 0) === 0) return sp.known.table[level - 1]?.[0] ?? 0;
  return 0;
}

/** The highest spell level a class casts at a character level (-1: none yet). */
export function maxSpellLevel(cls: CharacterClass, level: number): number {
  const sp = cls.spells;
  if (!sp) return -1;
  const row = sp.perDay[level - 1] ?? [];
  return row.length ? sp.minLevel + row.length - 1 : -1;
}

/** Full spell records of a class at one spell level, by id. */
const classSpellIds = (classId: string, level: number): string[] =>
  allSpells.filter((x) => x.detail === 'full' && x.levels[classId] === level).map((x) => x.id);

/** Wizards: how many spells of level 1 and up the book holds at a level (3 + Int modifier at 1st, then 2 per level). */
export function spellbookCapacity(cls: CharacterClass, level: number, intMod: number): number {
  const book = cls.spells?.book;
  if (!book) return 0;
  return evaluateFormula(book.starting.firstLevel, { intMod }).value + book.perLevel * (level - 1);
}

/** Spontaneous casters: the spells known of one spell level (1 and up) at a character level. */
export function knownCount(cls: CharacterClass, level: number, spellLevel: number): number {
  const sp = cls.spells;
  if (!sp || sp.mode !== 'spontaneous' || !sp.known) return 0;
  return sp.known.table[level - 1]?.[spellLevel - (sp.known.minLevel ?? 0)] ?? 0;
}

/** The spell levels (1 and up) a class casts at a character level. */
const castLevels = (cls: CharacterClass, level: number): number[] =>
  Array.from({ length: Math.max(0, maxSpellLevel(cls, level)) }, (_, i) => i + 1);

/**
 * The cantrips a class can choose: the full records of its level-0 spells (index entries do not play). A specialist
 * wizard's book has every cantrip but those of its opposition schools.
 */
export const cantripOptions = (classId: string, opposition: string[] = []): string[] =>
  allSpells.filter((x) => x.detail === 'full' && x.levels[classId] === 0 && !opposition.includes(x.school)).map((x) => x.id);

/** The number of a class feature at a level, from its values by level (trap sense +1 at 3rd, armor training 1 at 3rd); 0 before. */
export function featureValue(cls: CharacterClass, id: string, level: number): number {
  const f = cls.features.find((x) => x.id === id);
  const v = Object.entries((f?.values ?? {}) as Record<string, number | string>).filter(([l]) => Number(l) <= level).pop()?.[1];
  return typeof v === 'number' ? v : 0;
}

/** Every number on the sheet, from the build. Works for every class and level (the MVP limits are in playProblems). */
export function deriveCharacter(b: CharacterBuild): CharacterSheet {
  const r = raceById(b.race);
  const cls = characterClass(b.classId);
  const level = Math.max(1, Math.min(cls.table.length, b.level));
  const size = rules.sizes[r.size]!;
  const abilities = {} as AbilityScores;
  for (const a of ABILITIES) {
    let v = b.scores[a] + (r.abilityScores[a] ?? 0);
    if (r.abilityScores.choice && b.raceChoice === a) v += r.abilityScores.choice;
    for (const [l, ab] of Object.entries(b.increases)) if (Number(l) <= level && ab === a) v += rules.abilityScores.increases.value;
    abilities[a] = v;
  }
  const m = Object.fromEntries(ABILITIES.map((a) => [a, abilityModifier(abilities[a])])) as AbilityScores;
  const row = cls.table[level - 1]!;
  const bab = row.bab[0]!;

  const slots = featSlots({ ...b, level });
  const chosen = slots.map((s) => b.feats[s.id]).filter((f): f is string => !!f);
  const grantedFeats = effectsOf(r).filter((e) => e.type === 'rule' && e.id === 'bonus-feat' && e.feat !== 'any').map((e) => String(e.feat));
  const all = [...chosen, ...grantedFeats];
  const featEffects = all.flatMap((id) => {
    const [base, choice] = id.split(':') as [string, string | undefined];
    const f = allFeats.find((x) => x.id === base);
    return (f?.effects ?? []).map((effect) => ({ feat: base, ...(choice ? { choice } : {}), effect }));
  });
  const vars: Record<string, number> = { level, hitDice: level, bab, ...Object.fromEntries(ABILITIES.map((a) => [`${a}Mod`, m[a]])) };
  const value = (e: Effect, ranks = 0) => evaluateFormula((ranks >= 10 && e.valueWith10Ranks !== undefined ? e.valueWith10Ranks : e.value) as string | number, vars).value;
  /** Feat modifiers to a stat that always count (no "when"), for one choice if given. */
  const featMod = (stat: string, opts: { choice?: string; ranks?: number; type?: string; when?: string } = {}) => featEffects
    .filter(({ effect: e, choice }) => e.type === 'modifier' && e.stat === stat && (opts.when ? e.when === opts.when : !e.when)
      && (opts.choice === undefined || choice === opts.choice) && (opts.type === undefined || e.bonusType === opts.type))
    .reduce((sum, { effect }) => sum + value(effect, opts.ranks ?? 0), 0);
  const featRule = (id: string) => featEffects.filter(({ effect: e }) => e.type === 'rule' && e.id === id);
  // passive domain and school powers (Forewarned, Resistant Touch, Agile Feet...): modifiers that always count
  const powerEffects = passivePowerEffects(b, level);
  const powerMod = (stat: string) => powerEffects.filter(({ effect: e }) => e.type === 'modifier' && e.stat === stat && !e.when)
    .reduce((sum, { effect }) => sum + evaluateFormula(effect.value as string | number, vars).value, 0);
  const features = [...new Set(cls.table.slice(0, level).flatMap((row) => row.special))];

  // racial modifiers that always apply (no "when")
  const always = (stat: string) => effectsOf(r).filter((e) => e.type === 'modifier' && e.stat === stat && !e.when).reduce((s, e) => s + Number(e.value), 0);

  let hp = hitPoints(cls.id, level, abilities.con);
  if (b.favored === 'hp') hp += level;
  for (const { effect } of featRule('extra-hp')) hp += evaluateFormula(effect.formula as string, vars).value;

  const k = classKit(cls.id);
  const armor = k?.armor ? item(k.armor) : null;
  const shield = k?.shield ? item(k.shield) : null;
  // fighter's armor training: at each step 1 less armor check penalty and 1 more maximum Dex bonus (values by level)
  const trainingSteps = featureValue(cls, 'armor-training', level);
  const training = armor ? trainingSteps : 0;
  const maxDex = Math.min((armor?.maxDex ?? 99) + training, shield?.maxDex ?? 99);
  const dexAc = Math.min(m.dex, maxDex);
  const acp = Math.min(0, (armor?.armorCheckPenalty ?? 0) + training) + (shield?.armorCheckPenalty ?? 0);
  const dodge = featMod('ac', { type: 'dodge' });
  const gear = (armor?.acBonus ?? 0) + (shield ? (shield.acBonus ?? 0) + featMod('shield-ac') : 0);

  let speed = r.speed;
  // armor training also keeps the normal speed in medium armor (1st step) and in heavy armor (2nd step)
  const trainedFor = trainingSteps >= 2 ? ['medium', 'heavy'] : trainingSteps >= 1 ? ['medium'] : [];
  if (armor && armor.type !== 'light' && !trainedFor.includes(String(armor.type)) && !hasRule(r, 'speed-not-reduced-by-armor-or-load')) {
    speed = rules.speedInMediumOrHeavyArmor[String(r.speed)] ?? speed;
  }
  if (!armor || armor.type === 'light') speed += featMod('speed', { when: 'light-or-no-armor' });
  speed += powerMod('speed');
  const saveBonus = always('saves') + powerMod('saves');

  const perLevel = Math.max(1, evaluateFormula(rules.skills.ranksPerLevel, { classRanks: cls.skillRanks, intMod: m.int }).value);
  const skilled = hasRule(r, 'extra-skill-rank-per-level') ? 1 : 0;
  const skillBudget = level * (perLevel + skilled) + (b.favored === 'skill' ? level : 0);
  const maxRanks = evaluateFormula(rules.skills.maxRanks, { hitDice: level, level }).value;
  const classSkills = new Set(cls.classSkills);
  const skillLines: Record<string, SkillLine> = {};
  for (const s of skills) {
    const ranks = b.ranks[s.id] ?? 0;
    const classSkill = classSkills.has(s.id);
    const focus = featMod('chosen-skill', { choice: s.id, ranks }) + featMod(s.id, { ranks });
    const other = (classSkill && ranks > 0 ? rules.skills.classSkillBonus : 0) + (s.armorCheckPenalty ? acp : 0) + always(s.id) + focus + powerMod(s.id);
    skillLines[s.id] = { total: s.trainedOnly && ranks === 0 ? null : ranks + m[s.ability] + other, ranks, classSkill, ability: s.ability, other };
  }

  const attacks: AttackLine[] = [];
  for (const w of (k?.weapons ?? []).map((x) => item(x.id))) {
    const ranged = w.handling === 'ranged';
    const thrown = (w.groups ?? []).includes('thrown');
    const finesse = featRule('weapon-finesse').length > 0 && w.handling === 'light';
    const focus = featMod('chosen-weapon-attack', { choice: w.id });
    const special = featMod('chosen-weapon-damage', { choice: w.id });
    const dice = r.size === 'small' ? String(rules.smallWeaponDamage[w.damage ?? ''] ?? w.damage) : String(w.damage ?? '1d3');
    const strDamage = ranged ? 0 : w.handling === 'two-handed' ? Math.floor(m.str * 1.5) : m.str;
    const critical = w.critical ?? { from: 20, x: 2 };
    attacks.push({
      weapon: w.id, mode: ranged ? 'ranged' : 'melee', critical,
      attack: bab + (ranged ? m.dex : finesse ? Math.max(m.str, m.dex) : m.str) + size.attack + focus,
      damage: `${dice}${signed(strDamage + special)}`,
      ...(ranged ? { rangeIncrement: w.rangeIncrement } : {}),
    });
    if (thrown && !ranged) {
      attacks.push({ weapon: w.id, mode: 'thrown', critical, attack: bab + m.dex + size.attack + focus, damage: `${dice}${signed(m.str + special)}`, rangeIncrement: w.rangeIncrement });
    }
  }
  const melee = attacks.find((a) => a.mode === 'melee')?.weapon ?? attacks[0]?.weapon ?? null;
  const weapon = b.weapon && attacks.some((a) => a.weapon === b.weapon) ? b.weapon : melee;

  return {
    build: b, race: r, cls, level, abilities, modifiers: m, cantripSlots: cantripCount(cls, level),
    hitPoints: hp,
    ac: 10 + gear + dexAc + size.ac + dodge,
    touchAc: 10 + dexAc + size.ac + dodge,
    flatFootedAc: 10 + gear + size.ac + Math.min(0, m.dex),
    initiative: m.dex + featMod('initiative') + powerMod('initiative'),
    speed,
    bab: row.bab,
    cmb: bab + m.str + size.cmbCmd,
    cmd: 10 + bab + m.str + m.dex + size.cmbCmd + dodge,
    saves: {
      fortitude: row.fortitude + m.con + saveBonus + featMod('fortitude') + powerMod('fortitude'),
      reflex: row.reflex + m.dex + saveBonus + featMod('reflex') + powerMod('reflex'),
      will: row.will + m.wis + saveBonus + featMod('will') + powerMod('will'),
    },
    armorCheckPenalty: acp,
    kit: k, armor, shield,
    featIds: [...new Set(all.map(baseFeat))],
    featSlots: slots, grantedFeats,
    skillBudget, ranksSpent: Object.values(b.ranks).reduce((s, v) => s + v, 0), maxRanks,
    skills: skillLines, attacks, weapon, featEffects, features,
  };
}

// ---------------------------------------------------------------- checks

/** Prerequisites of a feat the character does not meet, in words. */
export function unmetPrerequisites(f: Feat, c: CharacterSheet): string[] {
  const p = f.prerequisites ?? {};
  const out: string[] = [];
  const has = (id: string) => c.featIds.includes(baseFeat(id));
  const featName = (id: string) => allFeats.find((x) => x.id === baseFeat(id))?.name.en ?? id;
  for (const [a, v] of Object.entries(p.abilityScores ?? {})) if (c.abilities[a as AbilityId] < v!) out.push(`${a.toUpperCase()} ${v}`);
  if (p.bab && c.bab[0]! < p.bab) out.push(`BAB +${p.bab}`);
  for (const x of p.feats ?? []) if (!has(x)) out.push(featName(x));
  if (p.featsOneOf && !p.featsOneOf.some(has)) out.push(`one of ${p.featsOneOf.map(featName).join(', ')}`);
  for (const [k, v] of Object.entries(p.classLevel ?? {})) if (c.cls.id !== k || c.level < v) out.push(`${k} ${v}`);
  if (p.casterLevel && !(c.cls.spells && evaluateFormula(c.cls.spells.casterLevel, { level: c.level }).value >= p.casterLevel)) out.push(`caster level ${p.casterLevel}`);
  for (const [k, v] of Object.entries(p.ranks ?? {})) if ((c.build.ranks[k] ?? 0) < v) out.push(`${v} ranks in ${k}`);
  const features = new Set(c.cls.table.slice(0, c.level).flatMap((r) => r.special));
  for (const x of p.features ?? []) if (!features.has(x)) out.push(x);
  if (p.featuresOneOf && !p.featuresOneOf.some((x) => features.has(x))) out.push(`one of ${p.featuresOneOf.join(', ')}`);
  // races: a half-orc counts as an orc and a half-elf as an elf
  const raceIds = [c.race.id, ...(c.race.id.startsWith('half-') ? [c.race.id.slice(5)] : [])];
  if (p.races && !p.races.some((r) => raceIds.includes(r))) out.push(p.races.join(' or '));
  const traits = new Set((c.race.traits ?? []).map((t) => t.id));
  if (p.racialTraits && !p.racialTraits.some((t) => traits.has(t))) out.push(`racial trait ${p.racialTraits.join(' or ')}`);
  if (p.characterLevel && c.level < p.characterLevel) out.push(`character level ${p.characterLevel}`);
  const row = c.cls.table[c.level - 1] as unknown as Record<string, number> | undefined;
  for (const [k, v] of Object.entries(p.baseSave ?? {})) if ((row?.[k] ?? 0) < v!) out.push(`base ${k} save +${v}`);
  if (p.channelDice && !(features.has('channel-energy') && Math.floor((c.level + 1) / 2) >= p.channelDice)) out.push(`channel energy ${p.channelDice}d6`);
  if (p.alignment === 'nonlawful' && c.build.alignment.startsWith('l')) out.push('a nonlawful alignment');
  if (p.ranksOneOf && !Object.entries(p.ranksOneOf).some(([k, v]) => Object.entries(c.build.ranks).some(([s, n]) => (s === k || s.startsWith(`${k}:`)) && n >= v))) {
    out.push(`ranks in ${Object.keys(p.ranksOneOf).join(' or ')}`);
  }
  if (p.teamworkFeats && allFeats.filter((x) => x.types.includes('teamwork') && c.featIds.includes(x.id)).length < p.teamworkFeats) out.push(`${p.teamworkFeats} other teamwork feat`);
  return out;
}

export interface FeatOption {
  /** The value to store in the slot: a feat id, or feat:choice. */
  id: string;
  label: string;
  feat: Feat;
  /** Missing prerequisites, in words: empty when the character qualifies. */
  unmet: string[];
}

/** Feats a slot can take, with their choices (Weapon Focus per kit weapon, Skill Focus per skill), sorted by name. */
/** The feats of a sheet as written in the build, with their choices (weapon-focus:longsword), chosen and granted. */
const chosenFeats = (c: CharacterSheet): string[] => [...c.featSlots.map((s) => c.build.feats[s.id]).filter((f): f is string => !!f), ...c.grantedFeats];

export function featOptions(c: CharacterSheet, slot: FeatSlot): FeatOption[] {
  const out: FeatOption[] = [];
  for (const f of [...allFeats].sort((a, b) => a.name.en.localeCompare(b.name.en))) {
    if (slot.combatOnly && !f.types.includes('combat')) continue;
    const unmet = unmetPrerequisites(f, c);
    const kind = FEAT_CHOICES[f.id];
    // a feat for one choice needs its prerequisite feats for the same choice (Weapon Specialization: Weapon Focus with that weapon)
    const sameChoice = (choice: string, name: string) => [...unmet, ...(f.prerequisites?.feats ?? [])
      .filter((p) => FEAT_CHOICES[baseFeat(p)] && !chosenFeats(c).includes(`${baseFeat(p)}:${choice}`) && c.featIds.includes(baseFeat(p)))
      .map((p) => `${allFeats.find((x) => x.id === baseFeat(p))?.name.en ?? p} (${name})`)];
    const each = (choices: { id: string; name: string }[]) => {
      for (const x of choices) out.push({ id: `${f.id}:${x.id}`, label: `${f.name.en} (${x.name.toLowerCase()})`, feat: f, unmet: sameChoice(x.id, x.name.toLowerCase()) });
    };
    if (kind === 'weapon') each((c.kit?.weapons ?? []).map((w) => ({ id: w.id, name: item(w.id).name.en })));
    else if (kind === 'skill') each(skills.map((s) => ({ id: s.id, name: s.name.en })));
    else if (kind === 'school') each(arcaneSchools.filter((x) => x.specialist).map((x) => ({ id: x.id, name: x.name.en })));
    else out.push({ id: f.id, label: f.name.en, feat: f, unmet });
  }
  return out;
}

/** Rule errors in a build: the sheet shows them, and a hero with errors cannot enter the dungeon. */
export function buildProblems(b: CharacterBuild): string[] {
  const out: string[] = [];
  let c: CharacterSheet;
  try {
    c = deriveCharacter(b);
  } catch (e) {
    return [(e as Error).message];
  }
  const g = rules.abilityScores.generation;
  try {
    const cost = pointBuyCost(b.scores);
    if (cost > g.points) out.push(`Point buy: ${cost} of ${g.points} points spent`);
  } catch (e) {
    out.push((e as Error).message);
  }
  if (c.race.abilityScores.choice && !b.raceChoice) out.push('Choose the ability for the racial bonus');
  if (!allowedAlignments(b.classId).includes(b.alignment)) out.push(`Alignment ${b.alignment} is not allowed for the ${b.classId}`);
  if (choosesEnergy(b) && !b.energy) out.push('Choose the energy you channel: positive (cures) or negative (inflict spells)');
  if (hasOpposition(b)) {
    const opp = b.opposition ?? [];
    const ok = opp.length === 2 && new Set(opp).size === 2 && opp.every((x) => x !== b.school && arcaneSchools.some((s) => s.id === x && s.specialist));
    if (!ok) out.push('Choose two opposition schools, other than your own school');
  } else if ((b.opposition ?? []).length) out.push('Only a specialist wizard has opposition schools');
  for (const l of rules.abilityScores.increases.levels) {
    const a = b.increases[String(l)];
    if (a && !ABILITIES.includes(a)) out.push(`Unknown ability for the increase at level ${l}: ${a}`);
  }
  const taken = new Map<string, number>();
  for (const s of c.featSlots) {
    const id = b.feats[s.id];
    if (!id) continue;
    let f: Feat;
    try {
      f = feat(baseFeat(id));
    } catch {
      out.push(`Unknown feat: ${id}`);
      continue;
    }
    taken.set(id, (taken.get(id) ?? 0) + 1);
    if (s.combatOnly && !f.types.includes('combat')) out.push(`${f.name.en} is not a combat feat (${s.label})`);
    const miss = unmetPrerequisites(f, c);
    if (miss.length) out.push(`${f.name.en}: missing ${miss.join(', ')}`);
  }
  for (const [id, n] of taken) if (n > 1) out.push(`${feat(baseFeat(id)).name.en} is taken twice`);
  for (const [id, n] of Object.entries(b.ranks)) {
    if (!skills.some((s) => s.id === id)) out.push(`Unknown skill: ${id}`);
    else if (n < 0 || n > c.maxRanks) out.push(`${id}: ${n} ranks, at most ${c.maxRanks}`);
  }
  if (c.ranksSpent > c.skillBudget) out.push(`Skill ranks: ${c.ranksSpent} of ${c.skillBudget} spent`);
  const chosen = b.cantrips ?? [];
  const options = cantripOptions(b.classId, b.opposition ?? []);
  for (const id of chosen) {
    if (options.includes(id)) continue;
    const opposed = cantripOptions(b.classId).includes(id) ? allSpells.find((x) => x.id === id) : undefined;
    out.push(opposed ? `${opposed.name.en} is of an opposition school (${opposed.school}): it is not in the spellbook` : `${id} is not a cantrip of the ${b.classId}`);
  }
  if (new Set(chosen).size < chosen.length) out.push('A cantrip is chosen twice');
  if (chosen.length > c.cantripSlots) out.push(`Cantrips: ${chosen.length} chosen, ${c.cantripSlots} at this level`);
  // the wizard's spellbook
  const book = b.spellbook ?? [];
  const sp = c.cls.spells;
  if (book.length && !sp?.book) out.push(`The ${b.classId} has no spellbook`);
  if (sp?.book) {
    const top = maxSpellLevel(c.cls, c.level);
    for (const id of book) {
      const l = allSpells.find((x) => x.id === id && x.detail === 'full')?.levels[b.classId];
      if (l === undefined || l < 1 || l > top) out.push(`${id} is not a ${b.classId} spell of level 1 to ${top}`);
    }
    if (new Set(book).size < book.length) out.push('A spell is twice in the spellbook');
    const cap = spellbookCapacity(c.cls, c.level, c.modifiers.int);
    if (book.length > cap) out.push(`Spellbook: ${book.length} spells, ${cap} at this level`);
    const higher = book.filter((id) => (allSpells.find((x) => x.id === id)?.levels[b.classId] ?? 1) > 1).length;
    if (higher > sp.book.perLevel * (c.level - 1)) out.push('Spellbook: the spells of the 1st level choice must be 1st-level spells');
  }
  // a spontaneous caster's spells known
  for (const [l, ids] of Object.entries(b.spellsKnown ?? {})) {
    if (!ids.length) continue;
    if (sp?.mode !== 'spontaneous') { out.push(`The ${b.classId} prepares spells: it has no spells known`); break; }
    const cap = knownCount(c.cls, c.level, Number(l));
    for (const id of ids) if (!classSpellIds(b.classId, Number(l)).includes(id)) out.push(`${id} is not a level-${l} ${b.classId} spell`);
    if (new Set(ids).size < ids.length) out.push(`A level-${l} spell is known twice`);
    if (ids.length > cap) out.push(`Spells known of level ${l}: ${ids.length}, ${cap} at this level`);
  }
  return out;
}

/** Choices still open (not errors): empty feat slots, ability increases, unspent skill ranks. */
export interface PendingChoices {
  feats: string[];
  increases: number[];
  ranks: number;
  /** Cantrips known still to choose (spontaneous casters: a prepared caster prepares them after each rest). */
  cantrips: number;
  /** Wizards: spells still to write in the spellbook. */
  spellbook: number;
  /** Spontaneous casters: spells known still to choose, by spell level. */
  spellsKnown: Record<string, number>;
}

export function pendingChoices(b: CharacterBuild): PendingChoices {
  const c = deriveCharacter(b);
  const sp = c.cls.spells;
  const book = b.spellbook ?? [];
  // what is open, never more than the full records the class has to choose from
  const bookRoom = sp?.book ? castLevels(c.cls, c.level).flatMap((l) => classSpellIds(b.classId, l)).filter((id) => !book.includes(id)).length : 0;
  const known: Record<string, number> = {};
  if (sp?.mode === 'spontaneous') {
    for (const l of castLevels(c.cls, c.level)) {
      const have = (b.spellsKnown ?? {})[String(l)] ?? [];
      const open = Math.min(knownCount(c.cls, c.level, l), classSpellIds(b.classId, l).length) - have.length;
      if (open > 0) known[String(l)] = open;
    }
  }
  return {
    // a class with fewer full cantrip records than slots leaves nothing open
    cantrips: sp?.mode === 'spontaneous' ? Math.max(0, Math.min(c.cantripSlots, cantripOptions(b.classId, b.opposition ?? []).length) - (b.cantrips ?? []).length) : 0,
    spellbook: Math.max(0, Math.min(spellbookCapacity(c.cls, c.level, c.modifiers.int) - book.length, bookRoom)),
    spellsKnown: known,
    feats: c.featSlots.filter((s) => !b.feats[s.id]).map((s) => s.label),
    increases: rules.abilityScores.increases.levels.filter((l) => l <= c.level && !b.increases[String(l)]),
    ranks: Math.max(0, c.skillBudget - c.ranksSpent),
  };
}

/** What keeps a build out of the dungeon: rule errors plus the MVP limits (docs/piano.md). */
export function playProblems(b: CharacterBuild): string[] {
  const out = buildProblems(b);
  if (!(MVP_CLASSES as readonly string[]).includes(b.classId)) out.push(`The ${b.classId} comes after the MVP: the dungeon takes ${MVP_CLASSES.join(', ')}`);
  if (b.level > MVP_MAX_LEVEL) out.push(`Level ${b.level}: the MVP goes up to level ${MVP_MAX_LEVEL}`);
  if (!deriveCharacter(b).weapon) out.push('No weapon in the kit');
  return out;
}

// ---------------------------------------------------------------- pregenerated heroes

/** Ready-made human heroes, one per MVP class: valid builds that also show how a build is written. */
const PREGENERATED: Record<string, Omit<CharacterBuild, 'name' | 'race' | 'classId' | 'level' | 'favored' | 'increases'>> = {
  fighter: {
    alignment: 'ln', raceChoice: 'str', scores: { str: 16, dex: 13, con: 14, int: 10, wis: 12, cha: 8 },
    feats: { 'general-1': 'toughness', race: 'dodge', 'class-1': 'weapon-focus:longsword' },
    ranks: { perception: 1, climb: 1, intimidate: 1 }, domains: [], school: null, weapon: 'longsword', cantrips: [], spellbook: [], spellsKnown: {}, energy: null, opposition: [],
  },
  rogue: {
    alignment: 'cn', raceChoice: 'dex', scores: { str: 12, dex: 16, con: 12, int: 14, wis: 10, cha: 10 },
    feats: { 'general-1': 'weapon-finesse', race: 'dodge' },
    ranks: {
      perception: 1, stealth: 1, 'disable-device': 1, acrobatics: 1, 'sense-motive': 1, climb: 1, 'escape-artist': 1,
      'sleight-of-hand': 1, bluff: 1, diplomacy: 1, 'knowledge-dungeoneering': 1,
    },
    domains: [], school: null, weapon: 'short-sword', cantrips: [], spellbook: [], spellsKnown: {}, energy: null, opposition: [],
  },
  cleric: {
    alignment: 'ng', raceChoice: 'wis', scores: { str: 14, dex: 10, con: 14, int: 10, wis: 16, cha: 10 },
    feats: { 'general-1': 'toughness', race: 'improved-initiative' },
    ranks: { perception: 1, heal: 1, 'knowledge-religion': 1 }, domains: ['good', 'healing'], school: null, weapon: 'heavy-mace',
    cantrips: ['resistance', 'virtue', 'guidance'], spellbook: [], spellsKnown: {}, energy: null, opposition: [],
  },
  wizard: {
    alignment: 'n', raceChoice: 'int', scores: { str: 10, dex: 14, con: 14, int: 16, wis: 10, cha: 10 },
    feats: { 'general-1': 'toughness', race: 'dodge' },
    ranks: {
      'knowledge-arcana': 1, spellcraft: 1, perception: 1, 'knowledge-dungeoneering': 1, 'knowledge-planes': 1, linguistics: 1, appraise: 1,
    },
    domains: [], school: 'evocation', weapon: 'quarterstaff', cantrips: ['acid-splash', 'ray-of-frost', 'daze'],
    spellbook: ['magic-missile', 'mage-armor', 'sleep', 'color-spray', 'burning-hands', 'shield', 'shocking-grasp'], spellsKnown: {}, energy: null, opposition: ['divination', 'necromancy'],
  },
};

export function pregeneratedBuild(classId: string, name: string): CharacterBuild {
  const p = PREGENERATED[classId];
  if (!p) throw new Error(`No pregenerated hero for ${classId}`);
  return structuredClone({ ...p, name, race: 'human', classId, level: 1, favored: 'hp', increases: {} });
}

// ---------------------------------------------------------------- hero codes

const CODE_PREFIX = 'NH1.';

/** A build as a short text the player can copy from the sheet and paste elsewhere (base64 of the JSON). */
export function encodeBuild(b: CharacterBuild): string {
  const bytes = new TextEncoder().encode(JSON.stringify(b));
  return CODE_PREFIX + btoa(String.fromCharCode(...bytes));
}

/** Reads a hero code or a saved build, filling fields that older saves lack. Throws on text that is not a build. */
export function decodeBuild(code: string): CharacterBuild {
  const text = code.trim();
  if (!text.startsWith(CODE_PREFIX)) throw new Error('Not a hero code');
  let raw: unknown;
  try {
    const bin = atob(text.slice(CODE_PREFIX.length));
    raw = JSON.parse(new TextDecoder().decode(Uint8Array.from(bin, (ch) => ch.charCodeAt(0))));
  } catch {
    throw new Error('The hero code is damaged');
  }
  return normalizeBuild(raw);
}

/**
 * Builds saved before a choice existed keep playing as they did (docs/motore-e-dati.md, «Salvataggi vecchi»): a
 * neutral cleric saved without `energy` channels positive energy, the old house rule; a specialist wizard saved
 * without `opposition` gets the two opposition schools with the fewest of its spells. A build that has the field, even
 * empty, is left as it is: the sheet asks for the choice.
 */
export function migrateBuild<T>(raw: T): T {
  if (!raw || typeof raw !== 'object') return raw;
  const o = raw as Partial<CharacterBuild>;
  if (typeof o.classId !== 'string' || !classes.some((c) => c.id === o.classId)) return raw;
  const out: Partial<CharacterBuild> = { ...o };
  if (o.energy === undefined) out.energy = choosesEnergy({ classId: o.classId, alignment: String(o.alignment ?? 'n') }) ? 'positive' : null;
  if (o.opposition === undefined) {
    out.opposition = hasOpposition({ classId: o.classId, school: o.school ?? null }) ? defaultOpposition(o.school!, [...(o.spellbook ?? []), ...(o.cantrips ?? [])]) : [];
  }
  return out as T;
}

/** Two opposition schools for a specialist: the ones with the fewest of the given spells, in the order of the data. */
export function defaultOpposition(school: string, spellIds: string[]): string[] {
  const count = (x: string) => spellIds.filter((id) => allSpells.find((sp) => sp.id === id)?.school === x).length;
  return arcaneSchools.filter((x) => x.specialist && x.id !== school).map((x) => x.id)
    .map((id, i) => ({ id, i, n: count(id) })).sort((a, b) => a.n - b.n || a.i - b.i).slice(0, 2).map((x) => x.id);
}

/** Checks the shape of a build from outside (a code, a save) and fills the optional fields. */
export function normalizeBuild(raw: unknown): CharacterBuild {
  const o = migrateBuild((raw ?? {}) as Partial<CharacterBuild>);
  if (typeof o.race !== 'string' || typeof o.classId !== 'string' || typeof o.level !== 'number' || typeof o.scores !== 'object' || !o.scores) {
    throw new Error('Not a hero build');
  }
  for (const a of ABILITIES) if (typeof o.scores[a] !== 'number') throw new Error(`Score missing: ${a}`);
  return {
    name: String(o.name ?? ''), race: o.race, classId: o.classId, level: o.level, alignment: String(o.alignment ?? 'n'),
    raceChoice: o.raceChoice ?? null, scores: { ...o.scores }, increases: { ...(o.increases ?? {}) },
    favored: o.favored === 'skill' ? 'skill' : 'hp', feats: { ...(o.feats ?? {}) }, ranks: { ...(o.ranks ?? {}) },
    domains: [...(o.domains ?? [])], school: o.school ?? null, weapon: o.weapon ?? null,
    cantrips: Array.isArray(o.cantrips) ? o.cantrips.map(String) : [],
    spellbook: Array.isArray(o.spellbook) ? o.spellbook.map(String) : [],
    spellsKnown: Object.fromEntries(Object.entries(o.spellsKnown ?? {}).map(([l, ids]) => [l, Array.isArray(ids) ? ids.map(String) : []])),
    energy: o.energy === 'positive' || o.energy === 'negative' ? o.energy : null,
    opposition: Array.isArray(o.opposition) ? o.opposition.map(String) : [],
  };
}
