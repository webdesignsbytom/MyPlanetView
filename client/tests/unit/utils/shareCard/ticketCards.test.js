// The share cards' ticket designs (22 Dec 2026, the user's wish: the share card lab's designs "put
// in", people choosing which one they share and, on a card with a map, its map style): which
// designs a card is offered, and what each draws from the card's words and its `ticket` ones
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { CARD_DESIGNS, MAP_STYLES, TICKET_PARTS, cardDesigns, drawTicketCard, mapStyleById } from '@/utils/shareCard/ticketCards';
import { FakePath2D, fakeContext, textsDrawn } from './fakeCanvas';

let contexts;
beforeEach(() => {
  contexts = [];
  vi.stubGlobal('Path2D', FakePath2D);
  vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockImplementation(function () {
    const ctx = fakeContext(this);
    contexts.push(ctx);
    return ctx;
  });
  vi.spyOn(HTMLCanvasElement.prototype, 'toBlob').mockImplementation((callback, type) => callback(new Blob(['png'], { type })));
});

// The card's own canvas: the first one made the card's size
const cardContext = () => contexts.find((ctx) => ctx.canvas?.width === 1080);
const texts = () => textsDrawn(cardContext());

const MAP_CARD = { kind: 'map', kicker: 'My travel map', title: 'Our map', highlight: ['FR'], stats: [{ value: 1, label: 'country' }] };
const YEAR = {
  kind: 'year',
  kicker: 'Our map',
  title: '2025 in travel',
  highlight: ['FR', 'IT'],
  stats: [{ value: 2, label: 'countries' }],
  ticket: {
    title: '2025',
    tagline: 'My year in travel',
    trips: [
      { title: 'Italian summer', month: 6, dates: '1 – 14 July 2025', places: ['Italy'] },
      { title: 'Somewhere', month: null, dates: '', places: [] },
    ],
    countries: [
      { code: 'FR', name: 'France', month: 2, isNew: false },
      { code: 'IT', name: 'Italy', month: null, isNew: true },
    ],
  },
};

describe('cardDesigns', () => {
  it('offers each kind of card its designs, a map card’s with a map', () => {
    expect(cardDesigns(MAP_CARD).map((design) => design.id)).toEqual(['ticketNavyOpen', 'ticketCreamOpen', 'ticketWindowOpen']);
    expect(cardDesigns(MAP_CARD).every((design) => design.map)).toBe(true);
    expect(cardDesigns({ kind: 'medal' }).some((design) => design.map)).toBe(false);
    expect(cardDesigns({ kind: 'trip' }).map((design) => design.id)).toEqual(['tripRouteNavy', 'tripRouteCream', 'tripRouteBurgundy']);
    expect(cardDesigns({ kind: 'badge' }).map((design) => design.id)).toEqual(['extraNavyCircles', 'extraCreamCircles', 'extraWindowCircles']);
    // Every design has a name, in all three colours
    for (const designs of Object.values(CARD_DESIGNS)) {
      expect(designs.length % 3).toBe(0);
      expect(designs.every((design) => design.name)).toBe(true);
    }
  });

  it('leaves out a year cover with nothing to show, and the map where a photo takes its place', () => {
    expect(cardDesigns(YEAR)).toHaveLength(12);
    // Only the months cover has a map
    expect(cardDesigns(YEAR).filter((design) => design.map).map((design) => design.id)).toEqual(['yearMonths', 'yearMonthsCream', 'yearMonthsWindow']);
    const noTrips = cardDesigns({ ...YEAR, ticket: { ...YEAR.ticket, trips: [] } }).map((design) => design.id);
    expect(noTrips.some((id) => id.startsWith('yearStack'))).toBe(false);
    expect(noTrips).toHaveLength(9);
    const noCountries = cardDesigns({ ...YEAR, ticket: { ...YEAR.ticket, countries: [] } }).map((design) => design.id);
    expect(noCountries.some((id) => id.startsWith('yearShapes'))).toBe(false);
    expect(cardDesigns({ kind: 'bucket', photo: '/a.webp' }).some((design) => design.map)).toBe(false);
    expect(cardDesigns({ kind: 'bucket', photo: null }).every((design) => design.map)).toBe(true);
    expect(cardDesigns({ title: 'No kind' })).toEqual([]);
  });
});

describe('mapStyleById', () => {
  it('finds a map style, or none for the design’s own', () => {
    expect(MAP_STYLES).toHaveLength(12);
    expect(mapStyleById('sepia').name).toBe('Sepia chart');
    expect(mapStyleById('nothing')).toBeNull();
    expect(mapStyleById(null)).toBeNull();
  });
});

describe('drawTicketCard', () => {
  it('refuses a design it doesn’t have', async () => {
    await expect(drawTicketCard({ ...MAP_CARD, design: 'nothing' })).rejects.toThrow('That design couldn’t be drawn.');
  });

  // 29 Dec 2026, the user's wish: "dont use the orginals anywhere and delete them": the map card
  // only on the bigger map, the boxed map's three gone
  it('offers the map card only with the bigger map, the boxed map’s designs gone', async () => {
    expect(CARD_DESIGNS.map.map((design) => [design.id, design.name])).toEqual([
      ['ticketNavyOpen', 'Navy ticket'],
      ['ticketCreamOpen', 'Cream ticket'],
      ['ticketWindowOpen', 'Admit one ticket'],
    ]);
    for (const design of ['ticketNavy', 'ticketCream', 'ticketWindow']) {
      await expect(drawTicketCard({ ...MAP_CARD, design })).rejects.toThrow('That design couldn’t be drawn.');
    }
  });

  it('draws a map card as a post or a story, its words and the site', async () => {
    const blob = await drawTicketCard({ ...MAP_CARD, design: 'ticketNavyOpen' });
    expect(blob.type).toBe('image/png');
    expect(cardContext().canvas.height).toBe(1350);
    expect(texts()).toEqual(expect.arrayContaining(['MY TRAVEL MAP', 'Our map', '1 COUNTRY', 'MYPLANETVIEW.ME']));
    contexts = [];
    await drawTicketCard({ ...MAP_CARD, design: 'ticketCreamOpen', format: 'story' });
    expect(cardContext().canvas.height).toBe(1920);
  });

  it('draws the map in the map style chosen, else the design’s own', async () => {
    const sea = '#8fbcd9';
    await drawTicketCard({ ...MAP_CARD, design: 'ticketNavyOpen', mapStyle: 'blue-classic' });
    expect(cardContext().calls.some((call) => call.name === 'fillRect' && call.fillStyle === sea)).toBe(true);
    contexts = [];
    await drawTicketCard({ ...MAP_CARD, design: 'ticketNavyOpen' });
    expect(cardContext().calls.some((call) => call.name === 'fillRect' && call.fillStyle === sea)).toBe(false);
  });

  it('draws the design’s own words over the card’s: a year cover’s year, trips and months', async () => {
    await drawTicketCard({ ...YEAR, design: 'yearStack' });
    expect(texts()).toEqual(expect.arrayContaining(['2025', 'My year in travel', 'Italian summer', '1 – 14 JULY 2025  ·  ITALY', 'Somewhere', 'JUL', 'TRIP', '2 TRIPS']));
    expect(texts()).not.toContain('2025 in travel');
    contexts = [];
    await drawTicketCard({ ...YEAR, design: 'yearShapesCream' });
    // A country with no month says none
    expect(texts()).toEqual(expect.arrayContaining(['France', 'Italy', 'March', 'NEW']));
    expect(texts().some((text) => String(text).includes('undefined'))).toBe(false);
  });

  it('draws a trip’s stops with their days and nights, leaving out what isn’t known', async () => {
    const trip = {
      kind: 'trip',
      kicker: 'My trip',
      title: 'Spring',
      highlight: [],
      stats: [],
      ticket: {
        tagline: '12 – 20 April 2025',
        started: 'Apr 2025',
        days: 9,
        stops: [
          { code: 'FR', name: 'France', date: '12 APR', day: 1, nights: 3, isNew: false },
          { code: 'IT', name: 'Italy', date: '15 APR', day: 4, nights: null, isNew: true },
        ],
      },
    };
    await drawTicketCard({ ...trip, design: 'tripRouteNavy' });
    expect(texts()).toEqual(expect.arrayContaining(['APR 2025', 'Spring', '12 – 20 April 2025', 'France', 'Italy', '12 APR', '3 NIGHTS', 'NEW', '9']));
    expect(texts().filter((text) => String(text).endsWith('NIGHTS') || String(text).endsWith('NIGHT'))).toEqual(['3 NIGHTS']);
    contexts = [];
    // No dates: no strip of days
    await drawTicketCard({ ...trip, ticket: { ...trip.ticket, tagline: '', started: '', days: null, stops: trip.ticket.stops.map((stop) => ({ ...stop, date: '', day: null, nights: null })) }, design: 'tripRouteCream' });
    expect(texts()).not.toContain('9');
    expect(texts().some((text) => String(text).includes('undefined') || String(text).includes('null'))).toBe(false);
  });

  it('draws a country badge as little badges of its countries, the last the one that earned it', async () => {
    const badge = { kind: 'badge', title: 'Three countries', highlight: [], stats: [], badge: { icon: null, short: '3' }, ticket: { kicker: 'New badge', corner: '22 DEC 2026', captions: [], badgeCountries: ['FR', 'IT', 'ES'] } };
    await drawTicketCard({ ...badge, design: 'extraNavyCircles' });
    expect(texts()).toEqual(expect.arrayContaining(['NEW BADGE', 'Three countries', '22 DEC 2026', 'France', 'Italy', 'Spain']));
  });

  it('draws any other badge as its icon in one navy and gold badge', async () => {
    const icon = { viewBox: [0, 0, 512, 512], paths: ['M0 0L10 10'] };
    const badge = { kind: 'badge', title: 'Six continents', highlight: [], stats: [], badge: { icon, short: '6' }, ticket: { kicker: 'New badge', corner: '', captions: [], badgeCountries: null } };
    await drawTicketCard({ ...badge, design: 'extraCreamCircles' });
    const iconFill = cardContext().calls.find((call) => call.name === 'fill' && call.args[0] instanceof FakePath2D && call.args[0].d === 'M0 0L10 10');
    expect(iconFill.fillStyle).toBe('#e6c36f');
    expect(texts()).toContain('6');
  });

  it('draws a medal’s “Awarded to” only with a name', async () => {
    vi.stubGlobal(
      'Image',
      class {
        decode() {
          return Promise.resolve();
        }
      },
    );
    const medal = { kind: 'medal', kicker: 'Silver medal', title: 'Malta', medal: 'silver', highlight: [], stats: [], ticket: { corner: '2 OF 3', person: 'Charlie' } };
    await drawTicketCard({ ...medal, design: 'ticketNavyMap' });
    expect(texts()).toEqual(expect.arrayContaining(['2 OF 3', 'AWARDED TO', 'Charlie']));
    contexts = [];
    await drawTicketCard({ ...medal, ticket: { corner: '2 OF 3', person: null }, design: 'ticketNavyMap' });
    expect(texts()).not.toContain('AWARDED TO');
    vi.unstubAllGlobals();
  });
});

describe('a photo on a ticket', () => {
  it('is a print with a thin white edge: 8 pixels round the photo', () => {
    const ctx = fakeContext();
    TICKET_PARTS.photoPrint(ctx, { x: 0, y: 0, width: 600, height: 400 }, { width: 1200, height: 800 });
    const paper = ctx.calls.find((c) => c.name === 'fillRect' && c.fillStyle === '#ffffff');
    const photo = ctx.calls.find((c) => c.name === 'rect');
    expect(paper.args[2] - photo.args[2]).toBe(16);
    expect(paper.args[3] - photo.args[3]).toBe(16);
  });
});
