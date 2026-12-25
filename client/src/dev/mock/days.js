// Mock mode only: a day from a request, as the server's utils/travelValidation.js parseDateOnly
import { DATE_ONLY } from '../../utils/functions/dates.js';

/** Missing -> undefined, null or "" -> null, a real day "YYYY-MM-DD" -> a Date at UTC midnight. -> `{ ok, value }` */
export function parseDateOnly(input) {
  if (input === undefined) return { ok: true, value: undefined };
  if (input === null || input === '') return { ok: true, value: null };
  const match = typeof input === 'string' ? DATE_ONLY.exec(input) : null;
  if (!match) return { ok: false };
  const [, y, m, d] = match.map(Number);
  const date = new Date(Date.UTC(y, m - 1, d));
  if (date.getUTCFullYear() !== y || date.getUTCMonth() !== m - 1 || date.getUTCDate() !== d) return { ok: false };
  return { ok: true, value: date };
}
