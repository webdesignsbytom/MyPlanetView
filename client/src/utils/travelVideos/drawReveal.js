// The map reveal (job 8; "build this first: it's the strongest of the three") on the share cards'
// ticket (24 Dec 2026, the user's wish: "ship them to the live side replacing the old ones";
// utils/pictures/ticketPictures.js), Navy, Cream or Admit one (`look`, the person's choice): the
// world on the ticket filling in country by country in the order visited, the count on its title
// and stub climbing, the place just reached and its year under it, and it ends on the continents.
// Each new country cross-fades in with the ticket's words. A frame is drawn once and kept while
// it shows.
import { frameCanvas, revealFrame, ticketFramesReady } from '@/utils/pictures/ticketPictures';
import { easeOut, frameStore, word } from './videoDrawing';
import { progressOf } from './videoRules';

// How long a place takes to come in, and the ending
const FADE_SECONDS = 0.3;
const END_SECONDS = 0.4;

/**
 * Get a reveal ready to draw: fonts loaded. -> `{ draw(ctx, t) }`
 * @param {{ map, timeline, continents, look }} scene `timeline` from revealTimeline, `continents`
 *   the map's count for the ending, `look` the ticket
 */
export async function revealPainter({ map, timeline, continents = null, look = 'navy' }) {
  await ticketFramesReady();
  const events = timeline.events;
  const base = { name: map.name, splitUk: Boolean(map.splitUk), inWorld: map.stats?.countriesInWorld };
  const ending = continents ? `${continents} ${word(continents, 'continent', 'continents')}` : 'My travels so far';
  // A frame for each count of places reached (-1 before the first), and the ending's
  const frame = frameStore((key) =>
    frameCanvas((ctx) => {
      const shown = key === 'end' ? events : events.slice(0, key + 1);
      const latest = shown.at(-1) ?? null;
      revealFrame(ctx, look, { ...base, codes: shown.map((event) => event.code), count: latest?.count ?? 0, latest, ending: key === 'end' ? ending : latest ? null : 'My travel map' });
    }),
  );

  function draw(ctx, t) {
    let reached = -1;
    while (reached + 1 < events.length && events[reached + 1].at <= t) reached += 1;
    const end = timeline.outroAt == null ? 0 : progressOf(t, timeline.outroAt, END_SECONDS);
    const now = end > 0 ? 'end' : reached;
    const before = end > 0 ? reached : reached - 1;
    const p = end > 0 ? easeOut(end) : reached >= 0 ? easeOut(progressOf(t, events[reached].at, FADE_SECONDS)) : 1;
    if (p < 1) {
      ctx.drawImage(frame(before), 0, 0);
      ctx.save();
      ctx.globalAlpha = p;
      ctx.drawImage(frame(now), 0, 0);
      ctx.restore();
    } else {
      ctx.drawImage(frame(now), 0, 0);
    }
  }
  return { draw };
}
