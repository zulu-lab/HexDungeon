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

/** A colour a step lighter (f > 1) or darker (f < 1); translucent colours keep their alpha. */
function tint(hex, f) {
  const n = parseInt(hex.slice(1, 7), 16);
  const c = [n >> 16, (n >> 8) & 255, n & 255].map((v) => Math.max(0, Math.min(255, Math.round(f > 1 ? v + (255 - v) * (f - 1) : v * f))).toString(16).padStart(2, '0'));
  return `#${c.join('')}${hex.slice(7)}`;
}
// a warm purple-brown for the deepest shadows, as pixel artists mix in instead of plain black
const DEEP = [0x1b, 0x10, 0x18];
/** A dark outline colour drawn from the colour it borders (a selective outline): never flat black. */
function inkOf(hex, f) {
  const n = parseInt(hex.slice(1, 7), 16);
  const c = [n >> 16, (n >> 8) & 255, n & 255].map((v, i) => Math.round(DEEP[i] + (v - DEEP[i]) * f).toString(16).padStart(2, '0'));
  return `#${c.join('')}`;
}

/**
 * Light and outline, the finish every sprite gets. The light comes from the top left: a painted pixel on the top or
 * left edge of its shape gets a highlight, one on the bottom or right edge a shade, so flat shapes gain volume (three
 * tones from one colour). Then the selective outline: each empty pixel next to the shape takes a deep tone of the
 * colour it touches, darker below and to the right, where the shadow falls.
 */
function outline(px, { light = true } = {}) {
  const h = px.length, w = px[0].length;
  const at = (x, y) => px[y]?.[x] ?? null;
  const lit = px.map((r) => [...r]);
  if (light) {
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const c = px[y][x];
      if (!c || c === OUTLINE || c.length > 7) continue; // the eyes' ink and translucent pixels stay as drawn
      const top = !at(x, y - 1), left = !at(x - 1, y), bottom = !at(x, y + 1), right = !at(x + 1, y);
      if ((top || left) && !(bottom && right)) lit[y][x] = tint(c, top && left ? 1.28 : 1.16);
      else if (bottom || right) lit[y][x] = tint(c, bottom && right ? 0.7 : 0.82);
    }
  }
  const out = lit.map((r) => [...r]);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    if (px[y][x]) continue;
    // the neighbour it borders: above or left means the outline is on the shadow side
    const above = at(x, y - 1), leftN = at(x - 1, y), below = at(x, y + 1), rightN = at(x + 1, y);
    const shadowSide = above || leftN;
    const n = above || leftN || below || rightN;
    if (n) out[y][x] = n === OUTLINE ? OUTLINE : inkOf(n, shadowSide ? 0.18 : 0.32);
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

// A 16 x 16 or 24 x 24 pixel sprite for each type of creature, with variants of shape and colour by creature (the id names
// them: a black dragon, a fire elemental, a goblin). B is the body colour of the variant; b (shade) and L (light)
// follow from it unless the variant gives them.
const FOE_DESIGNS = {
  humanoid: [
    '........................', '........BBBBBBB.........', '.......BBBBBBBBB........', 'BB....BBBBBBBBBBB....BB.',
    '.BBB.BBBBBBBBBBBBB.BBB..', '..BBBBBEEBBBBBEEBBBBB...', '...BBBBEkBBBBBEkBBBB....', '....BBBBBBBbbBBBBBB.....',
    '.....BBTBBBBBBBTBBB.....', '......BBkkkkkkkBB.......', '.......BBBBBBBBB........', '.....lllllllllllll......',
    '....BlllllDDlllllB...M..', '...BBlllllDDllllllB..M..', '...BB.lllllllllll.BB.M..', '...BB.KKKKKKKKKKK..BBgg.',
    '..BBB.lllllllllll...gB..', '......llll...llll.......', '......BBB.....BBB.......', '......BBB.....BBB.......',
    '......BBB.....BBB.......', '.....bbbb.....bbbb......', '....bbbbb.....bbbbb.....'],
  undead: ['', '.....BBBBBB.....', '....BBBBBBBB....', '....BkkBBkkB....', '....BkEBBkEB....', '....BBBbbBBB....', '.....bBbBbB.....', '......BBBB......',
    '....B.bBBb.B....', '...B.BbBBbB.B...', '...B.bBBBBb.B...', '..B...BbbB...B..', '......B..B......', '.....BB..BB.....', '.....B....B.....', '....BB....BB....'],
  skeleton: [
    '........................', '........BBBBBBB.........', '.......BBBBBBBBB........', '......BBBBBBBBBBB.......',
    '......BkkkBBBkkkB.......', '......BkEkBBBkEkB.......', '......BBBBBkBBBBB.......', '.......BBBBBBBBB........',
    '.......BkBkBkBkB.....M..', '........BBBBBBB......M..', '..........BBB........M..', '......BBBBBBBBBBB....M..',
    '.....B..BBBBBBB..B...M..', '.....B.BkkkBkkkB.B...M..', '....B...BBBBBBB...B..M..', '....B..BkkkBkkkB..B.DDD.',
    '...BB...BBBBBBB...BB.g..', '..........BBB...........', '........BBBBBBB.........', '........BB...BB.........',
    '........B.....B.........', '........B.....B.........', '.......BB.....BB........', '......BBB.....BBB.......'],
  // four-footed: a dog or wolf (the default), and the other body shapes of beasts
  animal: ['', '', '', '..B.B...........', '..BBBB..........', '.BBEBB.......b..', 'kBBBBBB......bb.', '..LLBBBBBBBBBBb.', '...LBBBBBBBBBB..', '...LBBBBBBBBBB..', '....LLLLBBBBBB..', '....bB.....bB...', '....bB.....bB...', '....bB.....bB...', '....bB.....bB...', '....kk.....kk...'],
  feline: ['', '', '', '', '..B.B.........B.', '.BBBBB........B.', '.BBEBB.......B..', '.kBBBB.......B..', '..LBBBBBBBBBBB..', '..LLBBBBBBBBBB..', '...LLLLLLBBBBB..', '...bB.....bB....', '...bB.....bB....', '...bB.....bB....', '..kk.....kk.....'],
  hoofed: ['', '...B............', '..BBB...........', '.BEBBb..........', 'BBBBBbb.........', 'kB.BBBbb........', '....BBBBBBBBBB..', '....BBBBBBBBBBbb', '....LBBBBBBBBBb.', '....LLLBBBBBBB.b', '....bB.....bB...', '....bB.....bB...', '....bB.....bB...', '....bB.....bB...', '....kk.....kk...'],
  unicorn: ['H...............', '.H.B............', '..BBB...........', '.BEBBb..........', 'BBBBBbb.........', 'kB.BBBbb........', '....BBBBBBBBBB..', '....BBBBBBBBBBbb', '....LBBBBBBBBBb.', '....LLLBBBBBBB.b', '....bB.....bB...', '....bB.....bB...', '....bB.....bB...', '....bB.....bB...', '....kk.....kk...'],
  pegasus: ['', '...B............', '..BBB...........', '.BEBBb....WW....', 'BBBBBbb.WWWw....', 'kB.BBBbWWWw.....', '....BBBWWwBBBB..', '....BBBBBBBBBBbb', '....LBBBBBBBBBb.', '....LLLBBBBBBB.b', '....bB.....bB...', '....bB.....bB...', '....bB.....bB...', '....bB.....bB...', '....kk.....kk...'],
  bovine: ['', '', '', 'H...............', '.H.BB...........', '..BBBBBBBBBB....', '.BEBBBBBBBBBBB..', 'BBBBBBBBBBBBBBb.', 'kBBBBBBBBBBBBB.b', '.BLLBBBBBBBBBB..', '..LLLLBBBBBBBB..', '...bBB....bBB...', '...bBB....bBB...', '...bB......bB...', '...kk......kk...'],
  boar: ['', '', '', '', '...BB...........', '..BBBBBBBBBB....', '.BEBBBBBBBBBBB..', 'BBBBBBBBBBBBBBbb', 'kTBBBBBBBBBBBB.b', '.BLLBBBBBBBBBB..', '..LLLLBBBBBBBB..', '...bBB....bBB...', '...bBB....bBB...', '...bB......bB...', '...kk......kk...'],
  rhino: ['', '', '', '', '...BB...........', 'H.BBBBBBBBBB....', 'HBEBBBBBBBBBBB..', 'BBBBBBBBBBBBBBb.', 'kBBBBBBBBBBBBB.b', '.BLLBBBBBBBBBB..', '..LLLLBBBBBBBB..', '...bBB....bBB...', '...bBB....bBB...', '...bB......bB...', '...kk......kk...'],
  bear: ['', '', '', '', '..BB............', '.BBBB...........', '.BEBBBBBBBBB....', 'kBBBBBBBBBBBBB..', '.BBBBBBBBBBBBBB.', '..LBBBBBBBBBBBB.', '..LLBBBBBBBBBBB.', '..LLLLBBBBBBBBB.', '..bBBB....bBBB..', '..bBBB....bBBB..', '..kkkk....kkkk..'],
  owlbear: ['', '', '', '', '.L..L...........', '.LBBL...........', '.LEBLBBBBBBB....', 'YYBBBBBBBBBBBB..', '.BBBBBBBBBBBBBB.', '..LBBBBBBBBBBBB.', '..LLBBBBBBBBBBB.', '..LLLLBBBBBBBBB.', '..bBBB....bBBB..', '..bBBB....bBBB..', '..kkkk....kkkk..'],
  reptile: ['', '', '', '', '', '', '', '', '', '..BBB...........', '.BBEBB..........', 'kBBBBBBBBBBB....', '.TLBBBBBBBBBBB..', '..LLLLLLLBBBBBBB', '..bB....bB....bb', '.bB....bB.......'],
  frog: ['', '', '', '', '', '', '', '...BB...........', '..BEBB..........', '.BBBBBBBB.......', 'kBBBBBBBBBB.....', '.LLLBBBBBBBB....', '..LLLLBBBBBBB...', '..bB..BBBBBBBB..', '.bB..BB....BBB..', '.kk.kkk...kkk...'],
  ape: ['', '', '....BBBB........', '...BBBBBB.......', '...BLELBB.......', '...BLLLLBBBB....', '..BBBLLBBBBBBB..', '.BBBBBBBBBBBBBB.', '.BB.BBBBBBBBBBB.', '.BB..BBBBBBBBB..', '.BB..BBBBBBBB...', '.BB..bBB..bBB...', '.BB..bB....bB...', '.kk..bB....bB...', '.....kk....kk...'],
  rodent: ['', '', '', '', '', '', '', '', '', '..B.............', '.BBB............', 'BEBBBBBBBBB.....', 'kBBBBBBBBBBB....', '.LLLBBBBBBBBSS..', '..bB....bB...SS.', '.kk....kk.......'],
  raptor: ['', '', '.BBBB...........', 'BBEBBB..........', 'kTTBBBB.........', '....BBB.........', '....BBBB........', '...CBBBBBBBBBBB.', '....LBBBBBBBBBBB', '.....LLBBB......', '......BBbB......', '......Bb.bB.....', '.....Bb...bB....', '....CC....CC....'],
  hydra: ['', '.BB..BB.........', 'BEB.BEB..BB.....', 'kB..kB..BEB.....', '.B...B..kB......', '.BB..B...B......', '..B..BB..B......', '..BB..B.BB......', '...BBBBBB.......', '...BBBBBBBBB....', '..BBBBBBBBBBBB..', '..LLLLBBBBBBBBB.', '...bB....bB...BB', '..bB....bB......', '.kk....kk.......'],
  bird: ['', '', '', '', 'B..............B', 'BB....BBBB....BB', 'BBB..BBBBBB..BBB', '.BBBBBEBBEBBBBB.', '..BBBBBYYBBBBB..', '...BBBBBBBBBB...', '....BBLLLLBB....',
    '.....BLLLLB.....', '......BBBB......', '......Y..Y......'],
  fish: ['', '', '', '', '', '', '.....BBBBB....BB', '...BBBBBBBBB.BBB', '.BBEBBBBBBBBBBB.', 'BBBBBLLLLBBBBB..', '.TBBLLLLLLBBBBB.', '...BBLLLLBBB.BBB', '.....BBBB.....BB'],
  snake: ['', '', '', '', '.......BBB......', '......BEBBB.....', '......BBBBq.....', '.......BBB......', '........BB......', '.......BBB......', '....BBBBB.......',
    '...BBLLLBBBB....', '..BBBBBBBBLBB...', '.BBLLLLBBBBBBB..', '.BBBBBBBBBBBBBB.', '..bbbbbbbbbbbb..'],
  vermin: ['', '', '', '', '', 'B.B..BBBBBB..B.B', '.B.BBEBBBBEBB.B.', '..BBBBEBBEBBBB..', 'BBB.BBBBBBBB.BBB', '...BBBBBBBBBB...', 'BB.BbBBBBBBbB.BB',
    '.B..BBBLLBBB..B.', 'B....BBBBBB....B', '.....BBBBBB.....', '......BBBB......'],
  outsider: ['', '....H......H....', '....HB....BH....', '.....BBBBBB.....', '....BEBBBBEB....', '....BBBBBBBB....', '.....BTTTTB.....', 'WW....BBBB....WW',
    'WWW.BBBBBBBB.WWW', '.WWBBBBBBBBBBWW.', '..WBBBbBBbBBBW..', '....BBBBBBBB....', '.....BB..BB...BB', '.....BB..BB..BB.', '....HHH..HHHBB..'],
  elemental: ['', '.......LL.......', '......LBBL......', '.....LBBBBL.....', '....LBEBBEBL....', '....BBBBBBBB....', '...LBBbBBbBBL...', '..LBBBBBBBBBBL..',
    '.LBBB.BBBB.BBBL.', '.BBB..BBBB..BBB.', '.LB...BBBB...BL.', '......BbbB......', '.....LBBBBL.....', '....LBB..BBL....', '...LLL....LLL...'],
  'magical-beast': ['', '', '.........W......', '........WWW.....', '.BB....WWwWW....', 'BBBB..WWwWWW....', 'YEBBB.WwWWW.....', 'YBBBBBBWWBBBB...', '.BBLLBBBBBBBBB.b', '..BLLLBBBBBBBBbb', '..BLLLBBBBBBBB..', '..BB.BB...BB.BB.', '..BB.BB...BB.BB.', '.CCC.CCC..CC.CC.'],
  dragon: [
    '...............w........', '...............ww.......', '..H...........wwwwwwww..', '..HH..........wwWwWWWWww',
    '...HHBB......WwWwWwWW...', '...BBBBBB....wWWwWWw....', '..BBBBEBBB..wWWWwWWWw...', 'BBBBBBBBBB..wWWWwWWWWw..',
    'kTkTkkBBBB.WwWWWwWWWWWw.', '.BBBBBBBB..wWWWWwWWW...w', '......BBBBwWWWWWwW......', '......BBBBB.WWWWWw......',
    '.....BLLLBBB...WWw......', '....BBllllBBB....w......', '...BBBLLLLLBBB..........', '..CBB.lllllBBBB.........',
    '..C...BLLLLLBBBB........', '......BlllllBBBBB...BBB.', '.......BBBBBBBBBBB.BB..B', '......BBBBB..BBBBBBB....',
    '......BBBB....BBBBB.....', '.....BBBB.....BBB.......', '.....BBB......BBBB......', '....CCCC.....CCCCC......'],
  'monstrous-humanoid': ['', '..H..........H..', '..HH.BBBBBB.HH..', '...HHBBBBBBHH...', '.....BEBBEBB....', '.....BBBBBBB....', '.....BBNNBBB....', '...BBBBBBBBBBB..',
    '..BBBBBBBBBBBBB.', '..BB.BBBBBBB.BBM', '..BB.BBBBBBB.BBM', '..LL.KKKKKKK.LLM', '.....FFFFFFF..g.', '.....BBB.BBB..g.', '.....BBB.BBB....', '.....HHH.HHH....'],
  aberration: ['', '', '.....BBBBBB.....', '...BBBBBBBBBB...', '..BBBBWWWWBBBB..', '.BBBBWWEEWWBBBB.', '.BBBBWWEEWWBBBB.', '.BBBBBWWWWBBBBB.', '.BBBBBBBBBBBBBB.',
    '..BTTTTTTTTTTB..', '...BBBBBBBBBB...', '.B..B..BB..B..B.', 'B..B..B..B..B..B', '.B..B..BB..B..B.', 'B....B....B....B'],
  plant: ['', '......PPPP......', '.....PPYYPP.....', '.....PYEEYP.....', '......PPPP......', '.......BB.......', '.LL....BB....LL.', '..LLL..BB..LLL..',
    '...LLLLBBLLLL...', '.......BB.......', '..L....BB....L..', '...LL..BB..LL...', '.....LBBBBL.....', '....RRRRRRRR....', '...R.R.RR.R.R...', '..R..R....R..R..'],
  fey: ['', '', '.WW..........WW.', 'WWWW...HH...WWWW', 'WWwWW.HHHH.WWwWW', 'WWWWW.SSSS.WWWWW', '.WWWW.SESE.WWWW.', '..WWW..SS..WWW..', '...WWWBBBBWWW...',
    '..WWW.BBBB.WWW..', '.WWW..BBBB..WWW.', '......BBBB......', '.....BBBBBB.....', '......S..S......', '......S..S......'],
  construct: ['', '.....BBBBBB.....', '.....BEBBEB.....', '.....BBBBBB.....', '......bbbb......', '..BBBBBBBBBBBB..', '.BBBbBBBBBBbBBB.', '.BBB.BRBBRB.BBB.',
    '.BBB.BBBBBB.BBB.', '.bbb.BBBBBB.bbb.', '.BBB.bbbbbb.BBB.', '.....BBB.BBB....', '.....BBB.BBB....', '.....bbb.bbb....', '....BBBB.BBBB...'],
  ooze: ['', '', '', '', '', '', '......BBBB......', '....BBBBBBBB....', '...BBLBBBBBBB...', '..BBLLBBBBoBBB..', '.BBBBBBBBBBBBBB.',
    '.BBBoBBBBBBBBBB.', 'BBBBBBBBBBBBoBBB', 'BBBoBBBBBBBBBBBB', '.bbbbbbbbbbbbbb.'],
  cube: ['', '', '..LLLLLLLLLLLL..', '..LBBBBBBBBBBL..', '..LBBoBBBBBBBL..', '..LBBBBBBkBBBL..', '..LBBBBBBBBBBL..', '..LBkBBBBBBoBL..', '..LBBBBBBBBBBL..',
    '..LBBBBoBBBBBL..', '..LBBBBBBBBBBL..', '..LBBBBBBBkBBL..', '..LBoBBBBBBBBL..', '..LBBBBBBBBBBL..', '..bbbbbbbbbbbb..'],
};
// fixed colours shared by the designs (a variant can change them)
const FOE_FIXED = { E: '#ffdf4a', T: '#efe3c8', k: '#1b1410', M: '#c3cad2', g: '#5a3a22', K: '#3a2a1a', D: '#5a3a22', l: '#7a5a3a', H: '#e9e3d3',
  W: '#5a2a3a', Y: '#e8b04a', q: '#d83a3a', C: '#efe3c8', N: '#e8c060', F: '#6b4a2a', P: '#d85a8a', R: '#6b4a2a', S: '#e8b98f', o: '#ffffff88' };
const TYPE_BODY = {
  humanoid: '#7a9a4a', undead: '#d9d2c0', animal: '#8a6a3a', vermin: '#4a3a4a', 'magical-beast': '#4a7a9a', aberration: '#8a4a6a', construct: '#8b8f99',
  dragon: '#b3261e', fey: '#6fbf9a', ooze: '#7cbf6a', outsider: '#b83a2a', plant: '#3a7a3a', 'monstrous-humanoid': '#8a5a3a',
};
// variants by words in the creature's id: [pattern, design or null, colours]
const FOE_VARIANTS = {
  humanoid: [[/kobold/, null, { B: '#b0603a' }], [/hobgoblin/, null, { B: '#c87a3a' }], [/goblin/, null, { B: '#7a9a4a' }], [/orc/, null, { B: '#6a8a5a' }],
    [/gnoll/, null, { B: '#b09a62' }], [/drow/, null, { B: '#4a4060', E: '#e85a5a' }], [/duergar|svirfneblin/, null, { B: '#8a8a8a', E: '#ff6a3a' }],
    [/lizard|troglodyte|boggard/, null, { B: '#4a8a5a' }], [/bugbear/, null, { B: '#8a5a3a' }], [/troll/, null, { B: '#5a7a4a' }], [/ogre|cyclops/, null, { B: '#b0905a' }], [/were/, null, { B: '#8a7a6a', E: '#e85a5a' }], [/merfolk|tengu/, null, { B: '#4a7aa8' }], [/./, null, { B: '#c98f68' }]],
  undead: [[/skelet/, 'skeleton', { E: '#e85a5a' }], [/zombie|ghoul|ghast/, null, { B: '#9aaa7a', E: '#e85a5a' }], [/mummy/, null, { B: '#d8cfa8', E: '#5ac8e8' }], [/wight/, null, { B: '#a8aab8', E: '#5ac8e8' }],
    [/shadow|wraith/, null, { B: '#3a3550', E: '#e85a5a' }], [/./, null, { E: '#e85a5a' }]],
  animal: [[/bat/, 'bird', { B: '#3a3040', Y: '#e9e3d3' }], [/raven/, 'bird', { B: '#2a2a34' }], [/owl/, 'bird', { B: '#8a6a4a' }], [/hawk|eagle/, 'bird', { B: '#7a5a3a' }],
    [/pteranodon/, 'bird', { B: '#a8785a', Y: '#e8b04a' }], [/deinonychus/, 'raptor', { B: '#7a8a4a' }],
    [/viper|snake|constrictor/, 'snake', { B: '#5a8a3a' }], [/dolphin|orca/, 'fish', { B: '#5a7a9a' }], [/shark/, 'fish', { B: '#7a8a9a' }],
    [/eel|moray/, 'fish', { B: '#6a7a3a' }], [/octopus|squid/, 'aberration', { B: '#b0605a', W: '#efe3c8' }],
    [/rat\b|rat-/, 'rodent', { B: '#7a7268', E: '#e85a5a', S: '#d89a8a' }], [/weasel/, 'rodent', { B: '#9a6a3a', S: '#7a5a3a' }], [/wolverine/, 'rodent', { B: '#5a3a2a', L: '#c8a87a', S: '#3a2a1a' }],
    [/wolf|dog|hyena/, null, { B: '#8a8478' }], [/bear/, 'bear', { B: '#6a4a2a' }], [/boar/, 'boar', { B: '#6a4a3a' }], [/rhino/, 'rhino', { B: '#8a8a8a' }],
    [/aurochs|bison/, 'bovine', { B: '#5a3a2a' }], [/horse|pony/, 'hoofed', { B: '#8a5a3a' }], [/lizard|crocodile/, 'reptile', { B: '#5a8a3a' }],
    [/cat|leopard|lion|tiger|cheetah/, 'feline', { B: '#c8963a' }], [/toad|frog/, 'frog', { B: '#6a8a3a' }], [/ape|monkey|gorilla/, 'ape', { B: '#5a4a3a', L: '#a8887a' }]],
  vermin: [[/beetle/, null, { B: '#8a3a2a', E: '#ffb04a' }], [/centipede/, null, { B: '#b0602a' }], [/scorpion/, null, { B: '#b09060' }], [/ant\b|giant-ant/, null, { B: '#9a2a1a' }],
    [/wasp/, null, { B: '#c8a02a', L: '#1b1410' }], [/leech/, null, { B: '#3a4a2a' }], [/crab/, null, { B: '#c8502a' }], [/mantis/, null, { B: '#5a9a3a' }]],
  outsider: [[/fire-elemental/, 'elemental', { B: '#e8702a', L: '#ffd66a', E: '#fff6c0' }], [/water-elemental/, 'elemental', { B: '#3a7ac8', L: '#9ad8ff', E: '#e9f6ff' }],
    [/air-elemental/, 'elemental', { B: '#b8c8d8', L: '#f0f6ff', E: '#3a6ac8' }], [/earth-elemental/, 'elemental', { B: '#7a5a3a', L: '#a8885a', E: '#ffd66a' }],
    [/archon/, 'elemental', { B: '#e8c060', L: '#fff6c0', E: '#ffffff' }], [/aasimar/, null, { B: '#e8d8b8', W: '#e9e3d3', H: '#e8c060' }],
    [/fire-mephit|magma/, null, { B: '#e8702a', E: '#fff6c0' }], [/water-mephit|ooze-mephit/, null, { B: '#3a7ac8' }], [/air-mephit|ice|steam/, null, { B: '#b8c8d8', E: '#3a6ac8' }],
    [/earth-mephit|dust|salt/, null, { B: '#9a7a5a' }], [/lemure/, null, { B: '#c87a7a' }], [/quasit|dretch/, null, { B: '#6a8a4a' }], [/hound/, null, { B: '#6a1a1a', E: '#ff8a2a' }]],
  'magical-beast': [[/stirge/, 'bird', { B: '#9a3a3a' }], [/phase-spider/, 'vermin', { B: '#5a4a9a', E: '#9ad8ff' }], [/ankheg/, 'vermin', { B: '#8a6a3a' }],
    [/winter-wolf/, 'animal', { B: '#d8e0e8', E: '#5ac8e8' }], [/shocker-lizard/, 'reptile', { B: '#4a7ac8', E: '#fff6c0' }], [/darkmantle/, 'aberration', { B: '#3a3040' }],
    [/manticore/, null, { B: '#b0703a' }], [/worg/, 'animal', { B: '#5a5a5a', E: '#e85a5a' }], [/owlbear/, 'owlbear', { B: '#7a5a3a', L: '#c8a87a' }],
    [/hydra/, 'hydra', { B: '#4a8a4a' }], [/basilisk/, 'reptile', { B: '#4a7a4a', E: '#e85a5a' }], [/cockatrice/, 'bird', { B: '#c8a86a', Y: '#d83a3a' }], [/griffon|giant-eagle/, null, { B: '#c8963a' }], [/unicorn/, 'unicorn', { B: '#e9e3d3', H: '#e8c060' }], [/pegasus/, 'pegasus', { B: '#e9e3d3', W: '#d8e0e8' }]],
  dragon: [[/black/, null, { B: '#3a3a44' }], [/blue/, null, { B: '#3a6ac8' }], [/green/, null, { B: '#3a8a4a' }], [/white/, null, { B: '#d8e0e8', W: '#a8b8c8' }],
    [/brass/, null, { B: '#c8a040' }], [/bronze/, null, { B: '#a8743a' }], [/copper/, null, { B: '#c86a3a' }], [/pseudo/, null, { B: '#8a5ac8' }]],
  'monstrous-humanoid': [[/gargoyle/, null, { B: '#8a8a8a' }], [/sahuagin|skum/, null, { B: '#3a7a6a' }], [/yeti/, null, { B: '#e9e3d3' }], [/hag/, null, { B: '#5a8a4a' }], [/morlock/, null, { B: '#c8b8a8' }]],
  aberration: [[/mimic/, null, { B: '#a8733f', W: '#efe3c8' }], [/rust/, null, { B: '#b0602a' }], [/otyugh/, null, { B: '#7a6a4a' }], [/cloaker/, null, { B: '#2a2a34' }]],
  plant: [[/violet/, null, { P: '#8a4ac8' }], [/musk/, null, { P: '#e8c060' }], [/basidirond/, null, { B: '#8a7a5a', P: '#c8b89a' }]],
  fey: [[/pixie|mite/, null, { W: '#9ad8ff', w: '#5ab0e8', B: '#3a7ac8' }], [/dryad/, null, { W: '#7ac85a', w: '#4a8a3a', B: '#4a8a3a' }], [/satyr/, null, { W: '#c8a87a', w: '#8a6a4a', B: '#7a5a3a' }]],
  ooze: [[/gelatinous/, 'cube', { B: '#7cd8c888', L: '#b8f0e8', b: '#3a8a7a' }], [/gray/, null, { B: '#8a8a8a' }], [/ochre/, null, { B: '#c8902a' }]],
  construct: [[/iron/, null, { B: '#6a6a74' }], [/homunculus/, null, { B: '#8a6a5a' }], [/animated/, null, { B: '#a8733f' }]],
};
/** The design and the colours of a creature: its type's sprite, or the variant its id names. */
export function foeLook(type, id = '') {
  const variant = (FOE_VARIANTS[type] ?? []).find(([re]) => re.test(id));
  const design = variant?.[1] ?? (FOE_DESIGNS[type] ? type : 'humanoid');
  const colours = { ...FOE_FIXED, B: TYPE_BODY[type] ?? '#9a7a5a', ...(variant?.[2] ?? {}) };
  colours.b ??= tint(colours.B, 0.7);
  colours.L ??= tint(colours.B, 1.35);
  // wings follow the body: a dragon's membrane is a darker tone of its scales, a beast's feathers a lighter one
  if (!variant?.[2]?.W && (design === 'dragon' || design === 'magical-beast')) colours.W = tint(colours.B, design === 'dragon' ? 0.62 : 1.3);
  colours.w ??= tint(colours.W, 0.7);
  // a dragon's belly plates: bands of a darker tone of its light scales
  if (design === 'dragon' && !variant?.[2]?.l) colours.l = tint(colours.L, 0.82);
  return { design, colours };
}
/** A creature's pixel sprite (16 or 24 pixels square, outlined): one design per type, with shapes and colours by creature. */
export function monsterSprite(type, label, id = '') {
  const { design, colours } = foeLook(type, id);
  const rows = FOE_DESIGNS[design];
  // a design is 16 or 24 pixels square (the detailed ones); the feet stand on the bottom row
  const n = Math.max(16, ...rows.map((r) => r.length));
  const top = n - rows.length;
  const px = outline(compose(n + 2, n + 2, [{ rows, pal: colours, x: 1, y: 1 + top }]));
  return `<svg viewBox="-1 -1 ${n + 4} ${n + 4}" role="img" aria-label="${esc(label)}" shape-rendering="crispEdges"><ellipse cx="${n / 2 + 1}" cy="${n + 1.4}" rx="${n * 0.44}" ry="${n / 16 + 0.1}" fill="#0006"/>${rects(px)}</svg>`;
}
/** The designs, for checks on the art: all the rows of a design have one width (16 or 24), and it is no taller. */
export const FOE_DESIGN_ROWS = FOE_DESIGNS;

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
