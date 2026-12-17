/**
 * Controllo delle risposte del narratore (docs/narratore.md): etichette, ordine, lunghezze, numeri delle regole.
 * Il server lo usa prima di mostrare il testo; nella settimana di test serve a contare gli errori.
 * Non giudica il tono né le invenzioni: quelle restano a una lettura umana.
 */

export const ETICHETTE = ['RECAP', 'SCENE', 'EVENT', 'COMPANION', 'MEMORY'] as const;
export type Etichetta = (typeof ETICHETTE)[number];

export const LIMITI_PAROLE: Partial<Record<Etichetta, number>> = { SCENE: 60, EVENT: 40, COMPANION: 20, MEMORY: 15 };

/** Sottoinsieme dei fatti che servono al controllo. */
export interface FattiNarratore {
  previous_event?: unknown;
  event?: { items?: string[] } | null;
  companion?: { speak?: boolean };
}

export interface ErroreNarratore {
  tipo: 'etichette' | 'lunghezza' | 'numeri';
  dettaglio: string;
}

export function dividiRisposta(testo: string): Map<Etichetta, string> | null {
  const parti = new Map<Etichetta, string>();
  let corrente: Etichetta | null = null;
  for (const riga of testo.split(/\r?\n/)) {
    const tag = /^\s*\[([A-Z]+)\]\s*$/.exec(riga)?.[1];
    if (tag !== undefined) {
      if (!(ETICHETTE as readonly string[]).includes(tag) || parti.has(tag as Etichetta)) return null;
      corrente = tag as Etichetta;
      parti.set(corrente, '');
    } else if (corrente) {
      parti.set(corrente, `${parti.get(corrente)}${riga}\n`.trimStart());
    } else if (riga.trim() !== '') {
      return null; // testo prima della prima etichetta
    }
  }
  for (const [k, v] of parti) parti.set(k, v.trim());
  return parti;
}

const contaParole = (s: string): number => s.split(/\s+/).filter(Boolean).length;

export function controllaRisposta(testo: string, fatti: FattiNarratore): ErroreNarratore[] {
  const errori: ErroreNarratore[] = [];
  const parti = dividiRisposta(testo);
  if (!parti) return [{ tipo: 'etichette', dettaglio: 'etichetta sconosciuta, ripetuta o testo fuori etichetta' }];

  const attese: Etichetta[] = ETICHETTE.filter(
    (e) =>
      (e !== 'RECAP' || fatti.previous_event != null) && (e !== 'COMPANION' || fatti.companion?.speak === true),
  );
  const trovate = [...parti.keys()];
  if (trovate.join() !== attese.join()) {
    errori.push({ tipo: 'etichette', dettaglio: `attese ${attese.join(', ')}; trovate ${trovate.join(', ')}` });
  }

  for (const [etichetta, contenuto] of parti) {
    const limite = LIMITI_PAROLE[etichetta];
    if (limite !== undefined && contaParole(contenuto) > limite) {
      errori.push({ tipo: 'lunghezza', dettaglio: `${etichetta}: ${contaParole(contenuto)} parole (max ${limite})` });
    }
    if (etichetta === 'MEMORY') continue; // contiene l'id della casella
    let senzaOggetti = contenuto;
    for (const oggetto of fatti.event?.items ?? []) senzaOggetti = senzaOggetti.split(oggetto).join('');
    if (/\d/.test(senzaOggetti)) errori.push({ tipo: 'numeri', dettaglio: `${etichetta}: contiene cifre` });
  }
  return errori;
}
