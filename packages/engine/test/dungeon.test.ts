import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  areAdjacent, canMoveTo, cellEvent, createHero, currentFloor, descend, dungeonRules, floorSize, generateFloor, hexDistance,
  autoResolveFight, hexKey, isOnStairs, monster, pregeneratedBuild, deriveCharacter, heroStats, gainXp, moveTo, narratorFacts, neighbors, parseHexKey, revealedCells, startRun, usePotion,
  type Hero, type RunState,
} from '../src/index.ts';

const FIGHTER = pregeneratedBuild('fighter', 'Brenna');

test('hex coordinates: neighbours and distance', () => {
  const o = { q: 0, r: 0 };
  assert.equal(neighbors(o).length, 6);
  assert.ok(neighbors(o).every((n) => hexDistance(o, n) === 1 && areAdjacent(o, n)));
  assert.equal(hexDistance(o, { q: 3, r: -1 }), 3);
  assert.deepEqual(parseHexKey(hexKey({ q: -2, r: 5 })), { q: -2, r: 5 });
});

test('floors: same seed, same floor; connected; stairs far from the entrance', () => {
  for (let seed = 1; seed <= 30; seed++) {
    for (let depth = 1; depth <= dungeonRules.floor.lastFloor; depth++) {
      const f = generateFloor(seed, depth);
      assert.deepEqual(generateFloor(seed, depth), f);
      const keys = Object.keys(f.cells);
      assert.equal(keys.length, floorSize(depth));
      assert.equal(new Set(keys.map((k) => f.cells[k]!.id)).size, keys.length, 'ids are unique');
      // every cell is reachable: distances were found for all of them
      assert.ok(keys.every((k) => Number.isInteger(f.cells[k]!.distance)));
      const far = Math.max(...keys.map((k) => f.cells[k]!.distance));
      assert.ok(f.cells[f.stairs]!.distance >= Math.ceil(far * 0.7), `seed ${seed} depth ${depth}: stairs too close`);
      assert.equal(f.cells[f.entrance]!.kind, 'entrance');
      assert.equal(f.cells[f.stairs]!.kind, 'stairs');
    }
  }
  assert.notDeepEqual(generateFloor(1, 1), generateFloor(2, 1));
});

test('cell events: fixed by the seed, creatures that belong to the floor', () => {
  const types = new Set(Object.keys(dungeonRules.events.weights));
  const seen = new Set<string>();
  for (let seed = 1; seed <= 20; seed++) {
    for (let depth = 1; depth <= dungeonRules.floor.lastFloor; depth++) {
      const f = generateFloor(seed, depth);
      assert.equal(cellEvent(f, f.entrance, seed), null);
      for (const k of Object.keys(f.cells)) {
        const e = cellEvent(f, k, seed);
        assert.deepEqual(cellEvent(f, k, seed), e);
        if (!e) continue;
        assert.ok(types.has(e.type));
        seen.add(e.type);
        if (e.type === 'encounter') {
          const m = monster(e.creature);
          assert.ok(m.floors![0] <= depth && depth <= m.floors![1], `${m.id} on floor ${depth}`);
          assert.ok(!dungeonRules.encounter.excludedCreatures.includes(m.id));
          assert.ok(e.count >= 1 && e.count <= dungeonRules.encounter.maxCreatures);
        }
      }
    }
  }
  assert.deepEqual([...seen].sort(), [...types].sort());
});

/** Next step towards the nearest unvisited cell, or the stairs once the floor is explored. */
function nextStep(s: RunState): string {
  const f = currentFloor(s);
  const prev = new Map<string, string>([[s.position, '']]);
  const queue = [s.position];
  const target = (k: string) => (s.visited.length < Object.keys(f.cells).length ? !s.visited.includes(k) : k === f.stairs);
  while (queue.length) {
    const k = queue.shift()!;
    if (k !== s.position && target(k)) {
      let c = k;
      while (prev.get(c) !== s.position) c = prev.get(c)!;
      return c;
    }
    for (const n of neighbors(parseHexKey(k)).map(hexKey)) if (f.cells[n] && !prev.has(n)) { prev.set(n, k); queue.push(n); }
  }
  throw new Error('no path');
}

test('phase 2 check: five floors explored cell by cell without errors', () => {
  const NARRATOR_TYPES = new Set(['encounter', 'treasure', 'trap', 'chance_encounter', 'mishap']);
  for (let seed = 1; seed <= 10; seed++) {
    // a hero who cannot fall, to walk every cell
    const hero: Hero = { ...createHero(FIGHTER), hp: 10_000, maxHp: 10_000 };
    let s = startRun(seed, hero);
    while (s.depth <= 5 && s.status === 'exploring') {
      if (isOnStairs(s) && s.visited.length === Object.keys(currentFloor(s).cells).length) {
        const before = s.depth;
        s = descend(s);
        if (s.status === 'exploring') assert.equal(s.depth, before + 1);
        continue;
      }
      const key = nextStep(s);
      assert.ok(canMoveTo(s, key));
      const isNew = !s.visited.includes(key);
      const xp = s.hero.xp;
      s = moveTo(s, key);
      if (s.status === 'fighting') {
        assert.equal(s.last?.outcome.result, 'fighting');
        s = autoResolveFight(s);
        assert.ok(['victory', 'escaped'].includes(s.last!.outcome.result), s.last!.outcome.result);
      }
      assert.ok(s.hero.hp >= dungeonRules.combat.deathAt && s.hero.hp <= s.hero.maxHp);
      // a new level sets the class hit points again: keep the hero standing
      if (s.hero.maxHp < 10_000) s = { ...s, hero: { ...s.hero, hp: 10_000, maxHp: 10_000 } };
      assert.ok(s.hero.xp >= xp && s.hero.coinsCp >= 0);
      assert.ok(revealedCells(s).has(key));
      if (isNew) {
        // entering a new cell always triggers an event, with its dice in the log
        assert.equal(s.last?.cell, key);
        assert.equal(s.revisit, false);
        const facts = narratorFacts(s) as { event: { type: string }; cell: { id: string } };
        assert.ok(NARRATOR_TYPES.has(facts.event.type), facts.event.type);
        assert.equal(facts.cell.id, currentFloor(s).cells[key]!.id);
      } else {
        assert.equal(s.revisit, true);
        assert.equal((narratorFacts(s) as { event: unknown }).event, null);
      }
    }
    assert.ok(s.depth === 6 || s.status === 'won', `seed ${seed}: stopped at floor ${s.depth}`);
  }
});

test('the state is the save file: a reloaded state plays on the same way', () => {
  let a = startRun(77, { ...createHero(FIGHTER), hp: 500, maxHp: 500 });
  const step = (s: RunState) => autoResolveFight(moveTo(s, nextStep(s)));
  for (let i = 0; i < 6; i++) a = step(a);
  let b = JSON.parse(JSON.stringify(a)) as RunState;
  for (let i = 0; i < 10; i++) {
    a = step(a);
    b = step(b);
  }
  assert.deepEqual(b, a);
});

test('moves only to neighbouring cells; potions heal; descending rests', () => {
  const s = startRun(5, createHero(FIGHTER));
  const far = Object.values(currentFloor(s).cells).find((c) => c.distance >= 2)!;
  assert.equal(canMoveTo(s, far.key), false);
  assert.throws(() => moveTo(s, far.key));
  const hurt = { ...s, hero: { ...s.hero, hp: 1 } };
  const healed = usePotion(hurt);
  assert.ok(healed.hero.hp > 1 && healed.hero.hp <= healed.hero.maxHp);
  assert.ok(!healed.hero.items.includes('potion-of-cure-light-wounds'));
  assert.throws(() => usePotion(healed));
  const onStairs = { ...hurt, position: currentFloor(s).stairs };
  const down = descend(onStairs);
  assert.equal(down.depth, 2);
  assert.equal(down.hero.hp, 1 + 4 * down.hero.level);
});

test('the hero in the dungeon is the hero of the character sheet', () => {
  const hero = createHero(FIGHTER);
  const sheet = deriveCharacter(FIGHTER);
  const st = heroStats(hero);
  assert.equal(hero.maxHp, sheet.hitPoints);
  assert.equal(st.ac, sheet.ac);
  assert.equal(st.attackBonus, sheet.attacks.find((a) => a.weapon === 'longsword')!.attack);
  assert.equal(st.perception, sheet.skills.perception!.total);
  assert.equal(hero.coinsCp, sheet.kit!.leftoverCp);
  // a new level recomputes the sheet: Toughness and the favored class bonus count again
  const up = gainXp(hero, 2000);
  assert.equal(up.hero.level, 2);
  assert.equal(up.hero.maxHp, deriveCharacter({ ...FIGHTER, level: 2 }).hitPoints);
  assert.throws(() => createHero({ ...FIGHTER, scores: { ...FIGHTER.scores, str: 18 } }), /cannot enter/);
  assert.throws(() => createHero({ ...FIGHTER, classId: 'barbarian', feats: {} }), /after the MVP/);
});
