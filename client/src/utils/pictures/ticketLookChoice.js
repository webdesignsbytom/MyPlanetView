// The ticket each of the site's pictures is drawn on (24 Dec 2026, the user's decision: people
// pick Navy, Cream or Admit one for each picture, the choice remembered): kept on the device
// (localStorage) as { [picture]: look }, the poster's, the stories', each video's and the compare
// map's each its own. The looks are the share cards' (ticketCards.js TICKET_LOOKS).

export const TICKET_LOOK_KEY = 'mpv:ticketLooks';

/** The tickets, in the order offered. */
export const TICKET_LOOKS = Object.freeze([
  Object.freeze({ id: 'navy', label: 'Navy' }),
  Object.freeze({ id: 'cream', label: 'Cream' }),
  Object.freeze({ id: 'window', label: 'Admit one' }),
]);

export const DEFAULT_TICKET_LOOK = 'navy';

/** Whether `id` names one of the tickets. */
export const isTicketLook = (id) => TICKET_LOOKS.some((look) => look.id === id);

function keptAll() {
  try {
    const kept = JSON.parse(window.localStorage.getItem(TICKET_LOOK_KEY) || '{}');
    return kept && typeof kept === 'object' && !Array.isArray(kept) ? kept : {};
  } catch {
    return {};
  }
}

/** The ticket kept for this picture, else Navy. */
export function keptTicketLook(picture) {
  const look = keptAll()[picture];
  return isTicketLook(look) ? look : DEFAULT_TICKET_LOOK;
}

/** Keep this picture's ticket (anything else is ignored). */
export function keepTicketLook(picture, look) {
  if (!picture || !isTicketLook(look)) return;
  try {
    window.localStorage.setItem(TICKET_LOOK_KEY, JSON.stringify({ ...keptAll(), [picture]: look }));
  } catch {
    // Storage off: it's chosen for this picture only
  }
}
