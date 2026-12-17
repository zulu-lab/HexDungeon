/** Regole di creazione del personaggio (docs/motore-e-dati.md, «Decisioni prese»). */
import { classe, regole, type IdCaratteristica } from './dati.ts';

export type Punteggi = Record<IdCaratteristica, number>;

export const modificatore = (punteggio: number): number => Math.floor((punteggio - 10) / 2);

/** Costo in punti di un insieme di punteggi (prima dei modificatori razziali). Errore se un punteggio è fuori limite. */
export function costoPointBuy(punteggi: Punteggi): number {
  const g = regole.caratteristiche.generazione;
  let totale = 0;
  for (const [id, valore] of Object.entries(punteggi)) {
    const costo = g.costi[String(valore)];
    if (costo === undefined || valore < g.punteggioMin || valore > g.punteggioMax) {
      throw new Error(`Punteggio fuori dal point buy: ${id} = ${valore}`);
    }
    totale += costo;
  }
  return totale;
}

export function pointBuyValido(punteggi: Punteggi): boolean {
  try {
    return costoPointBuy(punteggi) <= regole.caratteristiche.generazione.punti;
  } catch {
    return false;
  }
}

/** PF a un dato livello: massimo del dado al 1°, poi dadoVita/2 + 1 per livello, più Cos; minimo 1 per livello. */
export function puntiFerita(idClasse: string, livello: number, costituzione: number): number {
  const dv = classe(idClasse).dadoVita;
  const modCos = modificatore(costituzione);
  let pf = Math.max(1, dv + modCos);
  for (let l = 2; l <= livello; l++) pf += Math.max(1, dv / 2 + 1 + modCos);
  return pf;
}
