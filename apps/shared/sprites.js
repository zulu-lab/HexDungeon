// 8-bit pixel sprites shared by the temporary pages (sheet, map, combat screen): drawn as SVG rectangles.
const esc = (v) => String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

// 12 x 16 pixel heroes, one per MVP class; other classes borrow the fighter with a bronze armor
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
export function sprite(clsId) {
  const key = SPRITES[clsId] ? clsId : 'fighter';
  const pal = { ...PALETTES[key] };
  if (!SPRITES[clsId]) pal.A = '#8a6a3a';
  const rects = SPRITES[key].flatMap((row, y) => [...row].map((ch, x) => (pal[ch] ? `<rect x="${x}" y="${y}" width="1" height="1" fill="${pal[ch]}"/>` : '')));
  return `<svg viewBox="-1 -1 14 18" role="img" aria-label="Pixel portrait of the ${esc(clsId)}" shape-rendering="crispEdges"><ellipse cx="6" cy="16.3" rx="5" ry="0.8" fill="#0005"/>${rects.join('')}</svg>`;
}


// A 12 x 12 pixel creature, coloured by its type, for foes until each monster has its own sprite
const BEAST = ['....XXXX....', '..XXXXXXXX..', '.XXXXXXXXXX.', '.XEEXXXXEEX.', 'XXEEXXXXEEXX', 'XXXXXXXXXXXX', 'XXXXTTTTXXXX', 'XXXTTTTTTXXX',
  '.XXXXXXXXXX.', '.XX.XXXX.XX.', '.XX..XX..XX.', 'XX........XX'];
const TYPE_COLOURS = {
  humanoid: '#7a9a4a', undead: '#d9d2c0', animal: '#8a6a3a', vermin: '#7a4a8a', 'magical-beast': '#4a7a9a', aberration: '#9a4a6a',
  construct: '#8b8f99', dragon: '#b3261e', fey: '#6fbf9a', ooze: '#7cbf6a', outsider: '#c9502a', plant: '#4a8a3a', 'monstrous-humanoid': '#6a7a3a',
};
export function monsterSprite(type, label) {
  const body = TYPE_COLOURS[type] ?? '#9a7a5a';
  const pal = { X: body, E: '#1b1410', T: '#efe3c8' };
  const rects = BEAST.flatMap((row, y) => [...row].map((ch, x) => (pal[ch] ? `<rect x="${x}" y="${y}" width="1" height="1" fill="${pal[ch]}"/>` : '')));
  return `<svg viewBox="-1 -1 14 14" role="img" aria-label="${esc(label)}" shape-rendering="crispEdges"><ellipse cx="6" cy="12.3" rx="5" ry="0.8" fill="#0005"/>${rects.join('')}</svg>`;
}
