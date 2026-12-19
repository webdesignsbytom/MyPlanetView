import { beforeEach, describe, expect, it, vi } from 'vitest';
import { REVEAL_CLOSE_UP_MAX, placeLine, revealBox, revealPainter, revealView } from '@/utils/travelVideos/drawReveal';
import { revealPlaces, revealStrings, revealTimeline } from '@/utils/travelVideos/videoRules';
import { VIDEO_LAYOUT } from '@/utils/travelVideos/videoDrawing';
import { MAP_BOTTOM_NO_ANTARCTICA, MAP_BOTTOM_WITH_ANTARCTICA, MAP_TOP, MAP_WIDTH } from '@/utils/shareCard/drawShareCard';
import { SHARE_CARD_ATLAS as A, TRAVEL_VIDEO_COLOURS as V } from '@/utils/constants/brandColours';
import { DISPLAY_BUSINESS_URL } from '@/utils/constants/constants';
import { countryName } from '@/utils/map/countries';
import { FakePath2D, fakeContext, textsDrawn, wordsInBands } from '../shareCard/fakeCanvas';

let contexts;
beforeEach(() => {
  contexts = [];
  vi.stubGlobal('Path2D', FakePath2D);
  vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockImplementation(function () {
    const ctx = fakeContext(this);
    contexts.push(ctx);
    return ctx;
  });
});

const visit = (countryCode, firstVisitedOn) => ({ countryCode, status: 'VISITED', firstVisitedOn, markedAt: null });

describe('the reveal’s map', () => {
  it('shows one country among its neighbours, places near each other close up, the rest of the world whole', () => {
    expect(revealView(['FR']).kind).toBe('crop');
    expect(revealView(['FR', 'IT', 'ES']).kind).toBe('crop');
    expect(revealView(['US', 'JP', 'AU']).kind).toBe('world');
    expect(revealView([]).kind).toBe('world');
    expect(revealView(['AQ']).kind).toBe('world');
  });

  it('sizes the world’s box by its shape, a close-up’s within limits', () => {
    const width = VIDEO_LAYOUT.width - 140;
    expect(revealBox({ kind: 'world' }, false).height).toBeCloseTo((MAP_BOTTOM_NO_ANTARCTICA - MAP_TOP) * (width / MAP_WIDTH));
    expect(revealBox({ kind: 'world' }, true).height).toBeCloseTo((MAP_BOTTOM_WITH_ANTARCTICA - MAP_TOP) * (width / MAP_WIDTH));
    expect(revealBox({ kind: 'crop', view: [0, 0, 100, 10] }, false).height).toBe(VIDEO_LAYOUT.closeUpMin);
    expect(revealBox({ kind: 'crop', view: [0, 0, 100, 1000] }, false).height).toBe(REVEAL_CLOSE_UP_MAX);
    // Under the title's gold rule, as the share card's map
    expect(revealBox({ kind: 'world' }, false).y).toBe(VIDEO_LAYOUT.contentTop);
  });

  it('names the place reached and the year it was first visited', () => {
    expect(placeLine({ code: 'FR', year: 2014 })).toBe('France · 2014');
    expect(placeLine({ code: 'JP', year: null })).toBe('Japan');
    expect(placeLine(null)).toBe('');
  });
});

describe('revealPainter', () => {
  // Ten seconds: a second's intro, the places 7/3 seconds apart from 1, the total from 8
  const places = revealPlaces([visit('GB', '1990-01-14'), visit('FR', '2014-06-01'), visit('IT', '2016-05-01')]);
  const timeline = revealTimeline(places, { seconds: 10 });
  const strings = revealStrings([{ from: 'FR', to: 'GB' }, { from: 'FR', to: 'IT' }], timeline);
  const map = { name: 'Charlie & Alex’s travels', splitUk: false };
  const design = { string: '#00aa11', countries: { FR: '#112233' } };
  const frameAt = (painter, t) => {
    const ctx = fakeContext();
    painter.draw(ctx, t);
    return ctx;
  };

  it('draws the title once, and the count climbing as each place is reached', async () => {
    const painter = await revealPainter({ map, design, timeline, strings, continents: 1 });
    expect(textsDrawn(contexts[0])).toEqual(expect.arrayContaining(['MY TRAVELS', map.name, DISPLAY_BUSINESS_URL]));

    const before = textsDrawn(frameAt(painter, 0.5));
    expect(before).toEqual(expect.arrayContaining(['0', 'COUNTRIES']));
    expect(before.some((text) => text.includes('·'))).toBe(false);

    expect(textsDrawn(frameAt(painter, 1.2))).toEqual(expect.arrayContaining(['1', 'COUNTRY', `${countryName('GB')} · 1990`]));
    expect(textsDrawn(frameAt(painter, 3.6))).toEqual(expect.arrayContaining(['2', 'COUNTRIES', 'France · 2014']));
  });

  it('ends on the total, the continents and where to make your own', async () => {
    const painter = await revealPainter({ map, design, timeline, strings, continents: 1 });
    const end = textsDrawn(frameAt(painter, 9.9));
    expect(end).toEqual(expect.arrayContaining(['3', 'COUNTRIES', '1 continent', 'Map your own travels at']));
    expect(end).not.toContain('Italy · 2016');
  });

  // 19 Dec 2026, the user's wish ("update them all"): the share card's new look, the watercolour
  // map in a box with rounded corners under the title's rule, never the poster frame
  it('is drawn in the share card’s look: cream paper, the watercolour map, the site in gold', async () => {
    const painter = await revealPainter({ map, design, timeline, strings, continents: 1 });
    const [still, layer] = contexts;
    expect(still.calls[0]).toMatchObject({ name: 'fillRect', fillStyle: A.paper, args: [0, 0, 1080, 1920] });
    const site = still.calls.findLast((c) => c.name === 'fillText');
    expect([site.args[0], site.fillStyle, site.at[1]]).toEqual([DISPLAY_BUSINESS_URL, A.goldInk, VIDEO_LAYOUT.siteLineY]);
    frameAt(painter, 0.5);
    expect(layer.calls.some((c) => c.name === 'fillRect' && c.fillStyle === A.water.base)).toBe(true);
    const fonts = frameAt(painter, 9.9).calls.filter((c) => c.name === 'fillText').map((c) => c.font);
    expect(fonts.every((f) => f.endsWith('Gelasio'))).toBe(true);
  });

  it('fades a place in, in the design’s colour, under its star', async () => {
    const painter = await revealPainter({ map, design, timeline, strings });
    const france = timeline.events[1].at;
    const ctx = frameAt(painter, france + 0.1);
    const fills = ctx.calls.filter((c) => c.name === 'fill' && c.fillStyle === '#112233');
    expect(fills.length).toBeGreaterThan(0);
    expect(fills.every((c) => c.alpha > 0 && c.alpha < 1)).toBe(true);
    expect(ctx.calls.some((c) => c.name === 'fill' && c.fillStyle === V.star)).toBe(true);
  });

  it('draws the map’s strings in its design’s colour as their second end is reached', async () => {
    const painter = await revealPainter({ map, design, timeline, strings });
    const strokesOf = (ctx) => ctx.calls.filter((c) => c.name === 'stroke' && c.strokeStyle === '#00aa11');
    expect(strokesOf(frameAt(painter, timeline.events[1].at - 0.1))).toHaveLength(0);
    expect(strokesOf(frameAt(painter, timeline.events[1].at + 0.2))).toHaveLength(1);
    expect(strokesOf(frameAt(painter, 9.5))).toHaveLength(2);
    const plain = await revealPainter({ map, design: null, timeline, strings });
    expect(frameAt(plain, 9.5).calls.filter((c) => c.name === 'stroke' && c.strokeStyle === V.string)).toHaveLength(2);
  });

  it('redraws the map only when another place has finished fading in', async () => {
    const painter = await revealPainter({ map, timeline, strings });
    const layer = contexts[1];
    frameAt(painter, 1.5);
    const drawn = layer.calls.length;
    frameAt(painter, 2);
    frameAt(painter, 3);
    expect(layer.calls.length).toBe(drawn);
    frameAt(painter, timeline.events[1].at + 0.5);
    expect(layer.calls.length).toBeGreaterThan(drawn);
  });

  it('keeps every word clear of the apps’ bands, all the way through', async () => {
    const painter = await revealPainter({ map, design, timeline, strings, continents: 1 });
    expect(wordsInBands(contexts[0], VIDEO_LAYOUT)).toEqual([]);
    for (const t of [0, 1.2, 3.6, 6, 8.5, 9.99]) expect(wordsInBands(frameAt(painter, t), VIDEO_LAYOUT)).toEqual([]);
  });

  it('shows a reveal of no places as an empty map and a nought', async () => {
    const painter = await revealPainter({ map, timeline: revealTimeline([], { seconds: 3 }) });
    expect(textsDrawn(frameAt(painter, 1))).toEqual(expect.arrayContaining(['0', 'COUNTRIES']));
  });
});
