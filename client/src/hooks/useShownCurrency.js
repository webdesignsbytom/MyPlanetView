import { useSyncExternalStore } from 'react';
// Utils
import { DEFAULT_CURRENCY, currencyOf } from '@/utils/constants/plans';
import { subscribeToCurrency, visitorCurrency } from '@/utils/plans/currency';

/**
 * The currency to show prices in (docs/API.md "Prices in your currency"): GET /billing's
 * `currency` once `billing` is known (signed in: the one it's billed in, else this browser's pick,
 * else its profile's, else its guess), else this browser's own (its pick, else its time zone's
 * guess). The first render is DEFAULT_CURRENCY's, as the pre-rendered pages are; the browser's
 * follows straight after hydration, and every change of pick.
 */
export default function useShownCurrency(billing = null) {
  const visitor = useSyncExternalStore(subscribeToCurrency, visitorCurrency, () => DEFAULT_CURRENCY);
  return currencyOf(billing?.currency) ?? visitor;
}
