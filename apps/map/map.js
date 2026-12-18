// Temporary map prototype: draws the engine's floors and plays its moves. All rules live in the engine.
import {
  canMoveTo, cellEvent, characterClass, createHero, currentFloor, decodeBuild, descend, dungeonRules, heroCondition, heroStats,
  hexToPixel, isOnStairs, item, monster, moveTo, narratorFacts, normalizeBuild, parseHexKey, pendingChoices, playProblems,
  pregeneratedBuild, race, revealedCells, rules, startRun, usePotion,
} from '../../dist/web/engine/index.js';

const $ = (id) => document.getElementById(id);
const esc = (v) => String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const STORE = 'nethrune-map-run';
const POTION = 'potion-of-cure-light-wounds';
const TEST_HP = 999;

// The character sheet (apps/sheet) keeps its hero here; in the repository both pages share this browser storage.
const SHEET_STORE = 'nethrune-sheet-v2';
const SHEET_URL = '../sheet/';
function sheetBuild() {
  try {
    const raw = JSON.parse(localStorage.getItem(SHEET_STORE) || 'null');
    return raw ? normalizeBuild(raw) : null;
  } catch { return null; }
}
const describe = (b) => `${b.name || 'Hero'}, ${race(b.race).name.en.toLowerCase()} ${characterClass(b.classId).name.en.toLowerCase()} ${b.level}`;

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
  const track = rules.experience.tracks[rules.experience.track];
  $('depth').textContent = `${s.depth} of ${dungeonRules.floor.lastFloor}`;
  renderMap(s);
  const banner = s.status === 'dead' ? `<div class="banner">${esc(s.hero.name)} has fallen on floor ${s.depth}.</div>`
    : s.status === 'won' ? `<div class="banner won">${esc(s.hero.name)} has reached the bottom of the dungeon!</div>` : '';
  $('hero').innerHTML = `${banner}
    <div><b>${esc(s.hero.name)}</b> <span class="muted">level ${s.hero.level} ${esc(race(s.hero.build.race).name.en.toLowerCase())} ${esc(s.hero.classId)} · ${esc(heroCondition(s.hero))}${save.test ? ' · test mode' : ''}</span></div>
    <div class="muted">Hit points ${s.hero.hp} / ${s.hero.maxHp}</div>
    <div class="bar ${ratio < 0.34 ? 'low' : ''}" role="img" aria-label="Hit points ${s.hero.hp} of ${s.hero.maxHp}"><i style="width:${(ratio * 100).toFixed(0)}%"></i></div>
    <div class="stats">
      <div class="stat"><span>AC</span><b>${st.ac}</b></div>
      <div class="stat"><span>Attack</span><b>${st.attackBonus >= 0 ? '+' : ''}${st.attackBonus}</b></div>
      <div class="stat"><span>Damage</span><b>${esc(st.damage)}</b></div>
      <div class="stat"><span>Perception</span><b>${st.perception >= 0 ? '+' : ''}${st.perception}</b></div>
      ${[['Fort', st.fortitude], ['Ref', st.reflex], ['Will', st.will]].map(([k, v]) => `<div class="stat"><span>${k}</span><b>${v >= 0 ? '+' : ''}${v}</b></div>`).join('')}
      <div class="stat"><span>XP</span><b>${s.hero.xp}</b></div>
      <div class="stat"><span>Gold</span><b>${(s.hero.coinsCp / 100).toFixed(s.hero.coinsCp % 100 ? 2 : 0)}</b></div>
    </div>
    <div class="muted">${esc(item(s.hero.weapon).name.en)}${s.hero.armor ? `, ${esc(item(s.hero.armor).name.en)}` : ''}${s.hero.shield ? `, ${esc(item(s.hero.shield).name.en)}` : ''} · next level at ${track[s.hero.level] ?? '—'} XP</div>
    <div class="row" style="margin-top:10px">
      <button type="button" id="potion" ${potions && s.status === 'exploring' && s.hero.hp < s.hero.maxHp ? '' : 'disabled'}>Drink potion (${potions})</button>
      <button type="button" class="go" id="descend" ${isOnStairs(s) && s.status === 'exploring' ? '' : 'disabled'}>Go down the stairs</button>
    </div>
    ${pendingNote(s.hero)}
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

/** New feats, ability increases and skill ranks after a level-up: chosen on the level-up screen, which comes later. */
function pendingNote(hero) {
  const p = pendingChoices({ ...hero.build, level: hero.level });
  const parts = [p.feats.length && `${p.feats.length} feat${p.feats.length > 1 ? 's' : ''}`,
    p.increases.length && `+1 ability at level ${p.increases.join(', ')}`, p.ranks && `${p.ranks} skill rank${p.ranks > 1 ? 's' : ''}`].filter(Boolean);
  return parts.length ? `<p class="muted">Choices still open: ${esc(parts.join(', '))}. The level-up screen arrives later; the numbers above count only what is chosen.</p>` : '';
}

// ---------------------------------------------------------------- start
function newRun() {
  const f = $('setupForm');
  f.seed.value = String(Math.floor(Math.random() * 1e9));
  const b = sheetBuild();
  const opt = f.source.querySelector('option[value="sheet"]');
  opt.hidden = !b;
  opt.disabled = !b;
  if (b) opt.textContent = `From the character sheet: ${describe(b)}`;
  f.source.value = b ? 'sheet' : 'fighter';
  sourceChanged();
  $('setup').showModal();
}

/** The build the dialog points at, with the reasons it cannot play. */
function chosenBuild() {
  const f = $('setupForm');
  const v = f.source.value;
  try {
    const b = v === 'sheet' ? sheetBuild() : v === 'code' ? decodeBuild(f.code.value) : pregeneratedBuild(v, f.name.value.trim() || 'Hero');
    if (!b) return { problems: ['No hero saved in the character sheet'] };
    return { build: b, problems: playProblems(b) };
  } catch (err) {
    return { problems: [v === 'code' && !f.code.value.trim() ? 'Paste the code from the sheet' : err.message] };
  }
}
function sourceChanged() {
  const f = $('setupForm');
  const v = f.source.value;
  $('nameWrap').hidden = v === 'sheet' || v === 'code';
  $('codeWrap').hidden = v !== 'code';
  const { build, problems } = chosenBuild();
  $('setupInfo').innerHTML = problems.length
    ? `<span class="bad">${problems.map(esc).join('<br>')}</span>${v === 'sheet' ? `<br><a href="${SHEET_URL}">Open the sheet to fix it</a>` : ''}`
    : esc(describe(build));
  f.querySelector('button.go').disabled = problems.length > 0;
}
for (const n of ['source', 'name', 'code']) $('setupForm')[n].addEventListener('input', sourceChanged);
$('setupForm').addEventListener('submit', (e) => {
  const f = $('setupForm');
  const { build, problems } = chosenBuild();
  if (problems.length) { e.preventDefault(); sourceChanged(); return; }
  const seed = Number(f.seed.value) >>> 0;
  save = { state: startRun(seed, createHero(build)), test: f.test.checked };
  apply(save.state);
});
$('newRun').addEventListener('click', newRun);

save = load();
if (save?.state?.version === 2) { // older saves had a hero without a character sheet
  render();
} else {
  newRun();
}
