import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  areAdjacent, canMoveTo, encounterBudget, partyLevel, cellEvent, createHero, currentFloor, descend, dungeonRules, floorSize, generateFloor, hexDistance,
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

test('cell events: fixed by the seed, creatures within the budget of their difficulty', () => {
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
          const budget = encounterBudget(partyLevel([1]), e.difficulty!);
          assert.equal(e.cr, budget.cr);
          assert.ok(m.xp * e.count <= budget.xp || e.count === 1, `${e.count} ${m.id} over ${budget.xp} XP`);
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

test('party level and budget follow the Core Rulebook: APL - 1 for a small party, CR below 1 steps down', () => {
  assert.equal(partyLevel([1]), 0);
  assert.equal(partyLevel([3, 3]), 2);
  assert.equal(partyLevel([2, 3, 3, 4]), 3);
  assert.deepEqual(encounterBudget(0, 'average'), { cr: '1/2', xp: 200 }, 'the example of the plan: level 1, average fight');
  assert.deepEqual(encounterBudget(0, 'easy'), { cr: '1/3', xp: 135 });
  assert.deepEqual(encounterBudget(0, 'epic'), { cr: '3', xp: 800 });
  assert.deepEqual(encounterBudget(3, 'hard'), { cr: '5', xp: 1600 });
});

test('zones: every cell has a zone, lairs are the hardest cells, epic only after a series won in the zone', () => {
  const rank = ['easy', 'average', 'challenging', 'hard', 'epic'];
  const z = dungeonRules.encounter.zones;
  let lairFights = 0;
  let closer = 0, farther = 0, nClose = 0, nFar = 0;
  for (let seed = 1; seed <= 40; seed++) {
    const f = generateFloor(seed, 2);
    assert.ok(f.zones.length >= 2);
    for (const c of Object.values(f.cells)) assert.ok(f.zones[c.zone] && c.closeness >= 0 && c.closeness <= 1);
    for (const zone of f.zones) {
      assert.equal(f.cells[zone.lair]!.closeness, 1);
      const party = { levels: [1, 1] };
      const e = cellEvent(f, zone.lair, seed, party);
      if (e?.type !== 'encounter') continue;
      lairFights++;
      assert.equal(e.difficulty, z.lair, 'a lair without a series is hard');
      const others = Object.values(f.cells).filter((c) => c.zone === zone.id && c.key !== zone.lair).map((c) => c.key);
      const wins = others.slice(0, z.climaxAfter);
      if (wins.length < z.climaxAfter) continue;
      assert.equal((cellEvent(f, zone.lair, seed, { ...party, wins }) as { difficulty: string }).difficulty, z.climax, 'after the series: epic');
      const elsewhere = Object.values(f.cells).filter((c) => c.zone !== zone.id).slice(0, z.climaxAfter).map((c) => c.key);
      assert.equal((cellEvent(f, zone.lair, seed, { ...party, wins: elsewhere }) as { difficulty: string }).difficulty, z.lair, 'wins in other zones do not count');
    }
    for (const c of Object.values(f.cells)) {
      const e = cellEvent(f, c.key, seed, { levels: [1, 1] });
      if (e?.type !== 'encounter' || f.zones[c.zone]!.lair === c.key) continue;
      assert.notEqual(e.difficulty, 'epic', 'epic fights only in a lair');
      if (c.closeness >= 0.67) { closer += rank.indexOf(e.difficulty!); nClose++; } else if (c.closeness < 0.34) { farther += rank.indexOf(e.difficulty!); nFar++; }
    }
  }
  assert.ok(lairFights > 5);
  assert.ok(closer / nClose > farther / nFar, 'fights get harder towards the lair');
});

test('a hero alone gets easier fights more often; a zone keeps its creature types', () => {
  let solo = 0, duo = 0, n = 0;
  const rank = ['easy', 'average', 'challenging', 'hard', 'epic'];
  for (let seed = 1; seed <= 40; seed++) {
    const f = generateFloor(seed, 1);
    const types = new Map<number, Set<string>>();
    for (const c of Object.values(f.cells)) {
      const a = cellEvent(f, c.key, seed, { levels: [1] });
      const b = cellEvent(f, c.key, seed, { levels: [1, 1] });
      if (a?.type !== 'encounter' || b?.type !== 'encounter') continue;
      solo += rank.indexOf(a.difficulty!); duo += rank.indexOf(b.difficulty!); n++;
      if (!b.wandering) types.set(c.zone, (types.get(c.zone) ?? new Set()).add(monster(b.creature).type!));
    }
    // most zones keep to one or two types of creature
    for (const t of types.values()) assert.ok(t.size <= 3, [...t].join(', '));
  }
  assert.ok(solo / n < duo / n);
});
