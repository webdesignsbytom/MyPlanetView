import { useSyncExternalStore } from 'react';

const never = () => () => {};

/**
 * False in the first render (the build's pre-render, and hydration, which must draw the same),
 * true from then on in the browser. For what a pre-rendered page mustn't carry (the dropdowns'
 * `<button><selectedcontent>` was the first, 19 Nov 2026, the audit; it's put in by hand now,
 * hooks/useSelectBox.js).
 */
export default function useHydrated() {
  return useSyncExternalStore(
    never,
    () => true,
    () => false,
  );
}
