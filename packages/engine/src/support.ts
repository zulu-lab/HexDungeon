/**
 * What has an effect in the dungeon today: feats, class features and skills. The sheet and the level-up screen show
 * the rest in grey ("no effect in the dungeon yet"), the way spellSupport (combat.ts) does for spells. Feats work
 * from their effects in data/feats.json: a feat whose every effect is a primitive the engine plays works.
 */
import { crafting, dungeonRules, skills, type Effect, type Feat } from './data.ts';

/** Rule ids of feats that the engine plays (character.ts, combat.ts, the crafting of lobby.ts). */
export const FEAT_RULES = new Set([
  'extra-hp', 'weapon-finesse', 'no-shooting-into-melee-penalty', 'combat-option', 'cleave', 'extra-attack',
  'extra-attacks-of-opportunity', 'channel-uses',
]);

/** Modifier stats of feats that the engine plays, and the situations ("when") it knows. */
const FEAT_STATS = new Set([
  ...skills.map((s) => s.id), 'ac', 'initiative', 'fortitude', 'reflex', 'will', 'speed', 'shield-ac', 'chosen-skill',
  'chosen-weapon-attack', 'chosen-weapon-damage', 'chosen-school-dc', 'ranged-attack-and-damage', 'critical-confirmation', 'channel-dc',
]);
const FEAT_SITUATIONS = new Set(['light-or-no-armor', 'within-6-hexes', 'provoked-by-moving']);

/** Item creation feats with a recipe the lobby makes (potions and scrolls: the others need caster level 5 or more). */
export const CRAFTED_TYPES = new Set(['potion', 'scroll']);

export interface FeatSupport {
  works: boolean;
  /** passive: always on; combat: an action or option on the combat screen; crafting: a button to make items. */
  how: 'passive' | 'combat' | 'crafting' | null;
}

const effectWorks = (e: Effect) => (e.type === 'rule' ? FEAT_RULES.has(String(e.id))
  : e.type === 'modifier' && FEAT_STATS.has(String(e.stat)) && (!e.when || FEAT_SITUATIONS.has(String(e.when))));

/** Whether a feat does something in the dungeon today, and how. */
export function featSupport(f: Feat): FeatSupport {
  if (f.types.includes('item-creation')) {
    const type = crafting.magic.itemTypes.find((t) => t.feat === f.id);
    return type && CRAFTED_TYPES.has(type.id) ? { works: true, how: 'crafting' } : { works: false, how: null };
  }
  const effects = f.effects ?? [];
  if (!effects.length || !effects.every(effectWorks)) return { works: false, how: null };
  const combat = effects.some((e) => e.type === 'rule' && ['combat-option', 'cleave', 'extra-attack'].includes(String(e.id)));
  return { works: true, how: combat ? 'combat' : 'passive' };
}

/** Class features the engine plays (character.ts, combat.ts, run.ts, spellcasting.ts, lobby.ts). */
const FEATURES = new Set([
  'bonus-feat', 'armor-training', 'sneak-attack', 'trapfinding', 'evasion', 'trap-sense', 'uncanny-dodge',
  'channel-energy', 'domains', 'orisons', 'spontaneous-casting', 'arcane-school', 'cantrips', 'scribe-scroll', 'bravery',
]);
export const featureWorks = (id: string): boolean => FEATURES.has(id);

/** The skills that some event, check or recipe of the dungeon uses (dungeon.json lists them, crafting.json too). */
function skillsInRules(): Set<string> {
  const out = new Set<string>([crafting.magic.skill]);
  const walk = (x: unknown) => {
    if (Array.isArray(x)) x.forEach(walk);
    else if (x && typeof x === 'object') {
      for (const [k, v] of Object.entries(x)) {
        if (k === 'skills' && Array.isArray(v)) v.forEach((s) => out.add(String(s)));
        else walk(v);
      }
    }
  };
  walk(dungeonRules);
  return out;
}
const USED_SKILLS = skillsInRules();
export const skillWorks = (id: string): boolean => USED_SKILLS.has(id);
