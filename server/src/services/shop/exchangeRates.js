// The day's exchange rates for the print shop's prices in other currencies (docs/history/HISTORY.md job 5;
// utils/shopCurrency.js): the European Central Bank's daily reference rates (free, no key, a new
// file each working day about 16:00 CET), read at most every 12 hours per instance and shared by
// every request; when they can't be read, the last good ones, else fixed rates a little above
// the market (FALLBACK_RATES). Pounds never ask: a pound is a pound.
import { FALLBACK_RATES, ecbDate, ratesFromEcb } from '../../utils/shopCurrency.js';
import { currencyOf } from '../../utils/constants/plans.js';
import { HOUR_MS, MINUTE_MS } from '../../utils/time.js';

export const ECB_RATES_URL = 'https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml';
const FRESH_MS = 12 * HOUR_MS;
// A read that failed is tried again sooner
const RETRY_MS = 30 * MINUTE_MS;
const TIMEOUT_MS = 5000;

let kept = null;
let inFlight = null;

async function readRates() {
  try {
    const res = await fetch(ECB_RATES_URL, { signal: AbortSignal.timeout(TIMEOUT_MS) });
    if (!res.ok) throw new Error(`ECB answered ${res.status}`);
    const xml = await res.text();
    const rates = ratesFromEcb(xml);
    if (!rates) throw new Error('ECB rates unreadable');
    return { rates, date: ecbDate(xml), live: true };
  } catch (err) {
    console.error('[shop] exchange rates failed, using', kept ? 'the last ones' : 'the fixed ones', err?.message);
    return null;
  }
}

/** -> `{ rates: { GBP: 1, USD, EUR, CAD, AUD }, date, live }`: how much of each a pound buys */
export async function shopRates() {
  if (kept && Date.now() < kept.until) return kept.data;
  if (inFlight) return inFlight;
  inFlight = (async () => {
    try {
      const read = await readRates();
      if (read) {
        kept = { data: read, until: Date.now() + FRESH_MS };
        return read;
      }
      const data = kept?.data ?? { rates: FALLBACK_RATES, date: null, live: false };
      kept = { data, until: Date.now() + RETRY_MS };
      return data;
    } finally {
      inFlight = null;
    }
  })();
  return inFlight;
}

/** How much of `currency` a pound buys today; 1 for pounds, without asking anyone. */
export async function shopRate(currency) {
  const code = currencyOf(currency) ?? 'GBP';
  if (code === 'GBP') return 1;
  const { rates } = await shopRates();
  return rates[code] ?? FALLBACK_RATES[code];
}

/** Tests only: forget the rates read */
export function forgetShopRates() {
  kept = null;
  inFlight = null;
}
