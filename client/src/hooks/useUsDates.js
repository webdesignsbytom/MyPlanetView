import { useSyncExternalStore } from 'react';
// Utils
import { usesUsDates } from '@/utils/functions/usDates';

const never = () => () => {};

/**
 * Does this viewer read American dates (utils/functions/usDates.js)? False in the first render, as
 * the pre-rendered pages are drawn, then the browser's straight after hydration. For dates on the
 * pre-rendered pages, which pass it to the date helpers as `us`; elsewhere the helpers ask the
 * browser themselves.
 */
export default function useUsDates() {
  return useSyncExternalStore(never, usesUsDates, () => false);
}
