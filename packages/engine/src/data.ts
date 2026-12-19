/**
 * Typed access to the game data in data/. The types cover only the fields the engine uses:
 * extend them when a rule needs more.
 */
import rulesJson from '../../../data/rules.json' with { type: 'json' };
import classesJson from '../../../data/classes.json' with { type: 'json' };
import racesJson from '../../../data/races.json' with { type: 'json' };
import spellsJson from '../../../data/spells.json' with { type: 'json' };
import conditionsJson from '../../../data/conditions.json' with { type: 'json' };
import monstersJson from '../../../data/monsters.json' with { type: 'json' };
import tacticsJson from '../../../data/tactics.json' with { type: 'json' };
import templatesJson from '../../../data/templates.json' with { type: 'json' };
import equipmentJson from '../../../data/equipment.json' with { type: 'json' };
import dungeonJson from '../../../data/dungeon.json' with { type: 'json' };
import skillsJson from '../../../data/skills.json' with { type: 'json' };
import featsJson from '../../../data/feats.json' with { type: 'json' };
import kitsJson from '../../../data/kits.json' with { type: 'json' };
import craftingJson from '../../../data/crafting.json' with { type: 'json' };
import materialsJson from '../../../data/materials.json' with { type: 'json' };
import domainsJson from '../../../data/domains.json' with { type: 'json' };
import schoolsJson from '../../../data/arcane-schools.json' with { type: 'json' };

export type AbilityId = 'str' | 'dex' | 'con' | 'int' | 'wis' | 'cha';
/** English name plus the Italian one (null until translated). */
export type Name = { en: string; it: string | null };

export interface Rules {
  abilityScores: {
    generation: { points: number; minScore: number; maxScore: number; costs: Record<string, number> };
    increases: { levels: number[]; value: number };
  };
  feats: { levels: number[] };
  skills: { ranksPerLevel: string; maxRanks: string; classSkillBonus: number };
  alignments: { id: string; name: Name }[];
  /** Medium-size weapon dice → Small-size dice. */
  smallWeaponDamage: Record<string, string | number>;
  /** Base speed in hexes → speed in medium or heavy armor. */
  speedInMediumOrHeavyArmor: Record<string, number>;
  /** XP needed to reach each level, per track. */
  experience: { track: string; tracks: Record<string, number[]> };
  /** Size modifiers; space and reach in hexes. */
  sizes: Record<string, {
    ac: number; attack: number; cmbCmd: number; fly: number; stealth: number; gearWeightMultiplier: number;
    space: number; reach: { tall: number; long: number };
  }>;
}

export interface ClassTableRow {
  level: number;
  bab: number[];
  fortitude: number;
  reflex: number;
  will: number;
  special: string[];
}

export interface ClassFeature {
  id: string;
  name: Name;
  levels?: number[];
  text?: string;
  [field: string]: unknown;
}

export interface CharacterClass {
  id: string;
  name: Name;
  hitDie: number;
  skillRanks: number;
  classSkills: string[];
  /** allowed or forbidden alignment ids; a rule in words leaves every alignment open. */
  alignment: { allowed?: string[]; forbidden?: string[]; rule?: string };
  proficiencies: { weapons: string[]; armor: string[]; shields: string[] };
  features: ClassFeature[];
  /** Casters only; casterLevel is a formula on level. */
  spells?: {
    type: string; ability: AbilityId; mode: 'prepared' | 'spontaneous'; list: string; minLevel: number; perDay: number[][]; casterLevel: string;
    known?: { minLevel?: number; table: number[][] };
    /** One extra slot per spell level for a spell of the cleric's domains or of the wizard's school. */
    domainSlot?: number; schoolSlot?: number;
    /** Wizards: the spells in the book at level 1 (firstLevel is a formula) and the ones added at each new level. */
    book?: { starting: { cantrips: string; firstLevel: string }; perLevel: number };
    /** Clerics: a prepared spell can be lost for the spell of the same level listed here, by energy. */
    spontaneous?: { positive?: Record<string, string>; negative?: Record<string, string> };
  };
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
  /** choice: a bonus to one ability the player picks (human, half-elf, half-orc). */
  abilityScores: Partial<Record<AbilityId | 'choice', number>>;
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
  detail: 'index' | 'full';
  source: string;
  /** Full records only: */
  castingTime?: string;
  components?: string[];
  /** Close, medium, long and fixed ranges carry hexes: a number or a formula on level ("5 + floor(level / 2)"). */
  range?: { type: string; hexes?: number | string };
  /** value is a number or a formula on level ("level", "10 * level"); concentration may carry a max duration. */
  duration?: { unit: string; value?: number | string; max?: { unit: string; value: number | string }; dismissible?: boolean };
  savingThrow?: { type: 'fortitude' | 'reflex' | 'will'; outcome: string; harmless?: boolean } | null;
  spellResistance?: boolean;
  /** Who the spell reaches: self, creature(s), an area (who: enemies or allies, count) or an effect such as a ray. */
  targets?: { type: string; count?: number | string; max?: number | string; who?: string; filter?: string; totalHitDice?: number; [field: string]: unknown };
  descriptors?: string[];
  effects?: Effect[];
  text?: string;
}

export interface Condition {
  id: string;
  name: Name;
  text: string;
  effects: Effect[];
  source: string;
}

export interface MonsterAttack {
  name: string;
  type: string;
  /** null for swarms, which hit automatically. */
  bonus: number | null;
  /** Dice ("1d6+2"), a fixed amount (1) or null for an attack that deals no damage. */
  damage: string | number | null;
  damageType?: string;
  /** Damage added to a hit, such as "plus 1d6 fire". */
  extraDamage?: { dice: string; damageType: string }[];
  /** Ability damage of a hit, with the keys of the ability-damage primitive (shadow: 1d6 Str); drain: true for ability drain (wraith). */
  abilityDamage?: { stat: AbilityId; value: string | number; drain?: boolean }[];
  /** Other effects of a hit, with the primitives. */
  effects?: Effect[];
  critical?: { from: number; x: number };
  count?: number;
  rangeIncrement?: number;
  maxRange?: number;
  reach?: number;
  secondary?: boolean;
  special?: string;
}

/** A Bestiary monster. Index entries carry only id, name, cr, xp, type, source, verified and detail. */
export interface Monster {
  id: string;
  name: Name;
  /** Challenge rating as written: "1/3", "2". */
  cr: string;
  xp: number;
  type: string;
  source: string;
  verified: boolean;
  detail: 'index' | 'full';
  /** Full records only: */
  size?: string;
  alignment?: string;
  initiative?: number;
  ac?: { normal: number; touch: number; flatFooted: number };
  hp?: { dice: string; average: number };
  saves?: { fortitude: number; reflex: number; will: number };
  /** Hexes per movement mode: land, fly, swim, climb, burrow. */
  speed?: Record<string, number>;
  flyManeuverability?: 'clumsy' | 'poor' | 'average' | 'good' | 'perfect';
  /** Ids, with a value written as id:value ("channel-resistance:2"). */
  defenses?: string[];
  immunities?: string[];
  /** "5/magic", "5/cold-iron or good", "5/-" (nothing bypasses it). */
  damageReduction?: string | null;
  /** Energy resistance by damage type: { fire: 10 }. */
  resistances?: Record<string, number> | null;
  spellResistance?: number | null;
  attacks?: MonsterAttack[];
  abilityScores?: Partial<Record<AbilityId, number | null>>;
  bab?: number;
  cmb?: number;
  cmd?: number;
  feats?: string[];
  tactic?: string;
  /** A true dragon's age category ("wyrmling", "very-young"…). */
  ageCategory?: string;
  breathWeapon?: BreathWeapon;
  /** Poisons of its attacks (special "poison"): a save each round while it lasts, cured after `cure` saves in a row. */
  poisons?: { save: { type: 'fortitude' | 'reflex' | 'will'; dc: number }; effect: string; effects?: Effect[]; frequency?: { per: string; for?: { unit: string; value: string | number } }; cure?: number | null }[];
  /** Paralysis of its attacks (special "paralysis"): a save or paralyzed; races in `immune` are not affected. */
  paralysis?: { save: { type: 'fortitude' | 'reflex' | 'will'; dc: number }; duration: { unit: string; value: string | number }; immune?: string[] };
  /** Auras: a hero who starts its turn within the radius saves once against the effects. */
  auras?: { id: string; radius: number; save?: { type: 'fortitude' | 'reflex' | 'will'; dc: number }; effect: string; effects?: Effect[]; descriptors?: string[] }[];
  /** "vulnerability-to-fire" (half again as much damage), "light-sensitivity"... */
  weaknesses?: string[];
  /** Conditions it always has (a zombie is staggered). */
  permanentConditions?: string[];
  /** First and last dungeon floor where the monster appears (no longer used: encounters follow the party's level). */
  floors?: [number, number];
}

/** One shape of a breath weapon: a line or cone in hexes, with its save and what a failed save adds. */
export interface BreathForm {
  shape: 'line' | 'cone';
  length: number;
  /** Dice, or null for a breath that only carries onFail effects (sleep, slow). */
  damage: string | null;
  damageType?: string;
  save: { type: 'fortitude' | 'reflex' | 'will'; dc: number; onSave: 'half' | 'negates' };
  onFail?: Effect[];
}

/** A breath weapon: usable again after recharge (a duration in rounds), in one of its forms. */
export interface BreathWeapon {
  recharge: { unit: 'rounds'; value: string };
  forms: BreathForm[];
}

/** The profiles a companion can follow (data/dungeon.json companion.tactics). */
export type CompanionTactic = 'defender' | 'healer' | 'archer';

/** A tactical profile: plain-language rules the engine turns into choices (docs/motore-e-dati.md). */
export interface Tactic {
  id: string;
  rules: string[];
}

/** A creature template (celestial, fiendish) applied to a monster, for example by a summoning spell. */
export interface Template {
  id: string;
  name: Name;
  simple: boolean;
  usableWithSummons: boolean;
  /** Formula on hitDice: how much the CR grows. */
  crIncrease: string;
  senses?: Record<string, number>;
  /** Formula on cr. */
  spellResistance?: string;
  byHitDice: {
    minHitDice: number;
    maxHitDice: number | null;
    resistances: Record<string, number>;
    damageReduction: string | null;
  }[];
  specialAttacks?: { id: string; uses: string; effects: Effect[]; [field: string]: unknown }[];
}

/** An item of the starting equipment (weapons, armor, shields, gear). */
export interface Item {
  id: string;
  name: Name;
  category: 'weapon' | 'armor' | 'shield' | 'item';
  costCp: number;
  /** Weapons: */
  type?: string;
  handling?: string;
  damage?: string;
  critical?: { from: number; x: number };
  damageType?: string[];
  rangeIncrement?: number;
  groups?: string[];
  /** Armor and shields: */
  acBonus?: number;
  maxDex?: number | null;
  armorCheckPenalty?: number;
  weightLb?: number;
  effects?: Effect[];
}

export interface Skill {
  id: string;
  name: Name;
  ability: AbilityId;
  trainedOnly: boolean;
  armorCheckPenalty: boolean;
  source: string;
}

export interface Feat {
  id: string;
  name: Name;
  types: string[];
  benefit: string;
  prerequisites?: {
    abilityScores?: Partial<Record<AbilityId, number>>;
    bab?: number;
    feats?: string[];
    featsOneOf?: string[];
    classLevel?: Record<string, number>;
    casterLevel?: number;
    ranks?: Record<string, number>;
    features?: string[];
    featuresOneOf?: string[];
    /** Any of these races (a half-orc counts as an orc, a half-elf as an elf). */
    races?: string[];
    /** One of these racial traits. */
    racialTraits?: string[];
    characterLevel?: number;
    baseSave?: Partial<Record<'fortitude' | 'reflex' | 'will', number>>;
    channelDice?: number;
    /** nonlawful, nongood...: an alignment the character must not have. */
    alignment?: string;
    ranksOneOf?: Record<string, number>;
    /** Teamwork feats: where the ally with the same feat must be, and how many other teamwork feats are needed. */
    ally?: string;
    teamworkFeats?: number;
    other?: string;
  };
  effects?: Effect[];
  repeatable?: boolean;
  source: string;
}

/** A class's starting kit (data/kits.json). */
export interface Kit {
  class: string;
  weapons: { id: string; quantity: number }[];
  armor: string | null;
  shield: string | null;
  items: { id: string; quantity: number }[];
  leftoverCp: number;
}

/** A save in house-rule data: the dc is a formula on depth. */
export interface DungeonSave {
  type: 'fortitude' | 'reflex' | 'will';
  dc: string | number;
  outcome: 'negates' | 'half';
}

/**
 * A skill check outside a fight (dungeon.json skillChecks): the best of `skills` (skill ids, or ability ids for a plain
 * ability check) against a dc formula on depth, by the best member of the party or by the hero alone.
 */
export interface SkillCheck {
  skills: string[];
  dc: string | number;
  by: 'party' | 'hero';
  /** Mishaps: what a success does to the effects. */
  outcome?: 'negates' | 'half';
}

export interface Domain {
  id: string;
  name: Name;
  spells: Record<string, { id: string; limit?: string }>;
  [field: string]: unknown;
}

/** The hex dungeon's house rules (data/dungeon.json). */
export interface DungeonRules {
  floor: { cells: string | number; lastFloor: number; restOnDescent: string | number; roundsPerMove: number };
  events: { weights: Record<string, number> };
  encounter: {
    apl: { smallParty: number; adjustSmall: number; largeParty: number; adjustLarge: number };
    crXp: { cr: string; xp: number }[];
    difficulties: { id: EncounterDifficulty; crOffset: number }[];
    zones: {
      count: string | number;
      rings: { closeness: number; weights: Partial<Record<EncounterDifficulty, number>> }[];
      lair: EncounterDifficulty;
      climax: EncounterDifficulty;
      climaxAfter: number;
      wandering: EncounterDifficulty;
      wanderingChance: number;
      soloEasierChance: number;
    };
    maxCreatures: number;
    minFill: number;
    excludedCreatures: string[];
  };
  treasure: {
    coinsCp: string | number;
    items: { id: string; chance: number }[];
    /** Sometimes a locked chest: opening it adds its own coins and items. */
    lockedChest: {
      chance: number; text: string; check: SkillCheck; coinsCp: string | number; items: { id: string; chance: number }[];
      /** A wizard's spellbook in the chest: some spells of the class list, up to a spell level that grows with the floor. */
      spellbook: { chance: number; class: string; spells: string; maxSpellLevel: string };
    };
  };
  traps: {
    id: string; name: Name; spot: SkillCheck;
    /** A trap spotted can be disarmed for XP; a failure by springsOnFailureBy or more sets it off. */
    disarm: { check: SkillCheck; xp: string | number; springsOnFailureBy: number };
    save: DungeonSave; effects: Effect[];
  }[];
  mishaps: { id: string; name: Name; text: string; save?: DungeonSave; check?: SkillCheck; effects: Effect[] }[];
  chanceEncounters: {
    creatures: { id: string; name: Name }[];
    attitudes: Record<string, number>;
    /** The check that wins a stranger over by one step, by its attitude. */
    improve: Record<'indifferent' | 'unfriendly', SkillCheck>;
    /** What a friendly stranger does for the hero, and a little more with a skilled hand. */
    friendly: { text: string; effects: Effect[]; bonus: { text: string; check: SkillCheck; effects: Effect[] } };
    /** What a stranger still unfriendly does. */
    unfriendly: { text: string; effects: Effect[] };
  };
  cells: { terrains: string[]; lights: { id: string; weight: string | number }[] };
  /** The AI companion (run.ts, combat.ts). */
  companion: {
    tactics: CompanionTactic[];
    defaultTactic: Record<string, CompanionTactic>;
    defaultClass: Record<string, string>;
    personalities: string[];
    recoverHp: number;
  };
  /** The lobby between dungeons (lobby.ts). */
  lobby: {
    newDungeonDepth: string | number;
    rest: { costCp: string | number };
    spellItems: { maxSpellLevel: string | number; casterLevel: string | number };
    merchants: { id: string; name: Name; sells: 'potion' | 'scroll' | 'magic-item' }[];
    magicItems: MagicItem[];
    /** Wizards learn spells beyond the free ones by copying them into the spellbook (lobby.ts). */
    spellLearning: { check: SkillCheck; writingCostCp: string | number; teacher: { name: Name; feeCp: string | number } };
    /** How many items of each slot count at once. */
    slots: Record<string, number>;
  };
  /** The combat screen's line (combat.ts): distances in hexes. */
  combat: { startDistance: string | number; rangedStartDistance: string | number; escapeDistance: number; maxRounds: number; deathAt: number };
}

/** A magic item of the lobby's dealer: worn in a slot, its modifiers count while it is held. */
export interface MagicItem {
  id: string;
  name: Name;
  slot: string;
  /** Bought for a weapon or armor of the party (plus-1-weapon:longsword): it counts only while that one is held. */
  appliesTo?: 'weapon' | 'armor';
  pricing: string;
  bonus: number;
  costCp: number;
  minLevel: number;
  effects: Effect[];
}

/** Item creation rules (data/crafting.json): only the fields the engine uses. */
export interface Crafting {
  mundane: { masterwork: { componentPrice: { weapon: number; 'armor-or-shield': number } } };
  magic: {
    sellPrice: string;
    zeroLevelSpellValue: number;
    /** The skill of the creation check (spellcraft), its DC on the item's caster level, and what the maker pays. */
    skill: string;
    checkDc: string;
    creationCost: string;
    itemsPerDay: number;
    itemTypes: { id: string; feat: string; basePrice?: string; spellLevels?: [number, number]; excludedRange?: string }[];
  };
}

/** A crafting material found in the dungeon (data/materials.json). */
export interface Material {
  id: string;
  name: Name;
  source: string;
  feat: string;
  size: string;
  saleValueCp: number;
}

/** Difficulty of a fight, from easy (APL - 1) to epic (APL + 3): data/dungeon.json encounter.difficulties. */
export type EncounterDifficulty = 'easy' | 'average' | 'challenging' | 'hard' | 'epic';

export const rules = rulesJson as unknown as Rules;
export const classes = classesJson as unknown as CharacterClass[];
export const races = racesJson as unknown as Race[];
export const spells = (spellsJson as unknown as { spells: Spell[] }).spells;
export const conditions = conditionsJson as unknown as Condition[];
export const monsters = (monstersJson as unknown as { monsters: Monster[] }).monsters;
export const tactics = tacticsJson as unknown as Tactic[];
export const templates = (templatesJson as unknown as { templates: Template[] }).templates;
export const equipment = equipmentJson as unknown as Item[];
export const dungeonRules = dungeonJson as unknown as DungeonRules;
export const skills = skillsJson as unknown as Skill[];
export const feats = featsJson as unknown as Feat[];
export const kits = kitsJson as unknown as Kit[];
export const crafting = craftingJson as unknown as Crafting;
export const materials = (materialsJson as unknown as { materials: Material[] }).materials;
/** Cleric domains: the domain spell of each spell level. */
export const domains = (domainsJson as unknown as { domains: Domain[] }).domains;
/** The arcane schools of the wizard (data/arcane-schools.json): the eight schools a specialist picks from, and universalist. */
export interface ArcaneSchool { id: string; name: Name; specialist: boolean }
export const arcaneSchools = schoolsJson as unknown as ArcaneSchool[];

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
export const condition = (id: string): Condition => find(conditions, id, 'condition');
export const monster = (id: string): Monster => find(monsters, id, 'monster');
export const tactic = (id: string): Tactic => find(tactics, id, 'tactic');
export const template = (id: string): Template => find(templates, id, 'template');
export const item = (id: string): Item => find(equipment, id, 'item');
export const skill = (id: string): Skill => find(skills, id, 'skill');
export const feat = (id: string): Feat => find(feats, id, 'feat');
export const kit = (classId: string): Kit | null => kits.find((k) => k.class === classId) ?? null;

/** Spells with a full record that a class can cast at the given spell level. */
export function playableSpells(classId: string, level: number): Spell[] {
  return spells.filter((s) => s.detail === 'full' && s.levels[classId] === level);
}
