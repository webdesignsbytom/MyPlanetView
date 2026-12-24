import { beforeEach, describe, expect, it, vi } from 'vitest';
import { revealPainter } from '@/utils/travelVideos/drawReveal';
import { revealPlaces, revealTimeline } from '@/utils/travelVideos/videoRules';
import { VIDEO_LAYOUT } from '@/utils/travelVideos/videoDrawing';
import { countryName } from '@/utils/map/countries';
import { FakePath2D, fakeContext, textsDrawn, wordsInBands } from '../shareCard/fakeCanvas';

// The map reveal on the share cards' ticket (24 Dec 2026, the user's wish: "ship them to the live
// side replacing the old ones"), Navy, Cream or Admit one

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
// The ticket frames a moment of the video shows (each drawn once on a canvas of its own), and how see-through each is
const framesAt = (painter, t) => {
  const ctx = fakeContext();
  painter.draw(ctx, t);
  return ctx.calls.filter((c) => c.name === 'drawImage').map((c) => ({ ctx: contexts.find((x) => x.canvas === c.args[0]), alpha: c.alpha ?? 1 }));
};
const wordsAt = (painter, t) => textsDrawn(framesAt(painter, t).at(-1).ctx);
const frameCount = () => contexts.filter((ctx) => ctx.canvas?.height === VIDEO_LAYOUT.height).length;
// Every word clear of a story's bands, but the site's address, which sits where the share cards' stories have it
const inBands = (ctx) => wordsInBands(ctx, VIDEO_LAYOUT).filter((line) => !line.startsWith('MYPLANETVIEW.ME'));

describe('revealPainter', () => {
  const places = revealPlaces([visit('GB', '1990-01-14'), visit('FR', '2014-06-01'), visit('IT', '2016-05-01')]);
  const timeline = revealTimeline(places, { seconds: 10 });
  const [gb, fr, it3] = timeline.events;
  const map = { name: 'Charlie & Alex’s travels', splitUk: false, stats: { countriesInWorld: 195 } };

  it('counts up on the ticket as each place is reached, the place and its year under the count', async () => {
    const painter = await revealPainter({ map, timeline, continents: 1 });
    expect(wordsAt(painter, gb.at - 0.1)).toEqual(expect.arrayContaining(['CHARLIE & ALEX’S TRAVELS', '0 countries', 'My travel map']));
    expect(wordsAt(painter, gb.at + 0.5)).toEqual(expect.arrayContaining(['1 country', `${countryName('GB')}, 1990`]));
    expect(wordsAt(painter, fr.at + 0.5)).toEqual(expect.arrayContaining(['2 countries', 'France, 2014']));
    expect(wordsAt(painter, it3.at + 0.5)).toEqual(expect.arrayContaining(['3 countries', 'Italy, 2016']));
  });

  it('fades each new place in over the one before', async () => {
    const painter = await revealPainter({ map, timeline });
    const [under, over] = framesAt(painter, fr.at + 0.1);
    expect(textsDrawn(under.ctx)).toContain('1 country');
    expect(textsDrawn(over.ctx)).toContain('2 countries');
    expect(over.alpha).toBeGreaterThan(0);
    expect(over.alpha).toBeLessThan(1);
    expect(framesAt(painter, fr.at + 0.5)).toHaveLength(1);
  });

  it('ends on every place and the continents', async () => {
    const painter = await revealPainter({ map, timeline, continents: 1 });
    const end = wordsAt(painter, 9.9);
    expect(end).toEqual(expect.arrayContaining(['3 countries', '1 continent']));
    expect(end).not.toContain('Italy, 2016');
    const noContinents = await revealPainter({ map, timeline });
    expect(wordsAt(noContinents, 9.9)).toContain('My travels so far');
  });

  it('draws each ticket once, however many frames show it', async () => {
    const painter = await revealPainter({ map, timeline });
    framesAt(painter, gb.at + 0.5);
    const drawn = frameCount();
    framesAt(painter, gb.at + 0.7);
    framesAt(painter, fr.at - 0.1);
    expect(frameCount()).toBe(drawn);
    framesAt(painter, fr.at + 0.5);
    expect(frameCount()).toBe(drawn + 1);
  });

  it('is drawn on the ticket chosen', async () => {
    const window = await revealPainter({ map, timeline, look: 'window' });
    expect(wordsAt(window, 5)).toContain('ADMIT ONE');
    const navy = await revealPainter({ map, timeline, look: 'navy' });
    expect(wordsAt(navy, 5)).not.toContain('ADMIT ONE');
  });

  it('keeps its words clear of the apps’ bands, all the way through', async () => {
    const painter = await revealPainter({ map, timeline, continents: 1 });
    for (const t of [0, 1.2, 3.6, 6, 8.5, 9.99]) for (const { ctx } of framesAt(painter, t)) expect(inBands(ctx), `at ${t}`).toEqual([]);
  });

  it('shows a reveal of no places as an empty map and a nought', async () => {
    const painter = await revealPainter({ map, timeline: revealTimeline([], { seconds: 3 }) });
    expect(wordsAt(painter, 1)).toEqual(expect.arrayContaining(['0 countries']));
  });
});
