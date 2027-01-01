// "Your year in travel" as stories (10 Dec 2026, job 7): one story-shaped picture (1080 × 1920)
// for each of the recap's slides (recapSlides), to post one after another: the cover, the
// places, the photos, the landmarks stamped, the trips and moments, and the year's card. Each on
// the share cards' ticket (24 Dec 2026, the user's wish: "ship them to the live side replacing the
// old ones"; utils/pictures/ticketPictures.js), Navy, Cream or Admit one (`look`, the person's
// choice), its words clear of a story's top and bottom bands. The photos' story shows three of the
// year's photos, a country's best each (the recap's highlights: the user's decision, the same day,
// over the old promise of no photos).
import { drawTicketStory } from '@/utils/pictures/ticketPictures';
import { DEFAULT_TICKET_LOOK } from '@/utils/pictures/ticketLookChoice';
import { YEAR_LAYOUTS, YEAR_LOOKS, cardDesigns, drawTicketCard } from '@/utils/shareCard/ticketCards';
import { designsKeptFirst, keptCardDesign } from '@/utils/shareCard/cardDesignChoice';
import { recapCardOptions, recapSlides } from './recap';

/** What each story shows, for its picture's description. */
export const STORY_NAMES = Object.freeze({
  cover: 'the cover',
  places: 'the places',
  photos: 'the photos',
  stamps: 'the landmarks stamped',
  trips: 'the trips and moments',
  share: 'the year’s card',
});

/** A story's file name, from the year's card's: "my-planet-view-2025-story-1.png". */
export const storyFileName = (cardFileName, index) => `${String(cardFileName || 'my-planet-view.png').replace(/\.png$/i, '')}-story-${index + 1}.png`;

/**
 * The year's card as the last story: the layout chosen for it on the share slide (the share card's
 * kept design, else its first) on the stories' ticket, and the map style kept with it. -> `{
 * design, mapStyle }`
 */
export function yearCardStoryDesign(card, look) {
  const designs = cardDesigns(card);
  const kept = keptCardDesign(card.kind);
  const [first] = designsKeptFirst(designs, kept.design);
  // The longest layout name the design starts with (Shapes and months over Shapes)
  const layout = [...YEAR_LAYOUTS].sort((a, b) => b.id.length - a.id.length).find((entry) => first?.id.startsWith(entry.id));
  const suffix = YEAR_LOOKS.find((entry) => entry.look === look)?.suffix ?? '';
  const design = (layout && designs.find((entry) => entry.id === `${layout.id}${suffix}`)) ?? first;
  return { design: design?.id ?? null, mapStyle: kept.mapStyle };
}

/**
 * One slide of a recap as a story (`kind`: recapSlides' cover, places, photos, stamps, trips or
 * share) on `look`'s ticket. `map` (its name, `splitUk`), `design` (the shown design, or null),
 * `occasion` (a look back's: `{ kind: 'newYear' }` or `{ kind: 'birthday', name }`), `closeUp`
 * (the year's card's map close up: the owner's choice on the last slide) and `age` (the year
 * since a birthday's) as the dialog has them. `whose` (utils/map/mapOwnerWords.js): a viewer's
 * stories are the owner's year, "Riley’s year in travel" (2 Jan 2027, the browser test run's finding 38).
 * -> a PNG blob
 */
export async function drawRecapStory(kind, { recap, map, design = null, occasion = null, closeUp = false, age = null, whose = null, look = DEFAULT_TICKET_LOOK }) {
  const card = recapCardOptions(recap, map, design, { closeUp, age, whose });
  if (kind === 'share' || !STORY_NAMES[kind]) {
    const chosen = yearCardStoryDesign(card, look);
    return drawTicketCard({ ...card, design: chosen.design, mapStyle: chosen.mapStyle, format: 'story' });
  }
  return drawTicketStory(kind, look, { recap, map, photos: recap.highlights ?? [], occasion, age, whose });
}

/**
 * Every slide of a recap as a story, in order, drawn one after another: `[{ kind, blob,
 * fileName, label }]` (`label` what it shows, for its description).
 */
export async function drawRecapStories(options) {
  const card = recapCardOptions(options.recap, options.map, options.design ?? null, { closeUp: options.closeUp, age: options.age ?? null, whose: options.whose ?? null });
  const stories = [];
  // The year in numbers has no story of its own: the year's card carries its numbers
  const slides = recapSlides(options.recap).filter((kind) => kind !== 'stats');
  for (const [i, kind] of slides.entries()) {
    const blob = await drawRecapStory(kind, options);
    stories.push({ kind, blob, fileName: storyFileName(card.fileName, i), label: STORY_NAMES[kind] ?? kind });
  }
  return stories;
}
