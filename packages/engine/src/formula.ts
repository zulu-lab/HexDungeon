/**
 * Formulas in the data (CLAUDE.md, «Convenzioni dei dati»): numbers, dice ("1d4"), variables (level, hitDice, bab, spellLevel, opponentCmb,
 * classRanks, strMod…chaMod), + - * /, parentheses and floor/min/max. A numeric field holds a number or a formula.
 * Examples: "min(5, floor(level / 3))", "bab + wisMod", "2d8+1d10+3".
 */
import type { Roll } from './dice.ts';

export const FORMULA_VARIABLES = [
  'level', 'hitDice', 'hitDie', 'score', 'bab', 'classRanks', 'spellLevel', 'opponentCmb', 'strMod', 'dexMod', 'conMod', 'intMod', 'wisMod', 'chaMod', 'cr', 'depth', 'partySize',
  // data/crafting.json: prices in copper pieces, the item's caster level and the Craft check
  'price', 'basePrice', 'casterLevel', 'checkResult', 'dc', 'bonus', 'acBonus', 'strengthRating', 'charges',
] as const;
export type FormulaVariable = (typeof FORMULA_VARIABLES)[number];
export type FormulaVariables = Partial<Record<FormulaVariable, number>>;

type Node =
  | { kind: 'number'; value: number }
  | { kind: 'dice'; count: number; sides: number; text: string }
  | { kind: 'variable'; name: FormulaVariable }
  | { kind: 'negate'; operand: Node }
  | { kind: 'binary'; op: '+' | '-' | '*' | '/'; left: Node; right: Node }
  | { kind: 'call'; fn: 'floor' | 'min' | 'max'; args: Node[] };

const TOKEN = /\s*(\d+d\d+|\d+|[A-Za-z]+|[-+*/(),])/y;
const FUNCTIONS = new Set(['floor', 'min', 'max']);

function tokenize(text: string): string[] {
  const tokens: string[] = [];
  TOKEN.lastIndex = 0;
  while (TOKEN.lastIndex < text.trimEnd().length) {
    const start = TOKEN.lastIndex;
    const m = TOKEN.exec(text);
    if (!m) throw new Error(`Invalid formula "${text}" at ${start}`);
    tokens.push(m[1]!);
  }
  return tokens;
}

/** Parses a formula; throws on unknown variables, functions or bad syntax. */
export function parseFormula(text: string): Node {
  const tokens = tokenize(text);
  let i = 0;
  const peek = () => tokens[i];
  const next = () => {
    const t = tokens[i++];
    if (t === undefined) throw new Error(`Formula "${text}" ends too early`);
    return t;
  };
  const expect = (t: string) => {
    if (next() !== t) throw new Error(`Formula "${text}": expected "${t}"`);
  };

  function expression(): Node {
    let node = term();
    while (peek() === '+' || peek() === '-') node = { kind: 'binary', op: next() as '+' | '-', left: node, right: term() };
    return node;
  }
  function term(): Node {
    let node = unary();
    while (peek() === '*' || peek() === '/') node = { kind: 'binary', op: next() as '*' | '/', left: node, right: unary() };
    return node;
  }
  function unary(): Node {
    if (peek() === '-') {
      next();
      return { kind: 'negate', operand: unary() };
    }
    return primary();
  }
  function primary(): Node {
    const t = next();
    if (t === '(') {
      const node = expression();
      expect(')');
      return node;
    }
    const dice = /^(\d+)d(\d+)$/.exec(t);
    if (dice) return { kind: 'dice', count: Number(dice[1]), sides: Number(dice[2]), text: t };
    if (/^\d+$/.test(t)) return { kind: 'number', value: Number(t) };
    if (FUNCTIONS.has(t)) {
      expect('(');
      const args = [expression()];
      while (peek() === ',') {
        next();
        args.push(expression());
      }
      expect(')');
      if (t === 'floor' ? args.length !== 1 : args.length < 2) throw new Error(`Formula "${text}": ${t} arguments`);
      return { kind: 'call', fn: t as 'floor' | 'min' | 'max', args };
    }
    if ((FORMULA_VARIABLES as readonly string[]).includes(t)) return { kind: 'variable', name: t as FormulaVariable };
    throw new Error(`Formula "${text}": unknown name "${t}"`);
  }

  const node = expression();
  if (i !== tokens.length) throw new Error(`Formula "${text}": unexpected "${tokens[i]}"`);
  return node;
}

export interface FormulaResult {
  value: number;
  /** The dice rolled, to show the player. Empty when the formula has no dice or no generator was given. */
  rolls: Roll[];
}

/**
 * Evaluates a number or a formula. With a generator the dice are rolled; without one they count as their average
 * (useful for averages such as monster hit points). Missing variables throw.
 */
export function evaluateFormula(formula: number | string, vars: FormulaVariables = {}, rng?: () => number): FormulaResult {
  if (typeof formula === 'number') return { value: formula, rolls: [] };
  const rolls: Roll[] = [];
  const run = (n: Node): number => {
    switch (n.kind) {
      case 'number':
        return n.value;
      case 'dice': {
        if (!rng) return (n.count * (n.sides + 1)) / 2;
        const dice = Array.from({ length: n.count }, () => 1 + Math.floor(rng() * n.sides));
        const total = dice.reduce((s, d) => s + d, 0);
        rolls.push({ expression: n.text, dice, modifier: 0, total });
        return total;
      }
      case 'variable': {
        const v = vars[n.name];
        if (v === undefined) throw new Error(`Formula "${formula}": missing variable ${n.name}`);
        return v;
      }
      case 'negate':
        return -run(n.operand);
      case 'binary': {
        const l = run(n.left);
        const r = run(n.right);
        return n.op === '+' ? l + r : n.op === '-' ? l - r : n.op === '*' ? l * r : l / r;
      }
      case 'call': {
        const args = n.args.map(run);
        return n.fn === 'floor' ? Math.floor(args[0]!) : n.fn === 'min' ? Math.min(...args) : Math.max(...args);
      }
    }
  };
  return { value: run(parseFormula(formula)), rolls };
}
