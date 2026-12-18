import type { Roll } from './dice.ts';

/** One line of a log; the dice are always shown to the player. */
export interface LogEntry {
  text: string;
  rolls?: Roll[];
}
