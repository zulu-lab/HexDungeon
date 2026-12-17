/**
 * Accesso tipizzato ai dati di gioco in dati/. I tipi coprono solo i campi che il motore usa:
 * si estendono quando una regola ne ha bisogno.
 */
import regoleJson from '../../../dati/personaggio/regole.json' with { type: 'json' };
import classiJson from '../../../dati/personaggio/classi.json' with { type: 'json' };
import razzeJson from '../../../dati/personaggio/razze.json' with { type: 'json' };
import incantesimiJson from '../../../dati/personaggio/incantesimi.json' with { type: 'json' };

export type IdCaratteristica = 'for' | 'des' | 'cos' | 'int' | 'sag' | 'car';
export type Nome = { en: string; it: string };

export interface Regole {
  caratteristiche: {
    generazione: { punti: number; punteggioMin: number; punteggioMax: number; costi: Record<string, number> };
    aumenti: { livelli: number[]; valore: number };
  };
  talenti: { livelli: number[] };
}

export interface RigaTabellaClasse {
  livello: number;
  bab: number[];
  tempra: number;
  riflessi: number;
  volonta: number;
  speciale: string[];
}

export interface Classe {
  id: string;
  nome: Nome;
  dadoVita: number;
  gradiAbilita: number;
  abilitaDiClasse: string[];
  tabella: RigaTabellaClasse[];
  fonte: string;
}

export interface Razza {
  id: string;
  nome: Nome;
  caratteristiche: Partial<Record<IdCaratteristica, number>>;
  taglia: string;
  velocita: number;
  fonte: string;
}

/** Effetto espresso con una primitiva (docs/motore-e-dati.md). I campi dipendono dal tipo. */
export interface Effetto {
  tipo: string;
  [campo: string]: unknown;
}

export interface Incantesimo {
  id: string;
  nome: { en: string; it: string | null };
  scuola: string;
  livelli: Record<string, number>;
  scheda: 'indice' | 'completa';
  fonte: string;
  /** Solo nelle schede complete: */
  lancio?: string;
  componenti?: string[];
  gittata?: { tipo: string; base?: number; perLivello?: number };
  durata?: { unita: string; valore?: number; perLivello?: boolean };
  tiroSalvezza?: { tipo: 'tempra' | 'riflessi' | 'volonta'; esito: string; innocuo?: boolean } | null;
  resistenzaIncantesimi?: boolean;
  effetti?: Effetto[];
  testo?: string;
}

export const regole = regoleJson as unknown as Regole;
export const classi = classiJson as unknown as Classe[];
export const razze = razzeJson as unknown as Razza[];
export const incantesimi = (incantesimiJson as unknown as { incantesimi: Incantesimo[] }).incantesimi;

/** Le 4 classi dell'MVP (docs/piano.md). */
export const CLASSI_MVP = ['guerriero', 'ladro', 'chierico', 'mago'] as const;
export const LIVELLO_MAX_MVP = 4;

export function classe(id: string): Classe {
  const c = classi.find((x) => x.id === id);
  if (!c) throw new Error(`Classe sconosciuta: ${id}`);
  return c;
}

export function razza(id: string): Razza {
  const r = razze.find((x) => x.id === id);
  if (!r) throw new Error(`Razza sconosciuta: ${id}`);
  return r;
}

export function incantesimo(id: string): Incantesimo {
  const i = incantesimi.find((x) => x.id === id);
  if (!i) throw new Error(`Incantesimo sconosciuto: ${id}`);
  return i;
}

/** Incantesimi con scheda completa che una classe può lanciare al livello di incantesimo dato. */
export function incantesimiGiocabili(idClasse: string, livello: number): Incantesimo[] {
  return incantesimi.filter((i) => i.scheda === 'completa' && i.livelli[idClasse] === livello);
}
