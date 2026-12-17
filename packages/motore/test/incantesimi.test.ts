import { test } from 'node:test';
import assert from 'node:assert/strict';
import { incantesimi, incantesimo, incantesimiGiocabili, interpreta, razze } from '../src/index.ts';

const PRIMITIVE = new Set(['modificatore', 'danno', 'cura', 'condizione', 'regola', 'pf-temporanei', 'immunita', 'danno-caratteristica']);

test('chierico e mago hanno incantesimi giocabili ai livelli 0-2 dell\'MVP', () => {
  for (const id of ['chierico', 'mago']) {
    for (let l = 0; l <= 2; l++) assert.ok(incantesimiGiocabili(id, l).length >= 5, `${id} livello ${l}`);
  }
});

test('le schede complete usano solo primitive note e dadi validi', () => {
  const complete = incantesimi.filter((i) => i.scheda === 'completa');
  assert.equal(complete.length, 64);
  for (const i of complete) {
    assert.ok(i.effetti && i.effetti.length > 0, i.id);
    for (const e of i.effetti) {
      assert.ok(PRIMITIVE.has(e.tipo), `${i.id}: ${e.tipo}`);
      if (typeof e.dadi === 'string') assert.doesNotThrow(() => interpreta(e.dadi as string), `${i.id}: ${e.dadi}`);
    }
  }
});

test('gli incantesimi citati dalle razze esistono nell\'indice', () => {
  type Tratto = { effetti?: { incantesimi?: string[] }[] };
  const citati = razze.flatMap((r) => ((r as unknown as { tratti: Tratto[] }).tratti ?? [])
    .flatMap((t) => t.effetti ?? []).flatMap((e) => e.incantesimi ?? []));
  assert.ok(citati.includes('dancing-lights'));
  for (const id of citati) assert.doesNotThrow(() => incantesimo(id), id);
  assert.equal(incantesimo('magic-missile').livelli.mago, 1);
});
