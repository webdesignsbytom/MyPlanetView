import { beforeEach, describe, expect, it, vi } from 'vitest';
import { CROSS_FADE_SECONDS, slideshowPainter } from '@/utils/travelVideos/drawSlideshow';
import { slideshowPlan } from '@/utils/travelVideos/videoRules';
import { VIDEO_LAYOUT } from '@/utils/travelVideos/videoDrawing';
import { DISPLAY_BUSINESS_URL } from '@/utils/constants/constants';
import { FakePath2D, fakeContext, textsDrawn, wordsInBands } from '../shareCard/fakeCanvas';

// The photo slideshow on the share cards' ticket (24 Dec 2026, the user's wish: "ship them to the
// live side replacing the old ones"), Navy, Cream or Admit one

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

const photo = (id, countryCode, takenAt, extra = {}) => ({ id, countryCode, takenAt, kind: 'PHOTO', displayUrl: `https://x/${id}.jpg`, ...extra });
const picture = (id) => ({ id, width: 1600, height: 1200 });
// The ticket frames (each drawn once on a canvas of its own) a moment of the video shows
const frameAt = (painter, t) => {
  const ctx = fakeContext();
  painter.draw(ctx, t);
  return ctx;
};
const ticketsIn = (ctx) => ctx.calls.filter((c) => c.name === 'drawImage').map((c) => contexts.find((x) => x.canvas === c.args[0])).filter(Boolean);
const frameCount = () => contexts.filter((ctx) => ctx.canvas?.height === VIDEO_LAYOUT.height).length;
// Every word clear of a story's bands, but the site's address on a ticket, which sits where the share cards' stories have it
const inBands = (ctx) => wordsInBands(ctx, VIDEO_LAYOUT).filter((line) => !line.startsWith('MYPLANETVIEW.ME'));

describe('slideshowPainter', () => {
  const photos = [photo('p1', 'GB', '2019-03-01T10:00:00Z'), photo('p2', 'FR', '2020-06-01T10:00:00Z'), photo('p3', 'FR', '2020-06-02T10:00:00Z')];
  const plan = slideshowPlan(photos);
  const map = { name: 'Charlie & Alex’s travels', splitUk: false };
  const pictures = new Map(photos.map((p) => [p.id, picture(p.id)]));
  const slide = (test) => plan.slides.find(test);
  const settled = (s) => s.at + CROSS_FADE_SECONDS + 0.1;

  it('opens on a ticket with the world and what’s to come, and ends on “The end” with its photos as prints', async () => {
    const painter = await slideshowPainter({ map, plan, pictures });
    const [intro] = ticketsIn(frameAt(painter, 0.5));
    expect(textsDrawn(intro)).toEqual(expect.arrayContaining(['A TRAVEL FILM', map.name, '3 photos · 2 countries', '2019 – 2020']));
    const [end] = ticketsIn(frameAt(painter, plan.seconds - 0.1));
    expect(textsDrawn(end)).toEqual(expect.arrayContaining(['THE END', map.name, 'Thanks for watching']));
    const prints = end.calls.filter((c) => c.name === 'drawImage').map((c) => c.args[0]);
    for (const id of ['p1', 'p2', 'p3']) expect(prints).toContain(pictures.get(id));
  });

  it('puts a ticket with each country’s name, month and stop before its photos, drawn once', async () => {
    const painter = await slideshowPainter({ map, plan, pictures });
    const gb = slide((s) => s.kind === 'title' && s.countryCode === 'GB');
    expect(textsDrawn(ticketsIn(frameAt(painter, settled(gb)))[0])).toEqual(expect.arrayContaining(['NEXT STOP', 'United Kingdom', 'March 2019', 'STOP 1 OF 2']));
    const fr = slide((s) => s.kind === 'title' && s.countryCode === 'FR');
    expect(textsDrawn(ticketsIn(frameAt(painter, settled(fr)))[0])).toEqual(expect.arrayContaining(['France', 'June 2020', 'STOP 2 OF 2']));
    const made = frameCount();
    frameAt(painter, settled(fr) + 0.2);
    expect(frameCount()).toBe(made);
  });

  it('shows a photo across the frame, its number, country and month on a ticket at the foot', async () => {
    const painter = await slideshowPainter({ map, plan, pictures });
    const second = slide((s) => s.kind === 'photo' && s.photo.id === 'p2');
    const ctx = frameAt(painter, settled(second));
    const image = ctx.calls.find((c) => c.name === 'drawImage');
    expect(image.args[0]).toBe(pictures.get('p2'));
    // Filling the frame, a little zoomed for the slow pan
    expect(image.args[4]).toBeGreaterThan(VIDEO_LAYOUT.height);
    expect(textsDrawn(ctx)).toEqual(expect.arrayContaining(['PHOTO 2 OF 3', 'France', 'June 2020', DISPLAY_BUSINESS_URL.toUpperCase()]));
    expect(wordsInBands(ctx, VIDEO_LAYOUT)).toEqual([]);
  });

  it('moves a photo slowly while it shows', async () => {
    const painter = await slideshowPainter({ map, plan, pictures });
    const first = slide((s) => s.kind === 'photo');
    const placeAt = (t) => frameAt(painter, t).calls.find((c) => c.name === 'drawImage').args.slice(1);
    expect(placeAt(settled(first))).not.toEqual(placeAt(first.at + first.seconds - 0.1));
  });

  it('shows a photo whose picture didn’t load as black, still on its ticket', async () => {
    const painter = await slideshowPainter({ map, plan, pictures: new Map() });
    const first = slide((s) => s.kind === 'photo');
    const ctx = frameAt(painter, settled(first));
    expect(ctx.calls.some((c) => c.name === 'drawImage')).toBe(false);
    expect(textsDrawn(ctx)).toEqual(expect.arrayContaining(['PHOTO 1 OF 3', 'United Kingdom', 'March 2019']));
  });

  it('cross-fades from one slide into the next', async () => {
    const painter = await slideshowPainter({ map, plan, pictures });
    const first = slide((s) => s.kind === 'photo');
    const images = frameAt(painter, first.at + CROSS_FADE_SECONDS / 2).calls.filter((c) => c.name === 'drawImage');
    // The country's ticket under, the photo fading in over it
    expect(textsDrawn(contexts.find((x) => x.canvas === images[0].args[0]))).toContain('NEXT STOP');
    expect(images.at(-1).args[0]).toBe(pictures.get('p1'));
    expect(images.at(-1).alpha).toBeGreaterThan(0);
    expect(images.at(-1).alpha).toBeLessThan(1);
  });

  it('is drawn on the ticket chosen', async () => {
    const window = await slideshowPainter({ map, plan, pictures, look: 'window' });
    expect(textsDrawn(ticketsIn(frameAt(window, 0.5))[0])).toContain('ADMIT ONE');
    expect(textsDrawn(frameAt(window, settled(slide((s) => s.kind === 'photo'))))).toContain('ADMIT ONE  ·  PHOTO 1 OF 3');
  });

  it('keeps every word clear of the apps’ bands', async () => {
    const painter = await slideshowPainter({ map, plan, pictures });
    for (const s of plan.slides) {
      const ctx = frameAt(painter, s.at + s.seconds / 2);
      expect(inBands(ctx), s.kind).toEqual([]);
      for (const ticket of ticketsIn(ctx)) expect(inBands(ticket), s.kind).toEqual([]);
    }
  });
});
