// Temporary map prototype: draws the engine's floors and plays its moves. All rules live in the engine.
import {
  canMoveTo, cellEvent, createHero, currentFloor, descend, dungeonRules, heroCondition, heroStats, hexToPixel, isOnStairs, item,
  monster, moveTo, narratorFacts, parseHexKey, revealedCells, startRun, usePotion,
} from '../../dist/web/engine/index.js';
import kits from '../../data/kits.json' with { type: 'json' };

const $ = (id) => document.getElementById(id);
const esc = (v) => String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const STORE = 'nethrune-map-run';
const POTION = 'potion-of-cure-light-wounds';
const TEST_HP = 999;

// Pregenerated ability scores; equipment comes from the class kit in data/kits.json.
const SCORES = {
  fighter: { str: 17, dex: 13, con: 14, int: 10, wis: 12, cha: 8 },
  rogue: { str: 12, dex: 17, con: 12, int: 14, wis: 12, cha: 10 },
  cleric: { str: 14, dex: 10, con: 14, int: 10, wis: 17, cha: 12 },
  wizard: { str: 10, dex: 14, con: 14, int: 17, wis: 12, cha: 10 },
};
function pregenerated(name, cls) {
  const kit = kits.find((k) => k.class === cls);
  const melee = kit.weapons.map((w) => w.id).find((id) => item(id).handling !== 'ranged');
  const items = kit.items.flatMap((i) => (i.id === POTION ? Array(i.quantity).fill(POTION) : []));
  return createHero({ name, classId: cls, abilities: SCORES[cls], weapon: melee, armor: kit.armor, shield: kit.shield, items });
}

let save = null; // { state, test }
const load = () => { try { return JSON.parse(localStorage.getItem(STORE) || 'null'); } catch { return null; } };
const persist = () => { try { localStorage.setItem(STORE, JSON.stringify(save)); } catch { /* private mode */ } };

/** Test mode keeps the hero standing, also after a new level resets the class hit points. */
function apply(state) {
  if (save.test && state.hero.maxHp < TEST_HP) state = { ...state, hero: { ...state.hero, hp: TEST_HP, maxHp: TEST_HP } };
  save = { ...save, state };
  persist();
  render();
}

// ---------------------------------------------------------------- map
const ICON = { encounter: '⚔', treasure: '✦', trap: '▲', 'chance-encounter': '☺', mishap: '✶' };
const LIGHT = { torchlit: 'var(--torchlit)', dim: 'var(--dimlit)', dark: 'var(--dark)' };
const SIZE = 24;
const corners = (x, y) => Array.from({ length: 6 }, (_, i) => {
  const a = (Math.PI / 180) * (60 * i - 30);
  return `${(x + (SIZE - 1) * Math.cos(a)).toFixed(1)},${(y + (SIZE - 1) * Math.sin(a)).toFixed(1)}`;
}).join(' ');

function renderMap(s) {
  const floor = currentFloor(s);
  const seen = revealedCells(s);
  // frame the cells seen so far (at least about 7 hexes across), so the map grows as you explore
  const pts = [...seen].map((k) => hexToPixel(floor.cells[k], SIZE));
  const xs = pts.map((p) => p.x), ys = pts.map((p) => p.y);
  const pad = SIZE + 4, minSpan = SIZE * 12;
  const cx = (Math.min(...xs) + Math.max(...xs)) / 2, cy = (Math.min(...ys) + Math.max(...ys)) / 2;
  const w = Math.max(minSpan, Math.max(...xs) - Math.min(...xs) + 2 * pad);
  const h = Math.max(minSpan * 0.75, Math.max(...ys) - Math.min(...ys) + 2 * pad);
  const [minX, minY] = [cx - w / 2, cy - h / 2];
  const svg = $('map');
  svg.setAttribute('viewBox', `${minX} ${minY} ${w} ${h}`);
  const parts = [];
  for (const key of seen) {
    const c = floor.cells[key];
    const { x, y } = hexToPixel(c, SIZE);
    const visited = s.visited.includes(key);
    const here = key === s.position;
    const movable = canMoveTo(s, key);
    const cls = ['cell', visited ? '' : 'seen', movable ? 'move' : '', here ? 'here' : ''].join(' ');
    const label = `Cell ${c.id}${visited ? `, ${c.terrain}` : ', unexplored'}${c.kind === 'stairs' ? ', stairs down' : ''}`;
    const attrs = movable ? ` tabindex="0" role="button" data-key="${key}" aria-label="Move to ${esc(label)}"` : ` aria-label="${esc(label)}"`;
    parts.push(`<polygon class="${cls}" points="${corners(x, y)}" fill="${visited ? LIGHT[c.light] : ''}"${attrs}><title>${esc(label)}</title></polygon>`);
    let glyph = '', color = 'var(--dim)';
    if (here) { glyph = '◆'; color = 'var(--gold)'; }
    else if (c.kind === 'stairs') { glyph = '▼'; color = 'var(--blue)'; }
    else if (visited) glyph = ICON[cellEvent(floor, key, s.seed)?.type] ?? ''; // events are fixed by the seed
    else glyph = '?';
    if (glyph) parts.push(`<text x="${x}" y="${y}" font-size="${here ? 14 : 11}" fill="${color}">${glyph}</text>`);
  }
  svg.innerHTML = parts.join('');
}

$('map').addEventListener('click', (e) => { const k = e.target.dataset?.key; if (k) go(k); });
$('map').addEventListener('keydown', (e) => {
  const k = e.target.dataset?.key;
  if (k && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); go(k); }
});

function go(key) {
  apply(moveTo(save.state, key));
  // keep the keyboard on the map: focus the first cell reachable from the new position
  const first = $('map').querySelector('[data-key]');
  if (document.activeElement?.tagName !== 'BUTTON') first?.focus({ preventScroll: true });
}

// ---------------------------------------------------------------- panels
const dice = (rolls = []) => rolls.map((r) => `<span class="die" title="${esc(r.expression)}">${esc(r.expression)}: ${r.dice.length ? esc(r.dice.join('+')) : ''}${r.modifier ? (r.modifier > 0 ? '+' : '') + r.modifier : ''}${r.dice.length > 1 || r.modifier ? ` = ${r.total}` : ''}</span>`).join('');

function eventTitle(e) {
  switch (e.type) {
    case 'encounter': return `Fight: ${e.count} × ${monster(e.creature).name.en}`;
    case 'treasure': return 'Treasure';
    case 'trap': return `Trap: ${dungeonRules.traps.find((t) => t.id === e.trap).name.en}`;
    case 'chance-encounter': return `Stranger: ${dungeonRules.chanceEncounters.creatures.find((c) => c.id === e.creature).name.en}`;
    case 'mishap': return `Mishap: ${dungeonRules.mishaps.find((m) => m.id === e.mishap).name.en}`;
  }
}

function render() {
  const s = save.state;
  const floor = currentFloor(s);
  const st = heroStats(s.hero);
  const potions = s.hero.items.filter((i) => i === POTION).length;
  const ratio = Math.max(0, s.hero.hp / s.hero.maxHp);
  const track = [0, 2000, 5000, 9000];
  $('depth').textContent = `${s.depth} of ${dungeonRules.floor.lastFloor}`;
  renderMap(s);
  const banner = s.status === 'dead' ? `<div class="banner">${esc(s.hero.name)} has fallen on floor ${s.depth}.</div>`
    : s.status === 'won' ? `<div class="banner won">${esc(s.hero.name)} has reached the bottom of the dungeon!</div>` : '';
  $('hero').innerHTML = `${banner}
    <div><b>${esc(s.hero.name)}</b> <span class="muted">level ${s.hero.level} ${esc(s.hero.classId)} · ${esc(heroCondition(s.hero))}${save.test ? ' · test mode' : ''}</span></div>
    <div class="muted">Hit points ${s.hero.hp} / ${s.hero.maxHp}</div>
    <div class="bar ${ratio < 0.34 ? 'low' : ''}" role="img" aria-label="Hit points ${s.hero.hp} of ${s.hero.maxHp}"><i style="width:${(ratio * 100).toFixed(0)}%"></i></div>
    <div class="stats">
      <div class="stat"><span>AC</span><b>${st.ac}</b></div>
      <div class="stat"><span>Attack</span><b>${st.attackBonus >= 0 ? '+' : ''}${st.attackBonus}</b></div>
      <div class="stat"><span>Damage</span><b>${esc(st.damage)}</b></div>
      <div class="stat"><span>XP</span><b>${s.hero.xp}</b></div>
      <div class="stat"><span>Gold</span><b>${(s.hero.coinsCp / 100).toFixed(s.hero.coinsCp % 100 ? 2 : 0)}</b></div>
    </div>
    <div class="muted">${esc(item(s.hero.weapon).name.en)}${s.hero.armor ? `, ${esc(item(s.hero.armor).name.en)}` : ''}${s.hero.shield ? `, ${esc(item(s.hero.shield).name.en)}` : ''} · next level at ${track[s.hero.level] ?? '—'} XP</div>
    <div class="row" style="margin-top:10px">
      <button type="button" id="potion" ${potions && s.status === 'exploring' && s.hero.hp < s.hero.maxHp ? '' : 'disabled'}>Drink potion (${potions})</button>
      <button type="button" class="go" id="descend" ${isOnStairs(s) && s.status === 'exploring' ? '' : 'disabled'}>Go down the stairs</button>
    </div>
    <p class="muted">Explored ${s.visited.length} of ${Object.keys(floor.cells).length} cells.</p>`;
  $('potion').onclick = () => apply(usePotion(save.state));
  $('descend').onclick = () => apply(descend(save.state));

  const c = floor.cells[s.position];
  const here = !s.revisit && s.last && s.last.cell === s.position ? s.last : null;
  $('cell').innerHTML = `<p><b>${esc(c.id)}</b> · ${esc(c.terrain)} · ${esc(c.light)}${c.kind === 'stairs' ? ' · <span class="ev">stairs down</span>' : ''}${c.kind === 'entrance' ? ' · entrance' : ''}</p>
    ${here ? `<p class="ev">${esc(eventTitle(here.outcome.event))}</p>` : `<p class="muted">${s.revisit ? 'You have been here before: nothing new happens.' : c.kind === 'entrance' ? 'You arrive on this floor.' : ''}</p>`}`;
  const log = here ? here.outcome.log : [];
  $('log').innerHTML = log.map((l) => (/^Round \d+$/.test(l.text) ? `<li class="round">${esc(l.text)}</li>` : `<li>${esc(l.text)}${dice(l.rolls)}</li>`)).join('');
  $('facts').textContent = JSON.stringify(narratorFacts(s), null, 2);
}

// ---------------------------------------------------------------- start
function newRun() {
  const f = $('setupForm');
  f.seed.value = String(Math.floor(Math.random() * 1e9));
  $('setup').showModal();
}
$('setupForm').addEventListener('submit', () => {
  const f = $('setupForm');
  const seed = Number(f.seed.value) >>> 0;
  const hero = pregenerated(f.name.value.trim() || 'Hero', f.cls.value);
  save = { state: startRun(seed, hero), test: f.test.checked };
  apply(save.state);
});
$('newRun').addEventListener('click', newRun);

save = load();
if (save?.state?.version === 1) {
  render();
} else {
  newRun();
}
