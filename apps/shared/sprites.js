// 8-bit pixel sprites shared by the temporary pages (sheet, map, combat screen), drawn as SVG rectangles.
// Every sprite is built from layers of text rows (one letter per pixel, '.' empty), then gets a dark outline and a
// shadow, so the art reads on any background. Heroes are put together from their class and their gear: the armor,
// the weapon (or the staff) and the shield they carry show on the sprite, and so do a cloak, a belt or an amulet.
const esc = (v) => String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

const OUTLINE = '#1b1410';

/** Paints layers on a canvas: each layer is { rows, pal, x, y }; a letter missing from the palette stays empty. */
function compose(w, h, layers) {
  const px = Array.from({ length: h }, () => Array(w).fill(null));
  for (const { rows, pal, x = 0, y = 0 } of layers) {
    rows.forEach((row, ry) => {
      [...row].forEach((ch, rx) => {
        const c = pal[ch];
        const X = x + rx, Y = y + ry;
        if (c && X >= 0 && Y >= 0 && X < w && Y < h) px[Y][X] = c;
      });
    });
  }
  return px;
}

/** The outline: every empty pixel next to a painted one (up, down, left, right) turns dark. */
function outline(px) {
  const h = px.length, w = px[0].length;
  const out = px.map((r) => [...r]);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    if (px[y][x]) continue;
    if ([[0, 1], [0, -1], [1, 0], [-1, 0]].some(([dx, dy]) => px[y + dy]?.[x + dx])) out[y][x] = OUTLINE;
  }
  return out;
}

/** Rectangles for a canvas, one per run of the same colour in a row (fewer nodes than one per pixel). */
function rects(px, dx = 0, dy = 0) {
  const out = [];
  px.forEach((row, y) => {
    for (let x = 0; x < row.length;) {
      const c = row[x];
      let n = 1;
      while (c && row[x + n] === c) n++;
      if (c) out.push(`<rect x="${x + dx}" y="${y + dy}" width="${n}" height="1" fill="${c}"/>`);
      x += n;
    }
  });
  return out.join('');
}

/** A drop shadow: the outlined shape again, one pixel down and right, in translucent black. */
const shadow = (px) => rects(px.map((r) => r.map((c) => (c ? '#0007' : null))), 1, 1);

// ---------------------------------------------------------------- heroes: a body dressed in its gear (18 x 20)

const W = 18, H = 20;
const SKIN = { s: '#e8b98f', S: '#c98f68', e: '#1b1410' };
const HAIR = { h: '#5a3a22', H: '#3f2816' };
const BOOTS = { b: '#5a3a22', B: '#3a2614' };

const HEAD = [
  '', '',
  '......hhhhhh......',
  '.....hhhhhhhh.....',
  '.....hsssssSh.....',
  '.....hsessesh.....',
  '......ssssSS......',
  '.......sSSs.......',
];
const BODY = [
  '', '', '', '', '', '', '', '',
  '.....TTTTTTTT.....',
  '....aTTTTTTtta....',
  '....aTTTTTTtta....',
  '....aTTTTTTtta....',
  '....sKKKKKKKKs....',
  '.....TTTTTTtt.....',
];
const LEGS = [
  '', '', '', '', '', '', '', '', '', '', '', '', '', '',
  '......LLLLll......',
  '......Ll..Ll......',
  '......Ll..Ll......',
  '......bB..bB......',
  '.....bbB..bbB.....',
];
const ROBE = [
  '', '', '', '', '', '', '', '', '', '', '', '', '', '',
  '.....TTTTTTtt.....',
  '.....TTTTTTtt.....',
  '.....TTTTTTtt.....',
  '.....tTTTTTtt.....',
  '......bB..bB......',
];
const CAPE = [
  '', '', '', '', '', '', '', '',
  '....RRRRRRRRRR....',
  '....RRRRRRRRRR....',
  '....RRRRRRRRRR....',
  '....RRRRRRRRRR....',
  '....RRRRRRRRRR....',
  '....RRRRRRRRRR....',
  '....RRRRRRRRrr....',
  '....RRRrRRRRrr....',
  '....RrRrRRrRrr....',
  '.....rRr..rRr.....',
];

// headgear, by class and armor
const HELMET = ['', '.......MMMM.......', '......MMMMMm......', '.....MMMMMMmm.....', '.....M..M...m.....', '.....M..M...m.....'];
const HOOD = ['', '.......CCCC.......', '......CCCCCC......', '.....CCCCCCcc.....', '.....C......c.....', '.....C......c.....', '.....CC....cc.....', '....CCCc..cCCC....'];
const HAT = ['..........H.......', '.........HHh......', '........HHHh......', '.....GGGGGGGG.....', '....HHHHHHHHHh....', '', '......BBBBBB......', '.......BBBB.......'];

// what the torso is made of: cloth by class, or the armor worn
const CLOTH = {
  fighter: { T: '#8a3b2a', t: '#6b2a1e', a: '#6b2a1e', K: '#3a2a1a', L: '#4b4f5a', l: '#383b44' },
  rogue: { T: '#3d4a3a', t: '#2c3629', a: '#2c3629', K: '#3a2a1a', L: '#2c2a26', l: '#1f1d1a' },
  cleric: { T: '#d9d2c0', t: '#b5ac97', a: '#b5ac97', K: '#c9a25a', L: '#4b4f5a', l: '#383b44' },
  wizard: { T: '#3653a8', t: '#26407f', a: '#26407f', K: '#c9a25a', L: '#2c2a26', l: '#1f1d1a' },
};
const ARMOR = {
  'leather-armor': { pal: { T: '#8a5a32', t: '#6b4325', a: '#6b4325', D: '#c9a06a' }, rows: ['', '', '', '', '', '', '', '', '.....tt....tt.....', '', '.......DDDD.......', '', '', '......D....D......'] },
  'studded-leather': { pal: { T: '#7a4e2c', t: '#5e3b20', a: '#5e3b20', G: '#e8c060' }, rows: ['', '', '', '', '', '', '', '', '', '.....G.G.G.G......', '', '......G.G.G.G.....', '', '.....G.G.G.G......'] },
  'hide-armor': { pal: { T: '#7a5a3a', t: '#5e4329', a: '#5e4329', F: '#c2a474' }, rows: ['', '', '', '', '', '', '', '', '.....FFFFFFFF.....', '....F........F....', '', '', '', '.....F.F.F.F.F....'] },
  'scale-mail': { pal: { T: '#9aa3ad', t: '#6f7782', a: '#6f7782', M: '#c3cad2', m: '#6f7782' }, rows: ['', '', '', '', '', '', '', '', '....mMMMMMMMMm....', '.....MtMtMtMt.....', '.....tMtMtMtM.....', '.....MtMtMtMt.....', '', '.....tMtMtMtM.....'] },
};
const MEDIUM = new Set(['hide-armor', 'scale-mail']);

// weapons in the right hand (the viewer's left), drawn over columns 0-5; the hand is at column 4, row 12
const METAL = { M: '#dfe3e8', m: '#9aa3ad', G: '#c9a25a', g: '#5a3a22', W: '#8a5a32', w: '#5e3a1e', X: '#e9e3d3', k: '#6f7782', C: '#7fd4ff', c: '#3a8fc8' };
const pad = (rows, at) => [...Array(at).fill(''), ...rows];
const grain = (n, col) => Array.from({ length: n }, (_, i) => `${'.'.repeat(col)}${i % 3 === 2 ? 'w' : 'W'}`);
const WEAPONS = {
  longsword: pad(['...M', '..Mm', '..Mm', '..Mm', '..Mm', '..Mm', '..Mm', '..Mm', '..Mm', '.GGGG', '..gg', '...G'], 2),
  'short-sword': pad(['...M', '..Mm', '..Mm', '..Mm', '..Mm', '.GGGG', '..gg', '...G'], 6),
  dagger: pad(['...M', '..Mm', '..Mm', '..GG', '..g'], 8),
  scimitar: pad(['M', 'Mm', '.Mm', '.Mm', '..Mm', '..Mm', '..Mm', '.GGGG', '..gg', '...G'], 4),
  rapier: pad(['...M', '...M', '...M', '...M', '...M', '...M', '...M', '...M', '...M', '..GmG', '..gg', '...G'], 2),
  greataxe: pad(['...W', 'MM.W', 'MMmW', 'MMmW', 'MM.W', ...grain(11, 3)], 1),
  'heavy-mace': pad(['..M.M', '..MMM', '.mMMMm', '..mMm', ...grain(7, 3)], 3),
  club: pad(['..WW', '..Ww', '..Ww', '..WW', '...W', '...w', '...W', '...W'], 5),
  quarterstaff: pad(['...k', ...grain(16, 3), '...k'], 1),
  javelin: pad(['...M', '..MMm', '...M', ...Array.from({ length: 13 }, (_, i) => (i % 2 ? '...w' : '...W'))], 0),
  shortbow: pad(['...W', '..WX', '.W.X', '.W.X', 'W..X', 'W..X', '.W.X', '.W.X', '..WX', '...W'], 5),
  longbow: pad(['...W', '..WX', '..WX', '.W.X', '.W.X', '.W.X', 'W..X', 'W..X', 'W..X', 'W..X', '.W.X', '.W.X', '.W.X', '..WX', '..WX', '...W'], 2),
  'light-crossbow': pad(['M', 'Mmmm', 'MWWWW', 'M..g', 'M'], 9),
  sling: pad(['..gg', '.g..g', '..gk'], 12),
};
const TWO_HANDED = new Set(['greataxe', 'quarterstaff', 'shortbow', 'longbow', 'light-crossbow']);

// shields on the left arm (the viewer's right), over columns 12-17
const WOOD = { W: '#9a6a3a', w: '#6e4826', m: '#5e6168', M: '#c3cad2', G: '#e8c060' };
const SHIELDS = {
  'light-wooden-shield': pad(['.wWw', 'wWwWw', 'WwMwW', 'wWwWw', '.wWw'], 9),
  'heavy-wooden-shield': pad(['mmmmm', 'mWwWm', 'mWwWm', 'mwMwm', 'mWwWm', 'mWwWm', '.mWm', '..m'], 8),
  'heavy-steel-shield': pad(['mmmmm', 'mMGMm', 'mGGGm', 'mMGMm', 'mMMMm', 'mMMMm', '.mMm', '..m'], 8),
};

// what each class carries when the page knows nothing of its gear (the kits of data/kits.json)
const DEFAULT_GEAR = {
  fighter: { weapon: 'longsword', armor: 'scale-mail', shield: 'heavy-wooden-shield' },
  rogue: { weapon: 'short-sword', armor: 'leather-armor', shield: null },
  cleric: { weapon: 'heavy-mace', armor: 'scale-mail', shield: 'heavy-wooden-shield' },
  wizard: { weapon: 'quarterstaff', armor: null, shield: null },
  barbarian: { weapon: 'greataxe', armor: 'hide-armor', shield: null },
  bard: { weapon: 'rapier', armor: 'studded-leather', shield: null },
  druid: { weapon: 'scimitar', armor: 'hide-armor', shield: 'light-wooden-shield' },
  monk: { weapon: 'quarterstaff', armor: null, shield: null },
  paladin: { weapon: 'longsword', armor: 'scale-mail', shield: 'heavy-steel-shield' },
  ranger: { weapon: 'longbow', armor: 'studded-leather', shield: null },
  sorcerer: { weapon: 'quarterstaff', armor: null, shield: null },
};
const LOOK = { barbarian: 'fighter', paladin: 'fighter', ranger: 'rogue', bard: 'rogue', monk: 'rogue', druid: 'cleric', sorcerer: 'wizard' };

/**
 * A hero's pixels: the class gives the cloth and the head (a rogue's hood, a wizard's hat), the gear what shows over
 * it. `gear` is { weapon, armor, shield, items }: base item ids, and the items carried (a +1 weapon or armor shines,
 * a cloak hangs behind, a belt or an amulet shows). Without gear the class kit is drawn.
 */
function heroPixels(clsId, gear) {
  const look = CLOTH[clsId] ? clsId : LOOK[clsId] ?? 'fighter';
  const g = gear ?? DEFAULT_GEAR[clsId] ?? DEFAULT_GEAR.fighter;
  const items = gear?.items ?? [];
  const has = (prefix) => items.some((i) => i.startsWith(prefix));
  const magicWeapon = items.some((i) => i === `plus-1-weapon:${g.weapon}`);
  const magicArmor = !!g.armor && items.some((i) => i === `plus-1-armor:${g.armor}`);
  const cloth = { ...CLOTH[look] };
  const armor = g.armor ? ARMOR[g.armor] : null;
  const torso = { ...cloth, ...(armor?.pal ?? {}), ...SKIN, ...BOOTS };
  if (has('belt-of-')) torso.K = '#c9a25a';
  const robe = !armor && (look === 'cleric' || look === 'wizard');
  const layers = [];
  if (has('cloak-of-')) layers.push({ rows: CAPE, pal: { R: '#8a2a3a', r: '#5e1c28' } });
  layers.push({ rows: robe ? ROBE : LEGS, pal: torso });
  layers.push({ rows: BODY, pal: torso });
  if (armor) layers.push({ rows: armor.rows, pal: armor.pal });
  // a cleric's holy symbol on the chest, a belt's buckle
  if (look === 'cleric') layers.push({ rows: ['', '', '', '', '', '', '', '', '', '........GG........', '.......GGGG.......', '........GG........'], pal: { G: '#e8c060' } });
  if (has('belt-of-')) layers.push({ rows: pad(['........MM........'], 12), pal: { M: '#e9e3d3' } });
  if (magicArmor) layers.push({ rows: pad(['......*...........', '', '...........*......'], 9), pal: { '*': '#fff6c0' } });
  layers.push({ rows: HEAD, pal: { ...SKIN, ...HAIR } });
  if (look === 'wizard') layers.push({ rows: HAT, pal: { H: cloth.T, h: cloth.t, G: '#c9a25a', B: '#e9e3d3' } });
  else if (look === 'rogue') layers.push({ rows: HOOD, pal: { C: cloth.T, c: cloth.t } });
  else if (g.armor && MEDIUM.has(g.armor)) layers.push({ rows: HELMET, pal: { M: '#c3cad2', m: '#6f7782' } });
  if (has('amulet-of-')) layers.push({ rows: pad(['........C.........'], 8), pal: { C: '#5ac8e8' } });
  const w = WEAPONS[g.weapon];
  if (w) {
    const pal = magicWeapon ? { ...METAL, M: '#e6f4ff', m: '#7fb8e8' } : METAL;
    layers.push({ rows: w, pal });
    // a caster's staff ends in a crystal
    if (g.weapon === 'quarterstaff' && look === 'wizard') layers.push({ rows: ['..CC', '..cC'], pal: METAL, y: 0 });
    if (magicWeapon) layers.push({ rows: pad(['.*'], (w.findIndex((r) => /M/.test(r)) + 1) || 2), pal: { '*': '#fff6c0' } });
  }
  const sh = g.shield && !TWO_HANDED.has(g.weapon) ? SHIELDS[g.shield] : null;
  if (sh) layers.push({ rows: sh, pal: WOOD, x: 12 });
  return outline(compose(W + 2, H + 1, layers.map((l) => ({ ...l, x: (l.x ?? 0) + 1, y: (l.y ?? 0) }))));
}

/** The pixel hero of a class, dressed in its gear when given (see heroPixels). */
export function sprite(clsId, gear) {
  const px = heroPixels(clsId, gear);
  return `<svg viewBox="-1 -1 ${W + 4} ${H + 3}" role="img" aria-label="Pixel portrait of the ${esc(clsId)}" shape-rendering="crispEdges">`
    + `<ellipse cx="${W / 2 + 1}" cy="${H - 0.2}" rx="6" ry="1" fill="#0006"/>${rects(px)}</svg>`;
}

/** The gear of a hero of the engine (or of a build): what sprite() draws. */
export const gearOf = (h) => ({ weapon: h.weapon ?? null, armor: h.armor ?? null, shield: h.shield ?? null, items: h.items ?? [] });

// ---------------------------------------------------------------- foes

// A 12 x 12 pixel creature, coloured by its type, for foes until each monster has its own sprite
const BEAST = ['....XXXX....', '..XXXXXXXX..', '.XXXXXXXXXxx', '.XEEXXXXEExx', 'XXEEXXXXEExx', 'XXXXXXXXXXxx', 'XXXXTTTTXXxx', 'XXXTTTTTTXxx',
  '.XXXXXXXXxx.', '.XX.XXXX.xx.', '.XX..XX..xx.', 'XX........xx'];
const TYPE_COLOURS = {
  humanoid: '#7a9a4a', undead: '#d9d2c0', animal: '#8a6a3a', vermin: '#7a4a8a', 'magical-beast': '#4a7a9a', aberration: '#9a4a6a',
  construct: '#8b8f99', dragon: '#b3261e', fey: '#6fbf9a', ooze: '#7cbf6a', outsider: '#c9502a', plant: '#4a8a3a', 'monstrous-humanoid': '#6a7a3a',
};
/** A colour a step darker, for the shaded side of a sprite. */
function darker(hex, f = 0.72) {
  const n = parseInt(hex.slice(1), 16);
  const c = [n >> 16, (n >> 8) & 255, n & 255].map((v) => Math.round(v * f).toString(16).padStart(2, '0'));
  return `#${c.join('')}`;
}
export function monsterSprite(type, label) {
  const body = TYPE_COLOURS[type] ?? '#9a7a5a';
  const px = outline(compose(14, 14, [{ rows: BEAST, pal: { X: body, x: darker(body), E: '#1b1410', T: '#efe3c8' }, x: 1, y: 1 }]));
  return `<svg viewBox="-1 -1 16 16" role="img" aria-label="${esc(label)}" shape-rendering="crispEdges"><ellipse cx="7" cy="13.6" rx="5.5" ry="0.9" fill="#0006"/>${rects(px)}</svg>`;
}

// ---------------------------------------------------------------- map icons (12 x 12, outlined, with a shadow)

const ICONS = {
  // a wooden chest: vertical planks, iron bands, a gold lock
  treasure: {
    rows: ['', '', '...WWWWWW...', '..WwWwWwWw..', '.mmmmmmmmmm.', '.WwWwGGwWwW.', '.WwWwGkwWwW.', '.wWwWwWwWwW.', '.mmmmmmmmmm.', '.WwWwWwWwWw.', '.wwwwwwwwww.'],
    pal: { W: '#a8733f', w: '#74492a', m: '#5e6168', G: '#e8c060', k: '#3a2614' },
  },
  // two crossed swords
  encounter: {
    rows: ['M..........M', 'Mm........mM', '.Mm......mM.', '..Mm....mM..', '...Mm..mM...', '....MmmM....', '.....mM.....', '....mMMm....', '..GGm..mGG..', '...Gg..gG...', '...gg..gg...', '..G......G..'],
    pal: { M: '#dfe3e8', m: '#8b939c', G: '#c9a25a', g: '#5a3a22' },
  },
  // a bear trap: steel jaws with teeth around a pressure plate
  trap: {
    rows: ['', '', 'M.M.M..M.M.M', 'MmMmM..MmMmM', 'Mm........mM', 'Mm..wWWw..mM', '.Mm.wGGw.mM.', '..MmmmmmmM..', '...k.kk.k...'],
    pal: { M: '#c3cad2', m: '#6f7782', w: '#5e3a1e', W: '#8a5a32', G: '#e8c060', k: '#4b4f5a' },
  },
  // a hooded stranger with a lantern
  'chance-encounter': {
    rows: ['....CCC.....', '...CCCCC....', '..CCssssC...', '..CCesesC...', '..CCCssCC...', '.CCCCCCCCC..', '.CcCCCCCcCm.', '.CcCCCCCcYYm', '.CcCCCCCcYY.', '.CcCCCCCcC..', 'CCcCCCCCcCC.', 'CCCCCCCCCCC.'],
    pal: { C: '#6b5a8a', c: '#4a3d62', s: '#c98f68', e: '#1b1410', Y: '#ffd66a', m: '#8b8f99' },
    glow: { cx: 10, cy: 8, r: 3.2, fill: '#ffd66a33' },
  },
  // rocks falling on a cracked floor
  mishap: {
    rows: ['......RR....', '.....RLRr...', '.....RRrr...', '..RR..rr..d.', '.RLRr.....d.', '.RRrr...Rr..', '..rr....rr..', '....d.......', 'FFFFFkFFFFFF', 'fFFFkkFFkFFf', 'fffkfffkkfff'],
    pal: { R: '#9a958c', L: '#d8d2c6', r: '#5e5a54', d: '#8a8070', F: '#7a6650', f: '#5a4a3a', k: '#1b1410' },
  },
  // steps going down into a stone arch
  stairs: {
    rows: ['...AAAAAA...', '..AkkkkkkA..', '.AkkkkkkkkA.', '.AkkkSSkkkA.', '.AkkksskkkA.', '.AkkSSSSkkA.', '.AkksssskkA.', '.AkSSSSSSkA.', '.Ak' + 's'.repeat(6) + 'kA.', '.ASSSSSSSSA.', '.AssssssssA.', 'AAAAAAAAAAAA'],
    pal: { A: '#7d7466', k: '#0f0c0a', S: '#c9bfa8', s: '#8a8070' },
  },
  // an unexplored room: a pixel question mark carved in stone
  unexplored: {
    rows: ['', '....QQQQ....', '...QQ..QQ...', '.......QQ...', '......QQ....', '.....QQ.....', '.....qq.....', '', '.....QQ.....', '.....qq.....'],
    pal: { Q: '#a89c86', q: '#6e6556' },
  },
};

/** A map icon by event type, or stairs, or unexplored: 12 x 12 pixels with an outline and a shadow. */
export function cellIcon(kind, label = kind) {
  const ic = ICONS[kind];
  if (!ic) return '';
  const px = outline(compose(14, 14, [{ rows: ic.rows, pal: ic.pal, x: 1, y: 1 }]));
  const glow = ic.glow ? `<circle cx="${ic.glow.cx + 1}" cy="${ic.glow.cy + 1}" r="${ic.glow.r}" fill="${ic.glow.fill}"/>` : '';
  return `<svg viewBox="0 0 15 15" role="img" aria-label="${esc(label)}" shape-rendering="crispEdges">${glow}${shadow(px)}${rects(px)}</svg>`;
}
