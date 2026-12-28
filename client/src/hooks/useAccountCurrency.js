import { useCallback, useEffect, useState } from 'react';
// Auth
import { useAuth } from '@/auth/AuthContext';
// API
import { getBilling, saveCurrency } from '@/api/plansApi';
// Hooks
import useShownCurrency from '@/hooks/useShownCurrency';
// Utils
import { currencyOf } from '@/utils/constants/plans';
import { pickCurrency, pickedCurrency } from '@/utils/plans/currency';

/**
 * The currency a page shows prices in, and the picker's choice (docs/API.md "Prices in your
 * currency"): signed out, this browser's (its pick, else its guess); signed in, the account's from
 * GET /billing, which is `fixed` once it's billed in one. A pick is kept in this browser and, signed
 * in, on the account (PUT /billing/currency), so its emails and Checkout use it too.
 * -> `{ currency, fixed, pick(code) }`
 */
export default function useAccountCurrency() {
  const { user } = useAuth();
  const userId = user?.id ?? null;
  const [account, setAccount] = useState({ userId: null, currency: null, fixed: false });

  useEffect(() => {
    if (!userId) return undefined;
    let alive = true;
    getBilling().then(
      (billing) => {
        if (!alive) return;
        const currency = currencyOf(billing?.currency);
        setAccount({ userId, currency, fixed: Boolean(billing?.currencyFixed) });
        // This browser follows the account, so the next page shows its prices from the start, not
        // the time zone's guess until GET /billing answers (28 Dec 2026: a UK account signed in on
        // a browser with no pick saw dollars for a moment on each page)
        if (currency && currency !== pickedCurrency()) pickCurrency(currency);
      },
      // No answer: this browser's currency stands
      () => {},
    );
    return () => {
      alive = false;
    };
  }, [userId]);

  const mine = userId && account.userId === userId ? account : null;
  const currency = useShownCurrency(mine);
  const fixed = Boolean(mine?.fixed);

  const pick = useCallback(
    (code) => {
      const chosen = currencyOf(code);
      if (!chosen || fixed) return;
      pickCurrency(chosen);
      if (!userId) return;
      setAccount({ userId, currency: chosen, fixed: false });
      saveCurrency(chosen).then(
        (answer) => setAccount({ userId, currency: currencyOf(answer?.currency) ?? chosen, fixed: Boolean(answer?.fixed) }),
        // Not saved: this browser keeps the pick, and the next GET /billing sends it again
        () => {},
      );
    },
    [fixed, userId],
  );

  return { currency, fixed, pick };
}
