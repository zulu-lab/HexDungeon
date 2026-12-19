import { test } from 'node:test';
import assert from 'node:assert/strict';
import { autoFight, beginFight, createHero, heroAct, memberActions, pregeneratedBuild, spell, spellSupport, startCombat, type CharacterBuild, type Hero } from '../src/index.ts';

/** A sturdy hero, so that the monster lives long enough to show what it does. */
const sturdy = (build: Partial<CharacterBuild> = {}): Hero => {
  const h = createHero({ ...pregeneratedBuild('fighter', 'Bram'), ...build });
  return { ...h, hp: 60, maxHp: 60 };
};
/** The log lines of the first of a few fights (seeds 1-8) where one matches. */
function linesOf(creature: string, pattern: RegExp, hero = sturdy()): string[] {
  for (let seed = 1; seed <= 8; seed++) {
    const lines = autoFight(beginFight(seed, hero, [{ creature, count: 1 }])).combat.log.map((x) => x.text).filter((t) => pattern.test(t));
    if (lines.length) return lines;
  }
  return [];
}

test('breath weapons: a dragon breathes, the hero saves for half, and the breath needs rounds to come back', () => {
  const lines = linesOf('black-dragon-wyrmling', /breathes|against the breath/);
  assert.ok(lines.some((t) => /^Black Dragon \(Wyrmling\) breathes acid in a line/.test(t)));
  assert.ok(lines.some((t) => /reflex save against the breath .* vs DC 13/.test(t)));
  // the breath comes back after 1d4 rounds: in a long fight the dragon also bites and claws
  const all = autoFight(beginFight(1, sturdy(), [{ creature: 'black-dragon-wyrmling', count: 1 }])).combat.log.map((x) => x.text);
  assert.ok(all.some((t) => t.startsWith('Black Dragon (Wyrmling) breathes')));
  assert.ok(all.some((t) => /^Black Dragon \(Wyrmling\): (bite|claw)/.test(t)));
});

test('a breath that sickens: the condition comes with a failed save', () => {
  const lines = linesOf('dust-mephit', /against the breath .*failure|is sickened/);
  assert.ok(lines.some((t) => t.includes('failure')));
  assert.ok(lines.some((t) => /^Bram is sickened for 3 rounds$/.test(t)));
});

test("poison and paralysis on a hit; elves are immune to a ghoul's paralysis", () => {
  assert.ok(linesOf('giant-spider', /against Giant Spider's poison/).length > 0);
  assert.ok(linesOf('ghoul', /fortitude save against paralysis/).length > 0);
  const elf = linesOf('ghoul', /paralysis/, sturdy({ race: 'elf' }));
  assert.ok(elf.length > 0 && elf.every((t) => t === 'Bram is immune to the paralysis'));
});

test('ability damage of a touch: the shadow drains Strength, the wraith Constitution and hit points with it', () => {
  assert.ok(linesOf('shadow', /takes \d+ STR damage/).length > 0);
  assert.ok(linesOf('wraith', /loses \d+ hit points with its Constitution/).length > 0);
});

test('auras: a stench sickens a hero who fails the save, once per monster and fight', () => {
  const lines = linesOf('troglodyte', /stench/);
  assert.equal(lines.length, 1);
  // the mummy's despair is fear: paralyzed for 1d4 rounds on a failed Will save
  assert.ok(linesOf('mummy', /will save against Mummy's despair/).length > 0);
});

test('defenses and weaknesses: fast healing, regeneration, ferocity, a zombie always staggered', () => {
  assert.ok(linesOf('imp', /^Imp heals \d+ \(fast healing\)$/).length > 0);
  assert.ok(linesOf('troll', /^Troll heals \d+ \(regeneration\)$/).length > 0);
  assert.ok(linesOf('orc', /^Orc fights on in its ferocity$/).length > 0);
  const zombie = startCombat(1, sturdy(), [{ creature: 'human-zombie', count: 1 }]).fighters.find((f) => f.side === 'foe')!;
  assert.deepEqual(zombie.conditions, [{ id: 'staggered', rounds: null }]);
});

test('racial traits in a fight: defensive training against giants, hatred against orcs and goblinoids', () => {
  const dwarf = (): Hero => {
    const b = pregeneratedBuild('fighter', 'Bram');
    const h = createHero({ ...b, race: 'dwarf', raceChoice: undefined, ranks: { perception: 1, climb: 1 }, feats: { 'general-1': 'toughness', 'class-1': 'weapon-focus:longsword' } } as unknown as CharacterBuild);
    return { ...h, hp: 60, maxHp: 60 };
  };
  const acs = (creature: string) => autoFight(beginFight(3, dwarf(), [{ creature, count: 1 }])).combat.log
    .map((x) => x.text).filter((t) => t.includes('hits Bram') || t.includes('misses Bram')).map((t) => Number(/vs AC (\d+)/.exec(t)?.[1]));
  // the dwarf's AC is 18 (17 flat-footed): +4 dodge against the ogre (giant subtype) once it can act,
  // 20 while it charges (-2), 22 against an attack of opportunity; nothing against the orc
  assert.deepEqual(acs('ogre'), [17, 20, 22]);
  assert.deepEqual(acs('orc'), [17]);
});

test('spell records of the new data: dice counts, save outcomes, touches that miss, held charges', () => {
  const castFrom = (cls: string, sp: string, seed: number) => {
    const h = createHero(pregeneratedBuild(cls, 'T'));
    let f = beginFight(seed, { ...h, items: [...h.items, `scroll:${sp}`], hp: 40, maxHp: 40 }, [{ creature: 'orc', count: 1 }]);
    for (let i = 0; i < 10 && f.combat.status === 'active'; i++) {
      const acts = memberActions(f, 'hero');
      const a = acts.find((x) => x.action.type === 'cast' && x.action.spell === sp);
      if (a) return heroAct(f, a.action).combat.log.map((x) => x.text);
      f = heroAct(f, acts.find((x) => x.action.type === 'advance' || x.action.type === 'end-turn')!.action);
    }
    return [];
  };
  for (let seed = 1; seed <= 12; seed++) {
    const lines = castFrom('wizard', 'frigid-touch', seed);
    // 4d6 cold on a hit (the count of the dice stays), staggered only after a hit
    const dmg = lines.map((t) => /Frigid Touch deals (\d+) cold/.exec(t)).find(Boolean);
    if (dmg) assert.ok(Number(dmg[1]) >= 4 || lines.some((t) => t.includes('falls')));
    if (lines.some((t) => /Frigid Touch misses/.test(t))) assert.ok(!lines.some((t) => /is staggered/.test(t)));
    // cause fear: frightened on a failed save, shaken for 1 round on a successful one, never both
    const fear = castFrom('cleric', 'cause-fear', seed);
    assert.ok(!(fear.some((t) => /is frightened/.test(t)) && fear.some((t) => /is shaken/.test(t))));
  }
  assert.equal(spellSupport(spell('fire-breath')).castable, false);
});
