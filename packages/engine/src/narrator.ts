/**
 * Checks on narrator replies (docs/narratore.md): tags, order, lengths, rule numbers.
 * The server runs it before showing the text; during the prompt test week it counts errors.
 * It does not judge tone or invented details: those still need a human read.
 */

export const TAGS = ['RECAP', 'SCENE', 'EVENT', 'COMPANION', 'MEMORY'] as const;
export type Tag = (typeof TAGS)[number];

export const WORD_LIMITS: Partial<Record<Tag, number>> = { SCENE: 60, EVENT: 40, COMPANION: 20, MEMORY: 15 };

/** The subset of the FACTS object the check needs. */
export interface NarratorFacts {
  previous_event?: unknown;
  event?: { items?: string[] } | null;
  companion?: { speak?: boolean };
}

export interface NarratorError {
  kind: 'tags' | 'length' | 'numbers';
  detail: string;
}

export function splitReply(text: string): Map<Tag, string> | null {
  const parts = new Map<Tag, string>();
  let current: Tag | null = null;
  for (const line of text.split(/\r?\n/)) {
    const tag = /^\s*\[([A-Z]+)\]\s*$/.exec(line)?.[1];
    if (tag !== undefined) {
      if (!(TAGS as readonly string[]).includes(tag) || parts.has(tag as Tag)) return null;
      current = tag as Tag;
      parts.set(current, '');
    } else if (current) {
      parts.set(current, `${parts.get(current)}${line}\n`.trimStart());
    } else if (line.trim() !== '') {
      return null; // text before the first tag
    }
  }
  for (const [k, v] of parts) parts.set(k, v.trim());
  return parts;
}

const countWords = (s: string): number => s.split(/\s+/).filter(Boolean).length;

export function checkReply(text: string, facts: NarratorFacts): NarratorError[] {
  const errors: NarratorError[] = [];
  const parts = splitReply(text);
  if (!parts) return [{ kind: 'tags', detail: 'unknown or repeated tag, or text outside a tag' }];

  const expected: Tag[] = TAGS.filter(
    (t) => (t !== 'RECAP' || facts.previous_event != null) && (t !== 'COMPANION' || facts.companion?.speak === true),
  );
  const found = [...parts.keys()];
  if (found.join() !== expected.join()) {
    errors.push({ kind: 'tags', detail: `expected ${expected.join(', ')}; found ${found.join(', ')}` });
  }

  for (const [tag, content] of parts) {
    const limit = WORD_LIMITS[tag];
    if (limit !== undefined && countWords(content) > limit) {
      errors.push({ kind: 'length', detail: `${tag}: ${countWords(content)} words (max ${limit})` });
    }
    if (tag === 'MEMORY') continue; // holds the cell id
    let withoutItems = content;
    for (const item of facts.event?.items ?? []) withoutItems = withoutItems.split(item).join('');
    if (/\d/.test(withoutItems)) errors.push({ kind: 'numbers', detail: `${tag}: contains digits` });
  }
  return errors;
}
