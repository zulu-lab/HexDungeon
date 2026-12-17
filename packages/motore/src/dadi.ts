/**
 * Dadi con seme: browser e server, con lo stesso seme, ottengono gli stessi tiri.
 * Ogni tiro restituisce anche i singoli dadi, perché i tiri sono sempre visibili al giocatore.
 */

/** Generatore pseudo-casuale deterministico (mulberry32). Restituisce numeri in [0, 1). */
export function creaRng(seme: number): () => number {
  let a = seme >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export interface Espressione {
  numero: number;
  facce: number;
  modificatore: number;
}

export interface Tiro {
  espressione: string;
  dadi: number[];
  modificatore: number;
  totale: number;
}

const FORMATO = /^\s*(?:(\d*)d(\d+)\s*)?([+-]\s*\d+|\d+)?\s*$/i;

/** Interpreta espressioni come "1d4+1", "2d6", "d20", "3", "1d8-1". */
export function interpreta(espressione: string): Espressione {
  const m = FORMATO.exec(espressione);
  const [, quanti, facce, mod] = m ?? [];
  if (!m || (facce === undefined && mod === undefined) || facce === '0' || quanti === '0') {
    throw new Error(`Espressione di dadi non valida: "${espressione}"`);
  }
  return {
    numero: facce === undefined ? 0 : quanti ? Number(quanti) : 1,
    facce: facce === undefined ? 0 : Number(facce),
    modificatore: mod === undefined ? 0 : Number(mod.replace(/\s+/g, '')),
  };
}

/** Tira un'espressione con il generatore dato. */
export function tira(espressione: string, rng: () => number): Tiro {
  const e = interpreta(espressione);
  const dadi = Array.from({ length: e.numero }, () => 1 + Math.floor(rng() * e.facce));
  const totale = dadi.reduce((s, d) => s + d, 0) + e.modificatore;
  return { espressione, dadi, modificatore: e.modificatore, totale };
}

/** Media di un'espressione (es. PF medi dei mostri: "1d10+1" → 6,5, arrotondata per difetto dal chiamante). */
export function media(espressione: string): number {
  const e = interpreta(espressione);
  return (e.numero * (e.facce + 1)) / 2 + e.modificatore;
}
