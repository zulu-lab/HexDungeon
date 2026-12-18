// Developer mode for the prototypes: the tools we use to test the game (practice arena, autopilot, seeds, test mode,
// hero codes, the narrator's facts, the data explorers) stay out of the player's sight. Open a page with ?dev=1 to
// turn it on (it is remembered in this browser) and with ?dev=0 to turn it off.
const KEY = 'nethrune-dev';
const asked = new URLSearchParams(location.search).get('dev');
if (asked !== null) {
  try { if (asked === '0') localStorage.removeItem(KEY); else localStorage.setItem(KEY, '1'); } catch { /* private mode */ }
}
const stored = () => { try { return localStorage.getItem(KEY) === '1'; } catch { return false; } };

/** Whether the developer tools are shown. */
export const DEV = asked !== null ? asked !== '0' : stored();

// elements marked class="dev-only" are hidden unless the page is in developer mode (CSS on html.dev)
document.documentElement.classList.toggle('dev', DEV);
if (!document.getElementById('dev-style')) {
  const style = document.createElement('style');
  style.id = 'dev-style';
  style.textContent = 'html:not(.dev) .dev-only{display:none!important}';
  document.head.append(style);
}

/** Removes the options marked dev-only from the selects of a page (a hidden option can still be chosen in some browsers). */
export function dropDevOptions(root = document) {
  if (!DEV) for (const o of root.querySelectorAll('option.dev-only')) o.remove();
}
