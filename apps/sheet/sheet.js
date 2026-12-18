// Temporary character sheet: reads the game data and works out the numbers in the page.
// The engine (packages/engine) stays the authority; this page is for exploring the data.
{
  const FILES = ['rules', 'races', 'classes', 'skills', 'feats', 'equipment', 'kits', 'spells', 'monsters',
    'conditions', 'tactics', 'domains', 'arcane-schools'];
  const BASE = location.pathname.includes('/apps/sheet/') ? '../../data/' : 'data/';
  const MVP = ['fighter', 'rogue', 'cleric', 'wizard'];
  const ABS = ['str', 'dex', 'con', 'int', 'wis', 'cha'];
  const STORE = 'nethrune-sheet-v1';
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
  const mod = (s) => Math.floor((s - 10) / 2);
  const nm = (x) => esc(x?.name?.en ?? x?.id ?? '');
  const byId = (list) => Object.fromEntries(list.map((x) => [x.id, x]));
  let D = {}, S = {};

  // ---------------------------------------------------------------- formulas (same grammar as the engine)
  function formula(text, vars) {
    if (typeof text === 'number') return text;
    const toks = String(text).match(/\d+d\d+|\d+|[A-Za-z]+|[-+*/(),]/g) || [];
    let i = 0;
    const peek = () => toks[i], next = () => toks[i++];
    const expr = () => { let v = term(); while (peek() === '+' || peek() === '-') v = next() === '+' ? v + term() : v - term(); return v; };
    const term = () => { let v = unary(); while (peek() === '*' || peek() === '/') v = next() === '*' ? v * unary() : v / unary(); return v; };
    const unary = () => (peek() === '-' ? (next(), -unary()) : prim());
    const prim = () => {
      const t = next();
      if (t === '(') { const v = expr(); next(); return v; }
      const d = /^(\d+)d(\d+)$/.exec(t);
      if (d) return (Number(d[1]) * (Number(d[2]) + 1)) / 2;
      if (/^\d+$/.test(t)) return Number(t);
      if (t === 'floor' || t === 'min' || t === 'max') {
        next(); const a = [expr()]; while (peek() === ',') { next(); a.push(expr()); } next();
        return t === 'floor' ? Math.floor(a[0]) : Math[t](...a);
      }
      return vars[t] ?? 0;
    };
    return expr();
  }

  // ---------------------------------------------------------------- state
  const fresh = () => ({ name: '', race: 'human', cls: 'fighter', level: 1, align: 'n', raceChoice: 'str',
    scores: { str: 16, dex: 13, con: 14, int: 10, wis: 12, cha: 8 }, inc: {}, favored: 'hp', feats: [], ranks: {},
    domains: [], school: '' });
  function load() {
    let saved = window.claude?.hot?.data;
    if (!saved || !saved.cls) { try { saved = JSON.parse(localStorage.getItem(STORE) || 'null'); } catch { saved = null; } }
    S = Object.assign(fresh(), saved || {});
  }
  function save() {
    try { localStorage.setItem(STORE, JSON.stringify(S)); } catch { /* private mode */ }
  }
  window.claude?.hot?.snapshot?.(() => S);

  // ---------------------------------------------------------------- derived character
  function derive() {
    const race = D.racesById[S.race], cls = D.classesById[S.cls], lvl = S.level;
    const rules = D.rules, size = rules.sizes[race.size];
    const sc = {};
    for (const a of ABS) {
      let v = S.scores[a] + (race.abilityScores[a] || 0);
      if (race.abilityScores.choice && S.raceChoice === a) v += race.abilityScores.choice;
      for (const [L, ab] of Object.entries(S.inc)) if (Number(L) <= lvl && ab === a) v += 1;
      sc[a] = v;
    }
    const m = Object.fromEntries(ABS.map((a) => [a, mod(sc[a])]));
    const row = cls.table[lvl - 1];
    const bab = row.bab[0];
    // hit points: maximum die at 1st, then half the die + 1, plus Con (at least 1 per level)
    let hp = Math.max(1, cls.hitDie + m.con);
    for (let l = 2; l <= lvl; l++) hp += Math.max(1, cls.hitDie / 2 + 1 + m.con);
    if (S.favored === 'hp') hp += lvl;
    // racial modifiers without a condition
    const raceMods = race.traits.flatMap((t) => (t.effects || []).map((e) => ({ ...e, trait: t }))).filter((e) => e.type === 'modifier');
    const always = (stat) => raceMods.filter((e) => e.stat === stat && !e.when).reduce((s, e) => s + e.value, 0);
    const kit = D.kits.find((k) => k.class === S.cls);
    const armor = kit?.armor ? D.equipById[kit.armor] : null;
    const shield = kit?.shield ? D.equipById[kit.shield] : null;
    const maxDex = Math.min(armor?.maxDex ?? 99, shield?.maxDex ?? 99);
    const dexAc = Math.min(m.dex, maxDex);
    const acp = (armor?.armorCheckPenalty || 0) + (shield?.armorCheckPenalty || 0);
    const feats = new Set(S.feats.filter(Boolean).map((f) => f.split(':')[0]));
    const dodge = feats.has('dodge') ? 1 : 0;
    const ac = 10 + (armor?.acBonus || 0) + (shield?.acBonus || 0) + dexAc + size.ac + dodge;
    const touch = 10 + dexAc + size.ac + dodge;
    const flat = 10 + (armor?.acBonus || 0) + (shield?.acBonus || 0) + size.ac + Math.min(0, m.dex);
    const slow = race.traits.some((t) => (t.effects || []).some((e) => e.id === 'speed-not-reduced-by-armor-or-load'));
    let speed = race.speed;
    if (armor && armor.type !== 'light' && !slow) speed = rules.speedInMediumOrHeavyArmor[String(race.speed)] ?? speed;
    const saveBonus = always('saves');
    const saves = {
      fortitude: row.fortitude + m.con + saveBonus + (feats.has('great-fortitude') ? 2 : 0),
      reflex: row.reflex + m.dex + saveBonus + (feats.has('lightning-reflexes') ? 2 : 0),
      will: row.will + m.wis + saveBonus + (feats.has('iron-will') ? 2 : 0),
    };
    const init = m.dex + (feats.has('improved-initiative') ? 4 : 0);
    const cmb = bab + m.str + size.cmbCmd;
    const cmd = 10 + bab + m.str + m.dex + size.cmbCmd + dodge;
    // feat slots
    const general = rules.feats.levels.filter((l) => l <= lvl).length;
    const raceFeat = race.traits.some((t) => (t.effects || []).some((e) => e.id === 'bonus-feat' && e.feat === 'any')) ? 1 : 0;
    const bonusFeature = cls.features.find((f) => f.id === 'bonus-feat');
    const classFeat = bonusFeature ? bonusFeature.levels.filter((l) => l <= lvl).length : 0;
    const grantedFeats = race.traits.flatMap((t) => (t.effects || []).filter((e) => e.id === 'bonus-feat' && e.feat !== 'any').map((e) => e.feat));
    // skills
    const skilled = race.traits.some((t) => (t.effects || []).some((e) => e.id === 'extra-skill-rank-per-level')) ? 1 : 0;
    const perLevel = Math.max(1, formula(rules.skills.ranksPerLevel, { classRanks: cls.skillRanks, intMod: m.int }));
    const skillBudget = lvl * (perLevel + skilled) + (S.favored === 'skill' ? lvl : 0);
    return { race, cls, lvl, size, sc, m, row, bab, hp, ac, touch, flat, speed, saves, init, cmb, cmd, kit, armor, shield,
      acp, feats, raceMods, always, general, raceFeat, classFeat, grantedFeats, skillBudget, maxRanks: lvl };
  }

  // ---------------------------------------------------------------- prerequisites
  function unmet(feat, c) {
    const p = feat.prerequisites || {}, out = [];
    for (const [a, v] of Object.entries(p.abilityScores || {})) if (c.sc[a] < v) out.push(`${a.toUpperCase()} ${v}`);
    if (p.bab && c.bab < p.bab) out.push(`BAB +${p.bab}`);
    for (const f of p.feats || []) if (!c.feats.has(f.split(':')[0])) out.push(D.featsById[f.split(':')[0]]?.name.en ?? f);
    if (p.featsOneOf && !p.featsOneOf.some((f) => c.feats.has(f.split(':')[0]))) out.push('one of ' + p.featsOneOf.join(', '));
    for (const [k, v] of Object.entries(p.classLevel || {})) if (S.cls !== k || c.lvl < v) out.push(`${k} ${v}`);
    if (p.casterLevel && !(c.cls.spells && formula(c.cls.spells.casterLevel, { level: c.lvl }) >= p.casterLevel)) out.push(`caster level ${p.casterLevel}`);
    for (const [k, v] of Object.entries(p.ranks || {})) if ((S.ranks[k] || 0) < v) out.push(`${v} ranks in ${k}`);
    for (const f of p.features || []) if (!classFeatureIds(c).has(f)) out.push(f);
    return out;
  }
  const classFeatureIds = (c) => new Set(c.cls.table.slice(0, c.lvl).flatMap((r) => r.special));

  // ---------------------------------------------------------------- sprites (12 x 16 pixel heroes)
  const SPRITES = {
    fighter: ['....HHHH....', '...HHHHHH...', '...HSSSSH...', '...SESSES...', '...SSSSSS...', '....SSSS....', '..AAAAAAAA..',
      '.WAAAAAAAAD.', '.WAABAABAAD.', '.WAAAAAAAADD', '.W.AAAAAA.DD', '.W.LLLLLL...', '...LL..LL...', '...LL..LL...', '...BB..BB...', '..BBB..BBB..'],
    rogue: ['....CCCC....', '...CCCCCC...', '..CCSSSSCC..', '..CSESSESC..', '..CCSSSSCC..', '...CCSSCC...', '..CCCCCCCC..',
      '.SCCCCCCCCS.', '.SCCBCCBCCW.', '..CCCCCCCCW.', '...CCCCCC...', '...LLLLLL...', '...LL..LL...', '...LL..LL...', '...BB..BB...', '..BBB..BBB..'],
    cleric: ['....HHHH....', '...HHHHHH...', '...HSSSSH...', '...SESSES...', '...SSSSSS...', '....SSSS....', '..RRRRRRRR..',
      '.SRRRGGRRRS.', '.SRRGGGGRRW.', '..RRRGGRRRWW', '..RRRRRRRRWW', '..RRRRRRRR..', '..RRRRRRRR..', '...RR..RR...', '...BB..BB...', '..BBB..BBB..'],
    wizard: ['.....HH.....', '....HHHH....', '...HHHHHH...', '..HHHHHHHH..', '...SESSES...', '...SSSSSS...', '...WWSSWW...',
      '..RRWWWWRRW.', '.SRRRWWRRRW.', '.SRRRRRRRRW.', '..RRRRRRRRW.', '..RRRRRRRRW.', '..RRRRRRRRW.', '..RRRRRRRRW.', '...BB..BB.W.', '..BBB..BBBW.'],
  };
  const PALETTES = {
    fighter: { H: '#7d828c', S: '#e8b98f', E: '#1b1410', A: '#9aa3ad', B: '#5a3a22', W: '#d9dde3', D: '#8a3b2a', L: '#4b4f5a' },
    rogue: { C: '#3d4a3a', S: '#e8b98f', E: '#1b1410', B: '#3a2a1a', W: '#c8ccd2', L: '#2c2a26' },
    cleric: { H: '#c9a25a', S: '#e8b98f', E: '#1b1410', R: '#d9d2c0', G: '#e8b04a', W: '#8b8f99', B: '#5a3a22' },
    wizard: { H: '#3653a8', S: '#e8b98f', E: '#1b1410', R: '#3653a8', W: '#e9e3d3', B: '#3a2a1a' },
  };
  function sprite(clsId) {
    const key = SPRITES[clsId] ? clsId : 'fighter';
    const pal = { ...PALETTES[key] };
    if (!SPRITES[clsId]) pal.A = '#8a6a3a';
    const rects = SPRITES[key].flatMap((row, y) => [...row].map((ch, x) => (pal[ch] ? `<rect x="${x}" y="${y}" width="1" height="1" fill="${pal[ch]}"/>` : '')));
    return `<svg viewBox="-1 -1 14 18" role="img" aria-label="Pixel portrait of the ${esc(clsId)}" shape-rendering="crispEdges"><ellipse cx="6" cy="16.3" rx="5" ry="0.8" fill="#0005"/>${rects.join('')}</svg>`;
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
    const c = derive();
    $('name').value = S.name;
    options($('race'), D.races.map((r) => ({ v: r.id, t: r.name.en })), S.race);
    options($('cls'), [
      { group: 'MVP classes', items: D.classes.filter((x) => MVP.includes(x.id)).map((x) => ({ v: x.id, t: x.name.en })) },
      { group: 'Other classes (after the MVP)', items: D.classes.filter((x) => !MVP.includes(x.id)).map((x) => ({ v: x.id, t: x.name.en })) },
    ], S.cls);
    options($('level'), Array.from({ length: 20 }, (_, i) => ({ v: i + 1, t: `${i + 1}${i + 1 > 4 ? ' (after the MVP)' : ''}` })), S.level);
    const al = allowedAlignments(c.cls);
    if (!al.includes(S.align)) S.align = al[0];
    options($('align'), D.rules.alignments.filter((x) => al.includes(x.id)).map((x) => ({ v: x.id, t: x.name.en })), S.align);
    $('choiceWrap').hidden = !c.race.abilityScores.choice;
    options($('raceChoice'), ABS.map((a) => ({ v: a, t: a.toUpperCase() })), S.raceChoice);
    $('favored').value = S.favored;
    $('portrait').innerHTML = sprite(S.cls) + `<p class="muted" style="margin:6px 0 0;text-align:center">${esc(S.name || 'Hero')}<br>${nm(c.race)} ${nm(c.cls)} ${c.lvl}</p>`;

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
    $('increases').innerHTML = incLevels.map((l) => `<label>+1 at level ${l} <select data-inc="${l}">${ABS.map((a) => `<option value="${a}"${(S.inc[l] || 'str') === a ? ' selected' : ''}>${a.toUpperCase()}</option>`).join('')}</select></label>`).join('');
    for (const l of incLevels) if (!S.inc[l]) S.inc[l] = 'str';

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

    const weapons = (c.kit?.weapons || []).map((w) => D.equipById[w.id]).filter(Boolean);
    $('attacks').innerHTML = `<thead><tr><th>Weapon</th><th class="num">Attack</th><th>Damage</th><th>Critical</th></tr></thead><tbody>${weapons.map((w) => {
      const ranged = w.handling === 'ranged';
      const thrown = (w.groups || []).includes('thrown');
      const fin = c.feats.has('weapon-finesse') && w.handling === 'light';
      const atk = c.bab + (ranged ? c.m.dex : fin ? Math.max(c.m.str, c.m.dex) : c.m.str) + c.size.attack;
      const strDmg = ranged && !thrown ? 0 : w.handling === 'two-handed' ? Math.floor(c.m.str * 1.5) : c.m.str;
      const dice = c.race.size === 'small' ? (D.rules.smallWeaponDamage[w.damage] ?? w.damage) : w.damage;
      const dmg = `${dice}${strDmg ? sign(strDmg) : ''}`;
      const crit = `${w.critical.from < 20 ? `${w.critical.from}-20` : '20'}/×${w.critical.x}`;
      const rows = [`<tr><td>${nm(w)}${ranged ? ` <span class="muted">${w.rangeIncrement} hex</span>` : ''}</td><td class="num">${sign(atk)}</td><td>${esc(dmg)}</td><td>${esc(crit)}</td></tr>`];
      if (thrown && !ranged) rows.push(`<tr><td>${nm(w)} thrown <span class="muted">${w.rangeIncrement} hex</span></td><td class="num">${sign(c.bab + c.m.dex + c.size.attack)}</td><td>${esc(dice + (c.m.str ? sign(c.m.str) : ''))}</td><td>${esc(crit)}</td></tr>`);
      return rows.join('');
    }).join('') || '<tr><td colspan="4" class="muted">No weapons in the kit</td></tr>'}</tbody>`;

    renderFeats(c);
    // class features up to the level
    const ids = [...new Set(c.cls.table.slice(0, c.lvl).flatMap((r) => r.special))];
    const fById = byId(c.cls.features);
    $('features').innerHTML = `<ul class="plain">${ids.map((id) => {
      const f = fById[id];
      const v = f?.values && !Array.isArray(f.values) ? Object.entries(f.values).filter(([k]) => /^\d+$/.test(k) && Number(k) <= c.lvl).pop() : null;
      return `<li><b>${f ? nm(f) : esc(id)}</b>${v ? ` <span class="tag">${esc(typeof v[1] === 'object' ? JSON.stringify(v[1]) : v[1])}</span>` : ''}<br><span class="muted">${esc(f?.text ?? '')}</span></li>`;
    }).join('')}</ul>`;
    renderOptions(c);
    $('traits').innerHTML = `<ul class="plain">${c.race.traits.map((t) => `<li><b>${nm(t)}</b><br><span class="muted">${esc(t.text ?? '')}</span></li>`).join('')}</ul>
      <p class="muted">Languages: ${esc(c.race.languages.starting.join(', '))}; bonus: ${esc(Array.isArray(c.race.languages.bonus) ? c.race.languages.bonus.join(', ') : c.race.languages.bonus)}</p>`;
    renderSpellsSheet(c);
    renderKit(c);
    renderSkills(c);
    save();
  }

  function renderFeats(c) {
    const slots = c.general + c.raceFeat + c.classFeat;
    S.feats.length = Math.min(S.feats.length, slots);
    const labels = [...Array(c.general).fill('Feat'), ...Array(c.raceFeat).fill('Racial bonus feat'), ...Array(c.classFeat).fill(`${c.cls.name.en} bonus feat`)];
    const sorted = [...D.feats].sort((a, b) => a.name.en.localeCompare(b.name.en));
    const rows = labels.map((lab, i) => {
      const cur = S.feats[i] || '';
      const combatOnly = lab.includes('bonus feat') && c.cls.id === 'fighter';
      const opts = sorted.filter((f) => !combatOnly || f.types.includes('combat')).map((f) => {
        const miss = unmet(f, c);
        const taken = S.feats.includes(f.id) && cur !== f.id && !f.repeatable;
        return `<option value="${esc(f.id)}"${cur === f.id ? ' selected' : ''}${(miss.length || taken) && cur !== f.id ? ' disabled' : ''}>${esc(f.name.en)}${miss.length ? ' ✗' : ''}</option>`;
      }).join('');
      const f = D.featsById[cur];
      const miss = f ? unmet(f, c) : [];
      return `<div class="featrow"><label>${esc(lab)} <select data-feat="${i}"><option value="">Choose…</option>${opts}</select></label>
        ${f ? `<span class="muted">${esc(f.benefit)}</span>` : ''}${miss.length ? `<span class="why">Missing: ${esc(miss.join(', '))}</span>` : ''}</div>`;
    }).join('');
    const granted = c.grantedFeats.map((id) => `<li>${esc(D.featsById[id]?.name.en ?? id)} <span class="muted">(from the race)</span></li>`).join('');
    const prof = c.cls.proficiencies;
    $('feats').innerHTML = `${rows}${granted ? `<ul class="plain">${granted}</ul>` : ''}
      <p class="muted">Proficiencies: weapons ${esc(prof.weapons.join(', ') || 'none')}; armor ${esc(prof.armor.join(', ') || 'none')}; shields ${esc(prof.shields.join(', ') || 'none')}. Options marked ✗ miss a prerequisite.</p>`;
  }

  function renderOptions(c) {
    const box = $('optionsBox');
    if (S.cls === 'cleric') {
      box.hidden = false; $('optionsTitle').textContent = 'Domains';
      const doms = D.domains.domains;
      S.domains = [S.domains[0] || doms[0].id, S.domains[1] || doms[1].id];
      $('options').innerHTML = [0, 1].map((i) => `<label>Domain ${i + 1} <select data-dom="${i}">${doms.map((d) => `<option value="${esc(d.id)}"${S.domains[i] === d.id ? ' selected' : ''}${S.domains[1 - i] === d.id ? ' disabled' : ''}>${esc(d.name.en)}</option>`).join('')}</select></label>`).join('') +
        S.domains.map((id) => { const d = doms.find((x) => x.id === id); return `<h3 style="margin-top:12px">${nm(d)}</h3><ul class="plain">${d.powers.map((p) => `<li><b>${nm(p)}</b>${p.level ? ` <span class="tag">level ${esc(p.level)}</span>` : ''}<br><span class="muted">${esc(p.text ?? '')}</span></li>`).join('')}</ul><p class="muted">Domain spells: ${Object.entries(d.spells).map(([l, x]) => `${esc(l)}. ${esc(D.spellsById[x.id]?.name.en ?? x.id)}${x.limit ? ` (${esc(x.limit)})` : ''}`).join(' · ')}</p>`; }).join('');
    } else if (S.cls === 'wizard') {
      box.hidden = false; $('optionsTitle').textContent = 'Arcane school';
      const sch = D['arcane-schools'];
      if (!S.school) S.school = sch[0].id;
      const s = sch.find((x) => x.id === S.school) || sch[0];
      $('options').innerHTML = `<label>School <select data-school="1">${sch.map((x) => `<option value="${esc(x.id)}"${x.id === s.id ? ' selected' : ''}>${esc(x.name.en)}</option>`).join('')}</select></label>
        <ul class="plain" style="margin-top:8px">${(s.powers || []).map((p) => `<li><b>${nm(p)}</b>${p.level ? ` <span class="tag">level ${esc(p.level)}</span>` : ''}<br><span class="muted">${esc(p.text ?? '')}</span></li>`).join('')}</ul>`;
    } else box.hidden = true;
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
    const lines = per.map((n, i) => {
      const L = sp.minLevel + i;
      const list = D.spells.spells.filter((s) => s.levels[S.cls] === L);
      const full = list.filter((s) => s.detail === 'full');
      const extra = bonusSpells(am, L);
      return `<details><summary><b>Level ${L}</b>: ${n + extra} per day${extra ? ` (${n} + ${extra} bonus)` : ''}${known ? `, ${known[i] ?? 0} known` : ''}${S.cls === 'cleric' && L > 0 ? ' + 1 domain' : ''}${S.cls === 'wizard' && L > 0 ? ' + 1 school' : ''} <span class="muted">· ${list.length} spells, ${full.length} full</span></summary>
        ${list.map((s) => `<span class="tag${s.detail === 'full' ? ' full' : ''}" title="${esc(s.text ?? 'index only')}">${esc(s.name.en)}</span>`).join('')}</details>`;
    }).join('');
    $('spellsSheet').innerHTML = `<p class="muted">${esc(sp.type)} · ${esc(sp.mode)} · ${sp.ability.toUpperCase()} ${sign(am)} · caster level ${formula(sp.casterLevel, { level: c.lvl })} · save DC 10 + spell level ${sign(am)}</p>${lines || '<p class="muted">No spells at this level yet.</p>'}
      <p class="muted">Gold tags have full records; open the Spells tab for details.</p>`;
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
    const spent = Object.entries(S.ranks).reduce((s, [, v]) => s + v, 0);
    $('skillPoints').textContent = `Skill ranks: ${spent} of ${c.skillBudget} spent · at most ${c.maxRanks} per skill`;
    $('skillPoints').className = 'pts' + (spent > c.skillBudget ? ' bad' : '');
    const cs = new Set(c.cls.classSkills);
    $('skills').innerHTML = `<thead><tr><th>Skill</th><th class="num">Total</th><th>Ranks</th><th class="num">Ability</th><th class="num">Other</th></tr></thead><tbody>${D.skills.map((s) => {
      const r = S.ranks[s.id] || 0;
      const isCs = cs.has(s.id);
      const racial = c.always(s.id) + (S.feats.includes(`skill-focus:${s.id}`) ? (r >= 10 ? 6 : 3) : 0);
      const other = (isCs && r > 0 ? 3 : 0) + (s.armorCheckPenalty ? c.acp : 0) + racial;
      const total = r + c.m[s.ability] + other;
      const untrained = s.trainedOnly && r === 0;
      return `<tr><td>${isCs ? '<span class="cs" title="Class skill">◆</span> ' : ''}${nm(s)}${s.trainedOnly ? ' <span class="muted">(trained)</span>' : ''}</td>
        <td class="num">${untrained ? '—' : sign(total)}</td>
        <td><input class="ranks" type="number" min="0" max="${c.maxRanks}" value="${r}" data-rank="${esc(s.id)}" id="rank-${esc(s.id)}" aria-label="Ranks in ${nm(s)}"></td>
        <td class="num">${s.ability.toUpperCase()} ${sign(c.m[s.ability])}</td><td class="num">${other ? sign(other) : ''}</td></tr>`;
    }).join('')}</tbody>`;
  }

  // ---------------------------------------------------------------- explorers
  const match = (q, ...texts) => !q || texts.some((t) => String(t ?? '').toLowerCase().includes(q));
  function renderSpells() {
    const q = $('sq').value.trim().toLowerCase(), cl = $('scls').value, lv = $('slvl').value, full = $('sfull').value;
    const list = D.spells.spells.filter((s) => match(q, s.name.en, s.id, s.school) && (!cl || s.levels[cl] !== undefined)
      && (lv === '' || (cl ? s.levels[cl] === Number(lv) : Object.values(s.levels).includes(Number(lv)))) && (!full || s.detail === 'full'));
    $('scount').textContent = `${list.length} spells`;
    $('slist').innerHTML = list.slice(0, 300).map((s) => `<details><summary><b>${nm(s)}</b> <span class="muted">${esc(s.school)} · ${Object.entries(s.levels).map(([k, v]) => `${k} ${v}`).join(', ')}</span> ${s.detail === 'full' ? '<span class="tag full">full</span>' : ''}</summary>
      ${s.detail === 'full' ? `<p>${esc(s.text)}</p><div class="mini"><span>Casting: ${esc(s.castingTime)}</span><span>Components: ${esc(s.components.join(' '))}</span><span>Range: ${esc(s.range.type)}${s.range.hexes !== undefined ? ` (${esc(s.range.hexes)} hexes)` : ''}</span><span>Duration: ${esc(durationText(s.duration))}</span><span>Save: ${s.savingThrow ? esc(`${s.savingThrow.type} ${s.savingThrow.outcome}`) : 'none'}</span><span>Spell resistance: ${s.spellResistance ? 'yes' : 'no'}</span></div>
        <p class="muted">Effects: ${s.effects.map((e) => esc(JSON.stringify(e))).join('<br>')}</p>` : '<p class="muted">Index entry only: full record arrives with a later data block.</p>'}</details>`).join('') + (list.length > 300 ? '<p class="muted">Showing the first 300: refine the search.</p>' : '');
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
    const v = VIEWS.includes(location.hash.slice(1)) ? location.hash.slice(1) : 'sheet';
    for (const x of VIEWS) $('v-' + x).classList.toggle('on', x === v);
    for (const a of $('nav').querySelectorAll('a')) {
      if (a.getAttribute('href') === '#' + v) a.setAttribute('aria-current', 'page');
      else a.removeAttribute('aria-current');
    }
    ({ sheet: renderSheet, spells: renderSpells, monsters: renderMonsters, feats: renderFeatsList, conditions: renderConditions })[v]();
  }

  function bind() {
    $('name').addEventListener('input', (e) => { S.name = e.target.value; renderSheet(); });
    for (const [id, key, num] of [['race', 'race'], ['cls', 'cls'], ['level', 'level', true], ['align', 'align'], ['raceChoice', 'raceChoice'], ['favored', 'favored']]) {
      $(id).addEventListener('change', (e) => {
        S[key] = num ? Number(e.target.value) : e.target.value;
        if (key === 'cls') { S.feats = []; S.domains = []; S.school = ''; }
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
      if (t.dataset.inc) S.inc[t.dataset.inc] = t.value;
      else if (t.dataset.feat !== undefined) S.feats[Number(t.dataset.feat)] = t.value;
      else if (t.dataset.dom !== undefined) S.domains[Number(t.dataset.dom)] = t.value;
      else if (t.dataset.school) S.school = t.value;
      else if (t.dataset.rank) S.ranks[t.dataset.rank] = Math.max(0, Math.min(S.level, Number(t.value) || 0));
      else return;
      renderSheet();
    });
    for (const id of ['sq', 'scls', 'slvl', 'sfull']) $(id).addEventListener('input', renderSpells);
    for (const id of ['mq', 'mcr', 'mtype', 'mfull']) $(id).addEventListener('input', renderMonsters);
    for (const id of ['fq', 'ftype']) $(id).addEventListener('input', renderFeatsList);
    $('cq').addEventListener('input', renderConditions);
    addEventListener('hashchange', route);
  }

  function fillFilters() {
    const casters = D.classes.filter((c) => c.spells);
    options($('scls'), [{ v: '', t: 'Any class' }, ...casters.map((c) => ({ v: c.id, t: c.name.en }))], '');
    options($('slvl'), [{ v: '', t: 'Any level' }, ...Array.from({ length: 10 }, (_, i) => ({ v: i, t: `Level ${i}` }))], '');
    const crs = [...new Set(D.monsters.monsters.map((m) => m.cr))].sort((a, b) => crValue(a) - crValue(b));
    options($('mcr'), [{ v: '', t: 'Any CR' }, ...crs.map((c) => ({ v: c, t: `CR ${c}` }))], '');
    options($('mtype'), [{ v: '', t: 'Any type' }, ...[...new Set(D.monsters.monsters.map((m) => m.type))].sort().map((t) => ({ v: t, t }))], '');
    options($('ftype'), [{ v: '', t: 'Any type' }, ...[...new Set(D.feats.flatMap((f) => f.types))].sort().map((t) => ({ v: t, t }))], '');
  }

  async function start() {
    let loaded = 0;
    const out = await Promise.all(FILES.map(async (f) => {
      const res = await fetch(BASE + f + '.json');
      if (!res.ok) throw new Error(`${f}.json: ${res.status}`);
      const text = await res.text();
      loaded += text.length;
      $('loading').textContent = `Loading game data… ${(loaded / 1024).toFixed(0)} KB`;
      return [f, JSON.parse(text)];
    }));
    D = Object.fromEntries(out);
    Object.assign(D, {
      racesById: byId(D.races), classesById: byId(D.classes), featsById: byId(D.feats), equipById: byId(D.equipment),
      spellsById: byId(D.spells.spells), tacticsById: byId(D.tactics),
    });
    load();
    if (!D.racesById[S.race] || !D.classesById[S.cls]) S = fresh();
    $('loading').hidden = true;
    $('app').hidden = false;
    fillFilters();
    bind();
    route();
  }
  start().catch((err) => { $('loading').textContent = 'Could not load the game data: ' + err.message; });
}
