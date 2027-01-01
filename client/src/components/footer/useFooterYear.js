/* global __BUILD_YEAR__ */
import { useSyncExternalStore } from 'react';

// A pre-rendered page says the year it was built in, and hydration needs the first render
// to say the same (__BUILD_YEAR__, vite.config.js); this year follows straight after.
// The footer's © line and the sign-in pages' slim line (FooterSlimLine) both read it
const noSubscription = () => () => {};
const thisYear = () => new Date().getFullYear();
const buildYear = () => __BUILD_YEAR__;

export default function useFooterYear() {
  return useSyncExternalStore(noSubscription, thisYear, buildYear);
}
