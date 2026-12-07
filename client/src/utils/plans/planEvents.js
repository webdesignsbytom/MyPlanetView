// The account's plan changed in this tab (a free trial started from the upgrade dialog, the
// account page or the Pricing page): whatever shows a map's limits reads them again, so a
// country that was full takes photos at once. A window event, as the pages that listen
// (the map, a trip) are far from the buttons.
const PLAN_CHANGED = 'mpv:plan-changed';

/** Tell the page the plan changed. */
export function announcePlanChanged() {
  if (typeof window !== 'undefined') window.dispatchEvent(new Event(PLAN_CHANGED));
}

/** Run `listener` each time it does. -> a function that stops listening */
export function onPlanChanged(listener) {
  if (typeof window === 'undefined') return () => {};
  window.addEventListener(PLAN_CHANGED, listener);
  return () => window.removeEventListener(PLAN_CHANGED, listener);
}
