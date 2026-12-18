// Temporary map prototype: draws the engine's floors and plays its moves. All rules live in the engine.
import {
  ABILITIES, autoHeroAction, canMoveTo, cellEvent, characterClass, chooseLevelUp, condition, createHero, currentFloor, decodeBuild,
  descend, dungeonRules, featOptions, fightAction, fightOf, heroActions, heroCondition, heroSheet, heroStats, hexToPixel, isOnStairs,
  item, levelUpChoices, monster, monsters, moveTo, narratorFacts, normalizeBuild, playProblems, pregeneratedBuild, race,
  revealedCells, rules, skills, spellSlots, spellsLeft, startPractice, startRun, usePotion,
} from '../../dist/web/engine/index.js';
import { monsterSprite, sprite } from '../shared/sprites.js';

const $ = (id) => document.getElementById(id);
const esc = (v) => String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const STORE = 'nethrune-map-run';
const PRACTICE_STORE = 'nethrune-practice';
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

// Two saves: the run in the dungeon, and the practice fight of the arena (which never touches the run).
let save = null; // { state, test, practice?: { groups, seed, hero } }
const key = () => (save?.practice ? PRACTICE_STORE : STORE);
const load = (k) => { try { return JSON.parse(localStorage.getItem(k) || 'null'); } catch { return null; } };
const persist = () => { try { localStorage.setItem(key(), JSON.stringify(save)); } catch { /* private mode */ } };
const validRun = (v) => (v?.state?.version === 3 ? v : null); // older saves had simplified fights or no character sheet

/** Test mode keeps the hero standing, also after a new level resets the class hit points. */
function apply(state) {
  if (save.test && state.hero.maxHp < TEST_HP) state = { ...state, hero: { ...state.hero, hp: TEST_HP, maxHp: TEST_HP } };
  const before = save.state;
  save = { ...save, state };
  persist();
  render();
  // a new level opens the level-up screen as soon as the fight is over
  if (before && state.hero.level > before.hero.level && state.status === 'exploring' && hasChoices(state.hero)) openLevelUp();
}
/** Runs an engine call and shows its error instead of breaking the page. */
function attempt(fn) {
  try { apply(fn(save.state)); } catch (err) { alert(err.message); }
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
  if (!save.practice) renderMap(s);
  const fighting = s.status === 'fighting';
  $('mapBox').hidden = fighting || !!save.practice;
  $('fightBox').hidden = !fighting;
  $('practiceEnd').hidden = !(save.practice && !fighting);
  $('runLink').hidden = !save.practice;
  if (fighting) renderFight(s);
  if (save.practice && !fighting) renderPracticeEnd(s);
  const banner = save.practice ? `<div class="banner won">Practice fight: the run is kept apart.</div>`
    : s.status === 'dead' ? `<div class="banner">${esc(s.hero.name)} has fallen on floor ${s.depth}.</div>`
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
      ${save.practice ? '' : `<button type="button" class="go" id="descend" ${isOnStairs(s) && s.status === 'exploring' ? '' : 'disabled'}>Go down the stairs</button>`}
    </div>
    ${spellNote(s.hero)}
    ${pendingNote(s.hero)}
    <p class="muted">Explored ${s.visited.length} of ${Object.keys(floor.cells).length} cells.</p>`;
  $('potion').onclick = () => attempt(usePotion);
  $('descend')?.addEventListener('click', () => attempt(descend));
  $('levelUpOpen')?.addEventListener('click', openLevelUp);

  const c = floor.cells[s.position];
  const here = !s.revisit && s.last && s.last.cell === s.position ? s.last : null;
  $('cell').innerHTML = `<p><b>${esc(c.id)}</b> · ${esc(c.terrain)} · ${esc(c.light)}${c.kind === 'stairs' ? ' · <span class="ev">stairs down</span>' : ''}${c.kind === 'entrance' ? ' · entrance' : ''}</p>
    ${here ? `<p class="ev">${esc(eventTitle(here.outcome.event))}</p>` : `<p class="muted">${s.revisit ? 'You have been here before: nothing new happens.' : c.kind === 'entrance' ? 'You arrive on this floor.' : ''}</p>`}`;
  const log = here ? here.outcome.log : [];
  $('log').innerHTML = log.map((l) => (/^Round \d+$/.test(l.text) ? `<li class="round">${esc(l.text)}</li>` : `<li>${esc(l.text)}${dice(l.rolls)}</li>`)).join('');
  if (fighting) $('log').scrollTop = $('log').scrollHeight; // follow the fight
  $('cellTitle').textContent = fighting ? 'Fight log' : save.practice ? 'Last fight' : 'This cell';
  $('facts').textContent = JSON.stringify(narratorFacts(s), null, 2);
}

/** Spells left today, for casters. */
function spellNote(hero) {
  const slots = Object.entries(spellSlots(hero)).filter(([l]) => l !== '0');
  if (!slots.length) return '';
  return `<p class="muted">Spells left today: ${slots.map(([l]) => `level ${l}: ${spellsLeft(hero, Number(l))}`).join(', ')}. Cantrips at will; the stairs down give a rest.</p>`;
}

const hasChoices = (hero) => { const p = levelUpChoices(hero); return p.feats.length > 0 || p.increases.length > 0 || p.ranks > 0; };

/** New feats, ability increases and skill ranks: chosen on the level-up screen, between fights. */
function pendingNote(hero) {
  const p = levelUpChoices(hero);
  const parts = [p.feats.length && `${p.feats.length} feat${p.feats.length > 1 ? 's' : ''}`,
    p.increases.length && `+1 ability at level ${p.increases.join(', ')}`, p.ranks && `${p.ranks} skill rank${p.ranks > 1 ? 's' : ''}`].filter(Boolean);
  if (!parts.length) return '';
  const can = save.state.status === 'exploring';
  return `<p class="muted">Choices still open: ${esc(parts.join(', '))}. The numbers above count only what is chosen.</p>
    <button type="button" class="go" id="levelUpOpen" ${can ? '' : 'disabled'}>Level-up choices</button>`;
}

// ---------------------------------------------------------------- combat screen
const HEX = 40; // pixels per hex on the line
const COST = { standard: 'standard', move: 'move', 'full-round': 'full round', '5-foot step': '5-ft step', free: 'free' };
const GROUPS = [
  ['Attack', (a) => a.type === 'attack' || a.type === 'charge'],
  ['Spells', (a) => a.type === 'cast'],
  ['Move', (a) => ['advance', 'retreat', 'step', 'withdraw'].includes(a.type)],
  ['Other', () => true],
];
let target = null; // the foe the actions aim at: chosen in the initiative list, the nearest by default
const conditionName = (id) => { try { return condition(id).name.en; } catch { return id; } };

/** The fighters on the line: positions in hexes, a column of tokens where several stand on the same hex. */
function renderLine(c, heroClass, aim) {
  const shown = c.fighters.filter((f) => !f.out);
  const pos = shown.map((f) => f.pos);
  const lo = Math.min(...pos) - 1, hi = Math.max(...pos) + 1;
  const stack = {};
  const tokens = shown.map((f) => {
    const row = (stack[f.pos] = (stack[f.pos] ?? -1) + 1);
    return { f, row };
  });
  const rows = Math.max(1, ...tokens.map((t) => t.row + 1));
  const w = (hi - lo + 1) * HEX, rowH = 76, h = rows * rowH + 22;
  const parts = [];
  for (let p = lo; p <= hi; p++) {
    const x = (p - lo) * HEX;
    parts.push(`<rect x="${x + 1}" y="${h - 20}" width="${HEX - 2}" height="18" class="tile"/><text x="${x + HEX / 2}" y="${h - 11}" class="num">${p}</text>`);
  }
  const current = c.order[c.current];
  for (const { f, row } of tokens) {
    const x = (f.pos - lo) * HEX, y = h - 22 - (row + 1) * rowH;
    const m = f.monster ? monster(f.monster) : null;
    const art = (f.side === 'hero' ? sprite(heroClass) : monsterSprite(m.type, f.name))
      .replace('<svg ', `<svg x="${x + 4}" y="${y + 18}" width="${HEX - 8}" height="${HEX + 4}" `);
    const ratio = Math.max(0, f.hp / f.maxHp);
    parts.push(`<g class="token${f.id === current ? ' current' : ''}${f.side === 'hero' ? ' me' : ''}">
      ${f.id === aim ? `<text x="${x + HEX / 2}" y="${y + 66}" class="aim">▲</text>` : ''}
      ${f.id === current ? `<rect x="${x + 1}" y="${y + 14}" width="${HEX - 2}" height="${rowH - 14}" class="turn"/>` : ''}
      <rect x="${x + 4}" y="${y + 4}" width="${HEX - 8}" height="6" class="hpbg"/><rect x="${x + 4}" y="${y + 4}" width="${((HEX - 8) * ratio).toFixed(1)}" height="6" class="${ratio < 0.34 ? 'hplow' : 'hp'}"/>
      ${art}<title>${esc(f.name)}: ${f.hp} / ${f.maxHp} hp</title></g>`);
  }
  return `<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" role="img" aria-label="The line of the fight">${parts.join('')}</svg>`;
}

function renderFight(s) {
  const fight = fightOf(s);
  const c = fight.combat;
  const options = heroActions(fight);
  const aimable = [...new Set(options.map((o) => o.action.target).filter(Boolean))];
  const hero = c.fighters.find((f) => f.id === 'hero');
  const living = c.fighters.filter((f) => f.side === 'foe' && !f.out).sort((a, b) => Math.abs(a.pos - hero.pos) - Math.abs(b.pos - hero.pos));
  if (!living.some((f) => f.id === target)) target = living[0]?.id ?? null;
  $('fightLine').innerHTML = renderLine(c, s.hero.classId, target);
  // every fighter, in initiative order: hit points, distance from the hero, conditions; a click on a foe aims at it
  $('fightOrder').innerHTML = c.order.map((id, i) => {
    const f = c.fighters.find((x) => x.id === id);
    const conds = f.conditions.map((x) => `<span class="chip">${esc(conditionName(x.id))}${x.rounds != null ? ` ${x.rounds}` : ''}</span>`);
    const buffs = f.buffs.map((b) => `<span class="chip buff">${esc(b.source)}</span>`);
    const d = Math.abs(f.pos - hero.pos);
    const state = f.out === 'dead' ? ' · down' : f.out === 'fled' ? ' · fled' : ` · ${f.hp} / ${f.maxHp} hp${f.id !== 'hero' ? ` · ${d} ${d === 1 ? 'hex' : 'hexes'} away` : ''}`;
    const who = f.side === 'foe' && !f.out
      ? `<button type="button" class="aimBtn${f.id === target ? ' on' : ''}" data-aim="${f.id}" aria-pressed="${f.id === target}">${f.id === target ? '▲ ' : ''}${esc(f.name)}</button>`
      : esc(f.name);
    return `<li class="${i === c.current ? 'now' : ''}${f.out ? ' out' : ''}"><b>${f.initiative}</b> ${who}<span class="muted">${state}${!f.acted && !f.out ? ' · flat-footed' : ''}</span> ${conds.join('')}${buffs.join('')}</li>`;
  }).join('');
  const t = c.turn;
  const budget = [['Standard', t.standard], ['Move', t.move], ['5-ft step', !t.moved && !t.stepped]];
  $('fightTurn').innerHTML = `Round ${c.round} · your turn: ${budget.map(([k, v]) => `<span class="chip ${v ? 'buff' : 'used'}">${k}${v ? '' : ' used'}</span>`).join(' ')}`;
  const left = options.filter((o) => !o.action.target || o.action.target === target || o.action.type === 'charge');
  const others = aimable.filter((id) => id !== target).length;
  $('fightActions').innerHTML = GROUPS.map(([title, test]) => {
    const mine = left.filter((o) => test(o.action));
    mine.forEach((o) => left.splice(left.indexOf(o), 1));
    if (!mine.length) return '';
    return `<div class="group"><h3>${title}</h3>${mine.map((o) => `<button type="button" class="act${o.action.type === 'end-turn' ? '' : ' go'}" data-act="${esc(JSON.stringify(o.action))}">
      <span>${esc(o.label)}</span><small>${COST[o.cost]}${o.note ? ` · ${esc(o.note)}` : ''}</small></button>`).join('')}</div>`;
  }).join('') + (others ? `<p class="muted">Actions against the other foes: choose one in the list above.</p>` : '');
}

$('fightOrder').addEventListener('click', (e) => {
  const b = e.target.closest('[data-aim]');
  if (b) { target = b.dataset.aim; render(); }
});
$('fightActions').addEventListener('click', (e) => {
  const b = e.target.closest('[data-act]');
  if (b) attempt((s) => fightAction(s, JSON.parse(b.dataset.act)));
});
// the autopilot plays one action for the hero, from the same legal list
$('fightAuto').addEventListener('click', () => attempt((s) => fightAction(s, autoHeroAction(fightOf(s)))));

// ---------------------------------------------------------------- level-up screen
const abilityName = (a) => ({ str: 'Strength', dex: 'Dexterity', con: 'Constitution', int: 'Intelligence', wis: 'Wisdom', cha: 'Charisma' })[a];

function openLevelUp() {
  const hero = save.state.hero;
  const sheet = heroSheet(hero);
  const p = levelUpChoices(hero);
  const taken = new Set(Object.values(hero.build.feats));
  const slots = sheet.featSlots.filter((sl) => !hero.build.feats[sl.id]);
  const feats = slots.map((sl) => {
    const opts = featOptions(sheet, sl).map((o) => {
      const off = o.unmet.length > 0 || (taken.has(o.id) && !o.feat.repeatable);
      return `<option value="${esc(o.id)}" ${off ? 'disabled' : ''}>${esc(o.label)}${o.unmet.length ? ` (needs ${esc(o.unmet.join(', '))})` : ''}</option>`;
    });
    return `<label>${esc(sl.label)}<select data-slot="${sl.id}"><option value="">Choose later</option>${opts.join('')}</select></label>`;
  });
  const increases = p.increases.map((l) => `<label>+1 ability score (level ${l})<select data-increase="${l}"><option value="">Choose later</option>
    ${ABILITIES.map((a) => `<option value="${a}">${abilityName(a)} (${sheet.abilities[a]})</option>`).join('')}</select></label>`);
  const ranks = p.ranks ? `<fieldset><legend>Skill ranks: <b id="ranksLeft">${p.ranks}</b> of ${p.ranks} left (most ${sheet.maxRanks} per skill)</legend><div class="ranks">
    ${skills.map((sk) => {
      const line = sheet.skills[sk.id];
      if (!line) return '';
      const room = sheet.maxRanks - line.ranks;
      return `<label class="rank"><span>${esc(sk.name.en)}${line.classSkill ? ' ★' : ''} <span class="muted">${line.ranks} → </span></span>
        <input type="number" min="0" max="${Math.max(0, room)}" value="0" data-rank="${sk.id}" ${room > 0 ? '' : 'disabled'} aria-label="New ranks in ${esc(sk.name.en)}"></label>`;
    }).join('')}</div><p class="muted">★ class skill (+3 once it has a rank)</p></fieldset>` : '';
  $('levelUpBody').innerHTML = `<p class="muted">${esc(hero.name)}, level ${hero.level} ${esc(hero.classId)}. What you leave for later stays open.</p>
    ${feats.join('')}${increases.join('')}${ranks}`;
  $('levelUpError').textContent = '';
  $('levelUpBody').oninput = () => {
    const used = [...$('levelUpBody').querySelectorAll('[data-rank]')].reduce((n, i) => n + (Number(i.value) || 0), 0);
    if ($('ranksLeft')) $('ranksLeft').textContent = String(p.ranks - used);
  };
  $('levelUp').showModal();
}

$('levelUpForm').addEventListener('submit', (e) => {
  if (e.submitter?.value !== 'apply') return;
  e.preventDefault();
  const body = $('levelUpBody');
  const choices = { feats: {}, increases: {}, ranks: {} };
  for (const el of body.querySelectorAll('[data-slot]')) if (el.value) choices.feats[el.dataset.slot] = el.value;
  for (const el of body.querySelectorAll('[data-increase]')) if (el.value) choices.increases[el.dataset.increase] = el.value;
  for (const el of body.querySelectorAll('[data-rank]')) if (Number(el.value) > 0) choices.ranks[el.dataset.rank] = Number(el.value);
  try {
    const next = chooseLevelUp(save.state, choices);
    $('levelUp').close();
    apply(next);
  } catch (err) {
    $('levelUpError').textContent = err.message;
  }
});

// ---------------------------------------------------------------- practice arena
// Full monster records that can fight, by challenge rating.
const crValue = (cr) => (cr.includes('/') ? Number(cr.split('/')[0]) / Number(cr.split('/')[1]) : Number(cr));
const FIGHTERS = monsters.filter((m) => m.detail === 'full' && m.hp && m.attacks?.length).sort((a, b) => crValue(a.cr) - crValue(b.cr) || a.name.en.localeCompare(b.name.en));
let runSave = null; // the run, kept while the arena is open

function openPractice() {
  const f = $('practiceForm');
  f.creature.innerHTML = FIGHTERS.map((m) => `<option value="${m.id}">CR ${m.cr} · ${esc(m.name.en)}</option>`).join('');
  f.creature.value = save?.practice?.groups[0].creature ?? 'goblin';
  if (!f.creature.value) f.creature.selectedIndex = 0;
  f.seed.value = String(Math.floor(Math.random() * 1e9));
  const run = validRun(save?.practice ? runSave : save);
  const opt = f.pHero.querySelector('option[value="run"]');
  opt.hidden = opt.disabled = !(run && run.state.status !== 'dead');
  if (!opt.disabled) opt.textContent = `The run's hero: ${run.state.hero.name}, level ${run.state.hero.level}`;
  const sb = sheetBuild();
  const so = f.pHero.querySelector('option[value="sheet"]');
  so.hidden = so.disabled = !(sb && !playProblems(sb).length);
  if (!so.disabled) so.textContent = `From the character sheet: ${describe(sb)}`;
  f.pHero.value = !opt.disabled ? 'run' : !so.disabled ? 'sheet' : 'fighter';
  $('practice').showModal();
}

/** A copy of the chosen hero at full health, so the arena never changes the run. */
function practiceHero(v) {
  if (v === 'run') {
    const h = validRun(save?.practice ? runSave : save).state.hero;
    return { ...h, hp: h.maxHp, spellsUsed: {} };
  }
  return createHero(v === 'sheet' ? sheetBuild() : pregeneratedBuild(v, 'Hero'));
}

function startArena(hero, groups, seed) {
  if (!save?.practice) runSave = validRun(save);
  save = { state: startPractice(seed, hero, groups), test: false, practice: { groups, seed, hero } };
  persist();
  render();
}

$('practiceForm').addEventListener('submit', (e) => {
  if (e.submitter?.value !== 'fight') return;
  const f = $('practiceForm');
  const groups = [{ creature: f.creature.value, count: Number(f.count.value) }];
  startArena(practiceHero(f.pHero.value), groups, Number(f.seed.value) >>> 0);
});

function renderPracticeEnd(s) {
  const r = s.last?.outcome.result;
  const text = { victory: 'Victory!', defeat: `${s.hero.name} falls.`, escaped: `${s.hero.name} gets away.` }[r] ?? 'The fight is over.';
  $('practiceResult').innerHTML = `<p class="ev">${esc(text)}</p><p class="muted">${s.last?.outcome.xpGained ? `${s.last.outcome.xpGained} XP (the arena keeps it apart from the run). ` : ''}The whole fight, with every roll, is in the log.</p>`;
}

$('practiceAgain').addEventListener('click', () => {
  const p = save.practice;
  startArena(p.hero, p.groups, (p.seed + 1) >>> 0);
});
$('practiceNew').addEventListener('click', openPractice);
function backToRun() {
  try { localStorage.removeItem(PRACTICE_STORE); } catch { /* private mode */ }
  save = runSave ?? validRun(load(STORE));
  runSave = null;
  if (save) render(); else newRun();
}
$('practiceBack').addEventListener('click', backToRun);
$('runLink').addEventListener('click', backToRun);
$('practiceOpen').addEventListener('click', openPractice);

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
  if (save?.practice) { try { localStorage.removeItem(PRACTICE_STORE); } catch { /* private mode */ } }
  runSave = null;
  save = { state: startRun(seed, createHero(build)), test: f.test.checked };
  apply(save.state);
});
$('newRun').addEventListener('click', newRun);

// an open practice fight comes back first, with the run kept behind it
runSave = validRun(load(STORE));
save = validRun(load(PRACTICE_STORE)) ?? runSave;
if (save) {
  if (!save.practice) runSave = null;
  render();
} else {
  newRun();
}
