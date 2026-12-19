// Temporary map prototype: draws the engine's floors and plays its moves. All rules live in the engine.
import {
  ABILITIES, autoHeroAction, canMoveTo, cellEvent, characterClass, chooseLevelUp, condition, createCompanion, createHero, currentFloor, decodeBuild, partyContext,
  descend, dungeonRules, featOptions, fightAction, fightOf, heroActions, heroCondition, heroSheet, heroStats, hexToPixel, isOnStairs,
  item, levelUpChoices, monster, monsters, moveTo, migrateRun, narratorFacts, normalizeBuild, playProblems, pregeneratedBuild, race,
  revealedCells, rules, skills, spellSlots, spellsLeft, startPractice, startRun, usePotion,
  castSpellBetweenFights, describeRounds, fighterStats, spell, spellsBetweenFights,
  buyItem, enterLobby, itemInfo, isItem, leaveLobby, lobbyStock, newDungeonDepth, recruitCompanion, restCost, restInLobby, sellableItems,
  sellItem, wornMagicItems, MVP_CLASSES, checkName, cantripOptions, spellSupport,
  canPrepare, casterMode, maxSpellLevel, planOf, playableSpells, preparedSlots, prepareRunSpells, repertoire, learnableSpells, learnSpell,
  feat as featById, featSupport, featureWorks, skillWorks, channelOf, craftableItems, craftItem, craftingFeats, opposed,
} from '../../dist/web/engine/index.js';
import { cellIcon, gearOf, monsterSprite, sprite } from '../shared/sprites.js';
import { DEV, dropDevOptions } from '../shared/dev.js';

dropDevOptions();

const $ = (id) => document.getElementById(id);
const esc = (v) => String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const STORE = 'nethrune-map-run';
const PRACTICE_STORE = 'nethrune-practice';
const POTION = 'potion-of-cure-light-wounds';
const TEST_HP = 999;

// The character sheet (apps/sheet) keeps its hero here; in the repository both pages share this browser storage.
const SHEET_STORES = { hero: 'nethrune-sheet-v2', companion: 'nethrune-sheet-companion' };
const SHEET_URL = '../sheet/';
/** The build saved in the sheet for the hero or for the companion. */
function sheetBuild(who = 'hero') {
  try {
    const raw = JSON.parse(localStorage.getItem(SHEET_STORES[who]) || 'null');
    return raw ? normalizeBuild(raw) : null;
  } catch { return null; }
}
const describe = (b) => `${b.name || 'Hero'}, ${race(b.race).name.en.toLowerCase()} ${characterClass(b.classId).name.en.toLowerCase()} ${b.level}`;

// Two saves: the run in the dungeon, and the practice fight of the arena (which never touches the run).
let save = null; // { state, test, practice?: { groups, seed, hero } }
const key = () => (save?.practice ? PRACTICE_STORE : STORE);
const load = (k) => { try { return JSON.parse(localStorage.getItem(k) || 'null'); } catch { return null; } };
const persist = () => { try { localStorage.setItem(key(), JSON.stringify(save)); } catch { /* private mode */ } };
/**
 * Saves of version 6, 5 (before the lobby: still in their first dungeon), 4 (no fights won counted yet) or 3 (before
 * the companion: they go on without one); older ones had simplified fights.
 */
function validRun(v) {
  const st = v?.state;
  if (!st || st.version < 3 || st.version > 6) return null;
  const v6 = st.version === 6 ? st : { ...st, version: 6, dungeon: 0, floorWins: st.floorWins ?? [], companion: st.version === 3 ? null : st.companion };
  // the builds get the choices added since (a neutral cleric's energy, a specialist's opposition schools)
  const fix = (h) => h && { ...h, build: normalizeBuild(h.build) };
  try {
    return { ...v, state: migrateRun(v6), ...(v.practice ? { practice: { ...v.practice, hero: fix(v.practice.hero), companion: fix(v.practice.companion) ?? null } } : {}) };
  } catch { return null; }
}
const memberOf = (s, who) => (who === 'companion' ? s.companion : s.hero);

/** Test mode keeps the hero standing, also after a new level resets the class hit points. */
function apply(state) {
  if (save.test && state.hero.maxHp < TEST_HP) state = { ...state, hero: { ...state.hero, hp: TEST_HP, maxHp: TEST_HP } };
  const before = save.state;
  save = { ...save, state };
  persist();
  render();
  // a new level opens the level-up screen as soon as the fight is over: the hero's first, then the companion's
  if (before && state.status === 'exploring') {
    levelQueue = ['hero', 'companion'].filter((w) => memberOf(state, w) && memberOf(before, w)
      && memberOf(state, w).level > memberOf(before, w).level && hasChoices(memberOf(state, w)));
    nextLevelUp();
  }
}
let levelQueue = [];
function nextLevelUp() { const w = levelQueue.shift(); if (w) openLevelUp(w); }
/** Runs an engine call and shows its error instead of breaking the page. */
function attempt(fn) {
  try { apply(fn(save.state)); } catch (err) { toast(err.message); }
}

// Messages and questions stay inside the page: the browser's alert and confirm are blocked where the game is embedded.
let toastTimer = 0;
/** A short message at the bottom of the page (an action the rules refuse, for example). */
function toast(text) {
  const t = $('toast');
  t.textContent = text;
  t.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { t.hidden = true; }, 5000);
}
/** A yes-or-no question in a dialog of the page; resolves to true for yes. */
function ask(text, yes = 'Yes', no = 'No') {
  const d = $('ask');
  $('askText').textContent = text;
  $('askYes').textContent = yes;
  $('askNo').textContent = no;
  d.returnValue = '';
  d.showModal();
  return new Promise((resolve) => d.addEventListener('close', () => resolve(d.returnValue === 'yes'), { once: true }));
}

// ---------------------------------------------------------------- map
const LIGHT = { torchlit: 'var(--torchlit)', dim: 'var(--dimlit)', dark: 'var(--dark)' };
const SIZE = 24;
const corners = (x, y) => Array.from({ length: 6 }, (_, i) => {
  const a = (Math.PI / 180) * (60 * i - 30);
  return `${(x + (SIZE - 1) * Math.cos(a)).toFixed(1)},${(y + (SIZE - 1) * Math.sin(a)).toFixed(1)}`;
}).join(' ');

// the legend under the map, with the same pixel icons as the cells
$('legend').innerHTML = [['you', null], ['unexplored', 'unexplored'], ['stairs', 'stairs'], ['fight', 'encounter'], ['treasure', 'treasure'],
  ['trap', 'trap'], ['stranger', 'chance-encounter'], ['mishap', 'mishap']]
  .map(([t, k]) => `<span>${k ? cellIcon(k, t) : '<i class="you-dot"></i>'}${t}</span>`).join('');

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
    // pixel icons: the hero in their gear where the party stands, stairs, the event of a visited room, ? for the rest
    let art = '';
    if (here) art = sprite(s.hero.classId, gearOf(s.hero));
    else if (c.kind === 'stairs') art = cellIcon('stairs', 'stairs down');
    else if (visited) { const t = cellEvent(floor, key, s.seed, partyContext(s))?.type; art = t ? cellIcon(t) : ''; } // events are fixed by the seed
    else art = cellIcon('unexplored', 'unexplored');
    if (art) {
      const size = here ? SIZE * 1.25 : SIZE * 0.95;
      parts.push(art.replace('<svg ', `<svg class="icon" x="${(x - size / 2).toFixed(1)}" y="${(y - size / 2 - (here ? 2 : 0)).toFixed(1)}" width="${size.toFixed(1)}" height="${size.toFixed(1)}" `));
    }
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
    case 'encounter': return `Fight: ${e.count} × ${monster(e.creature).name.en}${e.difficulty ? ` · ${e.difficulty}${e.wandering ? ', wandering' : ''}${DEV ? ` (CR ${e.cr})` : ''}` : ''}`;
    case 'treasure': return 'Treasure';
    case 'trap': return `Trap: ${dungeonRules.traps.find((t) => t.id === e.trap).name.en}`;
    case 'chance-encounter': return `Stranger: ${dungeonRules.chanceEncounters.creatures.find((c) => c.id === e.creature).name.en}`;
    case 'mishap': return `Mishap: ${dungeonRules.mishaps.find((m) => m.id === e.mishap).name.en}`;
  }
}

/** The skill checks of an event, one chip each: who tried, which skill, how it went (the rolls are in the log). */
function checksLine(outcome) {
  const list = (outcome.checks ?? []).filter((c) => c.skill);
  return list.length ? `<p class="checks">${list.map((c) => `<span class="${c.success ? 'ok' : 'bad'}">${esc(c.who)}: ${esc(checkName(c.skill))} ${c.total} vs ${c.dc} ${c.success ? '✓' : '✗'}</span>`).join(' ')}</p>` : '';
}

// ---------------------------------------------------------------- the story: narrator and full log

/** Which tab of the story box is open: the narrator's short account, or the full log with every roll. */
let storyTab = 'story';
function showTab(tab) {
  storyTab = tab;
  for (const b of document.querySelectorAll('.tabs [data-tab]')) b.setAttribute('aria-selected', String(b.dataset.tab === tab));
  $('storyPane').hidden = tab !== 'story';
  $('logPane').hidden = tab !== 'log';
  const list = tab === 'story' ? $('journal') : $('log');
  list.scrollTop = list.scrollHeight;
}
for (const b of document.querySelectorAll('.tabs [data-tab]')) b.addEventListener('click', () => showTab(b.dataset.tab));

/** An event as the narrator opens it: who or what the party meets, without the numbers of the rules. */
function storyTitle(e) {
  if (e.type !== 'encounter') return eventTitle(e);
  const name = monster(e.creature).name.en;
  return e.count === 1 ? `A ${name.toLowerCase()} attacks` : `${e.count} × ${name.toLowerCase()} attack`;
}
const RESULT_TEXT = { fighting: 'The fight is on.', victory: 'The party wins.', defeat: 'The party falls.', escaped: 'The party gets away.' };
/** The story of an event in plain lines: the log without the dice, and for a fight only how it ends. */
function storyLines(o) {
  const plain = (l) => !l.rolls?.length && !/ vs |^Round \d+$/.test(l.text);
  if (o.event.type !== 'encounter') return o.log.filter(plain).map((l) => l.text);
  const keep = o.log.filter((l) => plain(l) && / falls$|reaches level|gets back up|is dead/.test(l.text)).map((l) => l.text);
  return [...keep, RESULT_TEXT[o.result] ?? ''].filter(Boolean);
}

/**
 * The narrator's journal, kept with the save: one entry per event (updated while a fight goes on), one when the party
 * reaches a floor or the lobby. Returns whether it changed.
 */
function updateJournal(s) {
  const j = save.journal ?? [];
  const put = (key, title, text) => {
    const i = j.findIndex((e) => e.key === key);
    const e = { key, title, text };
    if (i >= 0) { if (j[i].text === text && j[i].title === title) return false; j[i] = e; } else j.push(e);
    return true;
  };
  let changed = false;
  if (s.status === 'lobby' && !save.practice) changed = put(`lobby/${s.dungeon}`, 'Lobby', 'The party is back in the lobby, between dungeons.');
  else if (s.status !== 'lobby') {
    const floor = currentFloor(s);
    const where = (k) => floor.cells[k]?.terrain ?? '';
    if (!save.practice && s.visited.length && s.visited[0] === floor.entrance) {
      changed = put(`${s.dungeon}/${s.depth}/arrive`, `Floor ${s.depth}`, `The party arrives in the ${where(floor.entrance)}.`) || changed;
    }
    if (s.last) {
      const title = save.practice ? 'Arena' : `Floor ${s.depth} · ${where(s.last.cell)}`;
      changed = put(`${s.dungeon}/${s.depth}/${s.last.cell}${save.practice ? `/${save.practice.seed}` : ''}`, title,
        [storyTitle(s.last.outcome.event), ...storyLines(s.last.outcome)].join('. ').replace(/\.\./g, '.').replace(/([^.!?])$/, '$1.')) || changed;
    }
    if (s.status === 'dead') changed = put(`${s.dungeon}/end`, 'The end', `${s.hero.name} falls in the deep. The adventure is over.`) || changed;
    if (s.status === 'won') changed = put(`${s.dungeon}/end`, 'The end', 'The party comes back from the deepest floor. The adventure is won.') || changed;
  }
  if (changed) save = { ...save, journal: j.slice(-60) };
  return changed;
}

function renderJournal() {
  const j = save.journal ?? [];
  $('journal').innerHTML = j.length ? j.map((e) => `<li><b>${esc(e.title)}</b>${esc(e.text)}</li>`).join('') : '<li class="muted">The story starts with the first step.</li>';
  if (storyTab === 'story') $('journal').scrollTop = $('journal').scrollHeight;
}

function render() {
  const s = save.state;
  const floor = currentFloor(s);
  const st = memberStats(s, 'hero');
  const potions = s.hero.items.filter((i) => i === POTION).length;
  const ratio = Math.max(0, s.hero.hp / s.hero.maxHp);
  const track = rules.experience.tracks[rules.experience.track];
  $('depth').textContent = `${s.depth} of ${dungeonRules.floor.lastFloor}`;
  const inLobby = s.status === 'lobby' && !save.practice;
  if (!save.practice && !inLobby) renderMap(s);
  const fighting = s.status === 'fighting';
  $('mapBox').hidden = fighting || !!save.practice || inLobby;
  $('lobbyBox').hidden = !inLobby;
  if (inLobby) renderLobby(s);
  $('fightBox').hidden = !fighting;
  $('practiceEnd').hidden = !(save.practice && !fighting);
  $('runLink').hidden = !save.practice;
  if (fighting) renderFight(s);
  if (save.practice && !fighting) renderPracticeEnd(s);
  const banner = save.practice ? `<div class="banner won">Practice fight: the run is kept apart.</div>`
    : s.status === 'dead' ? `<div class="banner">${esc(s.hero.name)} has fallen on floor ${s.depth}.</div>`
    : s.status === 'won' ? `<div class="banner won">${esc(s.hero.name)} has reached the bottom of the dungeon!</div>` : '';
  $('hero').innerHTML = `${banner}
    <div class="who"><span class="mini" aria-hidden="true">${sprite(s.hero.classId, gearOf(s.hero))}</span><b>${esc(s.hero.name)}</b> <span class="muted">level ${s.hero.level} ${esc(race(s.hero.build.race).name.en.toLowerCase())} ${esc(s.hero.classId)} · ${esc(heroCondition(s.hero))}${save.test ? ' · test mode' : ''}</span></div>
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
      ${save.practice || inLobby ? '' : `<button type="button" class="go" id="descend" ${isOnStairs(s) && s.status === 'exploring' ? '' : 'disabled'}>Go down the stairs</button>`}
      ${save.practice || inLobby ? '' : `<button type="button" id="toLobby" ${s.status === 'exploring' ? '' : 'disabled'} title="Not during a fight; the dungeon left behind is gone">Return to the lobby</button>`}
    </div>
    ${packNote(s.hero)}
    ${effectsNote(st)}
    ${castBox(s, 'hero')}
    ${spellNote(s.hero)}
    ${featNote(s, 'hero')}
    ${pendingNote(s.hero, 'hero')}
    ${s.companion ? companionPanel(s) : ''}
    ${inLobby ? '' : `<p class="muted">Explored ${s.visited.length} of ${Object.keys(floor.cells).length} cells.</p>`}`;
  $('potion').onclick = () => attempt((x) => usePotion(x, 'hero'));
  $('companionPotion')?.addEventListener('click', () => attempt((x) => usePotion(x, 'companion')));
  $('descend')?.addEventListener('click', () => attempt(descend));
  $('toLobby')?.addEventListener('click', () => {
    ask('Leave the dungeon for the lobby? This dungeon is gone for good: the next descent opens a new one.', 'Go to the lobby', 'Stay')
      .then((yes) => { if (yes) attempt(enterLobby); });
  });
  for (const b of $('hero').querySelectorAll('[data-cast]')) {
    b.addEventListener('click', () => {
      const pick = $(`cast-${b.dataset.cast}`).value;
      if (pick) attempt((x) => castSpellBetweenFights(x, b.dataset.cast, JSON.parse(pick)));
    });
  }
  for (const b of $('hero').querySelectorAll('[data-levelup]')) b.addEventListener('click', () => openLevelUp(b.dataset.levelup));
  for (const b of $('hero').querySelectorAll('[data-prepare]')) b.addEventListener('click', () => openPrepare(b.dataset.prepare));
  for (const b of $('hero').querySelectorAll('[data-craft]')) {
    b.addEventListener('click', () => {
      const pick = $(`craft-${b.dataset.craft}`).value;
      if (!pick) return;
      try {
        const r = craftItem(save.state, pick, b.dataset.craft);
        apply(r.state);
        toast(r.log.map((e) => e.text).join(' '));
      } catch (err) { toast(err.message); }
    });
  }

  if (updateJournal(s)) persist();
  renderJournal();
  if (inLobby) {
    $('cell').innerHTML = '<p class="muted">The party is in the lobby, between dungeons.</p>';
    $('log').innerHTML = '';
    $('cellTitle').textContent = 'Lobby';
    $('facts').textContent = '';
    return;
  }
  const c = floor.cells[s.position];
  const here = !s.revisit && s.last && s.last.cell === s.position ? s.last : null;
  $('cell').innerHTML = `<p>${DEV ? `<b>${esc(c.id)}</b> · ` : ''}<b>${esc(c.terrain)}</b> · ${esc(c.light)}${c.kind === 'stairs' ? ' · <span class="ev">stairs down</span>' : ''}${c.kind === 'entrance' ? ' · entrance' : ''}</p>
    ${here ? `<p class="ev">${esc(eventTitle(here.outcome.event))}</p>${checksLine(here.outcome)}` : `<p class="muted">${s.revisit ? 'You have been here before: nothing new happens.' : c.kind === 'entrance' ? 'You arrive on this floor.' : ''}</p>`}`;
  const log = here ? here.outcome.log : [];
  $('log').innerHTML = log.map((l) => (/^Round \d+$/.test(l.text) ? `<li class="round">${esc(l.text)}</li>` : `<li>${esc(l.text)}${dice(l.rolls)}</li>`)).join('');
  $('log').scrollTop = $('log').scrollHeight; // follow the fight
  $('cellTitle').textContent = fighting ? 'The fight' : save.practice ? 'Last fight' : 'Where you are';
  $('facts').textContent = JSON.stringify(narratorFacts(s), null, 2);
}

/** The companion under the hero: its profile, hit points, potions, spells and open choices. */
function companionPanel(s) {
  const k = s.companion;
  const ratio = Math.max(0, k.hp / k.maxHp);
  const potions = k.items.filter((i) => i === POTION).length;
  const st = memberStats(s, 'companion');
  return `<div class="companion">
    <div class="who"><span class="mini" aria-hidden="true">${sprite(k.classId, gearOf(k))}</span><b>${esc(k.name)}</b> <span class="muted">companion · level ${k.level} ${esc(race(k.build.race).name.en.toLowerCase())} ${esc(k.classId)} · ${esc(k.tactic)} · ${esc(heroCondition(k))}</span></div>
    <div class="muted">Hit points ${k.hp} / ${k.maxHp} · AC ${st.ac} · attack ${st.attackBonus >= 0 ? '+' : ''}${st.attackBonus} (${esc(st.damage)}) · XP ${k.xp} · <i>${esc(k.personality)}</i></div>
    <div class="bar ${ratio < 0.34 ? 'low' : ''}" role="img" aria-label="Companion hit points ${k.hp} of ${k.maxHp}"><i style="width:${(ratio * 100).toFixed(0)}%"></i></div>
    <div class="row"><button type="button" id="companionPotion" ${potions && s.status === 'exploring' && k.hp < k.maxHp ? '' : 'disabled'}>${esc(k.name)}: potion (${potions})</button></div>
    ${packNote(k)}
    ${effectsNote(st)}
    ${castBox(s, 'companion')}
    ${spellNote(k, 'companion')}
    ${featNote(s, 'companion')}
    ${pendingNote(k, 'companion')}
  </div>`;
}

/** The numbers of a party member now: in a fight with the spells on its fighter, else with the spells that last. */
const memberStats = (s, who) => (s.status === 'fighting' && s.combat ? fighterStats(fightOf(s), who) : heroStats(memberOf(s, who)));

/** The spells on a party member, with what they change and the time left: they last after the fight, and run down on the map. */
function effectsNote(st) {
  if (!st.effects.length) return '';
  return `<div class="effects">${st.effects.map((e) => `<span class="chip buff" title="${esc(e.text)}">${esc(spellName(e.source))}: ${esc(e.text || 'active')} · ${esc(e.left)}</span>`).join(' ')}</div>`;
}

const spellName = (id) => {
  if (id.startsWith('feat:')) { try { return featById(id.slice(5)).name.en; } catch { return id; } }
  try { return spell(id).name.en; } catch { return { 'total-defense': 'Total defense', charge: 'Charge', 'magic-items': 'Magic items' }[id] ?? id; }
};

/** Spells cast between fights (mage armor before the next door, a cure after a fight): the engine lists the legal ones. */
function castBox(s, who) {
  if (s.status !== 'exploring') return '';
  const k = memberOf(s, who);
  const options = spellsBetweenFights(s.hero, s.companion, who);
  if (!options.length) return '';
  return `<div class="row cast"><select id="cast-${who}" aria-label="${esc(k.name)}: spell to cast">${options.map((o) => `<option value="${esc(JSON.stringify({ spell: o.spell, ...(o.target ? { target: o.target } : {}), ...(o.item ? { item: o.item } : {}) }))}">${esc(o.label)}</option>`).join('')}</select>
    <button type="button" data-cast="${who}">${who === 'hero' ? 'Use' : `${esc(k.name)}: use`}</button></div>`;
}

/**
 * The feats of a party member: in grey those with no effect in the dungeon yet; combat feats play on the combat
 * screen, and item creation feats make potions and scrolls here when the party is in the lobby (one item a day).
 */
function featNote(s, who) {
  const h = memberOf(s, who);
  const sheet = heroSheet(h);
  const label = (id) => {
    const [base, choice] = id.split(':');
    let f; try { f = featById(base); } catch { return { text: id, works: false }; }
    const choiceName = choice ? ` (${(() => { try { return item(choice).name.en.toLowerCase(); } catch { return choice.replace(/-/g, ' '); } })()})` : '';
    const sup = featSupport(f);
    return { text: `${f.name.en}${choiceName}`, works: sup.works, how: sup.how };
  };
  const ids = [...Object.values(h.build.feats), ...sheet.grantedFeats, ...craftingFeats(h).filter((x) => !sheet.featIds.includes(x))];
  if (!ids.length) return '';
  const chips = ids.map(label).map((x) => `<span class="${x.works ? '' : 'noeffect'}" title="${x.works ? (x.how === 'combat' ? 'On the combat screen' : x.how === 'crafting' ? 'Makes items in the lobby' : 'Always on') : 'No effect in the dungeon yet'}">${esc(x.text)}</span>`).join(', ');
  const ch = channelOf(h);
  const channelLine = ch ? `<p class="muted">Channel ${ch.energy} energy: ${ch.left} of ${ch.uses} left today (${esc(ch.dice)}${ch.energy === 'positive' ? ', heals the party' : ', harms the living'}).</p>` : '';
  let craft = '';
  if (craftingFeats(h).length) {
    if (s.status === 'lobby' && !save.practice) {
      const opts = craftableItems(s, who);
      const why = opts.find((o) => o.blocked)?.blocked;
      craft = !opts.some((o) => !o.blocked) ? `<p class="muted">Item creation: nothing to make now${why ? ` (${esc(why)})` : ''}.</p>` : `<div class="row cast"><select id="craft-${who}" aria-label="${esc(h.name)}: item to make">${opts.map((o) => `<option value="${esc(o.item)}" ${o.blocked ? 'disabled' : ''}>${esc(o.name)} · ${gp(o.costCp)}, Spellcraft DC ${o.dc}${o.blocked ? ` – ${esc(o.blocked)}` : ''}</option>`).join('')}</select>
        <button type="button" data-craft="${who}" ${opts.some((o) => !o.blocked) ? '' : 'disabled'}>Make</button></div>
        <p class="muted">One item a day: casting the spell uses it up, the cost (half the price) is paid at the start, and a failed Spellcraft check wastes it.</p>`;
    } else craft = '<p class="muted">Item creation: potions and scrolls are made in the lobby.</p>';
  }
  return `<p class="muted feats">Feats: ${chips}</p>${channelLine}${craft}`;
}

/** Spells until the next rest: what a prepared caster prepared (and the button to prepare), or a spontaneous caster's slots and spells. */
function spellNote(hero, who = 'hero') {
  const mode = casterMode(hero);
  if (!mode) return '';
  const name = (id) => spell(id).name.en;
  const levels = Object.keys(spellSlots(hero)).map(Number).filter((l) => l > 0);
  let text;
  if (mode === 'prepared') {
    const plan = planOf(hero);
    const parts = levels.map((l) => {
      const ids = plan[String(l)] ?? [];
      const counts = ids.reduce((m, id) => m.set(id, (m.get(id) ?? 0) + 1), new Map());
      const list = [...counts].map(([id, n]) => {
        const left = n - (hero.spellsUsed[`${l}:${id}`] ?? 0);
        return `${name(id)}${n > 1 ? ` ×${n}` : ''}${left < n ? ` (${left} left)` : ''}`;
      });
      return `level ${l}: ${list.join(', ') || 'none'}`;
    });
    const atWill = (plan['0'] ?? []).map(name);
    const open = canPrepare(hero) && (save.state.status === 'exploring' || save.state.status === 'lobby');
    text = `<p class="muted">Prepared until the next rest: ${esc(parts.join('; '))}.${atWill.length ? ` At will: ${esc(atWill.join(', '))}.` : ''}
      ${hero.build.domains.length ? ' A prepared spell can be given up for a cure of its level.' : ''}</p>
      ${open ? `<button type="button" data-prepare="${who}">Prepare spells${who === 'companion' ? `: ${esc(hero.name)}` : ''}</button> <span class="muted">once after each rest, before the first spell</span>` : ''}`;
  } else {
    const known = levels.map((l) => `level ${l}: ${repertoire(hero, l).map(name).join(', ') || 'none'} (${spellsLeft(hero, l)} left)`);
    text = `<p class="muted">Spells known: ${esc(known.join('; '))}. At will: ${esc((hero.build.cantrips ?? []).map(name).join(', ') || 'none')}.</p>`;
  }
  return `${text}<p class="muted">Rest on the stairs down or in the lobby to get every spell back.</p>`;
}

/** The preparation after a rest: one select per slot, the domain or school slot apart, cantrips without repeats. */
function openPrepare(who) {
  const hero = memberOf(save.state, who);
  const slots = preparedSlots(hero);
  const plan = planOf(hero);
  const opt = (ids, value, empty) => `${empty ? '<option value="">(empty)</option>' : ''}${ids.map((id) => `<option value="${esc(id)}" ${id === value ? 'selected' : ''}${spellSupport(spell(id)).castable ? '' : ' class="noeffect"'}>${esc(spell(id).name.en)}${opposed(hero, id) ? ' (opposition: takes 2 slots)' : ''}${spellSupport(spell(id)).castable ? '' : ' (no use in the dungeon yet)'}</option>`).join('')}`;
  $('prepareTitle').textContent = `Prepare spells: ${hero.name}`;
  $('prepare').dataset.who = who;
  $('prepareBody').innerHTML = Object.entries(slots).map(([l, slot]) => {
    const reps = repertoire(hero, Number(l));
    const have = [...(plan[l] ?? [])];
    const special = slot.extra ? have.find((id) => slot.eligible.includes(id)) : undefined;
    if (special && have.length > slot.base) have.splice(have.lastIndexOf(special), 1);
    const base = Array.from({ length: slot.base }, (_, i) => `<select data-level="${l}" aria-label="Level ${l} spell ${i + 1}">${opt(reps, have[i], true)}</select>`).join('');
    const extra = slot.extra ? `<label>${hero.build.domains.length ? 'Domain' : 'School'} slot <select data-level="${l}" data-extra="1">${opt(slot.eligible.filter((id) => reps.includes(id)), special, true)}</select></label>` : '';
    return `<fieldset><legend>${l === '0' ? `Cantrips (${slot.base}, each at will, all different)` : `Level ${l} (${slot.base} spells${slot.extra ? ' + 1 domain or school spell' : ''}; the same spell can fill more slots)`}</legend><div class="prep">${base}</div>${extra}</fieldset>`;
  }).join('') + (reps0Empty(hero) ? '<p class="muted">The spellbook has no spells of this level yet: write some on the level-up screen.</p>' : '');
  $('prepareError').textContent = '';
  $('prepare').showModal();
}
const reps0Empty = (hero) => casterMode(hero) === 'prepared' && hero.classId === 'wizard' && !repertoire(hero, 1).length;

$('prepareForm').addEventListener('submit', (e) => {
  if (e.submitter?.value !== 'apply') return;
  e.preventDefault();
  const plan = {};
  for (const el of $('prepareBody').querySelectorAll('[data-level]')) if (el.value) (plan[el.dataset.level] ??= []).push(el.value);
  try {
    const next = prepareRunSpells(save.state, plan, $('prepare').dataset.who);
    $('prepare').close();
    apply(next);
  } catch (err) {
    $('prepareError').textContent = err.message;
  }
});

const hasChoices = (hero) => { const p = levelUpChoices(hero); return p.feats.length > 0 || p.increases.length > 0 || p.ranks > 0 || p.cantrips > 0 || p.spellbook > 0 || Object.keys(p.spellsKnown).length > 0; };

/** New feats, ability increases and skill ranks: chosen on the level-up screen, between fights. */
function pendingNote(hero, who) {
  const p = levelUpChoices(hero);
  const parts = [p.feats.length && `${p.feats.length} feat${p.feats.length > 1 ? 's' : ''}`,
    p.increases.length && `+1 ability at level ${p.increases.join(', ')}`, p.ranks && `${p.ranks} skill rank${p.ranks > 1 ? 's' : ''}`,
    p.cantrips && `${p.cantrips} cantrip${p.cantrips > 1 ? 's' : ''}`, p.spellbook && `${p.spellbook} spell${p.spellbook > 1 ? 's' : ''} for the spellbook`,
    ...Object.entries(p.spellsKnown).map(([l, n]) => `${n} level-${l} spell${n > 1 ? 's' : ''} to learn`)].filter(Boolean);
  if (!parts.length) return '';
  const can = save.state.status === 'exploring' || save.state.status === 'lobby';
  return `<p class="muted">Choices still open${who === 'companion' ? ` for ${esc(hero.name)}` : ''}: ${esc(parts.join(', '))}.</p>
    <button type="button" class="go" data-levelup="${who}" ${can ? '' : 'disabled'}>Level-up choices${who === 'companion' ? `: ${esc(hero.name)}` : ''}</button>`;
}

/** The note of an action for the player: what the engine does not apply yet is for us (developer mode). */
const playerNote = (note) => (DEV || !note ? note : note.split('; ').filter((x) => !x.startsWith('not applied yet')).join('; '));

// ---------------------------------------------------------------- lobby
const gp = (cp) => `${(cp / 100).toFixed(cp % 100 ? 2 : 0)} gp`;

/** Potions, scrolls, magic items and materials carried (the kit's gear is on the sheet); worn items are marked. */
function packNote(h) {
  const worn = new Set(wornMagicItems(h).map((i) => i.id));
  const counts = new Map();
  for (const id of h.items) if (isItem(id) && itemInfo(id).kind !== 'gear') counts.set(id, (counts.get(id) ?? 0) + 1);
  if (!counts.size) return '';
  return `<p class="muted">Pack: ${[...counts].map(([id, n]) => `${esc(itemInfo(id).name)}${n > 1 ? ` ×${n}` : ''}${worn.has(id) ? ' (worn)' : ''}`).join(', ')}</p>`;
}

let shopper = 'hero';
/** The lobby: rest, a new companion when there is none, the three merchants and what the party can sell. */
function renderLobby(s) {
  const who = s.companion ? shopper : 'hero';
  const k = memberOf(s, who);
  const cost = restCost(s);
  const party = [s.hero, s.companion].filter(Boolean);
  const tired = party.some((h) => h.hp < h.maxHp || Object.values(h.spellsUsed).some((n) => n > 0) || h.craftedToday || (h.channelUsed ?? 0) > 0 || Object.values(h.powersUsed ?? {}).some((n) => n > 0));
  const empty = { potion: 'Nothing for your level yet.', scroll: 'Nobody in the party can read scrolls.', 'magic-item': 'Nothing for your level yet: come back at level 2.' };
  const shop = (m) => {
    const wares = lobbyStock(s, m.id);
    return `<div class="shop"><h3>${esc(m.name.en)}</h3>${wares.length ? wares.map((i) => `<div class="ware"><span>${esc(i.name)}</span><b>${gp(i.priceCp)}</b>
      <button type="button" data-buy="${esc(i.id)}" ${k.coinsCp >= i.priceCp ? '' : 'disabled'}>Buy</button></div>`).join('') : `<p class="muted">${empty[m.sells]}</p>`}</div>`;
  };
  const counts = (id) => k.items.filter((x) => x === id).length;
  const sell = sellableItems(k);
  $('lobby').innerHTML = `<p class="muted">The dungeon you left is gone: the next descent opens a new one on floor ${newDungeonDepth(s)}.</p>
    <div class="row"><button type="button" id="lobbyRest" ${tired && s.hero.coinsCp >= cost ? '' : 'disabled'}>Rest${cost ? ` (${gp(cost)})` : ''}: hit points, spells and daily uses</button>
      <button type="button" class="go" id="lobbyLeave">Enter a new dungeon</button></div>
    ${s.companion ? '' : recruitPart(s)}
    ${learnPart(s)}
    <div class="lobby-part">
      <div class="row">${s.companion ? `<label>Shopping for <select id="shopper"><option value="hero" ${who === 'hero' ? 'selected' : ''}>${esc(s.hero.name)}</option><option value="companion" ${who === 'companion' ? 'selected' : ''}>${esc(s.companion.name)}</option></select></label>` : ''}
      <span class="muted">${esc(k.name)} has ${gp(k.coinsCp)}. Each one pays with their own coins; the merchants buy at half price.</span></div>
      <div class="shops">${dungeonRules.lobby.merchants.map(shop).join('')}
        <div class="shop"><h3>Sell</h3>${sell.length ? sell.map((i) => `<div class="ware"><span>${esc(i.name)}${counts(i.id) > 1 ? ` ×${counts(i.id)}` : ''}</span><b>${gp(i.sellCp)}</b>
          <button type="button" data-sell="${esc(i.id)}">Sell</button></div>`).join('') : '<p class="muted">Nothing to sell.</p>'}</div>
      </div>
    </div>`;
  $('lobbyRest').onclick = () => attempt(restInLobby);
  $('lobbyLeave').onclick = () => attempt(leaveLobby);
  $('shopper')?.addEventListener('input', (e) => { shopper = e.target.value; render(); });
  for (const b of $('lobby').querySelectorAll('[data-buy]')) b.addEventListener('click', () => attempt((x) => buyItem(x, b.dataset.buy, who)));
  for (const b of $('lobby').querySelectorAll('[data-sell]')) b.addEventListener('click', () => attempt((x) => sellItem(x, b.dataset.sell, who)));
  for (const b of $('lobby').querySelectorAll('[data-learn]')) b.addEventListener('click', () => {
    const [w, from] = b.dataset.learn.split(':');
    const spellId = from === 'teacher' ? $(`teach-${w}`).value : b.dataset.spell;
    try {
      const r = learnSpell(save.state, { spell: spellId, from }, w);
      apply(r.state);
      toast(r.log.map((e) => e.text).join(' '));
    } catch (err) { toast(err.message); }
  });
  $('hire')?.addEventListener('click', () => {
    const cls = $('hireClass').value;
    const build = cls === 'sheet' ? sheetBuild('companion') : pregeneratedBuild(cls, $('hireName').value.trim() || 'Companion');
    attempt((x) => recruitCompanion(x, build, $('hireTactic').value, $('hirePersonality').value));
  });
  $('hireClass')?.addEventListener('input', () => {
    const cls = $('hireClass').value === 'sheet' ? sheetBuild('companion')?.classId : $('hireClass').value;
    $('hireTactic').value = dungeonRules.companion.defaultTactic[cls] ?? 'defender';
    $('hireName').disabled = $('hireClass').value === 'sheet';
  });
}

/** A wizard's spellbook: free spells come with each level, the others are copied from scrolls or from the teacher. */
function learnPart(s) {
  const L = dungeonRules.lobby.spellLearning;
  return ['hero', 'companion'].filter((w) => memberOf(s, w) && characterClass(memberOf(s, w).classId).spells?.book).map((w) => {
    const h = memberOf(s, w);
    const opts = learnableSpells(s, w);
    const label = (o) => `${spell(o.spell).name.en} (level ${o.level}, DC ${o.dc}, ${gp(o.costCp)})${o.blocked ? ` – ${o.blocked}` : ''}`;
    const scrolls = opts.filter((o) => o.from === 'scroll' || o.from === 'book');
    const taught = opts.filter((o) => o.from === 'teacher');
    return `<div class="lobby-part"><p><b>${esc(h.name)}'s spellbook</b> <span class="muted">Each level writes ${esc(h.name)}'s free spells; the others are copied here with a Spellcraft check, paid only on a success. A failed copy waits for a new rank in Spellcraft.</span></p>
      ${scrolls.map((o) => `<div class="ware"><span>${o.from === 'book' ? 'Copy from a found spellbook' : 'Copy the scroll of'} ${esc(label(o))}</span><button type="button" data-learn="${w}:${o.from}" data-spell="${esc(o.spell)}" ${o.blocked ? 'disabled' : ''}>Copy</button></div>`).join('')}
      <div class="row"><label>${esc(L.teacher.name.en)} <select id="teach-${w}">${taught.map((o) => `<option value="${esc(o.spell)}" ${o.blocked ? 'disabled' : ''}>${esc(label(o))}</option>`).join('')}</select></label>
        <button type="button" data-learn="${w}:teacher" ${taught.some((o) => !o.blocked) ? '' : 'disabled'}>Learn</button>
        <span class="muted">The teacher's fee is half the writing cost.</span></div></div>`;
  }).join('');
}

/** A new companion, ready-made, at the hero's level: its level-up choices open afterwards. */
function recruitPart(s) {
  const cfg = dungeonRules.companion;
  const cls = cfg.defaultClass[s.hero.classId] ?? 'fighter';
  const own = sheetBuild('companion');
  const ownOk = own && !playProblems(own).length;
  return `<div class="lobby-part"><p><b>A new companion</b> <span class="muted">joins at level ${s.hero.level}, like ${esc(s.hero.name)}, and makes its level-up choices then.</span></p>
    <div class="row">
      <label>Who <select id="hireClass">${MVP_CLASSES.map((c) => `<option value="${c}" ${c === cls ? 'selected' : ''}>Ready-made ${c}</option>`).join('')}
        ${ownOk ? `<option value="sheet">From the companion sheet: ${esc(describe(own))}</option>` : ''}</select></label>
      <label>Name <input id="hireName" value="Companion" maxlength="20"></label>
      <label>Profile <select id="hireTactic">${cfg.tactics.map((t) => `<option ${t === (cfg.defaultTactic[cls] ?? 'defender') ? 'selected' : ''}>${t}</option>`).join('')}</select></label>
      <label>Character <select id="hirePersonality">${cfg.personalities.map((p) => `<option>${esc(p)}</option>`).join('')}</select></label>
      <button type="button" class="go" id="hire">Hire</button>
    </div></div>`;
}

// ---------------------------------------------------------------- combat screen
const HEX = 40; // pixels per hex on the line
const COST = { standard: 'standard', move: 'move', 'full-round': 'full round', '5-foot step': '5-ft step', free: 'free' };
const GROUPS = [
  ['Attack', (a) => a.type === 'attack' || a.type === 'charge'],
  ['Spells', (a) => a.type === 'cast'],
  ['Feats and powers', (a) => a.type === 'option' || a.type === 'channel' || a.type === 'power'],
  ['Move', (a) => ['advance', 'retreat', 'step', 'withdraw'].includes(a.type)],
  ['Other', () => true],
];
let target = null; // the foe the actions aim at: chosen in the initiative list, the nearest by default
const conditionName = (id) => { try { return condition(id).name.en; } catch { return id; } };

/** The fighters on the line: positions in hexes, a column of tokens where several stand on the same hex. */
/** The line of the fight; `party` holds the hero and the companion, drawn in their gear. */
function renderLine(c, party, aim) {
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
    const art = (f.side === 'hero' ? sprite(party[f.id]?.classId, party[f.id] && gearOf(party[f.id])) : monsterSprite(m.type, f.name, m.id))
      // heroes and foes fill the hex; a foe larger than medium stands a little taller
      .replace('<svg ', f.side === 'hero' ? `<svg x="${x}" y="${y + 12}" width="${HEX}" height="${HEX + 10}" `
        : ['large', 'huge', 'gargantuan', 'colossal'].includes(m.size) ? `<svg x="${x - 6}" y="${y + 6}" width="${HEX + 12}" height="${HEX + 16}" ` : `<svg x="${x}" y="${y + 14}" width="${HEX}" height="${HEX + 6}" `);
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
  $('fightLine').innerHTML = renderLine(c, { hero: s.hero, companion: s.companion }, target);
  // every fighter, in initiative order: hit points, distance from the hero, conditions; a click on a foe aims at it
  $('fightOrder').innerHTML = c.order.map((id, i) => {
    const f = c.fighters.find((x) => x.id === id);
    const conds = f.conditions.map((x) => `<span class="chip">${esc(conditionName(x.id))}${x.rounds != null ? ` ${x.rounds}` : ''}</span>`);
    const buffs = f.buffs.map((b) => `<span class="chip buff">${esc(spellName(b.source))}${b.rounds != null ? ` · ${esc(describeRounds(b.rounds))}` : ''}</span>`);
    const d = Math.abs(f.pos - hero.pos);
    const state = f.out === 'dead' ? ' · down' : f.out === 'fled' ? ' · fled' : ` · ${f.hp} / ${f.maxHp} hp${f.id === 'hero' ? '' : f.side === 'hero' ? ` · ${d === 0 ? 'beside you' : `${d} ${d === 1 ? 'hex' : 'hexes'} from you`}` : ` · ${d} ${d === 1 ? 'hex' : 'hexes'} away`}`;
    const who = f.side === 'foe' && !f.out
      ? `<button type="button" class="aimBtn${f.id === target ? ' on' : ''}" data-aim="${f.id}" aria-pressed="${f.id === target}">${f.id === target ? '▲ ' : ''}${esc(f.name)}</button>`
      : `${esc(f.name)}${f.id === 'companion' ? ` <span class="muted">(companion, ${esc(s.companion.tactic)})</span>` : ''}`;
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
      <span>${esc(o.label)}</span><small>${COST[o.cost]}${playerNote(o.note) ? ` · ${esc(playerNote(o.note))}` : ''}</small></button>`).join('')}</div>`;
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

function openLevelUp(who = 'hero') {
  const hero = memberOf(save.state, who);
  if (!hero) return;
  $('levelUp').dataset.who = who;
  $('levelUpTitle').textContent = `Level up: ${hero.name}`;
  const sheet = heroSheet(hero);
  const p = levelUpChoices(hero);
  const taken = new Set(Object.values(hero.build.feats));
  const slots = sheet.featSlots.filter((sl) => !hero.build.feats[sl.id]);
  const feats = slots.map((sl) => {
    // only the feats available now
    const opts = featOptions(sheet, sl).filter((o) => !o.unmet.length && !(taken.has(o.id) && !o.feat.repeatable))
      .sort((a, b) => Number(featSupport(b.feat).works) - Number(featSupport(a.feat).works))
      .map((o) => `<option value="${esc(o.id)}"${featSupport(o.feat).works ? '' : ' class="noeffect"'}>${esc(o.label)}${featSupport(o.feat).works ? '' : ' (no effect in the dungeon yet)'}</option>`);
    return `<label>${esc(sl.label)}<select data-slot="${sl.id}"><option value="">Choose later</option>${opts.join('')}</select></label>`;
  });
  const increases = p.increases.map((l) => `<label>+1 ability score (level ${l})<select data-increase="${l}"><option value="">Choose later</option>
    ${ABILITIES.map((a) => `<option value="${a}">${abilityName(a)} (${sheet.abilities[a]})</option>`).join('')}</select></label>`);
  const ranks = p.ranks ? `<fieldset><legend>Skill ranks: <b id="ranksLeft">${p.ranks}</b> of ${p.ranks} left (most ${sheet.maxRanks} per skill)</legend><div class="ranks">
    ${skills.map((sk) => {
      const line = sheet.skills[sk.id];
      if (!line) return '';
      const room = sheet.maxRanks - line.ranks;
      return `<label class="rank${skillWorks(sk.id) ? '' : ' noeffect'}"${skillWorks(sk.id) ? '' : ' title="No effect in the dungeon yet"'}><span>${esc(sk.name.en)}${line.classSkill ? ' ★' : ''} <span class="muted">${line.ranks} → </span></span>
        <input type="number" min="0" max="${Math.max(0, room)}" value="0" data-rank="${sk.id}" ${room > 0 ? '' : 'disabled'} aria-label="New ranks in ${esc(sk.name.en)}"></label>`;
    }).join('')}</div><p class="muted">★ class skill (+3 once it has a rank). Skills in grey have no effect in the dungeon yet.</p></fieldset>` : '';
  const have = hero.build.cantrips ?? [];
  const cantrips = p.cantrips ? `<fieldset><legend>Cantrips: choose ${p.cantrips} more, each cast at will</legend>
    ${cantripOptions(hero.classId, hero.build.opposition ?? []).filter((id) => !have.includes(id)).map((id) => `<label class="check${spellSupport(spell(id)).castable ? '' : ' noeffect'}"><input type="checkbox" data-cantrip="${esc(id)}"> ${esc(spell(id).name.en)}${spellSupport(spell(id)).castable ? '' : ' <span class="muted">(no use in the dungeon yet)</span>'}</label>`).join('')}
    ${have.length ? `<p class="muted">Already chosen: ${esc(have.map((id) => spell(id).name.en).join(', '))}</p>` : ''}</fieldset>` : '';
  const pickBox = (title, attr, ids, limit, more = '') => `<fieldset data-limit="${limit}"><legend>${title}</legend>
    ${ids.map((id) => `<label class="check${spellSupport(spell(id)).castable ? '' : ' noeffect'}"><input type="checkbox" ${attr}="${esc(id)}" ${more}> ${esc(spell(id).name.en)} <span class="muted">(level ${spell(id).levels[hero.classId]}${opposed(hero, id) ? ', opposition: 2 slots' : ''})</span>${spellSupport(spell(id)).castable ? '' : ' <span class="muted">(no use in the dungeon yet)</span>'}</label>`).join('')}</fieldset>`;
  const top = maxSpellLevel(characterClass(hero.classId), hero.level);
  const book = [...(hero.build.spellbook ?? []), ...(hero.learned ?? [])];
  const bookPart = p.spellbook ? pickBox(`Spellbook: write ${p.spellbook} free spell${p.spellbook > 1 ? 's' : ''} (you prepare from the book after each rest; others are copied in the lobby)`, 'data-book',
    Array.from({ length: Math.max(0, top) }, (_, i) => playableSpells(hero.classId, i + 1).map((x) => x.id)).flat().filter((id) => !book.includes(id)), p.spellbook) : '';
  const knownPart = Object.entries(p.spellsKnown).map(([l, n]) => pickBox(`Level ${l}: learn ${n} spell${n > 1 ? 's' : ''} (cast them with the slots of the day)`, 'data-spell',
    playableSpells(hero.classId, Number(l)).map((x) => x.id).filter((id) => !(hero.build.spellsKnown?.[l] ?? []).includes(id)), n, `data-known="${l}"`)).join('');
  $('levelUpBody').innerHTML = `<p class="muted">${esc(hero.name)}, level ${hero.level} ${esc(hero.classId)}${who === 'companion' ? ' (your companion)' : ''}. What you leave for later stays open; what you choose is final.</p>
    ${feats.join('')}${increases.join('')}${cantrips}${bookPart}${knownPart}${ranks}`;
  $('levelUpError').textContent = '';
  $('levelUpBody').oninput = () => {
    const boxes = [...$('levelUpBody').querySelectorAll('[data-cantrip]')];
    const picked = boxes.filter((b) => b.checked).length;
    for (const b of boxes) b.disabled = !b.checked && picked >= p.cantrips;
    for (const fs of $('levelUpBody').querySelectorAll('fieldset[data-limit]')) {
      const list = [...fs.querySelectorAll('input[type=checkbox]')];
      const n = list.filter((b) => b.checked).length;
      for (const b of list) b.disabled = !b.checked && n >= Number(fs.dataset.limit);
    }
    const used = [...$('levelUpBody').querySelectorAll('[data-rank]')].reduce((n, i) => n + (Number(i.value) || 0), 0);
    if ($('ranksLeft')) $('ranksLeft').textContent = String(p.ranks - used);
  };
  $('levelUp').showModal();
}

$('levelUpForm').addEventListener('submit', (e) => {
  if (e.submitter?.value !== 'apply') { setTimeout(nextLevelUp); return; }
  e.preventDefault();
  const body = $('levelUpBody');
  const choices = { feats: {}, increases: {}, ranks: {}, cantrips: [] };
  for (const el of body.querySelectorAll('[data-cantrip]')) if (el.checked) choices.cantrips.push(el.dataset.cantrip);
  choices.spellbook = [...body.querySelectorAll('[data-book]')].filter((el) => el.checked).map((el) => el.dataset.book);
  choices.spellsKnown = {};
  for (const el of body.querySelectorAll('[data-known]')) if (el.checked) (choices.spellsKnown[el.dataset.known] ??= []).push(el.dataset.spell);
  for (const el of body.querySelectorAll('[data-slot]')) if (el.value) choices.feats[el.dataset.slot] = el.value;
  for (const el of body.querySelectorAll('[data-increase]')) if (el.value) choices.increases[el.dataset.increase] = el.value;
  for (const el of body.querySelectorAll('[data-rank]')) if (Number(el.value) > 0) choices.ranks[el.dataset.rank] = Number(el.value);
  try {
    const next = chooseLevelUp(save.state, choices, $('levelUp').dataset.who);
    $('levelUp').close();
    apply(next);
    nextLevelUp();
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
  const co = f.pCompanion.querySelector('option[value="run"]');
  co.hidden = co.disabled = !(run?.state.companion && run.state.status !== 'dead');
  if (!co.disabled) co.textContent = `The run's companion: ${run.state.companion.name}, ${run.state.companion.classId} ${run.state.companion.level}`;
  f.pCompanion.value = !co.disabled ? 'run' : 'none';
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

/** The companion of a practice fight: none, a copy of the run's at full health, or a ready-made one. */
function practiceCompanion(v) {
  if (v === 'none') return null;
  if (v === 'run') {
    const k = validRun(save?.practice ? runSave : save).state.companion;
    return { ...k, hp: k.maxHp, spellsUsed: {} };
  }
  return createCompanion(pregeneratedBuild(v, 'Companion'));
}

function startArena(hero, groups, seed, companion = null) {
  if (!save?.practice) runSave = validRun(save);
  save = { state: startPractice(seed, hero, groups, companion), test: false, practice: { groups, seed, hero, companion } };
  persist();
  render();
}

$('practiceForm').addEventListener('submit', (e) => {
  if (e.submitter?.value !== 'fight') return;
  const f = $('practiceForm');
  const groups = [{ creature: f.creature.value, count: Number(f.count.value) }];
  startArena(practiceHero(f.pHero.value), groups, Number(f.seed.value) >>> 0, practiceCompanion(f.pCompanion.value));
});

function renderPracticeEnd(s) {
  const r = s.last?.outcome.result;
  const text = { victory: 'Victory!', defeat: `${s.hero.name} falls.`, escaped: `${s.hero.name} gets away.` }[r] ?? 'The fight is over.';
  $('practiceResult').innerHTML = `<p class="ev">${esc(text)}</p><p class="muted">${s.last?.outcome.xpGained ? `${s.last.outcome.xpGained} XP (the arena keeps it apart from the run). ` : ''}The whole fight, with every roll, is in the log.</p>`;
}

$('practiceAgain').addEventListener('click', () => {
  const p = save.practice;
  startArena(p.hero, p.groups, (p.seed + 1) >>> 0, p.companion ?? null);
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
  if (!DEV) f.test.checked = false;
  const b = sheetBuild();
  const opt = f.source.querySelector('option[value="sheet"]');
  opt.hidden = !b;
  opt.disabled = !b;
  if (b) opt.textContent = `From the character sheet: ${describe(b)}`;
  f.source.value = b ? 'sheet' : 'fighter';
  const cb = sheetBuild('companion');
  const cs = f.cSource.querySelector('option[value="sheet"]');
  cs.hidden = cs.disabled = !cb;
  if (cb) cs.textContent = `From the companion sheet: ${describe(cb)}`;
  f.cPersonality.innerHTML = dungeonRules.companion.personalities.map((p) => `<option>${esc(p)}</option>`).join('');
  f.cPersonality.selectedIndex = Math.floor(Math.random() * dungeonRules.companion.personalities.length);
  sourceChanged(true);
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
/** The companion the dialog points at (or none), with the reasons it cannot play. */
function chosenCompanion() {
  const f = $('setupForm');
  const v = f.cSource.value;
  if (v === 'none') return { companion: null, problems: [] };
  try {
    const b = v === 'sheet' ? sheetBuild('companion') : v === 'code' ? decodeBuild(f.cCode.value) : pregeneratedBuild(v, f.cName.value.trim() || 'Companion');
    if (!b) return { problems: ['No companion saved in the character sheet'] };
    const problems = playProblems(b);
    return problems.length ? { problems } : { companion: createCompanion(b, f.cTactic.value, f.cPersonality.value), problems };
  } catch (err) {
    return { problems: [v === 'code' && !f.cCode.value.trim() ? 'Paste the code from the sheet' : err.message] };
  }
}

/** `heroChanged`: the hero's class changed, so the companion's class and profile go back to the ones that suit it. */
function sourceChanged(heroChanged = false) {
  const f = $('setupForm');
  const v = f.source.value;
  $('nameWrap').hidden = v === 'sheet' || v === 'code';
  $('codeWrap').hidden = v !== 'code';
  const { build, problems } = chosenBuild();
  $('setupInfo').innerHTML = problems.length
    ? `<span class="bad">${problems.map(esc).join('<br>')}</span>${v === 'sheet' ? `<br><a href="${SHEET_URL}">Open the sheet to fix it</a>` : ''}`
    : esc(describe(build));
  const cfg = dungeonRules.companion;
  if (heroChanged && build) f.cSource.value = sheetBuild('companion') ? 'sheet' : cfg.defaultClass[build.classId] ?? 'fighter';
  const cv = f.cSource.value;
  if (heroChanged || f.cSource.dataset.last !== cv) {
    const cb = cv === 'sheet' ? sheetBuild('companion') : ['fighter', 'rogue', 'cleric', 'wizard'].includes(cv) ? { classId: cv } : null;
    if (cb) f.cTactic.value = cfg.defaultTactic[cb.classId] ?? 'defender';
    f.cSource.dataset.last = cv;
  }
  $('cNameWrap').hidden = !['fighter', 'rogue', 'cleric', 'wizard'].includes(cv);
  $('cCodeWrap').hidden = cv !== 'code';
  $('cMore').hidden = cv === 'none';
  const k = chosenCompanion();
  $('companionInfo').innerHTML = k.problems.length ? `<span class="bad">${k.problems.map(esc).join('<br>')}</span>`
    : k.companion ? esc(`${k.companion.name}, ${k.companion.classId} ${k.companion.level}: ${k.companion.tactic}`) : 'The hero goes alone: the dungeon is much harder.';
  f.querySelector('button.go').disabled = problems.length > 0 || k.problems.length > 0;
}
for (const n of ['name', 'code', 'cSource', 'cName', 'cCode', 'cTactic', 'cPersonality']) $('setupForm')[n].addEventListener('input', () => sourceChanged());
$('setupForm').source.addEventListener('input', () => sourceChanged(true));
$('setupForm').addEventListener('submit', (e) => {
  const f = $('setupForm');
  const { build, problems } = chosenBuild();
  if (problems.length) { e.preventDefault(); sourceChanged(); return; }
  const seed = Number(f.seed.value) >>> 0;
  if (save?.practice) { try { localStorage.removeItem(PRACTICE_STORE); } catch { /* private mode */ } }
  runSave = null;
  save = { state: startRun(seed, createHero(build), chosenCompanion().companion ?? null), test: f.test.checked };
  apply(save.state);
});
$('quickRun').addEventListener('click', newRun);
/**
 * A new adventure goes through the character sheet: the hero, then the companion, then the descent (the sheet hands
 * the party over in ADVENTURE_STORE). An adventure in progress ends only once the player confirms it there.
 */
const NEW_ADVENTURE_URL = `${SHEET_URL}?new=1`;
$('newRun').addEventListener('click', async () => {
  const live = runSave ?? (save && !save.practice ? save : null);
  if (live && live.state.status !== 'dead' && live.state.status !== 'won'
    && !(await ask('Start a new adventure? You build the party on the character sheet; the adventure in progress ends when the new one goes down.', 'Build a new party', 'Keep playing'))) return;
  location.href = NEW_ADVENTURE_URL;
});
$('welcomeGo').href = NEW_ADVENTURE_URL;
$('welcomeQuick').addEventListener('click', () => { $('welcome').close(); newRun(); });
$('companionSheetLink').href = `${SHEET_URL}?for=companion`;

/** The party the character sheet sent down: it starts a new run, and the hand-over is forgotten. */
const ADVENTURE_STORE = 'nethrune-new-adventure';
function startAdventure() {
  const a = load(ADVENTURE_STORE);
  if (!a) return false;
  try { localStorage.removeItem(ADVENTURE_STORE); localStorage.removeItem(PRACTICE_STORE); } catch { /* private mode */ }
  try {
    const hero = normalizeBuild(a.hero);
    const companion = a.companion ? normalizeBuild(a.companion) : null;
    const problems = [...playProblems(hero), ...(companion ? playProblems(companion) : [])];
    if (problems.length) throw new Error(problems.join('; '));
    const seed = Math.floor(Math.random() * 1e9) >>> 0;
    save = { state: startRun(seed, createHero(hero), companion && createCompanion(companion, a.tactic, a.personality)), test: false };
    runSave = null;
    persist();
    return true;
  } catch (err) {
    toast(`The party could not go down: ${err.message}`);
    return false;
  }
}

// an open practice fight comes back first, with the run kept behind it
if (startAdventure()) { render(); } else {
runSave = validRun(load(STORE));
save = validRun(load(PRACTICE_STORE)) ?? runSave;
if (save) {
  if (!save.practice) runSave = null;
  render();
} else {
  $('welcome').showModal();
}
}
