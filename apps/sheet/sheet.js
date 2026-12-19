// Character sheet: the numbers come from the engine (packages/engine, built into dist/web), the page only draws them.
// The same build plays on the map prototype (apps/map). The player builds a level-1 hero of an MVP class; developer
// mode (?dev=1, apps/shared/dev.js) brings back every class and level, the monster list and the hero codes.
import {
  allowedAlignments, buildProblems, dungeonRules, featOptions, classes, conditions, deriveCharacter, encodeBuild, equipment, evaluateFormula, feats, kits, monsters,
  migrateBuild, normalizeBuild, pendingChoices, playProblems, pregeneratedBuild, cantripOptions, spellSupport, knownCount, maxSpellLevel, spellbookCapacity, races, rules, skills, spells, tactics, unmetPrerequisites,
  featSupport, featureWorks, skillWorks, choosesEnergy, hasOpposition, powerSupport,
} from '../../dist/web/engine/index.js';
import { sprite } from '../shared/sprites.js';
import { DEV } from '../shared/dev.js';

{
  const FILES = ['domains', 'arcane-schools'];
  const BASE = location.pathname.includes('/apps/sheet/') ? '../../data/' : '../data/';
  const MAP_URL = '../map/';
  const MVP = ['fighter', 'rogue', 'cleric', 'wizard'];
  const ABS = ['str', 'dex', 'con', 'int', 'wis', 'cha'];
  // the map reads the hero and the companion from here; the sheet edits one of them at a time
  const STORES = { hero: 'nethrune-sheet-v2', companion: 'nethrune-sheet-companion' };
  const WHO_STORE = 'nethrune-sheet-who';
  const RUN_STORE = 'nethrune-map-run'; // the map's run: its party is fixed once it starts
  const ADVENTURE_STORE = 'nethrune-new-adventure'; // the party the map starts its next run with, then forgets
  const TACTIC_TEXT = { defender: 'Defender: strikes whoever threatens the hero', healer: 'Healer: heals the wounded, stays behind the hero', archer: 'Archer: keeps out of melee and shoots' };
  const TEMPLATES = { hero: ['fighter', 'rogue', 'cleric', 'wizard'], companion: ['cleric', 'fighter', 'rogue', 'wizard'] };
  let WHO = 'hero';
  const OLD_STORE = 'nethrune-sheet-v1';
  const $ = (id) => document.getElementById(id);
  const esc = (v) => String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  // "level" → "1 minute/level", "10 * level" → "10 minutes/level"; other formulas as written
  const durationText = (d) => {
    const per = typeof d.value === 'string' && d.value.match(/^(?:(\d+) \* )?level$/);
    const unit = per && !per[1] ? d.unit.replace(/s$/, '') : d.unit;
    const main = d.value === undefined ? d.unit : per ? `${per[1] ?? 1} ${unit}/level` : `${d.value} ${d.unit}`;
    return d.max ? `${main}, up to ${durationText(d.max)}` : main;
  };
  const sign = (n) => (n >= 0 ? '+' : '') + n;
  /** An id of the data as words for the player: "short-sword" becomes "short sword". */
  const words = (id) => ({ 'any-except-secret': 'any but secret languages', 'except-tower': 'all but tower shields' })[id] ?? String(id).replace(/-/g, ' ');
  const wordList = (ids) => ids.map(words).join(', ');
  const mod = (s) => Math.floor((s - 10) / 2);
  const nm = (x) => esc(x?.name?.en ?? x?.id ?? '');
  const byId = (list) => Object.fromEntries(list.map((x) => [x.id, x]));
  /** A domain or school power: what it does in the dungeon (a fight action, always on) or in grey if nothing yet. */
  const powerLine = (p) => {
    const how = powerSupport(p).how;
    const tag = how === 'combat' ? `fight action${p.uses !== undefined ? `, ${esc(p.uses)} a day` : ''}` : how === 'passive' ? 'always on' : '';
    return `<li${how ? '' : ' class="noeffect"'}><b>${nm(p)}</b>${p.level ? ` <span class="tag">level ${esc(p.level)}</span>` : ''}${tag ? ` <span class="tag">${tag}</span>` : ''}${how ? '' : ' <span class="muted">(no effect in the dungeon yet)</span>'}<br><span class="muted">${esc(p.text ?? '')}</span></li>`;
  };
  let D = {}, S = {};

  const formula = (text, vars) => evaluateFormula(text, vars).value;

  // ---------------------------------------------------------------- state
  const fresh = () => ({ name: '', race: 'human', classId: 'fighter', level: 1, alignment: 'n', raceChoice: 'str',
    scores: { str: 16, dex: 13, con: 14, int: 10, wis: 12, cha: 8 }, increases: {}, favored: 'hp', feats: {}, ranks: {},
    domains: [], school: null, weapon: null, cantrips: [], spellbook: [], spellsKnown: {}, energy: null, opposition: [] });
  /** Version 1 kept feats as a list in slot order and used shorter keys: move them to the engine's build. */
  function fromV1(o) {
    const b = { ...fresh(), name: o.name ?? '', race: o.race, classId: o.cls, level: o.level, alignment: o.align, raceChoice: o.raceChoice,
      scores: o.scores, increases: o.inc ?? {}, favored: o.favored, ranks: o.ranks ?? {}, domains: o.domains ?? [], school: o.school || null };
    try {
      const slots = deriveCharacter({ ...b, feats: {} }).featSlots;
      const order = [...slots.filter((x) => x.kind === 'general'), ...slots.filter((x) => x.kind === 'race'), ...slots.filter((x) => x.kind === 'class')];
      (o.feats ?? []).forEach((f, i) => { if (f && order[i]) b.feats[order[i].id] = f; });
    } catch { /* unknown race or class: start fresh below */ }
    return b;
  }
  /** A new sheet: an empty hero, or a ready-made companion to change. */
  const blank = () => (WHO === 'companion' ? { ...fresh(), ...pregeneratedBuild('cleric', 'Companion') } : fresh());
  function load() {
    let saved = WHO === 'hero' ? window.claude?.hot?.data : null;
    if (!saved || !saved.classId) {
      try {
        saved = JSON.parse(localStorage.getItem(STORES[WHO]) || 'null');
        if (!saved && WHO === 'hero') { const old = JSON.parse(localStorage.getItem(OLD_STORE) || 'null'); saved = old && fromV1(old); }
      } catch { saved = null; }
    }
    try { S = saved ? normalizeBuild({ ...fresh(), ...migrateBuild(saved) }) : blank(); } catch { S = blank(); }
  }
  function save() {
    try { localStorage.setItem(STORES[WHO], JSON.stringify(S)); localStorage.setItem(WHO_STORE, WHO); } catch { /* private mode */ }
  }
  window.claude?.hot?.snapshot?.(() => S);
  /** The party of the run on the map, if one is going on: it keeps the builds it started with. */
  function runParty() {
    try {
      const st = JSON.parse(localStorage.getItem(RUN_STORE) || 'null')?.state;
      return st && st.status !== 'dead' && st.status !== 'won' ? st : null;
    } catch { return null; }
  }
  /** The player's start: a level-1 build of an MVP class (developer mode keeps any class and level). */
  function playerBuild() {
    if (!D.racesById[S.race] || !D.classesById[S.classId]) S = blank();
    if (!DEV && D.racesById[S.race].source !== 'pf1-core') S = { ...S, race: 'human', raceChoice: 'str', feats: {} };
    if (!DEV && !MVP.includes(S.classId)) S = { ...S, classId: 'fighter', feats: {}, domains: [], school: null, weapon: null, cantrips: [], spellbook: [], spellsKnown: {}, energy: null, opposition: [] };
    if (!DEV) S.level = 1;
    // feats that need a choice and were saved without one leave their slot open
    for (const [k, v] of Object.entries(S.feats)) if (v === 'weapon-focus' || v === 'skill-focus') delete S.feats[k];
  }
  function renderWho() {
    for (const b of document.querySelectorAll('[data-who]')) b.setAttribute('aria-pressed', String(b.dataset.who === WHO));
    options($('template'), TEMPLATES[WHO].map((c) => ({ v: c, t: `Ready-made ${D.classesById[c].name.en.toLowerCase()}` })), $('template').value || TEMPLATES[WHO][0]);
    const run = runParty();
    const member = run && (WHO === 'companion' ? run.companion : run.hero);
    const lock = member ? `Your adventure in progress goes on with ${member.name} (level ${member.level}): a party is fixed once it starts, and only level-up choices are added. What you build here is for a new adventure.` : '';
    $('whoNote').textContent = [WHO === 'companion' ? 'The companion follows you into the dungeon and fights on its own. You can also hire it later in the lobby.' : 'Build the hero first, then the companion: then the party goes down together.', lock].filter(Boolean).join(' ');
  }

  // ---------------------------------------------------------------- derived character (engine)
  function derive() {
    const c = deriveCharacter(S);
    return { ...c, sheet: c, lvl: c.level, size: rules.sizes[c.race.size], sc: c.abilities, m: c.modifiers, row: c.cls.table[c.level - 1],
      bab: c.bab[0], hp: c.hitPoints, touch: c.touchAc, flat: c.flatFootedAc, init: c.initiative, acp: c.armorCheckPenalty };
  }

  // ---------------------------------------------------------------- sheet render
  function options(sel, list, value) {
    sel.innerHTML = list.map((o) => o.group !== undefined
      ? `<optgroup label="${esc(o.group)}">${o.items.map((x) => `<option value="${esc(x.v)}">${esc(x.t)}</option>`).join('')}</optgroup>`
      : `<option value="${esc(o.v)}"${o.disabled ? ' disabled' : ''}>${esc(o.t)}</option>`).join('');
    sel.value = value;
  }
  function allowedAlignments(cls) {
    const a = cls.alignment || {}, all = D.rules.alignments.map((x) => x.id);
    if (a.allowed) return a.allowed;
    return all.filter((x) => !(a.forbidden || []).includes(x));
  }

  function renderSheet() {
    renderWho();
    const c = derive();
    save();
    $('name').value = S.name;
    const coreRace = (r) => r.source === 'pf1-core';
    options($('race'), DEV ? [
      { group: 'Core races', items: D.races.filter(coreRace).map((r) => ({ v: r.id, t: r.name.en })) },
      { group: 'Other races (after the MVP)', items: D.races.filter((r) => !coreRace(r)).map((r) => ({ v: r.id, t: r.name.en })) },
    ] : D.races.filter(coreRace).map((r) => ({ v: r.id, t: r.name.en })), S.race);
    options($('cls'), DEV ? [
      { group: 'MVP classes', items: D.classes.filter((x) => MVP.includes(x.id)).map((x) => ({ v: x.id, t: x.name.en })) },
      { group: 'Other classes (after the MVP)', items: D.classes.filter((x) => !MVP.includes(x.id)).map((x) => ({ v: x.id, t: x.name.en })) },
    ] : D.classes.filter((x) => MVP.includes(x.id)).map((x) => ({ v: x.id, t: x.name.en })), S.classId);
    options($('level'), Array.from({ length: 20 }, (_, i) => ({ v: i + 1, t: `${i + 1}${i + 1 > 4 ? ' (after the MVP)' : ''}` })), S.level);
    const al = allowedAlignments(S.classId);
    if (!al.includes(S.alignment)) S.alignment = al[0];
    options($('align'), D.rules.alignments.filter((x) => al.includes(x.id)).map((x) => ({ v: x.id, t: x.name.en })), S.alignment);
    $('choiceWrap').hidden = !c.race.abilityScores.choice;
    options($('raceChoice'), ABS.map((a) => ({ v: a, t: a.toUpperCase() })), S.raceChoice);
    $('favored').value = S.favored;
    // the portrait wears the gear of the sheet: the weapon chosen for the dungeon, the kit's armor and shield
    $('portrait').innerHTML = sprite(S.classId, { weapon: S.weapon ?? c.weapon?.id ?? null, armor: c.armor?.id ?? null, shield: c.shield?.id ?? null, items: [] }) + `<p class="muted" style="margin:6px 0 0;text-align:center">${esc(S.name || 'Hero')}<br>${nm(c.race)} ${nm(c.cls)} ${c.lvl}</p>`;

    $('bigstats').innerHTML = [
      ['Hit points', c.hp], ['Armor class', c.ac], ['Initiative', sign(c.init)], ['Speed (hexes)', c.speed],
      ['Base attack', sign(c.bab)], ['Fortitude', sign(c.saves.fortitude)], ['Reflex', sign(c.saves.reflex)], ['Will', sign(c.saves.will)],
    ].map(([k, v]) => `<div class="stat"><span>${k}</span><b>${esc(v)}</b></div>`).join('');

    // point buy
    const g = D.rules.abilityScores.generation;
    const spent = ABS.reduce((s, a) => s + g.costs[String(S.scores[a])], 0);
    $('points').textContent = `Point buy: ${spent} of ${g.points} spent`;
    $('points').className = 'pts' + (spent > g.points ? ' bad' : '');
    $('abilities').innerHTML = ABS.map((a) => {
      const racial = (c.race.abilityScores[a] || 0) + (c.race.abilityScores.choice && S.raceChoice === a ? c.race.abilityScores.choice : 0);
      return `<div class="ab"><span class="n">${a.toUpperCase()}</span>
        <button data-ab="${a}" data-d="-1" aria-label="Lower ${a}" ${S.scores[a] <= g.minScore ? 'disabled' : ''}>-</button>
        <output>${S.scores[a]}</output>
        <button data-ab="${a}" data-d="1" aria-label="Raise ${a}" ${S.scores[a] >= g.maxScore ? 'disabled' : ''}>+</button>
        <small>${c.sc[a]} (${sign(c.m[a])})${racial ? ` · racial ${sign(racial)}` : ''}</small></div>`;
    }).join('');
    const incLevels = D.rules.abilityScores.increases.levels.filter((l) => l <= c.lvl);
    $('increases').innerHTML = incLevels.map((l) => `<label>+1 at level ${l} <select data-inc="${l}">${ABS.map((a) => `<option value="${a}"${(S.increases[l] || 'str') === a ? ' selected' : ''}>${a.toUpperCase()}</option>`).join('')}</select></label>`).join('');
    for (const l of incLevels) if (!S.increases[l]) S.increases[l] = 'str';

    // combat table
    $('combat').innerHTML = `<tbody>${[
      ['Armor class', `${c.ac}`, `touch ${c.touch}, flat-footed ${c.flat}${c.armor ? ` · ${nm(c.armor)}` : ''}${c.shield ? `, ${nm(c.shield)}` : ''}`],
      ['Hit points', c.hp, `d${c.cls.hitDie}, Con ${sign(c.m.con)}${S.favored === 'hp' ? ', favored class +1/level' : ''}`],
      ['Base attack', c.row.bab.map(sign).join('/'), `${c.cls.progression?.bab ?? ''} progression`],
      ['Combat maneuver bonus', sign(c.cmb), `size ${sign(c.size.cmbCmd)}`],
      ['Combat maneuver defense', c.cmd, ''],
      ['Speed', `${c.speed} hexes`, `${c.speed * 5} ft${c.armor && c.armor.type !== 'light' ? ' (armor)' : ''}`],
      ['Armor check penalty', c.acp, ''],
      ['Size', c.race.size, `AC and attack ${sign(c.size.ac)}`],
    ].map(([a, b, n]) => `<tr><th>${esc(a)}</th><td class="num">${esc(b)}</td><td class="muted">${n}</td></tr>`).join('')}</tbody>`;

    $('attacks').innerHTML = `<thead><tr><th>Weapon</th><th class="num">Attack</th><th>Damage</th><th>Critical</th></tr></thead><tbody>${c.attacks.map((x) => {
      const w = D.equipById[x.weapon];
      const crit = `${x.critical.from < 20 ? `${x.critical.from}-20` : '20'}/×${x.critical.x}`;
      return `<tr><td>${nm(w)}${x.mode === 'thrown' ? ' thrown' : ''}${x.rangeIncrement ? ` <span class="muted">${x.rangeIncrement} hex</span>` : ''}${x.weapon === c.weapon && x.mode !== 'thrown' ? ' <span class="tag full">in the dungeon</span>' : ''}</td><td class="num">${sign(x.attack)}</td><td>${esc(x.damage)}</td><td>${esc(crit)}</td></tr>`;
    }).join('') || '<tr><td colspan="4" class="muted">No weapons in the kit</td></tr>'}</tbody>`;
    const choices = c.attacks.filter((x) => x.mode !== 'thrown');
    $('weaponWrap').hidden = choices.length < 2;
    options($('weapon'), choices.map((x) => ({ v: x.weapon, t: D.equipById[x.weapon].name.en })), c.weapon ?? '');

    renderFeats(c);
    // class features up to the level
    const ids = [...new Set(c.cls.table.slice(0, c.lvl).flatMap((r) => r.special))];
    const fById = byId(c.cls.features);
    $('features').innerHTML = `<ul class="plain">${ids.map((id) => {
      const f = fById[id];
      const v = f?.values && !Array.isArray(f.values) ? Object.entries(f.values).filter(([k]) => /^\d+$/.test(k) && Number(k) <= c.lvl).pop() : null;
      const works = featureWorks(id);
      return `<li${works ? '' : ' class="noeffect"'}><b>${f ? nm(f) : esc(id)}</b>${v ? ` <span class="tag">${esc(typeof v[1] === 'object' ? JSON.stringify(v[1]) : v[1])}</span>` : ''}${works ? '' : ' <span class="muted">(no effect in the dungeon yet)</span>'}<br><span class="muted">${esc(f?.text ?? '')}</span></li>`;
    }).join('')}</ul>`;
    renderOptions(c);
    $('traits').innerHTML = `<ul class="plain">${c.race.traits.map((t) => `<li><b>${nm(t)}</b><br><span class="muted">${esc(t.text ?? '')}</span></li>`).join('')}</ul>
      <p class="muted">Languages: ${esc(wordList(c.race.languages.starting))}; bonus: ${esc(Array.isArray(c.race.languages.bonus) ? wordList(c.race.languages.bonus) : words(c.race.languages.bonus))}</p>`;
    renderSpellsSheet(c);
    renderKit(c);
    renderSkills(c);
    renderPlay();
    save();
  }

  function renderFeats(c) {
    const slots = c.featSlots;
    for (const k of Object.keys(S.feats)) if (!slots.some((x) => x.id === k)) delete S.feats[k];
    const all = slots.flatMap((slot) => featOptions(c.sheet, slot));
    // a feat saved without its choice (an old save's bare weapon-focus) leaves the slot open
    for (const [k, v] of Object.entries(S.feats)) if (!all.some((o) => o.id === v)) delete S.feats[k];
    const rows = slots.map((slot) => {
      const cur = S.feats[slot.id] || '';
      // only the feats this character can take now (the one already in the slot stays, marked if it lost a prerequisite)
      const opts = featOptions(c.sheet, slot).filter((o) => {
        const taken = Object.entries(S.feats).some(([k, v]) => k !== slot.id && v === o.id) && !o.feat.repeatable;
        return cur === o.id || (!o.unmet.length && !taken);
      }).sort((a, b) => Number(featSupport(b.feat).works) - Number(featSupport(a.feat).works))
        .map((o) => `<option value="${esc(o.id)}"${cur === o.id ? ' selected' : ''}${featSupport(o.feat).works ? '' : ' class="noeffect"'}>${esc(o.label)}${o.unmet.length ? ' ✗' : ''}${featSupport(o.feat).works ? '' : ' (no effect in the dungeon yet)'}</option>`).join('');
      const f = D.featsById[cur.split(':')[0]];
      const miss = f ? unmetPrerequisites(f, c.sheet) : [];
      const how = f ? featSupport(f) : null;
      const use = !how ? '' : !how.works ? '<span class="noeffect">No effect in the dungeon yet.</span>'
        : how.how === 'combat' ? '<span class="tag">combat screen</span>' : how.how === 'crafting' ? '<span class="tag">make items in the lobby</span>' : '';
      return `<div class="featrow"><label>${esc(slot.label)} <select data-feat="${esc(slot.id)}"><option value="">Choose…</option>${opts}</select></label>
        ${f ? `<span class="${how?.works ? 'muted' : 'noeffect'}">${esc(f.benefit)}</span> ${use}` : ''}${miss.length ? `<span class="why">Missing: ${esc(miss.join(', '))}</span>` : ''}</div>`;
    }).join('');
    const granted = c.grantedFeats.map((id) => `<li${D.featsById[id] && !featSupport(D.featsById[id]).works ? ' class="noeffect"' : ''}>${esc(D.featsById[id]?.name.en ?? id)} <span class="muted">(from the race)</span></li>`).join('');
    const prof = c.cls.proficiencies;
    $('feats').innerHTML = `${rows}${granted ? `<ul class="plain">${granted}</ul>` : ''}
      <p class="muted">Proficiencies: weapons ${esc(wordList(prof.weapons) || 'none')}; armor ${esc(wordList(prof.armor) || 'none')}; shields ${esc(wordList(prof.shields) || 'none')}. The lists show only the feats available now: others open up with levels, scores and other feats (all of them are in the Feats tab). Feats in grey have no effect in the dungeon yet; combat feats show up on the combat screen, item creation feats in the party panel when the party is in the lobby.</p>`;
  }

  /** The other member's saved build (the hero while the companion is edited, and the other way round). */
  function savedBuild(who) {
    try { const raw = JSON.parse(localStorage.getItem(STORES[who]) || 'null'); return raw ? normalizeBuild({ ...fresh(), ...migrateBuild(raw) }) : null; } catch { return null; }
  }
  const describe = (b) => `${b.name || 'Hero'}, ${D.racesById[b.race].name.en.toLowerCase()} ${D.classesById[b.classId].name.en.toLowerCase()} ${b.level}`;

  /**
   * Rule errors, open choices and the way into the dungeon. A new adventure goes in this order: the hero (step 1), the
   * companion (step 2), then the descent, which hands the party to the map (it starts the run and forgets the hand-over).
   */
  function renderPlay() {
    const errors = buildProblems(S);
    const blockers = playProblems(S).filter((x) => !errors.includes(x));
    const p = pendingChoices(S);
    const open = [p.feats.length && `${p.feats.length} feat slot${p.feats.length > 1 ? 's' : ''} empty`, p.ranks && `${p.ranks} skill rank${p.ranks > 1 ? 's' : ''} unspent`,
      p.cantrips && `${p.cantrips} cantrip${p.cantrips > 1 ? 's' : ''} to choose`, p.spellbook && `${p.spellbook} spell${p.spellbook > 1 ? 's' : ''} for the spellbook`,
      ...Object.entries(p.spellsKnown).map(([l, n]) => `${n} level-${l} spell${n > 1 ? 's' : ''} to learn`)].filter(Boolean);
    $('problems').innerHTML = errors.length ? `<ul class="plain why">${errors.map((x) => `<li>${esc(x)}</li>`).join('')}</ul>`
      : `<p class="ok">The build follows the rules.</p>`;
    $('playInfo').innerHTML = [...blockers.map((x) => `<span class="why">${esc(x)}</span>`), open.length ? `<span class="muted">Still open: ${esc(open.join(', '))} (you can play anyway; what you choose later is final).</span>` : ''].filter(Boolean).join('<br>');
    for (const li of $('steps').querySelectorAll('[data-step]')) li.classList.toggle('on', li.dataset.step === WHO);
    const ok = errors.length + blockers.length === 0;
    // the way on is at the end of the sheet: the top says whether the build is ready and leads there
    const fix = errors.length + blockers.length;
    $('topStatus').innerHTML = `${fix ? `<span class="why">${fix} thing${fix > 1 ? 's' : ''} to fix before you go on.</span>` : `<span class="ok">Ready to go on.</span>`} <a href="#playBox" id="toEnd">${WHO === 'hero' ? 'Next step' : 'Descend'} at the end of the sheet ↓</a>`;
    $('toEnd').onclick = (e) => { e.preventDefault(); $('playBox').scrollIntoView({ behavior: 'smooth' }); };
    $('back').hidden = WHO === 'hero';
    if (WHO === 'hero') {
      $('playTitle').textContent = 'Step 1 of 2: your hero';
      $('partyBox').hidden = true;
      $('play').textContent = 'Next: your companion';
      $('play').disabled = !ok;
      return;
    }
    $('playTitle').textContent = 'Step 2 of 2: your companion, then down';
    $('partyBox').hidden = false;
    const hero = savedBuild('hero');
    const heroOk = hero && !playProblems(hero).length;
    $('partyLine').innerHTML = heroOk ? `Hero: <b>${esc(describe(hero))}</b> · companion: <b>${esc(describe(S))}</b>`
      : '<span class="why">Your hero is not ready yet: go back to step 1.</span>';
    const cfg = dungeonRules.companion;
    if (!$('cTactic').options.length) {
      $('cTactic').innerHTML = cfg.tactics.map((t) => `<option value="${t}">${esc(TACTIC_TEXT[t] ?? t)}</option>`).join('');
      $('cPersonality').innerHTML = cfg.personalities.map((x) => `<option>${esc(x)}</option>`).join('');
      $('cPersonality').selectedIndex = Math.floor(Math.random() * cfg.personalities.length);
    }
    if ($('cTactic').dataset.cls !== S.classId) { $('cTactic').value = cfg.defaultTactic[S.classId] ?? 'defender'; $('cTactic').dataset.cls = S.classId; }
    const take = $('takeCompanion').checked;
    $('companionMore').hidden = !take;
    $('endRunWrap').hidden = !runParty();
    $('play').textContent = take ? 'Descend into the dungeon' : 'Descend alone (much harder)';
    $('play').disabled = !heroOk || (take && !ok) || (!!runParty() && !$('endRun').checked);
  }

  /** The descent: the party goes to the map, which starts the new run from it. */
  function descend() {
    save();
    const hero = savedBuild('hero');
    const companion = $('takeCompanion').checked ? S : null;
    try {
      localStorage.setItem(ADVENTURE_STORE, JSON.stringify({ hero, companion, tactic: $('cTactic').value, personality: $('cPersonality').value }));
    } catch { /* private mode */ }
    location.href = MAP_URL;
  }

  function switchTo(who) {
    if (who === WHO) return;
    save();
    WHO = who;
    $('template').value = '';
    load();
    playerBuild();
    renderSheet();
    scrollTo({ top: 0 });
  }

  function renderOptions(c) {
    const box = $('optionsBox');
    if (S.classId === 'cleric') {
      box.hidden = false; $('optionsTitle').textContent = 'Domains';
      const doms = D.domains.domains;
      S.domains = [S.domains[0] || doms[0].id, S.domains[1] || doms[1].id];
      $('options').innerHTML = [0, 1].map((i) => `<label>Domain ${i + 1} <select data-dom="${i}">${doms.map((d) => `<option value="${esc(d.id)}"${S.domains[i] === d.id ? ' selected' : ''}${S.domains[1 - i] === d.id ? ' disabled' : ''}>${esc(d.name.en)}</option>`).join('')}</select></label>`).join('') +
        energyPart() +
        S.domains.map((id) => { const d = doms.find((x) => x.id === id); return `<h3 style="margin-top:12px">${nm(d)}</h3><ul class="plain">${d.powers.map(powerLine).join('')}</ul><p class="muted">Domain spells: ${Object.entries(d.spells).map(([l, x]) => `${esc(l)}. ${esc(D.spellsById[x.id]?.name.en ?? x.id)}${x.limit ? ` (${esc(x.limit)})` : ''}`).join(' · ')}</p>`; }).join('');
    } else if (S.classId === 'wizard') {
      box.hidden = false; $('optionsTitle').textContent = 'Arcane school';
      const sch = D['arcane-schools'];
      if (!S.school) S.school = sch[0].id;
      const s = sch.find((x) => x.id === S.school) || sch[0];
      const opp = (S.opposition ?? []).filter((x) => x !== s.id);
      if (!hasOpposition(S)) S.opposition = [];
      const oppSel = (i) => `<label>Opposition school ${i + 1} <select data-opp="${i}"><option value="">Choose…</option>${sch.filter((x) => x.specialist && x.id !== s.id).map((x) => `<option value="${esc(x.id)}"${opp[i] === x.id ? ' selected' : ''}${opp[1 - i] === x.id ? ' disabled' : ''}>${esc(x.name.en)}</option>`).join('')}</select></label>`;
      $('options').innerHTML = `<label>School <select data-school="1">${sch.map((x) => `<option value="${esc(x.id)}"${x.id === s.id ? ' selected' : ''}>${esc(x.name.en)}</option>`).join('')}</select></label>
        ${hasOpposition(S) ? `<div class="row">${oppSel(0)}${oppSel(1)}</div><p class="muted">A specialist gets one more spell slot per level for its school (the school slot), and gives up two opposition schools: their spells take two slots to prepare, and their cantrips are not in the spellbook.</p>` : ''}
        <ul class="plain" style="margin-top:8px">${(s.powers || []).map(powerLine).join('')}</ul>`;
    } else box.hidden = true;
  }

  /** A neutral cleric chooses once the energy it channels and turns prepared spells into; a good or evil one has no choice. */
  function energyPart() {
    if (choosesEnergy(S)) {
      return `<label>Energy <select data-energy="1"><option value="">Choose…</option><option value="positive"${S.energy === 'positive' ? ' selected' : ''}>Positive: cure spells, channel heals the party</option><option value="negative"${S.energy === 'negative' ? ' selected' : ''}>Negative: inflict spells, channel harms the living</option></select></label>
        <p class="muted">Neither good nor evil, you choose once which energy you channel. The choice stays for good.</p>`;
    }
    S.energy = null;
    const evil = ['le', 'ne', 'ce'].includes(S.alignment);
    return `<p class="muted">Your alignment gives you ${evil ? 'negative energy: inflict spells, and channel energy harms the living' : 'positive energy: cure spells, and channel energy heals the party'}.</p>`;
  }

  function bonusSpells(abilityMod, spellLevel) {
    return spellLevel >= 1 && abilityMod >= spellLevel ? Math.floor((abilityMod - spellLevel) / 4) + 1 : 0;
  }
  function renderSpellsSheet(c) {
    const sp = c.cls.spells;
    $('spellBox').hidden = !sp;
    if (!sp) return;
    const per = sp.perDay[c.lvl - 1] || [];
    const am = c.m[sp.ability];
    const known = sp.known ? sp.known.table[c.lvl - 1] : null;
    const knownAt = (L) => known?.[L - (sp.known.minLevel ?? 0)] ?? 0;
    const lines = per.map((n, i) => {
      const L = sp.minLevel + i;
      if (L === 0) return ''; // cantrips have their own part below: a number chosen, each at will
      // the player sees the spells the game plays; developer mode also the index entries
      const list = D.spells.spells.filter((s) => s.levels[S.classId] === L && (DEV || s.detail === 'full'));
      const full = list.filter((s) => s.detail === 'full');
      const extra = bonusSpells(am, L);
      return `<details><summary><b>Level ${L}</b>: ${n + extra} per day${extra ? ` (${n} + ${extra} bonus)` : ''}${known ? `, ${knownAt(L)} known` : ''}${S.classId === 'cleric' && L > 0 ? ' + 1 domain' : ''}${S.classId === 'wizard' && L > 0 ? ' + 1 school' : ''} <span class="muted">· ${DEV ? `${list.length} spells, ${full.length} full` : `${list.length} spells`}</span></summary>
        ${list.map((s) => `<span class="tag${s.detail === 'full' ? ' full' : ''}${s.detail === 'full' && !spellSupport(s).castable ? ' noeffect' : ''}" title="${esc(s.detail === 'full' && !spellSupport(s).castable ? 'No effect in the dungeon yet' : s.text ?? 'index only')}">${esc(s.name.en)}</span>`).join('')}</details>`;
    }).join('');
    $('spellsSheet').innerHTML = `<p class="muted">${esc(sp.type)} · ${esc(sp.mode)} · ${sp.ability.toUpperCase()} ${sign(am)} · caster level ${formula(sp.casterLevel, { level: c.lvl })} · save DC 10 + spell level ${sign(am)}</p>${cantripPart(c)}${repertoirePart(c)}${lines || '<p class="muted">No spells at this level yet.</p>'}
      <p class="muted">${DEV ? 'Gold tags have full records; open' : 'Open'} the Spells tab for details. Spells in grey have no effect in the dungeon yet.</p>`;
  }

  /** Cantrips: a fixed number (prepared or known), chosen here and cast at will; not spells per day. */
  function cantripPart(c) {
    const n = c.cantripSlots;
    if (!n) return '';
    const word = S.classId === 'cleric' || S.classId === 'druid' ? 'Orisons' : 'Cantrips';
    const chosen = S.cantrips ?? [];
    const full = chosen.length >= n;
    const boxes = cantripOptions(S.classId, S.opposition ?? []).map((id) => {
      const sp = D.spellsById[id];
      const on = chosen.includes(id);
      const plays = spellSupport(sp).castable;
      return `<label class="check${plays ? '' : ' noeffect'}"><input type="checkbox" data-cantrip="${esc(id)}" ${on ? 'checked' : ''} ${!on && full ? 'disabled' : ''}>
        <span title="${esc(sp.text ?? '')}">${esc(sp.name.en)}${plays ? '' : ' <span class="muted">(no use in the dungeon yet)</span>'}</span></label>`;
    }).join('');
    const how = c.cls.spells.mode === 'prepared'
      ? `the ${n} you prepare first (${chosen.length} chosen; after each rest you prepare them again). Each one is cast at will.`
      : `choose ${n} you know for good (${chosen.length} chosen). Each one is cast at will, as often as you like.`;
    return `<fieldset class="cantrips"><legend><b>${word}</b>: ${how}</legend>${boxes}</fieldset>`;
  }

  /** A checkbox list with a limit: the wizard's spellbook, a spontaneous caster's spells known of one level. */
  function pickList(title, attr, ids, chosen, limit, more = '') {
    const full = chosen.length >= limit;
    return `<fieldset class="cantrips"><legend>${title}</legend>${ids.map((id) => {
      const sp = D.spellsById[id];
      const on = chosen.includes(id);
      const plays = spellSupport(sp).castable;
      const opp = (S.opposition ?? []).includes(sp.school);
      return `<label class="check${plays ? '' : ' noeffect'}"><input type="checkbox" ${attr}="${esc(id)}" ${more} ${on ? 'checked' : ''} ${!on && full ? 'disabled' : ''}>
        <span title="${esc(sp.text ?? '')}">${esc(sp.name.en)}${opp ? ' <span class="muted">(opposition: 2 slots)</span>' : ''}${plays ? '' : ' <span class="muted">(no use in the dungeon yet)</span>'}</span></label>`;
    }).join('')}</fieldset>`;
  }
  const classSpells = (L) => D.spells.spells.filter((x) => x.detail === 'full' && x.levels[S.classId] === L).map((x) => x.id);

  /** Wizards write spells in a spellbook and prepare from it; spontaneous casters learn spells known, level by level. */
  function repertoirePart(c) {
    const sp = c.cls.spells;
    if (sp.book) {
      const cap = spellbookCapacity(c.cls, c.lvl, c.m.int);
      const top = maxSpellLevel(c.cls, c.lvl);
      const ids = Array.from({ length: Math.max(0, top) }, (_, i) => classSpells(i + 1)).flat();
      return pickList(`<b>Spellbook</b>: ${cap} spells (${(S.spellbook ?? []).length} written). After each rest you prepare from the book; each new level writes 2 more for free; any other spell is copied in the lobby, from a scroll or a teacher, with a Spellcraft check and a writing cost.`, 'data-book', ids, S.spellbook ?? [], cap);
    }
    if (sp.mode === 'spontaneous') {
      return Array.from({ length: Math.max(0, maxSpellLevel(c.cls, c.lvl)) }, (_, i) => i + 1).map((L) => {
        const n = knownCount(c.cls, c.lvl, L);
        const have = S.spellsKnown?.[String(L)] ?? [];
        return n ? pickList(`<b>Level ${L} spells known</b>: ${n} (${have.length} chosen), cast with the slots of the day; you learn more at new levels.`, 'data-spell', classSpells(L), have, n, `data-known="${L}"`) : '';
      }).join('');
    }
    return `<p class="muted">You prepare from the whole ${esc(c.cls.name.en.toLowerCase())} list after each rest${S.classId === 'cleric' ? ', plus one domain spell per level; a prepared spell can be given up for a cure of its level' : ''}.</p>`;
  }

  function renderKit(c) {
    const k = c.kit;
    if (!k) { $('kit').innerHTML = '<p class="muted">No kit for this class.</p>'; return; }
    const entries = [...k.weapons, ...(k.armor ? [{ id: k.armor, quantity: 1 }] : []), ...(k.shield ? [{ id: k.shield, quantity: 1 }] : []), ...k.items];
    let weight = 0;
    const rows = entries.map((e) => {
      const it = D.equipById[e.id] || { name: { en: e.id }, weightLb: 0 };
      const w = (it.weightLb || 0) * e.quantity * (c.race.size === 'small' ? D.rules.sizes.small.gearWeightMultiplier : 1);
      weight += w;
      return `<tr><td>${nm(it)}</td><td class="num">${e.quantity}</td><td class="num">${+w.toFixed(1)} lb</td></tr>`;
    }).join('');
    $('kit').innerHTML = `<div class="scroll"><table><thead><tr><th>Item</th><th class="num">Qty</th><th class="num">Weight</th></tr></thead><tbody>${rows}</tbody></table></div>
      <p class="muted">Total ${+weight.toFixed(1)} lb · leftover ${(k.leftoverCp / 100).toFixed(2)} gp</p>`;
  }

  function renderSkills(c) {
    const spent = c.ranksSpent;
    $('skillPoints').textContent = `Skill ranks: ${spent} of ${c.skillBudget} spent · at most ${c.maxRanks} per skill`;
    $('skillPoints').className = 'pts' + (spent > c.skillBudget ? ' bad' : '');
    const cs = new Set(c.cls.classSkills);
    $('skills').innerHTML = `<thead><tr><th>Skill</th><th class="num">Total</th><th>Ranks</th><th class="num">Ability</th><th class="num">Other</th></tr></thead><tbody>${D.skills.map((s) => {
      const line = c.skills[s.id];
      const r = line.ranks, isCs = line.classSkill, other = line.other, total = line.total;
      const untrained = total === null;
      const works = skillWorks(s.id);
      return `<tr${works ? '' : ' class="noeffect" title="No effect in the dungeon yet"'}><td>${isCs ? '<span class="cs" title="Class skill">◆</span> ' : ''}${nm(s)}${s.trainedOnly ? ' <span class="muted">(trained)</span>' : ''}</td>
        <td class="num">${untrained ? '—' : sign(total)}</td>
        <td><input class="ranks" type="number" min="0" max="${c.maxRanks}" value="${r}" data-rank="${esc(s.id)}" id="rank-${esc(s.id)}" aria-label="Ranks in ${nm(s)}"></td>
        <td class="num">${s.ability.toUpperCase()} ${sign(c.m[s.ability])}</td><td class="num">${other ? sign(other) : ''}</td></tr>`;
    }).join('')}</tbody>`;
  }

  // ---------------------------------------------------------------- explorers
  const match = (q, ...texts) => !q || texts.some((t) => String(t ?? '').toLowerCase().includes(q));
  function renderSpells() {
    const q = $('sq').value.trim().toLowerCase(), cl = $('scls').value, lv = $('slvl').value, full = DEV ? $('sfull').value : 'full';
    const list = D.spells.spells.filter((s) => match(q, s.name.en, s.id, s.school) && (!cl || s.levels[cl] !== undefined)
      && (lv === '' || (cl ? s.levels[cl] === Number(lv) : Object.values(s.levels).includes(Number(lv)))) && (!full || s.detail === 'full'));
    $('scount').textContent = `${list.length} spells`;
    $('slist').innerHTML = list.slice(0, 300).map((s) => `<details><summary><b>${nm(s)}</b> <span class="muted">${esc(s.school)} · ${Object.entries(s.levels).filter(([k]) => DEV || MVP.includes(k)).map(([k, v]) => `${k} ${v}`).join(', ')}</span> ${DEV && s.detail === 'full' ? '<span class="tag full">full</span>' : ''}</summary>
      ${s.detail === 'full' ? `<p>${esc(s.text)}</p><div class="mini"><span>Casting: ${esc(s.castingTime)}</span><span>Components: ${esc(s.components.join(' '))}</span><span>Range: ${esc(s.range.type)}${s.range.hexes !== undefined ? ` (${esc(s.range.hexes)} hexes)` : ''}</span><span>Duration: ${esc(durationText(s.duration))}</span><span>Save: ${s.savingThrow ? esc(`${s.savingThrow.type} ${s.savingThrow.outcome}`) : 'none'}</span><span>Spell resistance: ${s.spellResistance ? 'yes' : 'no'}</span></div>
        ${DEV ? `<p class="muted">Effects: ${s.effects.map((e) => esc(JSON.stringify(e))).join('<br>')}</p>` : ''}` : '<p class="muted">Index entry only: full record arrives with a later data block.</p>'}</details>`).join('') + (list.length > 300 ? '<p class="muted">Showing the first 300: refine the search.</p>' : '');
  }
  function crValue(cr) { const [a, b] = String(cr).split('/'); return b ? Number(a) / Number(b) : Number(a); }
  function list(xs) { return xs && xs.length ? xs.map((x) => esc(typeof x === 'string' ? x : JSON.stringify(x))).join('; ') : ''; }
  function renderMonsters() {
    const q = $('mq').value.trim().toLowerCase(), cr = $('mcr').value, ty = $('mtype').value, full = $('mfull').value;
    const ms = D.monsters.monsters.filter((m) => match(q, m.name.en, m.id, m.type) && (!cr || m.cr === cr) && (!ty || m.type === ty) && (!full || m.detail === 'full'))
      .sort((a, b) => crValue(a.cr) - crValue(b.cr) || a.name.en.localeCompare(b.name.en));
    $('mcount').textContent = `${ms.length} monsters`;
    $('mlist').innerHTML = ms.map((m) => {
      if (m.detail !== 'full') return `<details><summary><b>${nm(m)}</b> <span class="muted">CR ${esc(m.cr)} · ${esc(m.type)}</span> <span class="tag">index</span></summary><p class="muted">Index entry only.</p></details>`;
      const t = D.tacticsById[m.tactic];
      const atk = m.attacks.map((a) => `${esc(a.count ? `${a.count} ` : '')}${esc(a.name)} ${a.bonus === null ? '(auto)' : sign(a.bonus)} ${esc(a.damage ?? 'no damage')}${a.damageType ? ` ${esc(a.damageType)}` : ''}${(a.extraDamage || []).map((x) => ` plus ${esc(x.dice)} ${esc(x.damageType)}`).join('')}${(a.abilityDamage || []).map((x) => ` plus ${esc(x.value)} ${esc(x.stat.toUpperCase())} ${x.drain ? 'drain' : 'damage'}`).join('')}${a.special ? ` <span class="muted">(${esc(a.special)})</span>` : ''}`).join('; ');
      return `<details><summary><b>${nm(m)}</b> <span class="muted">CR ${esc(m.cr)} · ${esc(m.size)} ${esc(m.type)} · floors ${esc(m.floors.join('–'))}</span></summary>
        <div class="mini"><span>AC ${m.ac.normal} (touch ${m.ac.touch}, flat ${m.ac.flatFooted})</span><span>HP ${m.hp.average} (${esc(m.hp.dice)})</span><span>Init ${sign(m.initiative)} · Perception ${sign(m.perception)}</span>
        <span>Fort ${sign(m.saves.fortitude)} · Ref ${sign(m.saves.reflex)} · Will ${sign(m.saves.will)}</span><span>Speed ${esc(Object.entries(m.speed).map(([k, v]) => `${k} ${v}`).join(', '))}${m.flyManeuverability ? ` (${esc(m.flyManeuverability)})` : ''}</span>
        <span>BAB ${sign(m.bab)} · CMB ${m.cmb ?? '—'} · CMD ${m.cmd ?? '—'}</span><span>${ABS.map((a) => `${a.toUpperCase()} ${m.abilityScores[a] ?? '—'}`).join(' ')}</span></div>
        <p>Attacks: ${atk || "none"}</p>
        ${m.feats.length ? `<p class="muted">Feats: ${esc(m.feats.join(', '))}</p>` : ''}
        ${['defenses', 'immunities', 'specialAttacks', 'specialAbilities'].filter((k) => m[k]?.length).map((k) => `<p class="muted">${k}: ${list(m[k])}</p>`).join('')}
        ${(m.spellLikeAbilities || []).length ? `<p class="muted">Spell-like: ${m.spellLikeAbilities.map((s) => `${esc(D.spellsById[s.spell]?.name.en ?? s.spell)} ${esc(s.uses)}`).join(', ')}</p>` : ''}
        ${['poisons', 'diseases'].filter((k) => m[k]?.length).map((k) => `<p class="muted">${k}: ${m[k].map((p) => `${esc(p.effect)} (Fort DC ${p.save.dc}, cure ${p.cure === null ? "only after the curse is removed" : `${p.cure} saves`})`).join('; ')}</p>`).join('')}
        ${t ? `<p class="muted">Tactic ${esc(t.id)}: ${esc(t.rules.join('; '))}</p>` : ''}</details>`;
    }).join('');
  }
  function renderFeatsList() {
    const q = $('fq').value.trim().toLowerCase(), ty = $('ftype').value;
    const fs = D.feats.filter((f) => match(q, f.name.en, f.id, f.benefit) && (!ty || f.types.includes(ty))).sort((a, b) => a.name.en.localeCompare(b.name.en));
    $('fcount').textContent = `${fs.length} feats`;
    $('flist').innerHTML = fs.map((f) => {
      const p = f.prerequisites || {};
      const pre = [...Object.entries(p.abilityScores || {}).map(([a, v]) => `${a.toUpperCase()} ${v}`), p.bab ? `BAB +${p.bab}` : '', ...(p.feats || []).map((x) => D.featsById[x.split(':')[0]]?.name.en ?? x), p.other || ''].filter(Boolean);
      return `<details><summary><b>${nm(f)}</b> ${f.types.map((t) => `<span class="tag">${esc(t)}</span>`).join('')}</summary><p>${esc(f.benefit)}</p>${pre.length ? `<p class="muted">Prerequisites: ${esc(pre.join(', '))}</p>` : ''}</details>`;
    }).join('');
  }
  function renderConditions() {
    const q = $('cq').value.trim().toLowerCase();
    $('clist').innerHTML = D.conditions.filter((c) => match(q, c.name.en, c.text)).map((c) => `<details><summary><b>${nm(c)}</b></summary><p>${esc(c.text)}</p></details>`).join('');
  }

  // ---------------------------------------------------------------- routing and events
  const VIEWS = ['sheet', 'spells', 'monsters', 'feats', 'conditions'];
  function route() {
    const asked = location.hash.slice(1);
    const v = VIEWS.includes(asked) && (DEV || asked !== 'monsters') ? asked : 'sheet';
    for (const x of VIEWS) $('v-' + x).classList.toggle('on', x === v);
    for (const a of $('nav').querySelectorAll('a')) {
      if (a.getAttribute('href') === '#' + v) a.setAttribute('aria-current', 'page');
      else a.removeAttribute('aria-current');
    }
    ({ sheet: renderSheet, spells: renderSpells, monsters: renderMonsters, feats: renderFeatsList, conditions: renderConditions })[v]();
  }

  function bind() {
    $('name').addEventListener('input', (e) => { S.name = e.target.value; renderSheet(); });
    for (const [id, key, num] of [['race', 'race'], ['cls', 'classId'], ['level', 'level', true], ['align', 'alignment'], ['raceChoice', 'raceChoice'], ['favored', 'favored'], ['weapon', 'weapon']]) {
      $(id).addEventListener('change', (e) => {
        S[key] = num ? Number(e.target.value) : e.target.value;
        if (key === 'classId') { S.feats = {}; S.domains = []; S.school = null; S.weapon = null; S.cantrips = []; S.spellbook = []; S.spellsKnown = {}; S.energy = null; S.opposition = []; }
        renderSheet();
      });
    }
    $('v-sheet').addEventListener('click', (e) => {
      const b = e.target.closest('button[data-ab]');
      if (!b) return;
      const g = D.rules.abilityScores.generation, a = b.dataset.ab;
      S.scores[a] = Math.min(g.maxScore, Math.max(g.minScore, S.scores[a] + Number(b.dataset.d)));
      renderSheet();
    });
    $('v-sheet').addEventListener('change', (e) => {
      const t = e.target;
      if (t.dataset.inc) S.increases[t.dataset.inc] = t.value;
      else if (t.dataset.feat !== undefined) { if (t.value) S.feats[t.dataset.feat] = t.value; else delete S.feats[t.dataset.feat]; }
      else if (t.dataset.dom !== undefined) S.domains[Number(t.dataset.dom)] = t.value;
      else if (t.dataset.school) {
        S.school = t.value;
        // a universalist has no opposition schools; a specialist never opposes its own school
        S.opposition = hasOpposition(S) ? (S.opposition ?? []).filter((x) => x !== t.value) : [];
        S.cantrips = (S.cantrips ?? []).filter((id) => cantripOptions(S.classId, S.opposition).includes(id));
      } else if (t.dataset.opp !== undefined) {
        const o = [...(S.opposition ?? [])]; o[Number(t.dataset.opp)] = t.value; S.opposition = o.filter(Boolean);
        // the cantrips of an opposition school leave the book
        S.cantrips = (S.cantrips ?? []).filter((id) => cantripOptions(S.classId, S.opposition).includes(id));
      }
      else if (t.dataset.energy) S.energy = t.value || null;
      else if (t.dataset.book) S.spellbook = t.checked ? [...(S.spellbook ?? []), t.dataset.book] : (S.spellbook ?? []).filter((x) => x !== t.dataset.book);
      else if (t.dataset.known) {
        const L = t.dataset.known, have = S.spellsKnown?.[L] ?? [];
        S.spellsKnown = { ...(S.spellsKnown ?? {}), [L]: t.checked ? [...have, t.dataset.spell] : have.filter((x) => x !== t.dataset.spell) };
      }
      else if (t.dataset.cantrip) S.cantrips = t.checked ? [...(S.cantrips ?? []), t.dataset.cantrip] : (S.cantrips ?? []).filter((x) => x !== t.dataset.cantrip);
      else if (t.dataset.rank) S.ranks[t.dataset.rank] = Math.max(0, Math.min(S.level, Number(t.value) || 0));
      else return;
      renderSheet();
    });
    for (const id of ['sq', 'scls', 'slvl', 'sfull']) $(id).addEventListener('input', renderSpells);
    for (const id of ['mq', 'mcr', 'mtype', 'mfull']) $(id).addEventListener('input', renderMonsters);
    for (const id of ['fq', 'ftype']) $(id).addEventListener('input', renderFeatsList);
    $('cq').addEventListener('input', renderConditions);
    $('play').addEventListener('click', () => (WHO === 'hero' ? switchTo('companion') : descend()));
    $('back').addEventListener('click', () => switchTo('hero'));
    for (const id of ['takeCompanion', 'endRun']) $(id).addEventListener('change', renderPlay);
    for (const b of document.querySelectorAll('[data-who]')) b.addEventListener('click', () => switchTo(b.dataset.who));
    $('loadTemplate').addEventListener('click', () => {
      const name = S.name || (WHO === 'companion' ? 'Companion' : 'Hero');
      S = normalizeBuild({ ...fresh(), ...pregeneratedBuild($('template').value, name) });
      renderSheet();
    });
    $('copyCode').addEventListener('click', async () => {
      const code = encodeBuild(S);
      $('heroCode').value = code;
      $('heroCodeWrap').hidden = false;
      try { await navigator.clipboard.writeText(code); $('copyCode').textContent = 'Copied'; }
      catch { $('heroCode').select(); $('copyCode').textContent = 'Select and copy'; }
      setTimeout(() => { $('copyCode').textContent = 'Copy hero code'; }, 2000);
    });
    addEventListener('hashchange', route);
  }

  function fillFilters() {
    const casters = D.classes.filter((c) => c.spells);
    const shown = DEV ? casters : casters.filter((c) => MVP.includes(c.id));
    options($('scls'), [{ v: '', t: 'Any class' }, ...shown.map((c) => ({ v: c.id, t: c.name.en }))], '');
    // the MVP casts spells up to 2nd level: the player sees levels 0-2
    const levels = DEV ? 10 : 3;
    options($('slvl'), [{ v: '', t: 'Any level' }, ...Array.from({ length: levels }, (_, i) => ({ v: i, t: `Level ${i}` }))], '');
    const crs = [...new Set(D.monsters.monsters.map((m) => m.cr))].sort((a, b) => crValue(a) - crValue(b));
    options($('mcr'), [{ v: '', t: 'Any CR' }, ...crs.map((c) => ({ v: c, t: `CR ${c}` }))], '');
    options($('mtype'), [{ v: '', t: 'Any type' }, ...[...new Set(D.monsters.monsters.map((m) => m.type))].sort().map((t) => ({ v: t, t }))], '');
    options($('ftype'), [{ v: '', t: 'Any type' }, ...[...new Set(D.feats.flatMap((f) => f.types))].sort().map((t) => ({ v: t, t }))], '');
  }

  async function start() {
    const out = await Promise.all(FILES.map(async (f) => {
      const res = await fetch(BASE + f + '.json');
      if (!res.ok) throw new Error(`${f}.json: ${res.status}`);
      return [f, await res.json()];
    }));
    D = Object.fromEntries(out);
    Object.assign(D, { rules, races, classes, skills, feats, equipment, kits, conditions, tactics, spells: { spells }, monsters: { monsters } });
    Object.assign(D, {
      racesById: byId(D.races), classesById: byId(D.classes), featsById: byId(D.feats), equipById: byId(D.equipment),
      spellsById: byId(D.spells.spells), tacticsById: byId(D.tactics),
    });
    // a new adventure starts from the hero; ?for=companion opens the companion
    try { const q = new URLSearchParams(location.search); WHO = q.has('new') ? 'hero' : q.get('for') ?? localStorage.getItem(WHO_STORE) ?? 'hero'; } catch { WHO = 'hero'; }
    if (!STORES[WHO]) WHO = 'hero';
    load();
    playerBuild();
    $('loading').hidden = true;
    $('app').hidden = false;
    fillFilters();
    bind();
    route();
  }
  start().catch((err) => { $('loading').textContent = 'Could not load the game data: ' + err.message; });
}
